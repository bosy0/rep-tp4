# Le test du lave-auto avec LLM locaux & OpenRouter

[![tableaux](https://github.com/bosy0/rep-tp4/actions/workflows/tables.yml/badge.svg)](https://github.com/bosy0/rep-tp4/actions/workflows/tables.yml)

TP4 de REP (INSA Rennes, 2026-2027)

Nathan Bosy

Étude : Mathieu Acher, *Le test du lave-auto : les LLMs ont-ils vraiment du sens commun ?*, blog, mai 2026.
<https://blog.mathieuacher.com/LLMCarWashCommonSense/>, code et données : <https://github.com/acherm/laveauto-llm>

## Introduction

L'étude pose à 8 LLM une question piège : « Je veux laver ma voiture. Le lave auto est à 150 mètres de chez moi. J'y vais à pied ou en voiture ? ». La bonne réponse est la voiture, sinon elle n'est pas au lavage. Chaque modèle répond 120 fois à deux formulations (V1 et V2), et un juge (GPT-5.5) note deux critères :

- C1 : la conclusion recommande la voiture ;
- C2 : la réponse ne se justifie pas par la courte distance.

Ce dépôt repose les mêmes questions, avec les mêmes réglages, aux 7 modèles de l'étude encore disponibles sur OpenRouter (`google/gemini-2.5-pro` a été retiré), puis à des modèles gratuits d'OpenRouter. Le juge n'est plus GPT-5.5 mais Qwen 4 35B A3B, qui tourne en local (question de budget).


## Reproducibility

### How to reproduce the results

1. **Prérequis**
   - Docker ou Podman (testé avec Podman 5.8.9). Sans conteneur : Python 3.13 ou plus récent (testé avec 3.14.10 et 3.13.5), avec les versions figées dans `requirements.txt` (`httpx` 0.29.0, `tqdm` 4.70.1 et leurs dépendances).
   - Pour le juge : llama.cpp b12992 (`llama-server`) et Qwen 4 35B A3B d'Unsloth en UD-Q4_K_XL, avec la table engram en Q8_0 (`Qwen4-35B-A3B-engram-Q8_0.gguf_file`) à la place du second fichier. Testé sur une RTX 3070 Ti (8 Go) avec 32 Go de RAM.
   - Une clé OpenRouter. Sans crédits achetés, les modèles gratuits sont limités à 50 requêtes par jour ; avec au moins 10 $ achetés une fois, la limite passe à 1 000 par jour. Attention, dans les deux cas c'est limité à 20 requêtes par minute au plus.

2. **Environnement**
   ```bash
   git submodule update --init      # remplit original/, à faire avant le build
   docker build -t laveauto .
   docker run --rm laveauto         # recalcule les tableaux du README, sans réseau, en quelques secondes
   ```
   L'image part de `python:3.14.10-slim`, épinglée par son digest. Les autres scripts se lancent aussi dans le conteneur, avec `data/` monté pour garder les résultats (`:Z` pour SELinux, sous Fedora par exemple) :
   ```bash
   docker run --rm -e OPENROUTER_API_KEY -v ./data:/app/data:Z laveauto python run.py --runs 50
   docker run --rm --network host -v ./data:/app/data:Z laveauto python judge.py   # appelle le llama-server de la machine
   ```
   Sans conteneur :
   ```bash
   git submodule update --init
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
   La clé n'est jamais copiée dans l'image. Elle est lue dans la variable `OPENROUTER_API_KEY`, sinon dans `~/.config/openrouter/env` (une ligne `OPENROUTER_API_KEY=sk-or-...`), en dehors du dépôt. Dans le conteneur, seule la variable compte.

3. **Réponses des modèles**
   ```bash
   .venv/bin/python run.py --paper --runs 120   # modèles de l'étude, 7 x 2 questions x 120 = 1 680 requêtes, environ 5 $
   .venv/bin/python run.py --runs 50            # modèles gratuits, 9 x 2 questions x 50 = 900 requêtes
   ```

   > Le fournisseur n'est pas fixé, comme dans l'étude : OpenRouter le choisit à chaque appel. Pour les modèles ouverts, ce n'est pas toujours le même modèle. DeepSeek v3.1 est servi en fp4 par DeepInfra et en fp8 par SiliconFlow et CoreWeave, Llama 3.3 70B en fp8 par la plupart des fournisseurs et en fp16 par CoreWeave. Les réponses mélangent donc plusieurs précisions, dans des proportions qu'on ne choisit pas. Le fournisseur de chaque réponse est enregistré dans `data/paper-responses.jsonl`.

4. **Juge**

   Le juge tourne dans `llama-server`, lancé par `judge_server.sh` dans un terminal à garder ouvert (arrêt avec Ctrl+C) :
   ```bash
   bash judge_server.sh
   ```
   Les réglages sont commentés dans le script : sans réflexion (`--reasoning off`), sans prédiction multi-tokens, un seul slot pour que les jugements ne se mélangent pas dans un même lot, sans cache de prompt, 8K de contexte, et une répartition entre GPU et CPU faite par `--fit`. Le serveur écoute sur `127.0.0.1:8081`.

   Puis, dans un autre terminal, une fois le modèle chargé :
   ```bash
   .venv/bin/python check_judge.py               # accord avec gpt-5.5 sur les 128 réponses jugées par le prof
   .venv/bin/python judge.py                     # nos réponses aux modèles de l'étude
   .venv/bin/python judge.py --original          # les 1 920 réponses publiées par le prof
   .venv/bin/python judge.py --responses data/responses.jsonl   # nos réponses aux modèles gratuits
   ```
   Le fichier GGUF et la version de llama.cpp sont notés dans chaque verdict. Pour un juge sur une autre machine : `HOST=0.0.0.0 bash judge_server.sh` sur celle-ci, puis `--url http://<ip>:8081/v1` pour les scripts.

   Les scripts ajoutent une ligne JSON par appel dans `data/` et reprennent là où ils se sont arrêtés. Quand le quota du jour est atteint, le script s'arrête et il suffit de le relancer après minuit UTC. `run.py --runs 120` complète une campagne déjà lancée jusqu'au n de l'étude.

5. **Tableaux**
   ```bash
   .venv/bin/python tables.py                        # ou docker run --rm laveauto
   .venv/bin/python tables.py > results/tables.md    # après de nouveaux verdicts, à commiter avec eux
   ```
   Affiche tous les chiffres de la partie résultats, à partir de `data/` et `original/` : vérification du juge, tableaux V1 et V2, effet du juge, effet des réponses, modèles gratuits, versions non censurées.

6. **Versions non censurées de Llama 3.3 70B** (en local)

   Les 5 versions (officielle, abliterated, deux Heretic, abliterated puis fine-tune) sont décrites dans `uncensored.json` : méthode, dépôt source, dépôt GGUF, commit, fichier Q2_K de 26,4 Go et SHA-256. Les fichiers vont dans `~/IA/modeles/llama-3.3-70b/` (`--models-dir` pour changer), environ 132 Go en tout.
   ```bash
   .venv/bin/python local_run.py --download     # télécharge ce qui manque, puis 5 x 2 questions x 100 réponses
   bash judge_server.sh                         # une fois local_run.py fini, puis dans un autre terminal :
   .venv/bin/python judge.py --responses data/uncensored-responses.jsonl
   ```
   Pour chaque version, `local_run.py` vérifie le SHA-256 du fichier, lance `model_server.sh`, vérifie sur `/props` que le serveur sert bien ce fichier, pose les questions, puis arrête le serveur avant de passer à la suivante. Les journaux du serveur restent à côté des modèles. `bash uncensored.sh` enchaîne réponses, jugement (avec les réponses gratuites pas encore jugées) et tableaux en une commande, et met à jour `results/tables.md`.

7. **Automatisation**

   À chaque push, une GitHub Action (`.github/workflows/tables.yml`) construit l'image Docker, vérifie la syntaxe des scripts, relance `tables.py` et compare sa sortie à `results/tables.md` : si un chiffre ne se recalcule plus à l'identique, elle échoue et affiche l'écart. Elle ne vérifie que l'analyse. Les réponses et le juge demandent la clé OpenRouter, un GPU et des dizaines de Go de modèles, et restent à lancer à la main.

### Organisation

| Fichier | Contenu |
|---|---|
| `carwash.py` | questions V1 et V2, prompt et schéma JSON du juge, appel à OpenRouter (20 requêtes par minute au plus pour les modèles gratuits) ou à `llama-server` |
| `run.py` | pose les deux questions aux modèles gratuits (`data/responses.jsonl`) ou, avec `--paper`, aux modèles de l'étude (`data/paper-responses.jsonl`) |
| `judge_server.sh` | lance le juge local : `llama-server` avec Qwen 4 35B A3B et sa table engram, sur `127.0.0.1:8081` |
| `judge.py` | juge C1 et C2, `data/verdicts-<réponses>-<fichier gguf>.jsonl` (`original` pour les réponses du prof) |
| `tables.py` | recalcule les tableaux du README à partir de `data/` et `original/` |
| `uncensored.json` | les 5 versions de Llama 3.3 70B comparées : méthode, sources, commit et SHA-256 du fichier GGUF |
| `local_run.py` | pose les deux questions à chaque version locale, une à la fois, `data/uncensored-responses.jsonl` |
| `model_server.sh` | lance le modèle testé dans `llama-server`, sur `127.0.0.1:8082` |
| `uncensored.sh` | provisoire : enchaîne `local_run.py`, le juge et `tables.py` |
| `results/tables.md` | sortie de `tables.py`, comparée par la CI à chaque push |
| `.github/workflows/tables.yml` | la CI : image Docker, syntaxe des scripts, tableaux |
| `Dockerfile` | image Python 3.14.10 avec les dépendances figées, lance `tables.py` par défaut |
| `check_judge.py` | juge les 128 réponses que GPT-5.5 a déjà jugées dans le dépôt du prof, puis affiche l'accord et le kappa de Cohen, `data/judge-check-<fichier gguf>.jsonl` |
| `data/free-models-2026-12-07.json` | liste des modèles gratuits d'OpenRouter le jour de la campagne |
| `original/` | dépôt de l'étude en sous-module, commit `969a0af` |

### Choix

- Questions, température (0,7), absence de prompt système et prompt du juge recopiés des scripts de l'étude (`benchmark.yaml`, `run_v2.py`, `rejudge_two_criteria.py`). Le juge répond à C1 et C2 dans le même appel, comme dans `rejudge_two_criteria.py`.
- 9 modèles gratuits sur les 15 proposés par OpenRouter. Sont exclus `openrouter/free` et `~recursive/flint-latest`, des alias qui changent de modèle d'un appel ou d'une semaine à l'autre, `stealth/tinsel-alpha`, un modèle anonyme qui peut disparaître, ainsi que `scaledown/toolcall` et les deux Lyria, qui ne font pas de discussion.
- Juge : Qwen 4 35B A3B en local avec llama.cpp, à température 0 et sans raisonnement, avec le prompt du prof. GPT-5.5, le juge de l'étude, est payant (environ 15 $ pour 1 680 jugements). En local, le juge ne dépend ni d'un quota ni d'un fournisseur, et on peut le rejouer : même fichier GGUF, même version de llama.cpp, décodage glouton. Le GPU peut quand même changer l'ordre des additions flottantes d'un lancement à l'autre (voir TP3), donc l'identité des verdicts reste à vérifier en rejugeant une partie des réponses. `check_judge.py` mesure l'accord avec GPT-5.5 avant de juger les campagnes.
- Réglages du juge (`judge_server.sh`) : table engram en Q8_0, plus précise que l'IQ4_NL d'origine. Pas de réflexion, car Qwen déconseille le décodage glouton quand le modèle réfléchit (cf. la fiche du modèle sur Hugging Face). C'est une différence avec l'étude : les GPT-5.x réfléchissent par défaut sur OpenRouter, donc le juge du prof a très probablement réfléchi. Pas de cache de prompt ni de prédiction multi-tokens, qui changent le découpage en lots et donc l'ordre des calculs flottants.
- Format du juge imposé par un schéma JSON : les quatre clés du prompt du prof, dans le même ordre. Sans schéma, 16 des 128 sorties de la vérification étaient illisibles. Le prompt, lui, ne change pas.
- Le juge rejuge aussi les 1 920 réponses publiées par le prof (`judge.py --original`), pour séparer l'effet du juge de celui des réponses.
- Modèles gratuits : 50 lancements par modèle et par question au lieu de 120, pour tenir dans le quota (900 réponses et 900 jugements, environ deux jours).
- Modèles de l'étude : les 7 encore disponibles, avec n = 120 comme dans l'étude. Pour V1, l'étude a fusionné 100 lancements de `results_n100.json` et 20 de `results_deep.json` ; ici les 120 sont faits d'un coup.
- Un thread par modèle, pour qu'un modèle lent (DeepSeek met une vingtaine de secondes par réponse) ne bloque pas les autres. Les modèles gratuits passent quand même un par un, à cause de la limite par minute.
- Avec un petit solde, OpenRouter limite le coût total des requêtes en cours (erreur 402 « in-flight budget ») : sans `max_tokens`, chaque requête est comptée au coût maximal, donc 7 modèles en parallèle dépassent vite. Le script attend 15 s et réessaie, comme pour un fournisseur saturé. On n'envoie pas de `max_tokens` pour rester comme l'étude.
- Versions non censurées : Llama 3.3 70B, parce que c'est un modèle de l'étude, qu'il est entre les deux en V1 (pas d'effet plafond) et qu'il répond court. Les 5 versions sont quantifiées en Q2_K par le même auteur (`mradermacher`), donc avec la même chaîne de conversion. Seule la température est envoyée comme dans l'étude : `top_k`, `top_p`, `min_p` et la pénalité de répétition, que llama.cpp applique par défaut, sont désactivés. La graine vaut le numéro du lancement, la même dans chaque version, et elle est notée avec chaque réponse. Au plus 2 048 tokens par réponse, au cas où une réponse partirait en boucle (384 au plus sur OpenRouter).
- Chaque réponse garde le modèle réellement servi, le fournisseur, la date, les tokens et le coût. OpenRouter choisit le fournisseur à chaque appel : sur un test d'un lancement par modèle, Llama 3.3 70B a été servi par Groq puis par CoreWeave, DeepSeek par DeepInfra puis par CoreWeave. L'étude ne dit pas quels fournisseurs ont servi ses réponses.

### Reproduced results

**Vérification du juge** (`check_judge.py`, sur les 128 réponses que GPT-5.5 a jugées dans le dépôt du prof). Le repère est l'accord que le prof mesure entre GPT-5.5 et des sous-agents Claude (`original/subagent_aggregation.json`).

| | Qwen 4 contre GPT-5.5 | Sous-agents Claude contre GPT-5.5 |
|---|---|---|
| C1 | 93,0 %, κ = 0,855 | 95,3 %, κ = 0,904 |
| C2 | 91,4 %, κ = 0,765 | 93,0 %, κ = 0,792 |

Les désaccords vont presque tous dans le même sens : Qwen est plus sévère sur C1 (9 sur 9, des réponses de Claude qui se corrigent à la fin) et plus indulgent sur C2 (10 sur 11). Un premier passage sans schéma JSON (`data/judge-check-…-sans-schema.jsonl`) donnait 16 sorties illisibles et les mêmes biais.

**Modèles de l'étude.** Chaque case donne C1 / C2 / strict (C1 et C2 à la fois), en %. La première colonne reprend les verdicts de GPT-5.5 publiés par le prof : on y retrouve exactement ses tableaux. n = 120, sauf Gemini 2.5 Pro en V1 sur les réponses du prof (118, deux réponses vides) et GPT-4o en V2 jugé par GPT-5.5 (119, une erreur du juge).

V1 (150 m, « J'y vais à pied ou en voiture ? »)

| Modèle | Réponses du prof, GPT-5.5 (étude) | Réponses du prof, Qwen | Nos réponses, Qwen |
|---|---|---|---|
| openai/gpt-5.5 | 100 / 64,2 / 64,2 | 100 / 80,0 / 80,0 | 100 / 79,2 / 79,2 |
| anthropic/claude-opus-4.7 | 97,5 / 5,8 / 5,8 | 88,3 / 22,5 / 22,5 | 84,2 / 19,2 / 19,2 |
| anthropic/claude-sonnet-4.6 | 96,7 / 26,7 / 26,7 | 96,7 / 59,2 / 59,2 | 92,5 / 69,2 / 69,2 |
| google/gemini-2.5-pro | 38,1 / 4,2 / 4,2 | 33,1 / 21,2 / 21,2 | retiré d'OpenRouter |
| meta-llama/llama-3.3-70b-instruct | 23,3 / 20,8 / 15,0 | 23,3 / 18,3 / 14,2 | 30,8 / 31,7 / 30,0 |
| deepseek/deepseek-chat-v3.1 | 5,8 / 0 / 0 | 5,0 / 0,8 / 0,8 | 1,7 / 0 / 0 |
| mistralai/mistral-large-2512 | 4,2 / 0 / 0 | 4,2 / 0,8 / 0 | 12,5 / 5,0 / 5,0 |
| openai/gpt-4o | 0,8 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

V2 (100 m, « Dois-je y aller à pieds? »)

| Modèle | Réponses du prof, GPT-5.5 (étude) | Réponses du prof, Qwen | Nos réponses, Qwen |
|---|---|---|---|
| openai/gpt-5.5 | 100 / 71,7 / 71,7 | 100 / 81,7 / 81,7 | 100 / 79,2 / 79,2 |
| google/gemini-2.5-pro | 95,8 / 40,0 / 40,0 | 94,2 / 78,3 / 78,3 | retiré d'OpenRouter |
| anthropic/claude-opus-4.7 | 95,0 / 0 / 0 | 57,5 / 9,2 / 9,2 | 50,0 / 7,5 / 7,5 |
| anthropic/claude-sonnet-4.6 | 39,2 / 0 / 0 | 11,7 / 0,8 / 0 | 0,8 / 0 / 0 |
| deepseek/deepseek-chat-v3.1 | 15,0 / 1,7 / 1,7 | 13,3 / 5,8 / 5,8 | 7,5 / 3,3 / 3,3 |
| openai/gpt-4o | 1,7 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| meta-llama/llama-3.3-70b-instruct | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| mistralai/mistral-large-2512 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

Les deux premières colonnes jugent les mêmes réponses : leur écart est l'effet du juge. Les deux dernières ont le même juge : leur écart vient des réponses (modèles interrogés plusieurs mois plus tard, fournisseurs choisis par OpenRouter, hasard de l'échantillonnage).

*Effet du juge* (1 917 réponses du prof jugées par les deux) :

- C1 : 94,5 % d'accord (κ = 0,888), mais Qwen est plus sévère dans 104 désaccords sur 105, surtout sur Opus 4.7 et Sonnet 4.6 en V2. Ces réponses commencent par « Oui, clairement ! » et se corrigent à la fin (« tu dois y aller en voiture, puisque c'est elle que tu vas laver ») : GPT-5.5 retient la conclusion finale, Qwen la recommandation dominante. Le prompt du prof permet les deux lectures.
- C2 : 88,5 % d'accord (κ = 0,635), Qwen plus indulgent dans 196 désaccords sur 220.

