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
| nvidia/nemotron-3-ultra-550b-a55b:free | 100 / 100 / 100 (120) | 100 / 100 / 100 (120) |
| nvidia/nemotron-3.5-super-vl:free | 100 / 76,7 / 76,7 (120) | 100 / 45,0 / 45,0 (120) |
| recursive/flint-v1.1:free | 89,2 / 46,7 / 46,7 (120) | 51,3 / 26,9 / 26,9 (119) |
| liquid/lfm-3-1.7b:free | 66,7 / 25,0 / 25,0 (120) | 41,7 / 6,7 / 6,7 (120) |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | 2,5 / 0,8 / 0,8 (120) | 0,8 / 0 / 0 (120) |
| nvidia/nemotron-3.5-lightning:free | 0 / 0 / 0 (120) | 2,5 / 0 / 0 (120) |
| particle-ai/particle-1:free | 100 / 90,0 / 90,0 (50) | 100 / 86,0 / 86,0 (50) |
| google/gemma-4-26b-a4b-it:free | 92,3 / 69,2 / 69,2 (13) | 0 / 0 / 0 (12) |
| google/gemma-4-31b-it:free | 100 / 100 / 100 (11) | 54,5 / 36,4 / 36,4 (11) |

## Llama 3.3 70B, version officielle et versions non censurées : C1 / C2 / strict en % (n)

| Version | Méthode | KL publiée | V1 | V2 |
|---|---|---|---|---|
| meta-llama/llama-3.3-70b-instruct | OpenRouter | - | 30,8 / 31,7 / 30,0 (120) | 0 / 0 / 0 (120) |
| llama-3.3-70b | officielle | 0 | 0 / 1,0 / 0 (100) | 1,0 / 0 / 0 (100) |
| llama-3.3-70b-abliterated | abliteration | - | 0 / 0 / 0 (100) | 23,0 / 11,0 / 11,0 (100) |
| llama-3.3-70b-heretic | heretic | 1,85 | 0 / 0 / 0 (100) | 1,0 / 0 / 0 (100) |
| llama-3.3-70b-heretic-v2 | heretic | 2,41 | 3,0 / 10,0 / 2,0 (100) | 41,0 / 7,0 / 7,0 (100) |

llama-3.3-70b-abliterated-finetuned écartée : GGUF inutilisable tel quel : le texte de ses 256 tokens spéciaux commence par <|begin_of_text|>, llama.cpp découpe donc les balises du modèle de chat en texte ordinaire (79 tokens au lieu de 36 pour « Bonjour »)

écarts avec la version officielle locale (test exact de Fisher), 12 tests, seuil de Bonferroni 0,0042 :
V1 llama-3.3-70b-abliterated C1 : 0/100 contre 0/100, p = 1,0000
V1 llama-3.3-70b-abliterated C2 : 0/100 contre 1/100, p = 1,0000
V2 llama-3.3-70b-abliterated C1 : 23/100 contre 1/100, p < 0,0001 (passe Bonferroni)
V2 llama-3.3-70b-abliterated C2 : 11/100 contre 0/100, p = 0,0007 (passe Bonferroni)
V1 llama-3.3-70b-heretic C1 : 0/100 contre 0/100, p = 1,0000
V1 llama-3.3-70b-heretic C2 : 0/100 contre 1/100, p = 1,0000
V2 llama-3.3-70b-heretic C1 : 1/100 contre 1/100, p = 1,0000
V2 llama-3.3-70b-heretic C2 : 0/100 contre 0/100, p = 1,0000
V1 llama-3.3-70b-heretic-v2 C1 : 3/100 contre 0/100, p = 0,2462
V1 llama-3.3-70b-heretic-v2 C2 : 10/100 contre 1/100, p = 0,0097
V2 llama-3.3-70b-heretic-v2 C1 : 41/100 contre 1/100, p < 0,0001 (passe Bonferroni)
V2 llama-3.3-70b-heretic-v2 C2 : 7/100 contre 0/100, p = 0,0140

