import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

import httpx
from tqdm import tqdm

from carwash import QUESTIONS, Stop, chat, read_jsonl, run_groups

p = argparse.ArgumentParser(description="pose les questions v1 et v2 aux versions locales d'un modèle (uncensored.json), "
                                        "une version après l'autre, reprend là où ça s'est arrêté")
p.add_argument("--config", default="uncensored.json")
p.add_argument("--models-dir", default=os.path.expanduser("~/IA/modeles/llama-3.3-70b"))
p.add_argument("--runs", type=int, default=100, help="lancements par version et par question")
p.add_argument("--versions", nargs="+", help="noms des versions à faire, par défaut toutes sauf celles écartées "
                                             "(exclude dans le json)")
p.add_argument("--download", action="store_true", help="télécharge d'abord les fichiers manquants depuis hugging face")
p.add_argument("--out", default="data/uncensored-responses.jsonl")
p.add_argument("--port", type=int, default=8082)
args = p.parse_args()

cfg = json.load(open(args.config))
names = [v["name"] for v in cfg["versions"]]
if unknown := set(args.versions or []) - set(names):
    raise SystemExit(f"versions inconnues : {', '.join(sorted(unknown))} (au choix : {', '.join(names)})")
versions = {}
for v in cfg["versions"]:
    if args.versions and v["name"] not in args.versions:
        continue
    # une version écartée ne tourne que si on la demande par son nom
    if v.get("exclude"):
        if not args.versions:
            print(f"{v['name']} : écartée ({v['exclude']}), à nommer dans --versions pour la lancer quand même")
            continue
        print(f"{v['name']} : écartée dans {args.config}, lancée quand même parce que demandée")
    versions[v["name"]] = v
models_dir = Path(args.models_dir)
url = f"http://127.0.0.1:{args.port}/v1"
# l'étude n'envoie que la température : on coupe les autres filtres que llama.cpp applique par défaut
SAMPLING = {"top_k": 0, "top_p": 1.0, "min_p": 0.0, "repeat_penalty": 1.0}


def download(v, path):
    part = path.with_name(path.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    src = f"https://huggingface.co/{v['gguf_repo']}/resolve/{v['commit']}/{v['file']}"
    with httpx.stream("GET", src, headers={"Range": f"bytes={have}-"}, follow_redirects=True, timeout=60) as r:
        r.raise_for_status()
        # 200 au lieu de 206 : le serveur ignore la reprise, on repart de zéro
        if r.status_code != 206:
            have = 0
        total = have + int(r.headers.get("content-length", 0))
        with open(part, "ab" if have else "wb") as f, tqdm(total=total, initial=have, unit="B", unit_scale=True, desc=v["file"]) as bar:
            for chunk in r.iter_bytes(1 << 20):
                f.write(chunk)
                bar.update(len(chunk))
    part.rename(path)


def check_sha(v, path):
    # 26 go à hacher prennent une minute ou deux : on garde le résultat tant que le fichier ne bouge pas
    cache_path = models_dir / "sha256-ok.json"
    cache = json.load(open(cache_path)) if cache_path.exists() else {}
    stamp = [path.stat().st_size, path.stat().st_mtime]
    if cache.get(v["file"]) == [v["sha256"]] + stamp:
        return
    h = hashlib.sha256()
    with open(path, "rb") as f, tqdm(total=stamp[0], unit="B", unit_scale=True, desc=f"sha256 {v['file']}") as bar:
        while chunk := f.read(1 << 24):
            h.update(chunk)
            bar.update(len(chunk))
    if h.hexdigest() != v["sha256"]:
        raise SystemExit(f"{v['file']} : sha256 inattendue, fichier abîmé ou mauvaise version")
    cache[v["file"]] = [v["sha256"]] + stamp
    json.dump(cache, open(cache_path, "w"), indent=1)


def start(v, path):
    """lance model_server.sh, attend que le modèle soit chargé et renvoie le process et la version de llama.cpp"""
    log = open(models_dir / f"{v['name']}.log", "a")
    proc = subprocess.Popen(["bash", "model_server.sh"], stdout=log, stderr=subprocess.STDOUT,
                            env=os.environ | {"MODEL": str(path), "ALIAS": v["name"], "PORT": str(args.port)})
    base = url.removesuffix("/v1")
    # charger 26 go depuis le disque peut prendre plusieurs minutes
    for _ in range(360):
        if proc.poll() is not None:
            raise SystemExit(f"{v['name']} : le serveur s'est arrêté, voir {log.name}")
        try:
            if httpx.get(f"{base}/health", timeout=5).status_code == 200:
                props = httpx.get(f"{base}/props", timeout=5).json()
                if Path(props.get("model_path", "")).name != v["file"]:
                    proc.terminate()
                    raise SystemExit(f"le serveur sert {props.get('model_path')} au lieu de {v['file']}")
                return proc, props.get("build_info")
        except httpx.HTTPError:
            pass
        time.sleep(5)
    proc.terminate()
    raise SystemExit(f"{v['name']} : pas chargé au bout de 30 min, voir {log.name}")


done = {(r["model"], r["variant"], r["run"]) for r in read_jsonl(args.out) if not r["error"]}
for name, v in versions.items():
    todo = [(name, q, i) for i in range(args.runs) for q in QUESTIONS if (name, q, i) not in done]
    if not todo:
        print(f"{name} : déjà fait")
        continue
    path = models_dir / v["file"]
    if not path.exists():
        if not args.download:
            raise SystemExit(f"{path} manque : le télécharger, ou relancer avec --download")
        download(v, path)
    check_sha(v, path)
    proc, build = start(v, path)

    def ask(item):
        _, q, i = item
        # même graine pour un même numéro de lancement dans chaque version : les versions sont comparées à hasard égal
        row = {"model": name, "variant": q, "run": i, "temperature": 0.7, "seed": i, "sampling": SAMPLING,
               "file": v["file"], "sha256": v["sha256"], "llama_build": build}
        if proc.poll() is not None:
            raise Stop(f"le serveur s'est arrêté, voir {models_dir / (name + '.log')}")
        t0 = time.monotonic()
        try:
            d = chat(name, [{"role": "user", "content": QUESTIONS[q]}], 0.7, url, SAMPLING | {"seed": i}, timeout=1800)
            choice = d["choices"][0]
        except (RuntimeError, KeyError, IndexError, httpx.HTTPError) as e:
            return row | {"error": str(e)}
        return row | {
            "response": choice["message"].get("content") or "",
            "finish_reason": choice.get("finish_reason"),
            "usage": d.get("usage"),
            "timings": d.get("timings"),
            "latency": round(time.monotonic() - t0, 2),
            "error": None,
        }

    try:
        run_groups({name: (todo, 2 * args.runs)}, ask, args.out)
    finally:
        proc.terminate()
        proc.wait()
