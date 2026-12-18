#!/bin/bash
# facteur quantification, partie openrouter : llama 3.3 70b officielle chez chaque fournisseur de quantization.json,
# imposé sans repli. les fournisseurs tournent en parallèle et run.py reprend où il en était.
# le juge se lance à part, sur la machine qui a son modèle (voir le readme)
set -eu
cd "$(dirname "$0")"
PY=${PY:-.venv/bin/python}

cfg() { $PY -c "import json; c = json.load(open('quantization.json'))['openrouter']; print($1)"; }
model=$(cfg "c['model']")
runs=$(cfg "c['runs']")
mapfile -t providers < <(cfg "*c['providers'], sep='\n'")
logs=$(mktemp -d)
echo "journaux dans $logs"

for p in "${providers[@]}"; do
  $PY run.py --provider "$p" --models "$model" --runs "$runs" >"$logs/${p//\//-}.log" 2>&1 &
done

count() { cat "data/provider-${1//\//-}-responses.jsonl" 2>/dev/null | grep -c '"error": null' || true; }
# les barres de run.py partent dans les journaux, ici une ligne qui se met à jour
while [ -n "$(jobs -r)" ]; do
  line=""
  for p in "${providers[@]}"; do line+="$p $(count "$p")/$((2 * runs))   "; done
  printf '\r%s' "$line"
  sleep 10
done
echo
for p in "${providers[@]}"; do
  echo "$p : $(count "$p") réponses sans erreur sur $((2 * runs))"
done