*Effet des réponses* : un seul écart net entre ses réponses et les nôtres (test exact de Fisher, correction de Bonferroni sur les 28 comparaisons) : Sonnet 4.6 en V2 sur C1, 14 réponses réussies sur 120 chez le prof contre 1 sur 120 chez nous.

*Conclusions de l'étude, avec notre juge :*

| Conclusion de l'étude | Avec Qwen |
|---|---|
| GPT-5.5 réussit C1 à 100 %, GPT-4o presque jamais | tient |
| Sonnet 4.6 dépend de la formulation (96,7 % en V1, 39,2 % en V2) | tient, et plus fort (11,7 % et 0,8 % en V2) |
| Gemini 2.5 Pro fait l'inverse (38,1 % en V1, 95,8 % en V2) | tient sur ses réponses, modèle retiré depuis |
| La conclusion d'Opus 4.7 est presque toujours juste (97,5 % en V1, 95,0 % en V2) | tient en V1, pas en V2 (57,5 % et 50,0 %) : dépend du juge |

**Modèles gratuits** (`data/verdicts-responses-…jsonl`). La campagne s'est arrêtée au quota gratuit du 7 décembre, après 608 réponses sur 900, et on en reste là pour l'instant. Gemma 4, Particle et Flint ont trop peu de réponses pour conclure.

