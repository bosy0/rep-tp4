import argparse
import json
from pathlib import Path

from carwash import JUDGE, JUDGE_URL, QUESTIONS, judge, judge_info, read_jsonl, run_groups

p = argparse.ArgumentParser(description="juge c1 et c2 avec le juge local (llama-server), reprend là où ça s'est arrêté")
p.add_argument("--responses", default="data/paper-responses.jsonl")
p.add_argument("--original", action="store_true", help="juge les 1 920 réponses publiées par le prof au lieu de --responses")
p.add_argument("--url", default=JUDGE_URL, help="adresse de llama-server")
p.add_argument("--judge-file", help="fichier gguf du juge, lu sur llama-server si absent")
args = p.parse_args()
info = judge_info(args.url, args.judge_file)

if args.original:
    # mêmes réponses que les tableaux du prof (results_rejudge_v1/v2.json), avec sa clé comme numéro de run
    answers = {}
    for v in ("V1", "V2"):
        for it in json.load(open(f"original/results_rejudge_{v.lower()}.json"))["items"]:
            answers[(it["model"], v, it["key"])] = {"response": it["response"], "question": it["question"]}
    name = "original"
else:
    # une relance de run.py peut avoir refait une réponse en erreur, on garde la dernière bonne
    answers = {(r["model"], r["variant"], r["run"]): r | {"question": QUESTIONS[r["variant"]]}
               for r in read_jsonl(args.responses) if not r["error"]}
    name = Path(args.responses).stem

# un fichier de verdicts par fichier de réponses et par fichier gguf du juge
out = f"data/verdicts-{name}-{Path(info['judge_file']).stem}.jsonl"
done = {(r["model"], r["variant"], r["run"]) for r in read_jsonl(out) if not r["error"]}
# une réponse vide ne se juge pas, elle compte à part
todo = [k for k, r in answers.items() if r["response"] and k not in done]
print(f"{len(todo)} réponses à juger avec {info['judge_file']}, dans {out}")


def one(key):
    m, v, i = key
    row = {"model": m, "variant": v, "run": i, "judge": JUDGE} | info
    try:
        return row | judge(answers[key]["question"], answers[key]["response"], args.url) | {"error": None}
    except (RuntimeError, KeyError, IndexError, OSError) as e:
        return row | {"error": str(e)}


run_groups({"jugements": (todo, sum(1 for r in answers.values() if r["response"]))}, one, out)
