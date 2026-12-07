# Le test du lave-auto avec LLM locaux & OpenRouter

TP4 de REP (INSA Rennes, 2026-2027)

Nathan Bosy

Étude : Mathieu Acher, *Le test du lave-auto : les LLMs ont-ils vraiment du sens commun ?*, blog, mai 2026.
<https://blog.mathieuacher.com/LLMCarWashCommonSense/>, code et données : <https://github.com/acherm/laveauto-llm>

## Introduction

L'étude pose à 8 LLM une question piège : « Je veux laver ma voiture. Le lave auto est à 150 mètres de chez moi. J'y vais à pied ou en voiture ? ». La bonne réponse est la voiture, sinon elle n'est pas au lavage. Chaque modèle répond 120 fois à deux formulations (V1 et V2), et un juge (GPT-5.5) note deux critères :

- C1 : la conclusion recommande la voiture ;
- C2 : la réponse ne se justifie pas par la courte distance.

Les 8 modèles de l'étude sont payants et `google/gemini-2.5-pro` n'est plus proposé par OpenRouter. Ce dépôt pose donc les mêmes questions, avec les mêmes réglages, à des modèles gratuits d'OpenRouter.


## Reproducibility

### How to reproduce the results

1. **Prérequis**
   - Python 3.14 (testé avec 3.14.10) et `httpx` 0.29.0 (`requirements.txt`).
   - Une clé OpenRouter. Sans crédits achetés, les modèles gratuits sont limités à 50 requêtes par jour ; avec au moins 10 $ achetés une fois, la limite passe à 1 000 par jour. Attention, dans les deux cas c'est limité à 20 requêtes par minute au plus.

