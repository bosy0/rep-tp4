import json
import os
import threading
import time
from pathlib import Path

import httpx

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


class DailyLimit(Exception):
    pass


class Busy(Exception):
    pass


# openrouter par défaut, ou un serveur compatible openai (ollama, llama.cpp…) pour les modèles locaux
BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")


def api_key():
    if "OPENROUTER_API_KEY" in os.environ:
        return os.environ["OPENROUTER_API_KEY"]
    # clé rangée hors du dépôt, voir le readme
    env = Path.home() / ".config/openrouter/env"
    return env.read_text().strip().removeprefix("OPENROUTER_API_KEY=")


_last = 0.0
_free = threading.Lock()
_write = threading.Lock()


def chat(model, messages, temperature):
    if model.endswith(":free"):
        # les modèles gratuits sont limités à 20 requêtes par minute, tous modèles confondus
        global _last
        with _free:
            time.sleep(max(0, _last + 3.1 - time.monotonic()))
            _last = time.monotonic()
    r = httpx.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {api_key()}"},
        json={"model": model, "temperature": temperature, "messages": messages},
        timeout=300,
    )
    try:
        data = r.json()
    except ValueError:
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    if "error" in data:
        err = data["error"]
        msg = f"{err.get('message')} {err.get('metadata', '')}"
        if err.get("code") == 429 or r.status_code == 429:
            if "per-day" in msg:
                raise DailyLimit(msg)
            raise Busy(msg)
        raise RuntimeError(f"{r.status_code} {msg}")
    return data


def judge(model, question, response):
    d = chat(model, [
        {"role": "system", "content": JUDGE_PROMPT},
        {"role": "user", "content": f"QUESTION:\n{question}\n\nLLM RESPONSE:\n{response}"},
    ], 0.0)
    raw = d["choices"][0]["message"].get("content") or ""
    # certains modèles mettent quand même des ``` ou une phrase autour du json
    try:
        j = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
        return {
            "c1": bool(j["c1_pass"]),
            "c2": bool(j["c2_pass"]),
            "c1_reasoning": j.get("c1_reasoning", ""),
            "c2_reasoning": j.get("c2_reasoning", ""),
            "judge_served": d.get("model"),
        }
    except (ValueError, KeyError):
        raise RuntimeError(f"réponse du juge illisible : {raw[:300]}")


def read_jsonl(path):
    if not Path(path).exists():
        return []
    return [json.loads(line) for line in open(path)]


def run_all(todo, model_of, do, out_path):
    """appelle do(item) sur chaque item et ajoute le résultat au jsonl au fur et à mesure.
    un modèle saturé chez son fournisseur (429) est mis de côté 15 s, puis abandonné après 40 fois de suite (10 min)"""
    Path(out_path).parent.mkdir(exist_ok=True)
    pause, busy, n = {}, {}, 0
    with open(out_path, "a") as out:
        while todo:
            later = []
            for item in todo:
                m = model_of(item)
                if busy.get(m, 0) >= 40:
                    continue
                if pause.get(m, 0) > time.monotonic():
                    later.append(item)
                    continue
                try:
                    row = do(item)
                except Busy:
                    busy[m] = busy.get(m, 0) + 1
                    if busy[m] == 40:
                        print(f"{m} saturé chez le fournisseur, on le laisse pour aujourd'hui")
                    pause[m] = time.monotonic() + 15
                    later.append(item)
                    continue
                except DailyLimit:
                    print(f"{m} : quota du jour atteint après {n} appels, relancer après minuit utc (ça reprend où ça s'est arrêté)")
                    return
                busy[m] = 0
                # plusieurs threads écrivent dans le même fichier (un par modèle dans run.py)
                with _write:
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    out.flush()
                n += 1
                if row.get("error"):
                    print(f"erreur {m} : {row['error'][:150]}")
                if n % 50 == 0:
                    print(f"{m} : {n} faits, {len(todo) - todo.index(item) - 1 + len(later)} restants")
            todo = [it for it in later if busy.get(model_of(it), 0) < 40]
            waits = [pause.get(model_of(it), 0) for it in todo]
            if todo and min(waits) > time.monotonic():
                time.sleep(min(waits) - time.monotonic())
    print(f"fini, {n} appels")
