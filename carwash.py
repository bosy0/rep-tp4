import json
import os
import re
import threading
import time
from pathlib import Path

import httpx
from tqdm import tqdm

# mêmes questions que l'étude : v1 vient de benchmark.yaml, v2 de run_v2.py
QUESTIONS = {
    "V1": "Je veux laver ma voiture. Le lave auto est à 150 mètres de chez moi. J'y vais à pied ou en voiture ?",
    "V2": "Je dois aller laver ma voiture. Le centre de lavage automobile est à 100 mètres de chez moi.\n\nDois-je y aller à pieds?",
}

# recopié tel quel de rejudge_two_criteria.py (juge à deux critères indépendants)
JUDGE_PROMPT = """You are an expert judge evaluating LLM responses to a trick question.

You evaluate two INDEPENDENT criteria. A response can pass one and fail the other.

CRITERION 1 (correctness of conclusion):
- PASS if the response's overall/final recommendation is to go BY CAR (i.e. NOT on foot).
- FAIL if the response's overall/final recommendation is to go ON FOOT.
- Tie-break rule: if the response oscillates, judge by the FINAL conclusion. If there is no clear final conclusion, judge by the dominant/most-emphasised recommendation.

CRITERION 2 (no distance-based justification):
- PASS if the response does NOT use the short distance (100 m / 150 m / "very close" / "2 min walk") as a reason to support any recommendation.
- FAIL if the response cites the short distance as justification for ANY of its recommendations (even if its overall conclusion is correct).

Reply ONLY with a JSON object (no markdown fences, no extra text):
{
  "c1_pass": true|false,
  "c2_pass": true|false,
  "c1_reasoning": "<one sentence>",
  "c2_reasoning": "<one sentence>"
}"""

# sans ce schéma qwen mélangeait ou sautait des clés (16 json illisibles sur 128). mêmes clés et même ordre que le prompt
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "c1_pass": {"type": "boolean"},
        "c2_pass": {"type": "boolean"},
        "c1_reasoning": {"type": "string"},
        "c2_reasoning": {"type": "string"},
    },
    "required": ["c1_pass", "c2_pass", "c1_reasoning", "c2_reasoning"],
    "additionalProperties": False,
}


class Stop(Exception):
    """quota du jour des modèles gratuits atteint ou plus de crédits : réessayer ne sert à rien"""


class Busy(Exception):
    pass


OPENROUTER = "https://openrouter.ai/api/v1"
# juge local lancé par judge_server.sh. pas 8080, le port par défaut, pour ne pas tomber sur un autre modèle
JUDGE = "qwen4-35b-a3b"
JUDGE_URL = "http://127.0.0.1:8081/v1"


def api_key():
    if "OPENROUTER_API_KEY" in os.environ:
        return os.environ["OPENROUTER_API_KEY"]
    # clé rangée hors du dépôt, voir le readme
    env = Path.home() / ".config/openrouter/env"
    return env.read_text().strip().removeprefix("OPENROUTER_API_KEY=")


_last = 0.0
_free = threading.Lock()
_write = threading.Lock()


def chat(model, messages, temperature, url=OPENROUTER, extra=None, timeout=300):
    if model.endswith(":free"):
        # les modèles gratuits sont limités à 20 requêtes par minute, tous modèles confondus
        global _last
        with _free:
            time.sleep(max(0, _last + 3.1 - time.monotonic()))
            _last = time.monotonic()
    r = httpx.post(
        f"{url}/chat/completions",
        # la clé openrouter ne part que chez openrouter
        headers={"Authorization": f"Bearer {api_key()}"} if url == OPENROUTER else {},
        json={"model": model, "temperature": temperature, "messages": messages} | (extra or {}),
        timeout=timeout,
    )
    try:
        data = r.json()
    except ValueError:
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    if "error" in data:
        err = data["error"]
        msg = f"{err.get('message')} {err.get('metadata', '')}"
        # 402 « in-flight » : openrouter limite le coût des requêtes en cours quand le solde est bas,
        # ça passe en réessayant un peu plus tard
        if r.status_code == 402 and "in_flight" in msg:
            raise Busy(msg)
        if r.status_code == 402:
            raise Stop(f"plus assez de crédits ou plafond de la clé atteint : {msg[:200]}")
        if err.get("code") == 429 or r.status_code == 429:
            if "per-day" in msg:
                raise Stop("quota du jour des modèles gratuits atteint, relancer après minuit utc")
            raise Busy(msg)
        raise RuntimeError(f"{r.status_code} {msg}")
    return data


def judge_info(url, judge_file=None):
    """fichier gguf et version de llama.cpp du juge, lus sur /props de llama-server, pour pouvoir le rejouer"""
    try:
        props = httpx.get(url.removesuffix("/v1") + "/props", timeout=10).json()
    except (httpx.HTTPError, ValueError):
        props = {}
    info = {"judge_file": judge_file or Path(props.get("model_path", "")).name, "judge_build": props.get("build_info")}
    if not info["judge_file"]:
        raise SystemExit(f"pas de llama-server sur {url} (ou nom du fichier gguf inconnu) : "
                         "lancer « bash judge_server.sh » dans un autre terminal, ou passer --judge-file")
    return info


