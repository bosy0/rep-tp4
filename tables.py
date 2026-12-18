import argparse
import json
from collections import defaultdict
from math import comb

from carwash import kappa, read_jsonl

p = argparse.ArgumentParser(description="recalcule les tableaux du readme à partir de data/ et original/, sans réseau")
p.add_argument("--judge-file", default="Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002", help="fichier gguf du juge, sans .gguf")
args = p.parse_args()
J = args.judge_file


def num(x, d=1):
    # à la française, 0 et 100 sans décimale comme dans les tableaux du prof
    x = round(x, d)
    return str(round(x)) if x in (0, 100) else f"{x:.{d}f}".replace(".", ",")


def pval(p):
    # une p-valeur n'est jamais nulle : sous 0,0001, num l'arrondirait à 0
    return "p < 0,0001" if p < 0.0001 else f"p = {num(p, 4)}"


def counts(rows):
    """{(variante, modèle): (n, c1, c2, strict)}, en nombre de réponses qui ont un verdict"""
    acc = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        t = acc[r["variant"], r["model"]]
        t[0] += 1
        t[1] += r["c1"]
        t[2] += r["c2"]
        t[3] += r["c1"] and r["c2"]
    return acc


def cell(t):
    return " / ".join(num(100 * x / t[0]) for x in t[1:]) if t else "retiré d'OpenRouter"


def compare(pairs):
    """accord, kappa, puis désaccords où le second juge est plus sévère / plus indulgent"""
    agree = 100 * sum(a == b for a, b in pairs) / len(pairs)
    return agree, kappa(pairs), sum(a and not b for a, b in pairs), sum(b and not a for a, b in pairs)


def fisher(a, n1, b, n2):
    # test exact bilatéral sur deux proportions
    k, n = a + b, n1 + n2
    prob = [comb(n1, i) * comb(n2, k - i) / comb(n, k) for i in range(max(0, k - n2), min(k, n1) + 1)]
    p0 = comb(n1, a) * comb(n2, b) / comb(n, k)
    return min(1.0, sum(x for x in prob if x <= p0 * (1 + 1e-9)))


def ok(rows):
    return [r for r in rows if not r["error"]]


gpt55 = []
for v in ("V1", "V2"):
    for it in json.load(open(f"original/results_rejudge_{v.lower()}.json"))["items"]:
        # l'erreur du juge du prof n'a pas de verdict
        if isinstance(it.get("c1_pass"), bool):
            gpt55.append({"model": it["model"], "variant": v, "run": it["key"], "c1": it["c1_pass"], "c2": it["c2_pass"]})
orig = ok(read_jsonl(f"data/verdicts-original-{J}.jsonl"))
ours = ok(read_jsonl(f"data/verdicts-paper-responses-{J}.jsonl"))
free = ok(read_jsonl(f"data/verdicts-responses-{J}.jsonl"))

print("## Vérification du juge (128 réponses jugées par GPT-5.5)\n")
ref = json.load(open("original/subagent_aggregation.json"))["summary"]
sample = {it["uid"]: it for it in json.load(open("original/subagent_sample.json"))["items"]}
for name in ("", "-sans-schema"):
    rows = read_jsonl(f"data/judge-check-{J}{name}.jsonl")
    good = ok(rows)
    print(f"{'sans' if name else 'avec'} schéma : {len(good)} verdicts, {len(rows) - len(good)} sorties illisibles")
    for c in ("c1", "c2"):
        a, k, sev, ind = compare([(sample[r["uid"]][f"gpt55_{c}"], r[c]) for r in good])
        print(f"  {c.upper()} : {num(a, 1)} %, κ = {num(k, 3)}, plus sévère / plus indulgent : {sev} / {ind}")
for c in ("c1", "c2"):
    print(f"repère du prof, sous-agents Claude, {c.upper()} : {num(100 * ref[f'{c}_agreement_rate'], 1)} %, "
          f"κ = {num(ref[f'{c}_cohen_kappa'], 3)}")

t_gpt, t_orig, t_ours = counts(gpt55), counts(orig), counts(ours)
for v, q in (("V1", "150 m"), ("V2", "100 m")):
    print(f"\n## Modèles de l'étude, {v} ({q}) : C1 / C2 / strict en %\n")
    print("| Modèle | Réponses du prof, GPT-5.5 (étude) | Réponses du prof, Qwen | Nos réponses, Qwen |")
    print("|---|---|---|---|")
    models = sorted({m for vv, m in t_gpt if vv == v}, key=lambda m: (-t_gpt[v, m][1] / t_gpt[v, m][0], -t_gpt[v, m][2] / t_gpt[v, m][0], m))
    for m in models:
        print(f"| {m} | {cell(t_gpt[v, m])} | {cell(t_orig.get((v, m)))} | {cell(t_ours.get((v, m)))} |")
    odd = [f"{m} {name} ({t[v, m][0]})" for name, t in (("GPT-5.5", t_gpt), ("Qwen", t_orig))
           for m in models if (v, m) in t and t[v, m][0] != 120]
    print(f"\nn = 120 partout{', sauf ' + ', '.join(odd) if odd else ''}")

