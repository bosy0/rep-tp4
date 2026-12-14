#!/bin/bash
# lance un modèle testé en local (llama.cpp b12992), mêmes réglages de répartition que judge_server.sh.
# MODEL : fichier gguf, ALIAS : nom renvoyé par le serveur. local_run.py le lance et l'arrête tout seul
set -eu

LLAMA=${LLAMA:-$HOME/.local/opt/llama.cpp/llama-server}
MODEL=${MODEL:?fichier gguf à servir}
ALIAS=${ALIAS:-$(basename "$MODEL" .gguf)}
PORT=${PORT:-8082}

for f in "$LLAMA" "$MODEL"; do
  [ -e "$f" ] || { echo "introuvable : $f" >&2; exit 1; }
done
# pas assez de mémoire pour deux modèles
if pgrep -x llama-server >/dev/null; then
  echo "un llama-server tourne déjà, l'arrêter avant" >&2
  exit 1
fi

args=(
  -m "$MODEL"
  --fit on --fit-target 1024 -t 8 -fa on
  # un slot, sans cache de prompt ni mtp, comme pour le juge
  -np 1 -c 8192 --no-cache-prompt --spec-type none
  # garde-fou si une réponse part en boucle : llama répond en ~115 tokens, 384 au plus sur openrouter
  -n 2048
  --alias "$ALIAS" --no-webui
  --host 127.0.0.1 --port "$PORT"
)
exec "$LLAMA" "${args[@]}"