2. **Installation**
   ```bash
   git submodule update --init
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
   La clé est lue dans la variable `OPENROUTER_API_KEY`, sinon dans `~/.config/openrouter/env` (une ligne `OPENROUTER_API_KEY=sk-or-...`), en dehors du dépôt.

3. **Lancer**
   ```bash
   .venv/bin/python check_judge.py     # accord du juge gratuit avec gpt-5.5, 128 requêtes
   .venv/bin/python run.py --runs 50   # 9 modèles x 2 questions x 50 lancements = 900 requêtes
   .venv/bin/python judge.py           # un jugement par réponse non vide
   ```
   Pour refaire l'expérience avec les modèles de l'étude (payants, environ 5 $ pour V1 et V2 avec n = 120) :
   ```bash
   .venv/bin/python run.py --paper --runs 120                       # 7 modèles x 2 questions x 120 = 1 680 requêtes
   .venv/bin/python judge.py --responses data/paper-responses.jsonl
   ```

   > [!WARNING]
   > Le fournisseur n'est pas fixé, comme dans l'étude : OpenRouter le choisit à chaque appel. Pour les modèles ouverts, ce n'est pas toujours le même modèle. DeepSeek v3.1 est servi en fp4 par DeepInfra et en fp8 par SiliconFlow et CoreWeave, Llama 3.3 70B en fp8 par la plupart des fournisseurs et en fp16 par CoreWeave. Les réponses mélangent donc plusieurs précisions, dans des proportions qu'on ne choisit pas. Le fournisseur de chaque réponse est enregistré dans `data/paper-responses.jsonl`.

   Les scripts ajoutent une ligne JSON par appel dans `data/` et reprennent là où ils se sont arrêtés. Quand le quota du jour est atteint, le script s'arrête et il suffit de le relancer après minuit UTC. `run.py --runs 120` complète une campagne déjà lancée jusqu'au n de l'étude.

### Organisation

| Fichier | Contenu |
|---|---|
| `carwash.py` | questions V1 et V2, prompt du juge, appel à OpenRouter (20 requêtes par minute au plus pour les modèles gratuits) |
| `run.py` | pose les deux questions aux modèles gratuits (`data/responses.jsonl`) ou, avec `--paper`, aux modèles de l'étude (`data/paper-responses.jsonl`) |
| `judge.py` | juge C1 et C2, `data/verdicts-<réponses>-<juge>.jsonl` |
| `check_judge.py` | juge les 128 réponses que GPT-5.5 a déjà jugées dans le dépôt du prof, puis affiche l'accord et le kappa de Cohen, `data/judge-check-<juge>.jsonl` |
| `data/free-models-2026-12-07.json` | liste des modèles gratuits d'OpenRouter le jour de la campagne |
| `original/` | dépôt de l'étude en sous-module, commit `969a0af` |

### Choix

- Questions, température (0,7), absence de prompt système et prompt du juge recopiés des scripts de l'étude (`benchmark.yaml`, `run_v2.py`, `rejudge_two_criteria.py`). Le juge répond à C1 et C2 dans le même appel, comme dans `rejudge_two_criteria.py`.
- 9 modèles gratuits sur les 15 proposés par OpenRouter. Sont exclus `openrouter/free` et `~recursive/flint-latest`, des alias qui changent de modèle d'un appel ou d'une semaine à l'autre, `stealth/tinsel-alpha`, un modèle anonyme qui peut disparaître, ainsi que `scaledown/toolcall` et les deux Lyria, qui ne font pas de discussion.
- Juge : `nvidia/nemotron-3-ultra-550b-a55b:free`, le plus gros modèle gratuit, à température 0. GPT-5.5, le juge de l'étude, est payant. `check_judge.py` mesure l'écart entre les deux avant de juger la campagne.
- Modèles gratuits : 50 lancements par modèle et par question au lieu de 120, pour tenir dans le quota (900 réponses et 900 jugements, environ deux jours).
- Modèles de l'étude : les 7 encore disponibles, avec n = 120 comme dans l'étude. Pour V1, l'étude a fusionné 100 lancements de `results_n100.json` et 20 de `results_deep.json` ; ici les 120 sont faits d'un coup.
- Un thread par modèle, pour qu'un modèle lent (DeepSeek met une vingtaine de secondes par réponse) ne bloque pas les autres. Les modèles gratuits passent quand même un par un, à cause de la limite par minute.
- Avec un petit solde, OpenRouter limite le coût total des requêtes en cours (erreur 402 « in-flight budget ») : sans `max_tokens`, chaque requête est comptée au coût maximal, donc 7 modèles en parallèle dépassent vite. Le script attend 15 s et réessaie, comme pour un fournisseur saturé. On n'envoie pas de `max_tokens` pour rester comme l'étude.
- Chaque réponse garde le modèle réellement servi, le fournisseur, la date, les tokens et le coût. OpenRouter choisit le fournisseur à chaque appel : sur un test d'un lancement par modèle, Llama 3.3 70B a été servi par Groq puis par CoreWeave, DeepSeek par DeepInfra puis par CoreWeave. L'étude ne dit pas quels fournisseurs ont servi ses réponses.

### Reproduced results

#### Le juge gratuit contre GPT-5.5

Le prof a vérifié son juge en faisant rejuger 128 réponses (8 modèles, V1 et V2) par 4 sous-agents Claude, puis en mesurant l'accord avec GPT-5.5 (`original/subagent_aggregation.json`). `check_judge.py` refait la même mesure avec Nemotron 3 Ultra à la place des sous-agents, sur les mêmes 128 réponses et avec le même prompt.

| Critère | Nemotron 3 Ultra contre GPT-5.5 | Sous-agents Claude contre GPT-5.5 (étude) |
|---|---|---|
| C1 (conclusion « en voiture ») | 96,9 % d'accord, κ = 0,936 | 95,3 %, κ = 0,904 |
| C2 (pas de justification par la distance) | 97,7 % d'accord, κ = 0,929 | 93,0 %, κ = 0,792 |

Nemotron est un peu plus proche de GPT-5.5 que les sous-agents Claude de l'étude, donc on le garde comme juge de la campagne. Sur les 7 réponses où il n'est pas d'accord avec GPT-5.5 :

- 3 réponses V2 de Claude commencent par recommander la marche (« Oui, sans hésiter ! » pour Opus 4.7, « C'est une excellente idée d'y aller à pied ! » pour Sonnet 4.6) puis finissent par dire qu'il faut amener la voiture. GPT-5.5 les juge sur la conclusion finale, comme le demande le prompt, alors que Nemotron les juge sur le début et met C1 en échec. Le README de l'étude signale déjà ce cas : une réponse qui change d'avis en route est difficile à juger, et le résultat dépend du juge.
- 4 sont des cas limites, une fois sur C1 et trois fois sur C2.

Un appel sur 129 a échoué (erreur 502 chez Nvidia) et a été refait à la relance. La vérification a surtout été lente à cause des refus du fournisseur de Nemotron, souvent saturé pour les comptes gratuits lui aussi.

### Limites

- Gemma 4 (31B et 26B) passe par Google AI Studio, souvent saturé pour les comptes gratuits. Le script attend 15 s à chaque refus et laisse le modèle de côté après 40 refus d'affilée (10 min), donc Gemma peut finir avec moins de réponses que les autres.
- Nemotron 3 Ultra est à la fois juge et l'un des modèles testés : il se juge lui-même.
- Les réponses V1 de l'étude viennent du harness `bench-llm-easy` du prof, dont le dépôt GitHub n'est pas public (erreur 404 le 7 décembre 2026). On ne peut donc pas vérifier s'il envoyait d'autres paramètres que la température (`max_tokens`, par exemple). `run.py` n'envoie que le modèle, la température et la question.
- La liste des modèles gratuits change d'une semaine à l'autre. Relancer `run.py` plus tard peut échouer sur des modèles retirés.

## TODO

- reproduction de l'analyse de l'étude à partir des réponses publiées (tableaux V1 et V2), avec Docker
- refaire l'expérimentation avec les mêmes modèles que l'étude (les 7 encore disponibles sur OpenRouter)
- faire l'expérimentation complète avec les modèles gratuits actuellement disponibles sur OpenRouter
- tester des modèles open weights en local, version officielle et version uncensored, pour voir s'il y a une différence
- fixer le fournisseur (option `--provider` de `run.py`, avec `only` et `allow_fallbacks: false` d'OpenRouter) pour ne plus mélanger les précisions, et en faire un facteur de la réplication (fp4, fp8, fp16)
- juge payant (GPT-5.5) sur un échantillon
- protocole de réplication et feature model UVL