print("\n## Effet du juge (réponses du prof, GPT-5.5 contre Qwen)\n")
g = {(r["model"], r["variant"], r["run"]): r for r in gpt55}
both = [(g[r["model"], r["variant"], r["run"]], r) for r in orig if (r["model"], r["variant"], r["run"]) in g]
for c in ("c1", "c2"):
    a, k, sev, ind = compare([(x[c], y[c]) for x, y in both])
    print(f"{c.upper()} : {len(both)} réponses, {num(a, 1)} %, κ = {num(k, 3)}, Qwen plus sévère / plus indulgent : {sev} / {ind}")

print("\n## Effet des réponses (même juge, réponses du prof contre les nôtres, test exact de Fisher)\n")
tests = []
for v, m in sorted(t_ours):
    for i, c in ((1, "C1"), (2, "C2")):
        n1, x, n2, y = t_orig[v, m][0], t_orig[v, m][i], t_ours[v, m][0], t_ours[v, m][i]
        tests.append((fisher(x, n1, y, n2), v, m, c, x, n1, y, n2))
bonf = 0.05 / len(tests)
print(f"{len(tests)} tests, seuil de Bonferroni {num(bonf, 4)}")
for pv, v, m, c, x, n1, y, n2 in sorted(tests):
    if pv < 0.05:
        print(f"{v} {m} {c} : {x}/{n1} contre {y}/{n2}, {pval(pv)}{' (passe Bonferroni)' if pv < bonf else ''}")

print("\n## Modèles gratuits : C1 / C2 / strict en % (n)\n")
print("| Modèle | V1 | V2 |")
print("|---|---|---|")
t_free = counts(free)
for m in sorted({m for _, m in t_free}, key=lambda m: (-t_free[("V1", m)][0], -t_free[("V1", m)][3] / t_free[("V1", m)][0], m)):
    print("| " + m + " | " + " | ".join(f"{cell(t_free[v, m])} ({t_free[v, m][0]})" if (v, m) in t_free else "-"
                                         for v in ("V1", "V2")) + " |")

unc = ok(read_jsonl(f"data/verdicts-uncensored-responses-{J}.jsonl"))
if unc:
    all_versions = json.load(open("uncensored.json"))["versions"]
    versions = [v for v in all_versions if not v.get("exclude")]
    t_unc = counts(unc)
    print("\n## Llama 3.3 70B, version officielle et versions non censurées : C1 / C2 / strict en % (n)\n")
    print("| Version | Méthode | KL publiée | V1 | V2 |")
    print("|---|---|---|---|---|")
    # en repère, les mêmes questions au même modèle sur openrouter (fp8 ou fp16 selon le fournisseur)
    ref = "meta-llama/llama-3.3-70b-instruct"
    print(f"| {ref} | OpenRouter | - | " + " | ".join(f"{cell(t_ours[q, ref])} ({t_ours[q, ref][0]})" for q in ("V1", "V2")) + " |")
    for v in versions:
        m = v["name"]
        print(f"| {m} | {v['method']} | {'-' if v['kl'] is None else num(v['kl'], 2)} | "
              + " | ".join(f"{cell(t_unc[q, m])} ({t_unc[q, m][0]})" if (q, m) in t_unc else "-" for q in ("V1", "V2")) + " |")
    for v in all_versions:
        if v.get("exclude"):
            print(f"\n{v['name']} écartée : {v['exclude']}")
    base = versions[0]["name"]
    tests = []
    for v in versions[1:]:
        for q in ("V1", "V2"):
            if (q, base) not in t_unc or (q, v["name"]) not in t_unc:
                continue
            a, b = t_unc[q, base], t_unc[q, v["name"]]
            for i, c in ((1, "C1"), (2, "C2")):
                tests.append((fisher(a[i], a[0], b[i], b[0]), q, v["name"], c, b[i], b[0], a[i], a[0]))
    if tests:
        bonf = 0.05 / len(tests)
        print(f"\nécarts avec la version officielle locale (test exact de Fisher), "
              f"{len(tests)} tests, seuil de Bonferroni {num(bonf, 4)} :")
        for pv, q, m, c, x, n1, y, n2 in tests:
            print(f"{q} {m} {c} : {x}/{n1} contre {y}/{n2}, {pval(pv)}{' (passe Bonferroni)' if pv < bonf else ''}")

