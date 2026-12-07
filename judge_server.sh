#!/bin/bash
# lance le juge (qwen 4 35b a3b, llama.cpp b12992), réglé pour une rtx 3070 ti 8 go et 32 go de ram.
# ailleurs : LLAMA, MODEL et ENGRAM pour les chemins, HOST=0.0.0.0 pour juger depuis une autre machine
set -eu

LLAMA=${LLAMA:-$HOME/.local/opt/llama.cpp/llama-server}
MODEL=${MODEL:-$HOME/IA/modeles/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf}
# table engram en Q8_0 à la place du fichier 2 sur 2 d'unsloth (IQ4_NL)
ENGRAM=${ENGRAM:-$HOME/IA/modeles/Qwen4-35B-A3B-engram-Q8_0.gguf_file}
HOST=${HOST:-127.0.0.1}
PORT=${PORT:-8081}

for f in "$LLAMA" "$MODEL" "$ENGRAM"; do
  [ -e "$f" ] || { echo "introuvable : $f" >&2; exit 1; }
done
# pas assez de mémoire pour deux modèles
if pgrep -x llama-server >/dev/null; then
  echo "un llama-server tourne déjà, l'arrêter avant de lancer le juge" >&2
  exit 1
fi

args=(
  -m "$MODEL"
  --ple "$ENGRAM" --lazy-mode on
  # répartit le modèle entre gpu et cpu, 8 threads = les cœurs p
  --fit on --fit-target 1024 -t 8 -fa on
  # un slot, sans cache de prompt ni mtp : le découpage en lots ne doit pas changer un verdict
  -np 1 -c 8192 --no-cache-prompt --spec-type none
  # qwen déconseille le décodage glouton avec réflexion
  --reasoning off
  --alias qwen4-35b-a3b --no-webui
  --host "$HOST" --port "$PORT"
)
exec "$LLAMA" "${args[@]}"