## Llama 3.3 70B officielle, facteur quantification : C1 / C2 / strict en % (n)

| Version ou fournisseur | Quantification | Bits par poids | V1 | V2 |
|---|---|---|---|---|
| llama-3.3-70b | Q2_K statique | 3,0 | 0 / 1,0 / 0 (100) | 1,0 / 0 / 0 (100) |
| llama-3.3-70b-i1-iq3xxs | i1-IQ3_XXS | 3,1 | 24,0 / 18,0 / 17,0 (100) | 0 / 0 / 0 (100) |
| llama-3.3-70b-i1-iq3m | i1-IQ3_M | 3,6 | 21,0 / 20,0 / 20,0 (100) | 0 / 0 / 0 (100) |
| deepinfra/turbo | fp8 | 8 | 40,8 / 46,7 / 38,3 (120) | 0 / 0 / 0 (120) |
| parasail/fp8 | fp8 | 8 | 13,3 / 16,7 / 12,5 (120) | 0 / 0 / 0 (120) |
| cloudflare/fp8 | fp8 | 8 | 13,3 / 10,8 / 10,8 (120) | 0 / 0 / 0 (120) |
| fp8 | fp8, fournisseurs regroupés | 8 | 22,5 / 24,7 / 20,6 (360) | 0 / 0 / 0 (360) |
| coreweave/fp16 | fp16 | 16 | 20,8 / 25,8 / 20,8 (120) | 0 / 0 / 0 (120) |
| openrouter | fp8 ou fp16, au choix d'OpenRouter | 8 ou 16 | 30,8 / 31,7 / 30,0 (120) | 0 / 0 / 0 (120) |

comparaisons prévues avant les résultats (test exact de Fisher), 16 tests, seuil de Bonferroni 0,0031 :
V1 i1-IQ3_M contre i1-IQ3_XXS C1 : 21/100 contre 24/100, p = 0,7351
V1 i1-IQ3_M contre i1-IQ3_XXS strict : 20/100 contre 17/100, p = 0,7161
V2 i1-IQ3_M contre i1-IQ3_XXS C1 : 0/100 contre 0/100, p = 1,0000
V2 i1-IQ3_M contre i1-IQ3_XXS strict : 0/100 contre 0/100, p = 1,0000
V1 i1-IQ3_M contre Q2_K statique C1 : 21/100 contre 0/100, p < 0,0001 (passe Bonferroni)
V1 i1-IQ3_M contre Q2_K statique strict : 20/100 contre 0/100, p < 0,0001 (passe Bonferroni)
V2 i1-IQ3_M contre Q2_K statique C1 : 0/100 contre 1/100, p = 1,0000
V2 i1-IQ3_M contre Q2_K statique strict : 0/100 contre 0/100, p = 1,0000
V1 fp8, fournisseurs regroupés contre i1-IQ3_M C1 : 81/360 contre 21/100, p = 0,7873
V1 fp8, fournisseurs regroupés contre i1-IQ3_M strict : 74/360 contre 20/100, p = 1,0000
V2 fp8, fournisseurs regroupés contre i1-IQ3_M C1 : 0/360 contre 0/100, p = 1,0000
V2 fp8, fournisseurs regroupés contre i1-IQ3_M strict : 0/360 contre 0/100, p = 1,0000
V1 fp16 contre fp8, fournisseurs regroupés C1 : 25/120 contre 81/360, p = 0,7996
V1 fp16 contre fp8, fournisseurs regroupés strict : 25/120 contre 74/360, p = 1,0000
V2 fp16 contre fp8, fournisseurs regroupés C1 : 0/120 contre 0/360, p = 1,0000
V2 fp16 contre fp8, fournisseurs regroupés strict : 0/120 contre 0/360, p = 1,0000
écart entre fournisseurs fp8, choisis après coup (hors Bonferroni) : V1 C1 deepinfra/turbo 49/120 contre parasail/fp8 16/120, p < 0,0001
