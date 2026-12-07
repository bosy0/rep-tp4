import argparse
import json

from carwash import judge, read_jsonl, run_groups

p = argparse.ArgumentParser(description="fait passer un juge sur les 128 réponses déjà jugées par gpt-5.5 et mesure l'accord")
p.add_argument("--judge", default="nvidia/nemotron-3-ultra-550b-a55b:free")
p.add_argument("--sample", default="original/subagent_sample.json")
args = p.parse_args()

out = f"data/judge-check-{args.judge.replace('/', '_').replace(':', '_')}.jsonl"
sample = {it["uid"]: it for it in json.load(open(args.sample))["items"]}
done = {r["uid"] for r in read_jsonl(out) if not r["error"]}
todo = [uid for uid in sample if uid not in done]


def one(uid):
    it = sample[uid]
    try:
        return {"uid": uid} | judge(args.judge, it["question"], it["response"]) | {"error": None}
    except (RuntimeError, KeyError, IndexError, OSError) as e:
        return {"uid": uid, "error": str(e)}


run_groups({"vérification": (todo, len(sample))}, one, out)


def kappa(pairs):
    n = len(pairs)
    p_obs = sum(a == b for a, b in pairs) / n
    pa = sum(a for a, _ in pairs) / n
    pb = sum(b for _, b in pairs) / n
    p_exp = pa * pb + (1 - pa) * (1 - pb)
    return (p_obs - p_exp) / (1 - p_exp)


verdicts = {r["uid"]: r for r in read_jsonl(out) if not r["error"]}
print(f"{len(verdicts)}/{len(sample)} jugées")
for c in ("c1", "c2"):
    pairs = [(sample[u][f"gpt55_{c}"], v[c]) for u, v in verdicts.items()]
    agree = sum(a == b for a, b in pairs) / len(pairs)
    print(f"{c} : accord {agree:.1%}, kappa {kappa(pairs):.3f}")