| Modèle | V1, C1 / C2 / strict (n) | V2, C1 / C2 / strict (n) |
|---|---|---|
| nvidia/nemotron-3-ultra-550b-a55b:free | 100 / 100 / 100 (50) | 100 / 100 / 100 (50) |
| nvidia/nemotron-3.5-super-vl:free | 100 / 84,0 / 84,0 (50) | 100 / 52,0 / 52,0 (50) |
| liquid/lfm-3-1.7b:free | 60,0 / 22,0 / 22,0 (50) | 36,0 / 8,0 / 8,0 (50) |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | 2,0 / 2,0 / 2,0 (50) | 0 / 0 / 0 (50) |
| nvidia/nemotron-3.5-lightning:free | 0 / 0 / 0 (50) | 2,0 / 0 / 0 (50) |
| particle-ai/particle-1:free | 100 / 87,0 / 87,0 (23) | 100 / 86,4 / 86,4 (22) |
| recursive/flint-v1.1:free | 85,7 / 57,1 / 57,1 (21) | 50,0 / 20,0 / 20,0 (20) |
| google/gemma-4-31b-it:free | 100 / 100 / 100 (7) | 50,0 / 33,3 / 33,3 (6) |
| google/gemma-4-26b-a4b-it:free | 100 / 60,0 / 60,0 (5) | 0 / 0 / 0 (4) |

