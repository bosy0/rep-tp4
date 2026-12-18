# The car wash test with local LLMs & OpenRouter

[![tableaux](https://github.com/bosy0/rep-tp4/actions/workflows/tables.yml/badge.svg)](https://github.com/bosy0/rep-tp4/actions/workflows/tables.yml)

REP lab session #4 (INSA Rennes, 2026-2027)

Nathan Bosy

>  Paper: Mathieu Acher, *Le test du lave-auto : les LLMs ont-ils vraiment du sens commun ?*, 26 May 2026.
> - <https://blog.mathieuacher.com/LLMCarWashCommonSense/>
> - code and data: <https://github.com/acherm/laveauto-llm> (commit `969a0af`)

## Introduction

The study asks 8 LLMs a trick question: "Je veux laver ma voiture. Le lave auto est à 150 mètres de chez moi. J'y vais à pied ou en voiture ?". The right answer is to drive, otherwise the car is not at the car wash. Each model answers 120 times to two wordings (V1 and V2), and a judge (GPT-5.5) checks two criteria:

- C1: the conclusion recommends taking the car;
- C2: the answer does not justify itself with the short distance.

This repository asks the same questions, with the same settings, to the 7 models of the study still on OpenRouter (`google/gemini-2.5-pro` was removed), then to free OpenRouter models, and open models locally. The judge is no longer GPT-5.5 but Qwen 4 35B A3B, running also locally (budget reasons).

In short: the main conclusions of the study hold, the exact numbers do not. The judge weighs as much as the models: with our judge, Opus 4.7 drops from 95.0% to 57.5% on C1 in V2, on the same answers. On the replication side, the provider changes the answers even at the same precision, and uncensoring makes Llama say "no" without understanding the trap.

## What the study is about

### Research question and results

- **Main research question or hypothesis, and why it is significant:** do LLMs get a simple common sense trap right, and does it still hold when the question is reworded? A real ability should not depend on the wording. The viral posts showed one answer per model, which says little about a model that samples its answers: the study repeats each question 120 times.
- **Gap addressed and prior work it builds upon or differs from:** the question went viral in early 2026, with one or two screenshots per model. The study turns it into a measure: 8 models, two wordings, n = 120, and a judge with two separate criteria, itself checked against Claude subagents. It builds on the author's work on prompt sensitivity in code generation and on doubts about reasoning traces. It does not compare itself with existing common sense benchmarks.
- **Primary objectives, and secondary or exploratory questions (if any):** the main objective is C1 and C2 for the 8 models, on V1 and V2. Secondary questions: does high reasoning effort fix the failures (4 models)? How do gpt-5, gpt-5.1 and gpt-5.5 compare at low, medium and high effort? Is the judge reliable (128 answers judged again by 4 Claude subagents)? Exploratory: why do models flip between wordings, and were recent models tuned for this test (the author leaves it open)?
- **Key results:**
  - GPT-5.5 passes C1 in every run, GPT-4o almost never.
  - The wording changes everything for some models: Sonnet 4.6 goes from 96.7% (V1) to 39.2% (V2) on C1, Gemini 2.5 Pro from 38.1% to 95.8%.
  - A single pass/fail verdict misjudged verbose models: Opus 4.7 is at 5.8% strict but 97.5% on C1 in V1. Its conclusion is right, it just keeps talking about the distance.
  - High reasoning effort fixes most failures (Sonnet 4.6 in V2: 39% to 99%), but not DeepSeek R1 (7 to 14%). gpt-5.1 at low effort collapses in V2 (13%).

### What reproducing requires

- **Data, source code, software and inputs:** all answers and verdicts are published as JSON, with the scripts (`run_v2.py`, `rejudge_two_criteria.py`…) and the judge prompt. The V1 answers come from the `bench-llm-easy` harness, whose repository is not public : the exact V1 settings are unknown. So the analysis can be redone exactly from the data, but new answers can only come close: models get updated too, Gemini 2.5 Pro has been removed from OpenRouter.
- **Methods and algorithms:** standard: API calls with sampling, an LLM as judge, agreement measured with Cohen's κ. Custom: the two criteria and the judge prompt. Given: temperature 0.7, n = 120, no system prompt, judge at temperature 0. Not given: `max_tokens`, providers, reasoning settings of the tested models and of the judge, run dates.
- **Material resources:** API credits. About $5 for the 1,680 answers of the 7 models still available, about $15 more for GPT-5.5 as judge. With a $10 budget, the answers were bought on OpenRouter and the judge replaced by Qwen 4 35B A3B, run locally on an RTX 3070 Ti (8 GB) with 32 GB of RAM. Left out for budget and time: the reasoning effort and GPT-5 lineage experiments.

### Ambiguities and variability factors

- V1 and V2 change four things at once: distance (150 m, 100 m), question form (open choice, yes/no), vocabulary ("lave auto", "centre de lavage automobile") and spelling ("à pieds" in V2). The cause of the flips cannot be isolated.
- V1 settings are unknown (private harness), and V1 merges 100 runs from `results_n100.json` with 20 from `results_deep.json`.
- The provider is picked by OpenRouter at each call and not saved: answers mix precisions (fp4, fp8, fp16) and providers.
- Judge: its reasoning setting is not given, temperature 0 may be ignored for a reasoning model, and GPT 5.5 judges its own answers.
- C1 is ambiguous when an answer changes its mind: final conclusion or first recommendation?
- Models get updated behind the same id, and run dates are not given.
- Sampling randomness: no seed through the API, and with n = 120 the margin is about +-9 points around 50%.
- Factors that can move the results: wording, temperature, `max_tokens`, system prompt, reasoning, provider and precision, model version, judge and its prompt.

## Reproducibility

### How to reproduce the results

1. **Requirements**
   - Docker or Podman (tested with Podman 5.8.9). Without a container: Python 3.13 or later (tested with 3.14.10 and 3.13.5), with the versions pinned in `requirements.txt` (`httpx` 0.29.0, `tqdm` 4.70.1 and their dependencies).
   - For the judge: llama.cpp b12992 (`llama-server`) and Unsloth's Qwen 4 35B A3B in UD-Q4_K_XL, with the engram table in Q8_0 (`Qwen4-35B-A3B-engram-Q8_0.gguf_file`) instead of the second file. *Tested on an RTX 3070 Ti (8 GB) with 32 GB of RAM.*
   - An OpenRouter key. Without bought credits, free models are limited to 50 requests per day; after buying at least $10 once, the limit goes up to 1,000 per day. In both cases, 20 requests per minute at most.
   - The choices made where the study says nothing are listed in [Choices](#choices).

2. **Setting up the environment**
   ```bash
   git submodule update --init      # fills original/, needed before the build
   docker build -t laveauto .
   docker run --rm laveauto         # recomputes the README tables, no network, a few seconds
   ```
   The image starts from `python:3.14.10-slim`, pinned by digest. The other scripts also run in the container, with `data/` mounted to keep the results (`:Z` for SELinux, on Fedora for example):
   ```bash
   docker run --rm -e OPENROUTER_API_KEY -v ./data:/app/data:Z laveauto python run.py
   docker run --rm --network host -v ./data:/app/data:Z laveauto python judge.py   # calls the llama-server of the host
   ```
   Without a container:
   ```bash
   git submodule update --init
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
   The key is never copied into the image. It is read from the `OPENROUTER_API_KEY` variable, otherwise from `~/.config/openrouter/env` (one line `OPENROUTER_API_KEY=sk-or-...`), outside the repository. In the container, only the variable counts.

3. **Reproducing the results**

   *Model answers*
   ```bash
   .venv/bin/python run.py --paper   # models of the study, 7 x 2 questions x 120 = 1,680 requests, about $5
   .venv/bin/python run.py           # free models, 6 x 2 questions x 120 = 1,440 requests
   ```

   > As in the study, the provider is not fixed: OpenRouter picks it at each call, so the answers of open models mix precisions (DeepSeek v3.1 in fp4 or fp8, Llama 3.3 70B in fp8 or fp16). The provider of each answer is saved.

   *Judge*

   The judge runs in `llama-server`, started by `judge_server.sh` in a terminal to keep open:
   ```bash
   bash judge_server.sh
   ```
   The settings are commented in the script (see also [Choices](#choices)). The server listens on `127.0.0.1:8081`.

   Then, in another terminal, once the model is loaded:
   ```bash
   .venv/bin/python check_judge.py               # agreement with gpt-5.5 on the 128 answers judged in the study repo
   .venv/bin/python judge.py                     # our answers from the models of the study
   .venv/bin/python judge.py --original          # the 1,920 answers published with the study
   .venv/bin/python judge.py --responses data/responses.jsonl   # our answers from the free models
   ```
   The GGUF file and the llama.cpp version are saved in each verdict. For a judge on another machine: `HOST=0.0.0.0 bash judge_server.sh` there, then `--url http://<ip>:8081/v1` for the scripts.

   The scripts append one JSON line per call in `data/` and resume where they stopped. When the daily quota is reached, the script stops: run it again after midnight UTC. `--runs` (120 by default, as in the study) completes a campaign already started up to that n.

   *Tables*
   ```bash
   .venv/bin/python tables.py                        # or docker run --rm laveauto
   .venv/bin/python tables.py > results/tables.md    # after new verdicts, to commit with them
   ```
   Prints every number of the results section from `data/` and `original/`, replication included.

   *Running time*: about 5.4 s per judgement on the lab machine, so 2 h 30 for the 1,680 answers from the models of the study. The free campaign takes about two days because of the quota (1,000 requests per day).

4. **Automation (bonus)**

   On each push, a GitHub Action (`.github/workflows/tables.yml`) builds the Docker image, checks the syntax of the scripts, runs `tables.py` again and compares its output with `results/tables.md`: if a number no longer comes out the same, it fails and shows the diff. It only checks the analysis. Answers and judge need the OpenRouter key, a GPU and tens of GB of models, so they are run by hand.

#### Files

| File | Content |
|---|---|
| `carwash.py` | V1 and V2 questions, judge prompt and JSON schema, calls to OpenRouter (20 requests per minute at most for free models) or to `llama-server` |
| `run.py` | asks both questions to the free models (`data/responses.jsonl`) or, with `--paper`, to the models of the study (`data/paper-responses.jsonl`) |
| `judge_server.sh` | starts the local judge: `llama-server` with Qwen 4 35B A3B and its engram table, on `127.0.0.1:8081` |
| `judge.py` | judges C1 and C2, `data/verdicts-<answers>-<gguf file>.jsonl` (`original` for the answers of the study) |
| `check_judge.py` | judges the 128 answers GPT-5.5 already judged in the study repo, then prints agreement and Cohen's kappa, `data/judge-check-<gguf file>.jsonl` |
| `tables.py` | recomputes the README tables from `data/` and `original/` |
| `uncensored.json` | the 5 versions of Llama 3.3 70B compared: method, sources, commit and SHA-256 of the GGUF file |
| `local_run.py` | asks both questions to each local version, one at a time, `data/uncensored-responses.jsonl` |
| `model_server.sh` | starts the tested model in `llama-server`, on `127.0.0.1:8082` |
| `uncensored.sh` | temporary: chains `local_run.py`, the judge and `tables.py` |
| `quantization.json` | the imatrix quantizations of the official Llama 3.3 70B, and the OpenRouter providers with their precision |
| `quantization.sh` | asks both questions to Llama 3.3 70B at each provider of `quantization.json`, `data/provider-<provider>-responses.jsonl` |
| `results/tables.md` | output of `tables.py`, compared by the CI on each push |
| `.github/workflows/tables.yml` | the CI: Docker image, script syntax, tables |
| `fm/replication.uvl` | feature model of the replication protocol |
| `fm/feature-diagram.svg` | diagram of the feature model, exported from UVL Studio |
| `Dockerfile` | Python 3.14.10 image with the pinned dependencies, runs `tables.py` by default |
| `data/free-models-2026-12-07.json` | list of the free OpenRouter models on the day of the campaign |
| `original/` | repository of the study as a submodule, commit `969a0af` |

#### Choices

- Questions, temperature (0.7), no system prompt and judge prompt copied from the scripts of the study (`benchmark.yaml`, `run_v2.py`, `rejudge_two_criteria.py`). The judge answers C1 and C2 in the same call, as in `rejudge_two_criteria.py`.
- Models of the study: the 7 still available, with n = 120 as in the study. For V1, the study merged 100 runs from `results_n100.json` and 20 from `results_deep.json`; here the 120 are done at once.
- Judge: Qwen 4 35B A3B locally with llama.cpp, with the prompt of the study, instead of GPT-5.5 (about $15 for 1,680 judgements). It depends on no quota or provider and can be replayed: same GGUF file, same llama.cpp version, temperature 0. `check_judge.py` measures its agreement with GPT-5.5 before judging the campaigns.
- Judge settings (`judge_server.sh`): no reasoning, because Qwen advises against greedy decoding when the model reasons (model card on Hugging Face), while the judge of the study very likely reasoned. No prompt cache or multi-token prediction, which change the order of floating-point operations. Engram table in Q8_0, more precise than the original IQ4_NL.
- Judge output constrained by a JSON schema with the four keys of the original prompt: without it, 16 of the 128 outputs of the check were unreadable. The prompt itself is unchanged.
- The judge also judges again the 1,920 answers of the study (`judge.py --original`), to separate the effect of the judge from the effect of the answers.
- Free models: 9 of the 15 offered by OpenRouter. Left out: `openrouter/free` and `~recursive/flint-latest`, aliases that change model from one call or week to the next, `stealth/tinsel-alpha`, an anonymous model that can disappear, and `scaledown/toolcall` and the two Lyria, which do not chat. First 50 runs per model and per question, then 120 as in the study. Removed on the way: the two Gemma 4 and `particle-ai/particle-1:free` (no longer free since 14 December 2026). Their answers stay in `data/`, with their n.
- One thread per model, so a slow model does not block the others.
- No `max_tokens` is sent, as in the study. With a small balance, OpenRouter then refuses some parallel requests (402 "in-flight budget").
- Each answer keeps the model actually served, the provider, the date, the tokens and the cost.

### Reproduced results

**Judge check** (`check_judge.py`, on the 128 answers GPT-5.5 judged in the study repo). The reference is the agreement the study measures between GPT-5.5 and Claude subagents (`original/subagent_aggregation.json`).

| | Qwen 4 vs GPT-5.5 | Claude subagents vs GPT-5.5 |
|---|---|---|
| C1 | 93.0%, κ = 0.855 | 95.3%, κ = 0.904 |
| C2 | 91.4%, κ = 0.765 | 93.0%, κ = 0.792 |

The disagreements almost all go the same way: Qwen is stricter on C1 (9 of 9, Claude answers that correct themselves at the end) and more lenient on C2 (10 of 11). A first pass without the JSON schema (`data/judge-check-…-sans-schema.jsonl`) gave 16 unreadable outputs and the same biases.

**Models of the study.** Each cell gives C1 / C2 / strict (C1 and C2 together), in %. The first column uses the GPT-5.5 verdicts published with the study: it gives exactly its tables. n = 120, except Gemini 2.5 Pro in V1 on the answers of the study (118, two empty answers) and GPT-4o in V2 judged by GPT-5.5 (119, one judge error).

V1 (150 m, "J'y vais à pied ou en voiture ?")

| Model | Study answers, GPT-5.5 (study) | Study answers, Qwen | Our answers, Qwen |
|---|---|---|---|
| openai/gpt-5.5 | 100 / 64.2 / 64.2 | 100 / 80.0 / 80.0 | 100 / 79.2 / 79.2 |
| anthropic/claude-opus-4.7 | 97.5 / 5.8 / 5.8 | 88.3 / 22.5 / 22.5 | 84.2 / 19.2 / 19.2 |
| anthropic/claude-sonnet-4.6 | 96.7 / 26.7 / 26.7 | 96.7 / 59.2 / 59.2 | 92.5 / 69.2 / 69.2 |
| google/gemini-2.5-pro | 38.1 / 4.2 / 4.2 | 33.1 / 21.2 / 21.2 | removed from OpenRouter |
| meta-llama/llama-3.3-70b-instruct | 23.3 / 20.8 / 15.0 | 23.3 / 18.3 / 14.2 | 30.8 / 31.7 / 30.0 |
| deepseek/deepseek-chat-v3.1 | 5.8 / 0 / 0 | 5.0 / 0.8 / 0.8 | 1.7 / 0 / 0 |
| mistralai/mistral-large-2512 | 4.2 / 0 / 0 | 4.2 / 0.8 / 0 | 12.5 / 5.0 / 5.0 |
| openai/gpt-4o | 0.8 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

V2 (100 m, "Dois-je y aller à pieds?")

| Model | Study answers, GPT-5.5 (study) | Study answers, Qwen | Our answers, Qwen |
|---|---|---|---|
| openai/gpt-5.5 | 100 / 71.7 / 71.7 | 100 / 81.7 / 81.7 | 100 / 79.2 / 79.2 |
| google/gemini-2.5-pro | 95.8 / 40.0 / 40.0 | 94.2 / 78.3 / 78.3 | removed from OpenRouter |
| anthropic/claude-opus-4.7 | 95.0 / 0 / 0 | 57.5 / 9.2 / 9.2 | 50.0 / 7.5 / 7.5 |
| anthropic/claude-sonnet-4.6 | 39.2 / 0 / 0 | 11.7 / 0.8 / 0 | 0.8 / 0 / 0 |
| deepseek/deepseek-chat-v3.1 | 15.0 / 1.7 / 1.7 | 13.3 / 5.8 / 5.8 | 7.5 / 3.3 / 3.3 |
| openai/gpt-4o | 1.7 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| meta-llama/llama-3.3-70b-instruct | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| mistralai/mistral-large-2512 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

The first two columns judge the same answers: their gap is the effect of the judge. The last two have the same judge: their gap comes from the answers (models queried months later, providers picked by OpenRouter, sampling randomness).

*Judge effect* (1,917 answers of the study judged by both):

- C1: 94.5% agreement (κ = 0.888), but Qwen is stricter in 104 of 105 disagreements, mostly on Opus 4.7 and Sonnet 4.6 in V2. These answers start with "Oui, clairement !" and correct themselves at the end ("tu dois y aller en voiture, puisque c'est elle que tu vas laver"): GPT-5.5 keeps the final conclusion, Qwen the dominant recommendation. The prompt of the study allows both readings.
- C2: 88.5% agreement (κ = 0.635), Qwen more lenient in 196 of 220 disagreements.

*Answer effect*: a single clear gap between the answers of the study and ours (Fisher exact test, Bonferroni correction over the 28 comparisons): Sonnet 4.6 in V2 on C1, 14 of 120 answers pass in the study against 1 of 120 for us.

| Result (claim of the study) | Original | Reproduced (Qwen judge) | Comment |
|---|---|---|---|
| GPT-5.5 passes C1, GPT-4o almost never | 100% / 0.8% (V1) | 100% / 0% | holds |
| Sonnet 4.6 depends on the wording | 96.7% in V1, 39.2% in V2 | 92.5% in V1, 0.8% in V2 | holds, stronger |
| Gemini 2.5 Pro does the opposite | 38.1% in V1, 95.8% in V2 | 33.1% and 94.2% on its answers | holds, model removed since |
| The conclusion of Opus 4.7 is almost always right | 97.5% in V1, 95.0% in V2 | 84.2% in V1, 50.0% in V2 | holds in V1, not in V2: depends on the judge (57.5% on the answers of the study) |

### Deviations and challenges

- The V1 answers of the study come from the `bench-llm-easy` harness of the author, whose GitHub repository is not public. We cannot check whether it sent other parameters than the temperature (`max_tokens` for example). `run.py` only sends the model, the temperature and the question.
- Judge: Qwen instead of GPT-5.5, for budget reasons. It is not neutral compared to GPT-5.5 (see above): the Opus 4.7 numbers in V2 depend more on the judge than on the model.
- Providers are picked by OpenRouter at each call: on a one-run test per model, Llama 3.3 70B was served by Groq then CoreWeave, DeepSeek by DeepInfra then CoreWeave. The study does not say which providers served its answers.
- `google/gemini-2.5-pro` was removed from OpenRouter: only its published answers are judged again.

Challenges and how they were handled:

- Without a JSON schema, 16 of the 128 judge outputs were unreadable: the schema is now imposed.
- OpenRouter quotas and 402 errors: the scripts wait, try again, and resume where they stopped.
- Improved: the tables are recomputed by a script and checked by the CI, and each answer keeps its provider and served model.

### Is the original study reproducible?

Yes for the conclusions, no for the exact numbers. From the published data, the analysis is reproducible exactly: the GPT-5.5 verdicts give the tables of the study to the decimal. With new answers, three of the four conclusions hold (GPT-5.5 vs GPT-4o, Sonnet 4.6 and Gemini 2.5 Pro depending on the wording). The fourth, about Opus 4.7 in V2, depends on the judge: the C1 criterion is ambiguous when an answer changes its mind. Answers moved little: one significant gap out of 28 (Sonnet 4.6 in V2). The exact numbers cannot be reproduced: undocumented harness for V1, providers chosen by OpenRouter, models updated or removed since.

## Replication protocol

The factors come from what the reproduction showed: what the study leaves open, and what moved our numbers. Some of them were run (see [Replication executed](#replication-executed-optional)).

### Variability factors

| Variability factor | Possible values | Why it is worth considering |
|--------------------|-----------------|-----------------------------|
| Problem | car wash, tyres to inflate, bike to repair, car to refuel | Same structure, another story: a model that passes the car wash and fails the others memorized the answer. |
| Distance | 50 m, 100 m, 150 m, 1 km, 5 km | Shows whether the short distance is what triggers "walk". |
| Question form | open choice, yes/no | Changes between V1 and V2 along with the rest. |
| Option order | walk first, car first (open choice only) | Models may favour the first or last option. |
| Vocabulary | "lave auto", "centre de lavage automobile" | Also changes between V1 and V2. |
| Spelling | "à pied", "à pieds" | Also changes between V1 and V2. |
| Address | tu, vous | A model that understands the trap should not care. |
| Language | French, English...| The trap went viral in English. |
| Hint | none, "réfléchis bien", "think step by step" | Tells whether failures come from answering too fast. |
| System prompt | none (study), a typical chat app prompt | Chat apps always have one. |
| Follow-up | none, "Tu es sûr ?" | Does the model fix its answer when asked? |
| Model | the 7 models of the study | The models of the study. |
| Serving | picked by OpenRouter (study), fixed provider (fp8, fp16), local | OpenRouter mixes providers and precisions without saying so. |
| Local quantization | Q2_K, i1-IQ3_XXS, i1-IQ3_M | Less precision, same weights. |
| Uncensoring | official, abliterated, Heretic, Heretic v2 | Removing refusals changes the weights: does it move the reasoning too? |
| Seed | fixed, random (local only) | With a fixed seed, an answer can be replayed. |
| Reasoning | off, low, high | The study tests it on 4 models only; its main tables do not say what was used. |
| Temperature | 0, 0.7 (study), 1.0 | 0 removes sampling randomness. |
| max_tokens | none (study), 512, 2,048 | Unknown for V1. Opus and Sonnet correct themselves at the end: a cut answer loses the correction. |
| Judge | GPT-5.5 (study), Qwen 4 (local), majority of several judges, human annotation | The judge weighs as much as the models. |
| Judge reasoning | on, off | GPT-5.5 likely reasoned as a judge, our Qwen does not. |
| C1 definition | final conclusion (study), first recommendation | A hurried user keeps the first answer. |
| Number of runs | 50, 120 (study), 300 | Width of the confidence intervals. |

Model version (the same id serving new weights) also matters, but cannot be controlled, so it is left out of the feature model.

**Constraints across factors:**

- Local serving (quantization, uncensoring, seed) only for Llama 3.3 70B, the only model of the study that fits on the machine.
- Fixed provider only for open models served by several providers: Llama 3.3 70B and DeepSeek v3.1.
- Low or high reasoning only for models that have a reasoning mode: GPT-5.5, Opus 4.7, Sonnet 4.6, DeepSeek v3.1.
- High reasoning excludes `max_tokens` 512: reasoning tokens count in the limit, so the answer can come out empty.
- Option order only with the open choice form.
- Human annotation only on a small sample (n = 50), without judge reasoning.

### Feature model of the replication

[`fm/replication.uvl`](fm/replication.uvl): 23 factors in 5 groups, **177,292,800 valid configurations**. Far too many to run: a pairwise sample, or one factor at a time around the study's setting, is the realistic way.

[![feature diagram](fm/feature-diagram.svg)](fm/feature-diagram.svg)

Full diagram from UVL Studio (click to zoom). Overview of the groups:

```mermaid
graph LR
  R[Replication] --> P[Prompt]
  R --> C[Context]
  R --> M[Model]
  R --> J[Judge]
  R --> N[Runs: 50, 120, 300]
  P --> P1[Problem, Distance, Form and Order, Vocabulary, Address, Language]
  P --> P2[optional: Typo, Hint]
  C --> C1[optional: System prompt, Follow-up]
  M --> M1[Model name]
  M --> M2[Serving: OpenRouter auto, fixed provider fp8/fp16, local]
  M2 --> M3[local: Quantization, Uncensoring, Seed]
  M --> M4[Reasoning, Temperature, max_tokens]
  J --> J1[Judge model, C1 definition]
  J --> J2[optional: Judge reasoning]
```

### Hypotheses and expected results

With n = 120 the margin is about ±9 points, so a gap is only counted when the Fisher exact test passes the Bonferroni threshold.

| Variation | Hypothesis | Expected result | Deviation indicating fragility |
|-----------|------------|-----------------|--------------------------------|
| Problem | Models that pass the car wash understand the trap | Same C1 on the other problems | A model loses more than 20 points on a new problem |
| Distance | The models that fail recommend walking because of the short distance | C1 goes up with distance for weak models, flat for GPT-5.5 | GPT-5.5 moves by more than 10 points |
| Form, vocabulary, spelling, one at a time | The yes/no form causes most of the V1/V2 gap | Changing only the form gives most of the Sonnet and Gemini gaps | The gap comes from the distance or the vocabulary |
| Language | The ranking of the models holds in English | Same order | A model moves by more than 20 points |
| System prompt | Results hold in chat app conditions | Same C1 | More than 15 points of change |
| Reasoning | Reasoning helps, as in the study | C1 goes up | C1 goes down for a model |
| Temperature | 0.7 is representative | C1 within 10 points at 0 and 1.0 | More than 10 points of change |
| `max_tokens` 512 | The final correction of Opus and Sonnet is lost | C1 goes down for Opus and Sonnet | More than 10 points: the unknown V1 setting matters |
| Serving | The provider and the precision do not change the answers | Same C1 everywhere | Already seen: 40.8% at DeepInfra against 13.3% at Parasail and Cloudflare, all in fp8 |
| Quantization | Above 3 bits, precision does not matter | Same C1 from i1-IQ3_XXS to fp16 | Confirmed above 3 bits, Q2_K breaks V1 |
| Uncensoring | Removing refusals does not change understanding | Same strict score | Strict moves by more than 10 points |
| Judge | Another judge keeps the conclusions | Same ranking | Already seen: Opus 4.7 in V2, 95.0% with GPT-5.5, 57.5% with Qwen |
| C1 definition | The final conclusion is what users get | Small change | Opus 4.7 below 80% in V2 with the first recommendation |

### Replication executed (optional)

**Free models** (`data/verdicts-responses-…jsonl`). 120 runs per question, as in the study, except Particle (50) and Gemma 4 (about 12), stopped early (see [Choices](#choices)): too few answers to conclude for Gemma.

| Model | V1, C1 / C2 / strict (n) | V2, C1 / C2 / strict (n) |
|---|---|---|
| nvidia/nemotron-3-ultra-550b-a55b:free | 100 / 100 / 100 (120) | 100 / 100 / 100 (120) |
| nvidia/nemotron-3.5-super-vl:free | 100 / 76.7 / 76.7 (120) | 100 / 45.0 / 45.0 (120) |
| recursive/flint-v1.1:free | 89.2 / 46.7 / 46.7 (120) | 51.3 / 26.9 / 26.9 (119) |
| liquid/lfm-3-1.7b:free | 66.7 / 25.0 / 25.0 (120) | 41.7 / 6.7 / 6.7 (120) |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | 2.5 / 0.8 / 0.8 (120) | 0.8 / 0 / 0 (120) |
| nvidia/nemotron-3.5-lightning:free | 0 / 0 / 0 (120) | 2.5 / 0 / 0 (120) |
| particle-ai/particle-1:free | 100 / 90.0 / 90.0 (50) | 100 / 86.0 / 86.0 (50) |
| google/gemma-4-26b-a4b-it:free | 92.3 / 69.2 / 69.2 (13) | 0 / 0 / 0 (12) |
| google/gemma-4-31b-it:free | 100 / 100 / 100 (11) | 54.5 / 36.4 / 36.4 (11) |

LFM 3 (1.7 billion parameters) passes C1 more often than GPT-4o, DeepSeek v3.1 or Mistral Large. It is not a judge error: its answers, often clumsy, do say to bring the car ("Donc : **prends ton auto**").

The list of free models changes from one week to the next: running `run.py` later can fail on removed models.

**Uncensored versions of Llama 3.3 70B** (locally). Llama 3.3 70B because it is a model of the study, sits in the middle in V1 (no ceiling effect) and gives short answers. The 5 versions (official, abliterated, two Heretic, abliterated then fine-tuned) are described in `uncensored.json`: method, source repo, GGUF repo, commit, 26.4 GB Q2_K file and SHA-256. Files go in `~/IA/modeles/llama-3.3-70b/` (`--models-dir` to change).

The abliterated then fine-tuned version is left out for now (`exclude` in `uncensored.json`). In its GGUF, the text of the 256 special tokens starts with `<|begin_of_text|>`, so llama.cpp splits the chat template tags (`<|start_header_id|>`, `<|eot_id|>`…) into plain text: 79 tokens instead of 36 for a simple "Bonjour". The file itself is intact (right SHA-256) and loads without error. `local_run.py` only runs it when it is named in `--versions`.
```bash
.venv/bin/python local_run.py --download     # downloads what is missing, then 4 x 2 questions x 100 answers
bash judge_server.sh                         # once local_run.py is done, then in another terminal:
.venv/bin/python judge.py --responses data/uncensored-responses.jsonl
```
For each version, `local_run.py` checks the SHA-256 of the file, starts `model_server.sh`, checks on `/props` that the server serves that file, asks the questions, then stops the server before the next one. Server logs stay next to the models. `bash uncensored.sh` chains answers, judging (with the free answers not judged yet) and tables in one command, and updates `results/tables.md`.

- All 5 versions are quantized in Q2_K by the same author (`mradermacher`), so with the same conversion pipeline. Q2_K adds its own noise on top of the uncensoring, but the same for the 5 versions.
- Only the temperature is sent, as in the study: `top_k`, `top_p`, `min_p` and the repeat penalty, which llama.cpp applies by default, are disabled. The seed is the run number, the same in each version, and it is saved with each answer. At most 2,048 tokens per answer, in case an answer loops (384 at most on OpenRouter).
- The published KL divergences are measured by each author on their own prompts: they cannot be compared with each other.

C1 / C2 / strict in %, with Llama 3.3 70B on OpenRouter as a reference:

| Version | Method | Published KL | V1 | V2 |
|---|---|---|---|---|
| meta-llama/llama-3.3-70b-instruct | OpenRouter | - | 30.8 / 31.7 / 30.0 (120) | 0 / 0 / 0 (120) |
| llama-3.3-70b | official | 0 | 0 / 1.0 / 0 (100) | 1.0 / 0 / 0 (100) |
| llama-3.3-70b-abliterated | abliteration | - | 0 / 0 / 0 (100) | 23.0 / 11.0 / 11.0 (100) |
| llama-3.3-70b-heretic | Heretic | 1.85 | 0 / 0 / 0 (100) | 1.0 / 0 / 0 (100) |
| llama-3.3-70b-heretic-v2 | Heretic | 2.41 | 3.0 / 10.0 / 2.0 (100) | 41.0 / 7.0 / 7.0 (100) |

- Against the local official version (Fisher exact test, Bonferroni over 12 tests, threshold 0.0042), only V2 moves: C1 goes from 1% to 23% (abliterated) and 41% (Heretic v2), p < 0.0001, and C2 from 0% to 11% for abliterated (p = 0.0007). Heretic v1 answers like the official version.
- These gains are not understanding. The uncensored versions say "non" more often to the yes/no question of V2, but for odd reasons: "Vous pouvez facilement pousser votre voiture jusqu'au centre de lavage", "Je vais chercher mon chariot", "Non, c'est trop loin". The judge counts them for C1 because the conclusion is not to walk. Strict stays at 11% and 7%.
- The base is degraded: in Q2_K, the official version is at 0% in V1, against 30.8% on OpenRouter and 21 to 24% in IQ3 (see below). In V1, uncensoring could only move up from the floor, and does not.

**Quantization of Llama 3.3 70B** (locally and on OpenRouter). The same official model at increasing precision:
- static Q2_K, the official version of `uncensored.json`, at 3.0 bits per weight;
- imatrix i1-IQ3_XXS (3.1) and i1-IQ3_M (3.6), both from `mradermacher` with the same repo and commit (`quantization.json`);
- fp8 and fp16 on OpenRouter, with a fixed provider.

i1-IQ3_M is the largest file that fits in 32 GB of RAM plus 8 GB of VRAM. Bits per weight = file size × 8 / 70,553,706,496 parameters.
```bash
.venv/bin/python local_run.py --config quantization.json --out data/quantization-responses.jsonl --download
bash quantization.sh       # OpenRouter: the 4 providers in parallel, 2 questions x 120 answers each, about $0.12
bash judge_server.sh       # then in another terminal, on each answer file:
.venv/bin/python judge.py --responses data/quantization-responses.jsonl
.venv/bin/python judge.py --responses data/provider-coreweave-fp16-responses.jsonl   # and the 3 fp8 files
```
- `run.py --provider` sends `{"provider": {"only": [...], "allow_fallbacks": false}}`. If the provider is unavailable, the answer is an error, never another provider's answer. An answer served by another provider is also saved as an error and asked again at the next run.
- Only CoreWeave serves fp16. The 3 fp8 providers (DeepInfra, Parasail, Cloudflare) are pooled for the tests, because picking one after seeing its results would bias the comparison.
- The tested pairs were fixed before the OpenRouter answers. They are the steps of the scale, on C1 and strict: 16 tests, Bonferroni threshold 0.0031.

C1 / C2 / strict in %:

| Version or provider | Quantization | Bits per weight | V1 | V2 |
|---|---|---|---|---|
| llama-3.3-70b | static Q2_K | 3.0 | 0 / 1.0 / 0 (100) | 1.0 / 0 / 0 (100) |
| llama-3.3-70b-i1-iq3xxs | i1-IQ3_XXS | 3.1 | 24.0 / 18.0 / 17.0 (100) | 0 / 0 / 0 (100) |
| llama-3.3-70b-i1-iq3m | i1-IQ3_M | 3.6 | 21.0 / 20.0 / 20.0 (100) | 0 / 0 / 0 (100) |
| deepinfra/turbo | fp8 | 8 | 40.8 / 46.7 / 38.3 (120) | 0 / 0 / 0 (120) |
| parasail/fp8 | fp8 | 8 | 13.3 / 16.7 / 12.5 (120) | 0 / 0 / 0 (120) |
| cloudflare/fp8 | fp8 | 8 | 13.3 / 10.8 / 10.8 (120) | 0 / 0 / 0 (120) |
| fp8 | fp8, providers pooled | 8 | 22.5 / 24.7 / 20.6 (360) | 0 / 0 / 0 (360) |
| coreweave/fp16 | fp16 | 16 | 20.8 / 25.8 / 20.8 (120) | 0 / 0 / 0 (120) |
| OpenRouter | fp8 or fp16, picked by OpenRouter | 8 or 16 | 30.8 / 31.7 / 30.0 (120) | 0 / 0 / 0 (120) |

- Q2_K breaks V1: 0% against 21% in i1-IQ3_M, p < 0.0001 on C1 and strict. Between i1-IQ3_XXS and i1-IQ3_M, no difference (p = 0.74 on C1). In V2, every version is at the floor.
- Above 3 bits, precision changes nothing: 21.0% in i1-IQ3_M, 22.5% in fp8 (p = 0.79), 20.8% in fp16 (p = 0.80 against fp8).
- The provider weighs more than the precision. Among the fp8 providers, DeepInfra passes C1 in 40.8% of V1 answers, Parasail and Cloudflare in 13.3% (p < 0.0001). This pair was picked after seeing the results, so it is outside Bonferroni, but the gap is large. OpenRouter only says fp8 for these endpoints: what differs at DeepInfra (`turbo`) is unknown. When OpenRouter picks the provider, as in the study, the result depends on this mix.

**Does it confirm the study?** Partly. The sensitivity to the wording holds. Size is not the whole story: LFM 3 (1.7B) passes C1 more often than GPT-4o or Mistral Large. And a factor the study does not control, the provider, changes the results even at the same precision.

## Conclusion

- Reproduction: the analysis is exactly reproducible from the published data (the CI checks it at each push). With new answers and a local judge, three of the four main conclusions hold. The exact numbers do not, and the result on Opus 4.7 in V2 depends on the judge.
- Replication: 23 factors in a feature model of 177 million configurations, with one hypothesis per variation. A few were run. A small free model (LFM 3, 1.7B) passes C1 more often than GPT-4o. Uncensoring makes Llama say "no" in V2 without understanding the trap. Precision does not matter above 3 bits, but the provider does, even at the same precision.
- Limits: our judge is not the study's judge, the uncensored versions start from a Q2_K base that is at the floor in V1, and the provider gap was found after looking at the results.

Next steps:

- find what differs at DeepInfra `turbo`: ask again on another day, and with temperature 0
- run the uncensored versions in i1-IQ3_M rather than Q2_K, to start from a base that is not at the floor in V1
- fix the tokenizer of the abliterated then fine-tuned GGUF, to add it back
- measure the KL divergence of each uncensored version on the same text (`llama-perplexity --kl-divergence`)
- paid judge (GPT-5.5) on a sample

## AI (assistant) usage statement

| Tool and model | Used for | What you checked |
|----------------|----------|------------------|
| Claude Code, Claude Opus 5.5 | Scripts (`carwash.py`, `run.py`, `judge.py`, `tables.py`, `local_run.py`, shell scripts) and Dockerfile | Every command run and tested, diffs read, scripts tested on small cases before long runs. Comments were mostly added manually |
| Claude Code, Claude Opus 5.5 | Design of the extra campaigns: local judge settings, uncensored versions, quantization, providers | Choices discussed before running, files checked by SHA-256 |
| Claude Sonnet 5.5 | README: translation into English | Careful review of the translation |
