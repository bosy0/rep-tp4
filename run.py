import argparse
import time

from carwash import QUESTIONS, chat, read_jsonl, run_all

# modèles gratuits d'openrouter au 7 décembre 2026 (copie de la liste dans data/free-models-2026-12-07.json).
# on laisse de côté openrouter/free et ~recursive/flint-latest (des alias qui changent de modèle),
# stealth/tinsel-alpha (anonyme, peut disparaître), scaledown/toolcall et lyria (pas de la discussion)
MODELS = [
    "google/gemma-4-26b-a4b-it:free",
    "google/gemma-4-31b-it:free",
    "liquid/lfm-3-1.7b:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3.5-lightning:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "particle-ai/particle-1:free",
    "recursive/flint-v1.1:free",
]

p = argparse.ArgumentParser(description="pose les questions v1 et v2 aux modèles gratuits, reprend là où ça s'est arrêté")
p.add_argument("--runs", type=int, default=50, help="lancements par modèle et par question")
p.add_argument("--models", nargs="+", default=MODELS)
p.add_argument("--out", default="data/responses.jsonl")
args = p.parse_args()

done = {(r["model"], r["variant"], r["run"]) for r in read_jsonl(args.out) if not r["error"]}
# boucle sur les lancements d'abord : si on coupe en route, chaque modèle a à peu près le même n
todo = [(m, v, i) for i in range(args.runs) for m in args.models for v in QUESTIONS if (m, v, i) not in done]
print(f"{len(todo)} appels à faire")


def ask(item):
    m, v, i = item
    row = {"model": m, "variant": v, "run": i, "temperature": 0.7}
    t0 = time.monotonic()
    try:
        # même réglage que l'étude : température 0.7, pas de prompt système
        d = chat(m, [{"role": "user", "content": QUESTIONS[v]}], 0.7)
        msg = d["choices"][0]["message"]
    except (RuntimeError, KeyError, IndexError, OSError) as e:
        return row | {"error": str(e)}
    return row | {
        "response": msg.get("content") or "",
        "served_model": d.get("model"),
        "provider": d.get("provider"),
        "id": d.get("id"),
        "created": d.get("created"),
        "usage": d.get("usage"),
        "latency": round(time.monotonic() - t0, 2),
        "error": None,
    }


run_all(todo, lambda it: it[0], ask, args.out)