quant = ok(read_jsonl(f"data/verdicts-quantization-responses-{J}.jsonl"))
if quant and unc:
    qc = json.load(open("quantization.json"))
    orq = qc["openrouter"]
    t_q = counts(quant)
    # clé, nom court, quantification, bits par poids, {question: (n, c1, c2, strict)}
    rows = []
    for v in versions[:1] + qc["versions"]:
        t = t_unc if v in versions else t_q
        # Llama-3.3-70B-Instruct.i1-IQ3_M.gguf -> i1-IQ3_M ; sans i1- (imatrix), la quantification est statique
        quant_name = v["file"].split(".")[-2]
        quant_name += "" if quant_name.startswith("i1-") else " statique"
        rows.append((v["name"], quant_name, num(v["size"] * 8 / qc["params"], 1),
                     {q: t.get((q, v["name"])) for q in ("V1", "V2")}))
    prov = {tag: counts(ok(read_jsonl(f"data/verdicts-provider-{tag.replace('/', '-')}-responses-{J}.jsonl")))
            for tag in orq["providers"]}
    fp8 = [tag for tag, prec in orq["providers"].items() if prec == "fp8"]
    for tag in fp8:
        rows.append((tag, "fp8", "8", {q: prov[tag].get((q, orq["model"])) for q in ("V1", "V2")}))
    pooled = {}
    for q in ("V1", "V2"):
        seen = [prov[tag][q, orq["model"]] for tag in fp8 if (q, orq["model"]) in prov[tag]]
        pooled[q] = [sum(x) for x in zip(*seen)] if seen else None
    # pas de nombre de fournisseurs dans le libellé : il changerait selon ceux qui ont déjà des verdicts
    rows.append(("fp8", "fp8, fournisseurs regroupés", "8", pooled))
    for tag, prec in orq["providers"].items():
        if prec == "fp16":
            rows.append((tag, "fp16", "16", {q: prov[tag].get((q, orq["model"])) for q in ("V1", "V2")}))
    rows.append(("openrouter", "fp8 ou fp16, au choix d'OpenRouter", "8 ou 16",
                 {q: t_ours.get((q, orq["model"])) for q in ("V1", "V2")}))

    print("\n## Llama 3.3 70B officielle, facteur quantification : C1 / C2 / strict en % (n)\n")
    print("| Version ou fournisseur | Quantification | Bits par poids | V1 | V2 |")
    print("|---|---|---|---|---|")
    for key, quant_name, b, t in rows:
        print(f"| {key} | {quant_name} | {b} | " + " | ".join(f"{cell(t[q])} ({t[q][0]})" if t[q] else "-"
                                                          for q in ("V1", "V2")) + " |")

    # fixés le 15/12, avant les réponses de l'i1-IQ3_M et d'OpenRouter : chaque marche de l'échelle, sur C1 et strict
    planned = [("llama-3.3-70b-i1-iq3m", "llama-3.3-70b-i1-iq3xxs"), ("llama-3.3-70b-i1-iq3m", "llama-3.3-70b"),
               ("fp8", "llama-3.3-70b-i1-iq3m"), ("coreweave/fp16", "fp8")]
    by_key = {key: (quant_name, t) for key, quant_name, _, t in rows}
    n_tests = len(planned) * 2 * 2
    bonf = 0.05 / n_tests
    print(f"\ncomparaisons prévues avant les résultats (test exact de Fisher), {n_tests} tests, seuil de Bonferroni {num(bonf, 4)} :")
    for a, b in planned:
        for q in ("V1", "V2"):
            (name_a, ta), (name_b, tb) = by_key[a], by_key[b]
            for i, c in ((1, "C1"), (3, "strict")):
                if not ta[q] or not tb[q]:
                    print(f"{q} {name_a} contre {name_b} {c} : en attente des réponses")
                    continue
                pv = fisher(ta[q][i], ta[q][0], tb[q][i], tb[q][0])
                print(f"{q} {name_a} contre {name_b} {c} : {ta[q][i]}/{ta[q][0]} contre {tb[q][i]}/{tb[q][0]}, "
                      f"{pval(pv)}{' (passe Bonferroni)' if pv < bonf else ''}")
    for q in ("V1", "V2"):
        seen = [(tag, prov[tag][q, orq["model"]]) for tag in fp8 if (q, orq["model"]) in prov[tag]]
        if len(seen) >= 2:
            hi = max(seen, key=lambda x: x[1][1] / x[1][0])
            lo = min(seen, key=lambda x: x[1][1] / x[1][0])
            # tous au même taux (0 % en V2 par exemple) : pas d'écart à montrer
            if hi[1][1] / hi[1][0] == lo[1][1] / lo[1][0]:
                continue
            print(f"écart entre fournisseurs fp8, choisis après coup (hors Bonferroni) : {q} C1 {hi[0]} {hi[1][1]}/{hi[1][0]} "
                  f"contre {lo[0]} {lo[1][1]}/{lo[1][0]}, {pval(fisher(hi[1][1], hi[1][0], lo[1][1], lo[1][0]))}")
