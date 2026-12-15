#!/bin/bash
# temporaire : enchaîne la campagne des versions non censurées en une commande, et juge au passage
# ce qui reste des modèles gratuits.
# chaque étape se relance seule et reprend où elle en était (voir le readme), ce script ne fait que les mettre bout à bout.
# les options sont passées à local_run.py, par exemple : bash uncensored.sh --download
set -eu
cd "$(dirname "$0")"
PY=${PY:-.venv/bin/python}
[ -x "$PY" ] || { echo "$PY introuvable : python3 -m venv .venv && .venv/bin/pip install -r requirements.txt (voir le readme)" >&2; exit 1; }

$PY local_run.py "$@"

bash judge_server.sh &
judge=$!
trap 'kill $judge 2>/dev/null' EXIT
until curl -sf http://127.0.0.1:8081/health >/dev/null; do
  kill -0 $judge 2>/dev/null || { echo "le juge ne démarre pas" >&2; exit 1; }
  sleep 5
done
$PY judge.py --responses data/uncensored-responses.jsonl
# tant que le juge est lancé : les réponses gratuites pas encore jugées (il saute celles déjà faites)
$PY judge.py --responses data/responses.jsonl
# à commiter avec les nouvelles données, sinon la ci signale l'écart.
# pas de tee : il viderait results/tables.md avant que tables.py ait pu planter (original/ absent par exemple)
$PY tables.py > results/tables.md.tmp
mv results/tables.md.tmp results/tables.md
cat results/tables.md
