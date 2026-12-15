import argparse
import time

from carwash import OPENROUTER, QUESTIONS, chat, read_jsonl, run_groups

# modèles gratuits d'openrouter au 7 décembre 2026 (copie de la liste dans data/free-models-2026-12-07.json).
# on laisse de côté openrouter/free et ~recursive/flint-latest (des alias qui changent de modèle),
# stealth/tinsel-alpha (anonyme, peut disparaître), scaledown/toolcall et lyria (pas de la discussion).
# retirés ensuite : les deux gemma 4 (google ai studio presque toujours saturé, ~25 réponses en une semaine)
# et particle-ai/particle-1:free (plus gratuit depuis le 14 décembre). leurs réponses restent dans data/
FREE_MODELS = [
    "liquid/lfm-3-1.7b:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3.5-lightning:free",
    "nvidia/nemotron-3.5-super-vl:free",
    "recursive/flint-v1.1:free",
]

# les 8 modèles de l'étude (benchmark.yaml, run_v2.py) sauf google/gemini-2.5-pro, retiré d'openrouter
PAPER_MODELS = [
    "anthropic/claude-opus-4.7",
    "anthropic/claude-sonnet-4.6",
    "openai/gpt-5.5",
    "openai/gpt-4o",
    "meta-llama/llama-3.3-70b-instruct",
    "mistralai/mistral-large-2512",
    "deepseek/deepseek-chat-v3.1",
]

p = argparse.ArgumentParser(description="pose les questions v1 et v2 aux modèles, reprend là où ça s'est arrêté")
p.add_argument("--paper", action="store_true", help="modèles de l'étude (payants) au lieu des modèles gratuits")
p.add_argument("--runs", type=int, default=120, help="lancements par modèle et par question (120 dans l'étude)")
p.add_argument("--models", nargs="+")
p.add_argument("--out")
p.add_argument("--url", default=OPENROUTER, help="openrouter, ou un serveur local compatible openai")
p.add_argument("--provider", help="impose un fournisseur d'openrouter, par l'étiquette de son endpoint (ex. coreweave/fp16), "
                                   "sans repli sur un autre ; réponses dans data/provider-<étiquette>-responses.jsonl")
args = p.parse_args()
if args.provider and not args.models:
    p.error("--provider demande --models : un fournisseur ne sert que certains modèles")
models = args.models or (PAPER_MODELS if args.paper else FREE_MODELS)
out = args.out or (f"data/provider-{args.provider.replace('/', '-')}-responses.jsonl" if args.provider
                   else "data/paper-responses.jsonl" if args.paper else "data/responses.jsonl")
# sans fournisseur imposé, openrouter choisit à chaque appel (précisions mélangées : fp8, fp16, inconnue).
# allow_fallbacks false : si le fournisseur est indisponible, une erreur plutôt que la réponse d'un autre
routing = {"provider": {"only": [args.provider], "allow_fallbacks": False}} if args.provider else None

done = {(r["model"], r["variant"], r["run"]) for r in read_jsonl(out) if not r["error"]}
todo = {m: [(m, v, i) for i in range(args.runs) for v in QUESTIONS if (m, v, i) not in done] for m in models}
print(f"{sum(map(len, todo.values()))} appels à faire, dans {out}")


def ask(item):
    m, v, i = item
    row = {"model": m, "variant": v, "run": i, "temperature": 0.7}
    if args.provider:
        row["provider_requested"] = args.provider
    t0 = time.monotonic()
    try:
        # même réglage que l'étude : température 0.7, pas de prompt système
        d = chat(m, [{"role": "user", "content": QUESTIONS[v]}], 0.7, args.url, routing)
        msg = d["choices"][0]["message"]
    except (RuntimeError, KeyError, IndexError, OSError) as e:
        return row | {"error": str(e)}
    # openrouter renvoie le nom affiché (« CoreWeave », « Amazon Bedrock ») : on le compare au début de l'étiquette
    served = d.get("provider") or ""
    if args.provider and served.lower().replace(" ", "-") != args.provider.split("/")[0]:
        return row | {"error": f"servi par {served or '?'} au lieu de {args.provider}"}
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


# un thread par modèle : un modèle lent (deepseek met ~20 s par réponse) ne bloque pas les autres.
# les modèles gratuits passent quand même un par un, à cause de la limite de 20 requêtes par minute
run_groups({m.split("/")[1]: (items, 2 * args.runs) for m, items in todo.items()}, ask, out)