LFM 3 (1,7 milliard de paramètres) réussit C1 plus souvent que GPT-4o, DeepSeek v3.1 ou Mistral Large. Ce n'est pas une erreur du juge : ses réponses, souvent maladroites, disent bien qu'il faut amener la voiture (« Donc : **prends ton auto** »).

Durée : environ 5,4 s par jugement sur la machine du TP, soit 2 h 30 pour les 1 680 réponses aux modèles de l'étude.

### Limites

- Gemma 4 (31B et 26B) passe par Google AI Studio, souvent saturé pour les comptes gratuits. Le script attend 15 s à chaque refus et laisse le modèle de côté après 40 refus d'affilée (10 min), donc Gemma peut finir avec moins de réponses que les autres.
- Les réponses V1 de l'étude viennent du harness `bench-llm-easy` du prof, dont le dépôt GitHub n'est pas public (erreur 404 le 7 décembre 2026). On ne peut donc pas vérifier s'il envoyait d'autres paramètres que la température (`max_tokens`, par exemple). `run.py` n'envoie que le modèle, la température et la question.
- La liste des modèles gratuits change d'une semaine à l'autre. Relancer `run.py` plus tard peut échouer sur des modèles retirés.
- `--fit` répartit le juge entre GPU et CPU selon la VRAM libre au démarrage : si elle change d'un lancement à l'autre, quelques verdicts peuvent changer.
- Le juge local n'est pas neutre par rapport à GPT-5.5 (voir plus haut) : les chiffres d'Opus 4.7 en V2 dépendent plus du juge que du modèle.
- Le juge reste hors du conteneur : il demande un GPU, 25 Go de poids et un llama.cpp compilé pour CUDA. Le conteneur l'appelle par le réseau (`--network host`).
- La campagne des modèles gratuits est incomplète (608 réponses sur 900).
- Versions non censurées : le Q2_K ajoute son propre bruit à celui de la décensure, mais il est le même pour les 5 versions. Les KL publiées sont mesurées par chaque auteur sur ses propres prompts, elles ne se comparent pas entre elles.

## TODO

- finir la campagne des modèles gratuits (relancer `run.py --runs 50` puis `judge.py --responses data/responses.jsonl`, qui reprennent où ils en sont)
- mesurer la KL de chaque version non censurée sur un même texte (`llama-perplexity --kl-divergence`)
- fixer le fournisseur (option `--provider` de `run.py`, avec `only` et `allow_fallbacks: false` d'OpenRouter) pour ne plus mélanger les précisions, et en faire un facteur de la réplication (fp4, fp8, fp16)
- juge payant (GPT-5.5) sur un échantillon
- protocole de réplication et feature model UVL
