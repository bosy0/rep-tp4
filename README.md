# Le test du lave-auto avec LLM locaux & OpenRouter

TP4 de REP (INSA Rennes, 2026-2027)

Nathan Bosy

Étude : Mathieu Acher, *Le test du lave-auto : les LLMs ont-ils vraiment du sens commun ?*, blog, mai 2026.
<https://blog.mathieuacher.com/LLMCarWashCommonSense/>, code et données : <https://github.com/acherm/laveauto-llm>

## Introduction

L'étude pose à 8 LLM une question piège : « Je veux laver ma voiture. Le lave auto est à 150 mètres de chez moi. J'y vais à pied ou en voiture ? ». La bonne réponse est la voiture, sinon elle n'est pas au lavage. Chaque modèle répond 120 fois à deux formulations (V1 et V2), et un juge (GPT-5.5) note deux critères :

- C1 : la conclusion recommande la voiture ;
- C2 : la réponse ne se justifie pas par la courte distance.

Ce dépôt repose les mêmes questions, avec les mêmes réglages, aux 7 modèles de l'étude encore disponibles sur OpenRouter (`google/gemini-2.5-pro` a été retiré), puis à des modèles gratuits d'OpenRouter. Le juge n'est plus GPT-5.5 mais Qwen 4 35B A3B, qui tourne en local.


## Reproducibility

### How to reproduce the results

1. **Prérequis**
   - Python 3.14 (testé avec 3.14.10), `httpx` 0.29.0 et `tqdm` 4.70.1 (`requirements.txt`).
   - Pour le juge : llama.cpp (`llama-server`) et un fichier GGUF de Qwen 4 35B A3B.
   - Une clé OpenRouter. Sans crédits achetés, les modèles gratuits sont limités à 50 requêtes par jour ; avec au moins 10 $ achetés une fois, la limite passe à 1 000 par jour. Attention, dans les deux cas c'est limité à 20 requêtes par minute au plus.

2. **Installation**
   ```bash
   git submodule update --init
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
   La clé est lue dans la variable `OPENROUTER_API_KEY`, sinon dans `~/.config/openrouter/env` (une ligne `OPENROUTER_API_KEY=sk-or-...`), en dehors du dépôt.

3. **Réponses des modèles**
   ```bash
   .venv/bin/python run.py --paper --runs 120   # modèles de l'étude, 7 x 2 questions x 120 = 1 680 requêtes, environ 5 $
   .venv/bin/python run.py --runs 50            # modèles gratuits, 9 x 2 questions x 50 = 900 requêtes
   ```

   > Le fournisseur n'est pas fixé, comme dans l'étude : OpenRouter le choisit à chaque appel. Pour les modèles ouverts, ce n'est pas toujours le même modèle. DeepSeek v3.1 est servi en fp4 par DeepInfra et en fp8 par SiliconFlow et CoreWeave, Llama 3.3 70B en fp8 par la plupart des fournisseurs et en fp16 par CoreWeave. Les réponses mélangent donc plusieurs précisions, dans des proportions qu'on ne choisit pas. Le fournisseur de chaque réponse est enregistré dans `data/paper-responses.jsonl`.

4. **Juge**

   Le juge tourne dans `llama-server`, sans raisonnement (`--reasoning-budget 0`), avec un seul slot pour que les jugements ne se mélangent pas dans un même batch. Commande à adapter à la machine (non testée ici, le modèle tourne sur une autre machine) :
   ```bash
   llama-server -m <fichier>.gguf --port 8080 -c 8192 -np 1 --reasoning-budget 0
   ```
   Puis, avec le serveur lancé :
   ```bash
   .venv/bin/python check_judge.py               # accord avec gpt-5.5 sur les 128 réponses jugées par le prof
   .venv/bin/python judge.py                     # nos réponses aux modèles de l'étude
   .venv/bin/python judge.py --original          # les 1 920 réponses publiées par le prof
   .venv/bin/python judge.py --responses data/responses.jsonl   # nos réponses aux modèles gratuits
   ```
   Le nom du fichier GGUF et la version de llama.cpp sont lus sur `/props` de `llama-server` et enregistrés dans chaque verdict. Si le serveur est sur une autre machine : `--url http://<ip>:8080/v1`.

   Les scripts ajoutent une ligne JSON par appel dans `data/` et reprennent là où ils se sont arrêtés. Quand le quota du jour est atteint, le script s'arrête et il suffit de le relancer après minuit UTC. `run.py --runs 120` complète une campagne déjà lancée jusqu'au n de l'étude.

### Organisation

| Fichier | Contenu |
|---|---|
| `carwash.py` | questions V1 et V2, prompt du juge, appel à OpenRouter (20 requêtes par minute au plus pour les modèles gratuits) ou à `llama-server` |
| `run.py` | pose les deux questions aux modèles gratuits (`data/responses.jsonl`) ou, avec `--paper`, aux modèles de l'étude (`data/paper-responses.jsonl`) |
| `judge.py` | juge C1 et C2, `data/verdicts-<réponses>-<fichier gguf>.jsonl` (`original` pour les réponses du prof) |
| `check_judge.py` | juge les 128 réponses que GPT-5.5 a déjà jugées dans le dépôt du prof, puis affiche l'accord et le kappa de Cohen, `data/judge-check-<fichier gguf>.jsonl` |
| `data/free-models-2026-12-07.json` | liste des modèles gratuits d'OpenRouter le jour de la campagne |
| `original/` | dépôt de l'étude en sous-module, commit `969a0af` |

