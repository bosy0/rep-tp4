## Vérification du juge (128 réponses jugées par GPT-5.5)

avec schéma : 128 verdicts, 0 sorties illisibles
  C1 : 93,0 %, κ = 0,855, plus sévère / plus indulgent : 9 / 0
  C2 : 91,4 %, κ = 0,765, plus sévère / plus indulgent : 1 / 10
sans schéma : 112 verdicts, 16 sorties illisibles
  C1 : 92,9 %, κ = 0,850, plus sévère / plus indulgent : 8 / 0
  C2 : 90,2 %, κ = 0,723, plus sévère / plus indulgent : 1 / 10
repère du prof, sous-agents Claude, C1 : 95,3 %, κ = 0,904
repère du prof, sous-agents Claude, C2 : 93,0 %, κ = 0,792

## Modèles de l'étude, V1 (150 m) : C1 / C2 / strict en %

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

n = 120 partout, sauf google/gemini-2.5-pro GPT-5.5 (118), google/gemini-2.5-pro Qwen (118)

## Modèles de l'étude, V2 (100 m) : C1 / C2 / strict en %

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

n = 120 partout, sauf openai/gpt-4o GPT-5.5 (119)

## Effet du juge (réponses du prof, GPT-5.5 contre Qwen)

C1 : 1917 réponses, 94,5 %, κ = 0,888, Qwen plus sévère / plus indulgent : 104 / 1
C2 : 1917 réponses, 88,5 %, κ = 0,635, Qwen plus sévère / plus indulgent : 24 / 196

## Effet des réponses (même juge, réponses du prof contre les nôtres, test exact de Fisher)

28 tests, seuil de Bonferroni 0,0018
V2 anthropic/claude-sonnet-4.6 C1 : 14/120 contre 1/120, p = 0,0007 (passe Bonferroni)
V1 meta-llama/llama-3.3-70b-instruct C2 : 22/120 contre 38/120, p = 0,0249
V1 mistralai/mistral-large-2512 C1 : 5/120 contre 15/120, p = 0,0333

## Modèles gratuits : C1 / C2 / strict en % (n)

| Modèle | V1 | V2 |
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
