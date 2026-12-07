import argparse
from pathlib import Path

from carwash import QUESTIONS, judge, read_jsonl, run_groups

p = argparse.ArgumentParser(description="juge les réponses de run.py (c1 et c2), reprend là où ça s'est arrêté")
p.add_argument("--judge", default="nvidia/nemotron-3-ultra-550b-a55b:free")
p.add_argument("--responses", default="data/responses.jsonl")
args = p.parse_args()

# un fichier de verdicts par fichier de réponses et par juge
out = f"data/verdicts-{Path(args.responses).stem}-{args.judge.replace('/', '_').replace(':', '_')}.jsonl"
# une relance de run.py peut avoir refait une réponse en erreur, on garde la dernière bonne
answers = {(r["model"], r["variant"], r["run"]): r for r in read_jsonl(args.responses) if not r["error"]}
done = {(r["model"], r["variant"], r["run"]) for r in read_jsonl(out) if not r["error"]}
# une réponse vide ne se juge pas, elle compte à part
todo = [k for k, r in answers.items() if r["response"] and k not in done]
print(f"{len(todo)} réponses à juger avec {args.judge}")


def one(key):
    m, v, i = key
    row = {"model": m, "variant": v, "run": i, "judge": args.judge}
    try:
        return row | judge(args.judge, QUESTIONS[v], answers[key]["response"]) | {"error": None}
    except (RuntimeError, KeyError, IndexError, OSError) as e:
        return row | {"error": str(e)}


run_groups({"jugements": (todo, sum(1 for r in answers.values() if r["response"]))}, one, out)