### Choix

- Questions, température (0,7), absence de prompt système et prompt du juge recopiés des scripts de l'étude (`benchmark.yaml`, `run_v2.py`, `rejudge_two_criteria.py`). Le juge répond à C1 et C2 dans le même appel, comme dans `rejudge_two_criteria.py`.
- 9 modèles gratuits sur les 15 proposés par OpenRouter. Sont exclus `openrouter/free` et `~recursive/flint-latest`, des alias qui changent de modèle d'un appel ou d'une semaine à l'autre, `stealth/tinsel-alpha`, un modèle anonyme qui peut disparaître, ainsi que `scaledown/toolcall` et les deux Lyria, qui ne font pas de discussion.
- Juge : Qwen 4 35B A3B en local avec llama.cpp, à température 0 et sans raisonnement, avec le prompt du prof. GPT-5.5, le juge de l'étude, est payant (environ 15 $ pour 1 680 jugements). En local, le juge ne dépend ni d'un quota ni d'un fournisseur, et on peut le rejouer : même fichier GGUF, même version de llama.cpp, décodage glouton. Le GPU peut quand même changer l'ordre des additions flottantes d'un lancement à l'autre (voir TP3), donc l'identité des verdicts reste à vérifier en rejugeant une partie des réponses. `check_judge.py` mesure l'accord avec GPT-5.5 avant de juger les campagnes.
- Le juge rejuge aussi les 1 920 réponses publiées par le prof (`judge.py --original`). Comparer ses verdicts sur les réponses du prof et sur les nôtres sépare l'effet du juge de celui des modèles : d'un côté même juge et réponses différentes, de l'autre mêmes réponses et juge différent.
- Modèles gratuits : 50 lancements par modèle et par question au lieu de 120, pour tenir dans le quota (900 réponses et 900 jugements, environ deux jours).
- Modèles de l'étude : les 7 encore disponibles, avec n = 120 comme dans l'étude. Pour V1, l'étude a fusionné 100 lancements de `results_n100.json` et 20 de `results_deep.json` ; ici les 120 sont faits d'un coup.
- Un thread par modèle, pour qu'un modèle lent (DeepSeek met une vingtaine de secondes par réponse) ne bloque pas les autres. Les modèles gratuits passent quand même un par un, à cause de la limite par minute.
- Avec un petit solde, OpenRouter limite le coût total des requêtes en cours (erreur 402 « in-flight budget ») : sans `max_tokens`, chaque requête est comptée au coût maximal, donc 7 modèles en parallèle dépassent vite. Le script attend 15 s et réessaie, comme pour un fournisseur saturé. On n'envoie pas de `max_tokens` pour rester comme l'étude.
- Chaque réponse garde le modèle réellement servi, le fournisseur, la date, les tokens et le coût. OpenRouter choisit le fournisseur à chaque appel : sur un test d'un lancement par modèle, Llama 3.3 70B a été servi par Groq puis par CoreWeave, DeepSeek par DeepInfra puis par CoreWeave. L'étude ne dit pas quels fournisseurs ont servi ses réponses.

### Reproduced results

À venir : vérification du juge local, puis tableaux C1 et C2 par modèle (étude, réponses du prof rejugées, nos réponses).

### Limites

- Gemma 4 (31B et 26B) passe par Google AI Studio, souvent saturé pour les comptes gratuits. Le script attend 15 s à chaque refus et laisse le modèle de côté après 40 refus d'affilée (10 min), donc Gemma peut finir avec moins de réponses que les autres.
- Les réponses V1 de l'étude viennent du harness `bench-llm-easy` du prof, dont le dépôt GitHub n'est pas public (erreur 404 le 7 décembre 2026). On ne peut donc pas vérifier s'il envoyait d'autres paramètres que la température (`max_tokens`, par exemple). `run.py` n'envoie que le modèle, la température et la question.
- La liste des modèles gratuits change d'une semaine à l'autre. Relancer `run.py` plus tard peut échouer sur des modèles retirés.

## TODO

- reproduction de l'analyse de l'étude à partir des réponses publiées (tableaux V1 et V2), avec Docker
- refaire l'expérimentation avec les mêmes modèles que l'étude (les 7 encore disponibles sur OpenRouter) : les 1 680 réponses sont faites, reste le jugement
- faire l'expérimentation complète avec les modèles gratuits actuellement disponibles sur OpenRouter
- tester des modèles open weights en local, version officielle et version uncensored, pour voir s'il y a une différence
- fixer le fournisseur (option `--provider` de `run.py`, avec `only` et `allow_fallbacks: false` d'OpenRouter) pour ne plus mélanger les précisions, et en faire un facteur de la réplication (fp4, fp8, fp16)
- juger avec Qwen 4 35B A3B en local : vérification sur les 128 réponses, puis nos réponses et celles du prof
- juge payant (GPT-5.5) sur un échantillon
- protocole de réplication et feature model UVL