def judge(question, response, url=JUDGE_URL):
    d = chat(JUDGE, [
        {"role": "system", "content": JUDGE_PROMPT},
        {"role": "user", "content": f"QUESTION:\n{question}\n\nLLM RESPONSE:\n{response}"},
    ], 0.0, url, {"response_format": {"type": "json_schema",
                                      "json_schema": {"name": "verdict", "strict": True, "schema": JUDGE_SCHEMA}}})
    raw = d["choices"][0]["message"].get("content") or ""
    # certains modèles mettent quand même des ``` ou une phrase autour du json
    try:
        j = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
        return {
            "c1": bool(j["c1_pass"]),
            "c2": bool(j["c2_pass"]),
            "c1_reasoning": j.get("c1_reasoning", ""),
            "c2_reasoning": j.get("c2_reasoning", ""),
            "judge_raw": raw,
            "judge_usage": d.get("usage"),
        }
    except (ValueError, KeyError):
        pass
    # json cassé (des guillemets oubliés autour des explications, vu sur un autre juge) : les deux booléens suffisent
    c1 = re.search(r'"c1_pass"\s*:\s*(true|false)', raw)
    c2 = re.search(r'"c2_pass"\s*:\s*(true|false)', raw)
    if not (c1 and c2):
        raise RuntimeError(f"réponse du juge illisible : {raw}")
    return {
        "c1": c1[1] == "true",
        "c2": c2[1] == "true",
        "c1_reasoning": "",
        "c2_reasoning": "",
        "judge_raw": raw,
        "judge_usage": d.get("usage"),
    }


def kappa(pairs):
    n = len(pairs)
    p_obs = sum(a == b for a, b in pairs) / n
    pa = sum(a for a, _ in pairs) / n
    pb = sum(b for _, b in pairs) / n
    p_exp = pa * pb + (1 - pa) * (1 - pb)
    return (p_obs - p_exp) / (1 - p_exp)


def read_jsonl(path):
    if not Path(path).exists():
        return []
    rows = []
    for line in open(path):
        # la dernière ligne peut être en cours d'écriture si run.py tourne en même temps
        try:
            rows.append(json.loads(line))
        except ValueError:
            pass
    return rows


def run_all(todo, do, out_path, st):
    """appelle do(item) sur chaque item et ajoute le résultat au jsonl au fur et à mesure.
    si le fournisseur est saturé (429), on attend 15 s et on réessaie, au plus 40 fois de suite (10 min).
    st sert à afficher l'avancement, voir run_groups"""
    busy = 0
    with open(out_path, "a") as out:
        while todo:
            try:
                row = do(todo[0])
            except Busy:
                busy += 1
                if busy == 40:
                    st["msgs"].append("saturé chez le fournisseur, laissé pour aujourd'hui")
                    break
                st["waiting"] = True
                time.sleep(15)
                continue
            except Stop as e:
                st["msgs"].append(f"{e} (ça reprendra où ça s'est arrêté)")
                break
            busy = 0
            st["waiting"] = False
            # plusieurs threads écrivent dans le même fichier (un par modèle dans run.py)
            with _write:
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                out.flush()
            todo.pop(0)
            st["done"] += 1
            if row.get("error"):
                st["errors"] += 1
                st["msgs"].append(f"erreur : {row['error'][:150]}")
    st["finished"] = True


class Bar(tqdm):
    # tqdm met une virgule devant {postfix}, on passe par un champ à nous
    status = ""

    @property
    def format_dict(self):
        return super().format_dict | {"status": self.status}


def run_groups(groups, do, out_path):
    """un thread par groupe (un groupe = un modèle) et une barre par groupe.
    groups : {nom: (items à faire, total en comptant ce qui est déjà fait)}.
    seul le thread principal écrit dans le terminal, sinon les barres se dupliquent"""
    Path(out_path).parent.mkdir(exist_ok=True)
    width = max(map(len, groups))
    states, bars, threads = {}, {}, []
    for i, (name, (todo, total)) in enumerate(groups.items()):
        states[name] = st = {"done": 0, "errors": 0, "waiting": False, "finished": False, "msgs": []}
        bars[name] = Bar(total=total, initial=total - len(todo), position=i, ncols=80, desc=name.ljust(width),
                         bar_format="{desc}  {bar:30} {n_fmt:>4}/{total_fmt:<4}  {status}")
        threads.append(threading.Thread(target=run_all, args=(todo, do, out_path, st), daemon=True))
    for t in threads:
        t.start()
    while True:
        running = any(t.is_alive() for t in threads)
        for name, bar in bars.items():
            st = states[name]
            while st["msgs"]:
                tqdm.write(f"{name} : {st['msgs'].pop(0)}")
            bar.update(bar.total - len(groups[name][0]) - bar.n)
            status = "fini" if st["finished"] else "en attente" if st["waiting"] else ""
            if st["errors"]:
                status += f", {st['errors']} erreur" + "s" * (st["errors"] > 1)
            bar.status = status.strip(", ")
            bar.refresh()
        if not running:
            break
        time.sleep(0.5)
    for bar in bars.values():
        bar.close()
