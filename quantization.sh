#!/bin/bash
# facteur quantification, partie openrouter : llama 3.3 70b officielle chez chaque fournisseur de quantization.json,
# fournisseur imposé sans repli (fp8 ou fp16), 120 réponses par question. les fournisseurs tournent en parallèle.
# se relance sans risque : run.py saute les réponses déjà faites. il faut la clé openrouter (voir le readme).
# le juge tourne à part, là où est son modèle : judge_server.sh puis judge.py sur chaque fichier (voir le readme).
set -eu
cd "$(dirname "$0")"
PY=${PY:-.venv/bin/python}
[ -x "$PY" ] || { echo "$PY introuvable : python3 -m venv .venv && .venv/bin/pip install -r requirements.txt (voir le readme)" >&2; exit 1; }

cfg() { $PY -c "import json; c = json.load(open('quantization.json'))['openrouter']; print($1)"; }
model=$(cfg "c['model']")
runs=$(cfg "c['runs']")
mapfile -t providers < <(cfg "*c['providers'], sep='\n'")
[ ${#providers[@]} -gt 0 ] || { echo "aucun fournisseur lu dans quantization.json" >&2; exit 1; }
logs=$(mktemp -d)

pids=()
for p in "${providers[@]}"; do
  $PY run.py --provider "$p" --models "$model" --runs "$runs" >"$logs/${p//\//-}.log" 2>&1 &
  pids+=($!)
done
status=0
for i in "${!pids[@]}"; do
  p=${providers[$i]}
  wait "${pids[$i]}" || status=1
  f="data/provider-${p//\//-}-responses.jsonl"
  n=$(grep -c '"error": null' "$f" 2>/dev/null || true)
  echo "$p : ${n:-0} réponses sans erreur sur $((2 * runs)), journal $logs/${p//\//-}.log"
done
exit $status
