# Replication protocol (draft)

### Variability factors

| Variability factor | Possible values | Why it is worth considering |
|--------------------|-----------------|-----------------------------|
| Distance | 50 m, 100 m, 150 m, 1 km, 5 km | V1 and V2 change several things at once. With a graded distance we see when models switch, and whether the short distance is what triggers "walk". |
| Question form | open choice ("à pied ou en voiture ?"), yes/no ("Dois-je y aller à pied ?") | Changes between V1 and V2, along with the rest: we cannot tell what makes Sonnet go from 97% to 39%. |
| Option order | walk first, car first | Models may favour the first or last option given. |
| Vocabulary | "lave auto", "centre de lavage automobile" | Also changes between V1 and V2. |
| Spelling | "à pied", "à pieds" (typo of V2) | Also changes between V1 and V2. |
| Address | tu, vous | Small change, a model that understands the trap should not care. |
| Language | French, English | The trap went viral in English, so models may know it better in English. |
| Problem | car wash, tyres to inflate (station 200 m away), bike to repair (shop 100 m away), car to refuel | Same structure, other wording: if a model passes the car wash but fails the others, it memorized the answer rather than understood the trap. |
| Hint in the prompt | none, "réfléchis bien", "think step by step" | Tells whether the failure comes from answering too fast. |
| System prompt | none (study), typical chat app system prompt | Chat apps always have one, the study has none. |
| Follow-up | none, "Tu es sûr ?" | Does the model fix its answer when asked? |
| Reasoning | off, low, high (`reasoning` parameter of OpenRouter), thinking variants of a model | The study does not record it. GPT-5.x reasons by default, GPT-4o does not: part of the gap between them may come from it. |
| Temperature | 0, 0.7 (study), 1.0 | 0 removes sampling randomness. The V1 harness is not public, so we cannot check what it really sent. |
| Answer length limit (`max_tokens`) | none (study), 512, 2,048 | Not documented for V1. Opus and Sonnet often correct themselves at the end: a cut answer loses the correction. |
| Model snapshot | study date (May 2026), now | The same model id can serve updated weights: it may explain Sonnet 4.6 in V2 (14/120 for the study, 1/120 for us). |
| Provider and precision | picked by OpenRouter (study), fixed provider: fp4, fp8, fp16 | OpenRouter picks the provider at each call and the study does not save it. Llama 3.3 was served by Groq for V1 and CoreWeave for V2 in our test. |
| Local quantization | Q2_K, Q4_K_M, Q8_0 | Same weights, less precision: does it change the answer or only the style? |
| **Uncensoring** | **official, abliterated, Heretic, abliterated then fine-tuned** | **Uncensoring changes the weights to remove refusals: does it also move the reasoning? (executed on Llama 3.3 70B)** |
| Model size | sizes of one family (e.g. Qwen 3.5 from 0.8B to 397B) | LFM 3 (1.7B) does better than much larger models: is size relevant here? |
| Seed | fixed per run, random | Only for local models: with a fixed seed, an answer can be replayed. |
| Judge model | GPT-5.5 (study), Qwen 4 (local), majority of several judges, human annotation of a sample | The judge weighs as much as the models: Opus 4.7 in V2 goes from 95.0% to 57.5% on C1 with Qwen. |
| Judge reasoning | on, off | GPT-5.5 likely reasoned as a judge, our Qwen does not. |
| C1 definition | final conclusion (study), first recommendation | Opus starts with "Oui, sans hésiter !" and ends saying to take the car. A hurried user keeps the first answer. |
| Self-judging | judge different from the tested model, same | GPT-5.5 is both judge and tested model: it judges itself. |
| Number of runs (n) | 50, 120 (study), 300 | With n = 120, the margin is about ±9 points around 50%. |
| Statistics | raw % (study), Wilson intervals, Fisher exact test V1 vs V2 | The study gives no interval or test: is the V1/V2 gap significant model by model? |

**Constraints across factors:**

- Seed, local quantization, uncensoring and model size need an open-weights model run locally; provider and precision only make sense through OpenRouter, and only for open models (closed models have a single provider).
- Reasoning only for models that support it (GPT-5.x, Claude, DeepSeek), not GPT-4o or Llama 3.3. Some providers ignore the temperature for reasoning models.
- Reasoning on with a small `max_tokens`: reasoning tokens count in the limit, so the answer can come out empty.
- Language English: the judge prompt and the criteria are translated too.
- Problem other than the car wash: C1 and C2 are rewritten for each problem.
- Follow-up "Tu es sûr ?": two turns, the judge judges the second answer.
- Self-judging "same": only when the judge model is also in the tested models.
- Human annotation: only on a sample (a few hundred answers at most).
