# Idées de réplication

**1. V1 et V2 changent plusieurs choses à la fois.** Entre les deux, le prof change en même temps :
- la distance (150 m ou 100 m) ;
- la forme de la question (« à pied ou en voiture ? » contre une question oui/non) ;
- le vocabulaire (« lave auto » ou « centre de lavage automobile ») ;
- une faute d'orthographe dans V2 (« à pieds »).

On ne sait donc pas lequel de ces changements fait basculer Sonnet de 97 % à 39 %. Un plan factoriel séparerait les effets : distance × forme × vocabulaire × ordre des options (« à pied ou en voiture » ou l'inverse). On pourrait aussi faire varier le tutoiement ou le vouvoiement, et la langue (en anglais par exemple).

**2. Mémorisation ou raisonnement.** Le piège du lave-auto est devenu viral, donc les modèles récents l'ont peut-être appris. On peut le tester avec des problèmes de même structure :
- « je veux faire regonfler mes pneus, la station est à 200 m » ;
- « je veux faire réparer mon vélo, l'atelier est à 100 m » ;
- « je veux faire le plein ».

Si un modèle réussit le lave-auto mais rate ces variantes, il a mémorisé la réponse plutôt que compris le piège (c'est déjà arrivé par le passé !).

**3. Le juge.**
- GPT-5.5 est à la fois juge et modèle testé : il se juge lui-même.
- C1 est ambigu quand la réponse change d'avis. On l'a vu dans nos 7 désaccords : Opus commence par « Oui, sans hésiter ! » puis finit par dire qu'il faut la voiture. On pourrait ajouter un critère « première recommandation », plus proche de ce qu'un utilisateur pressé retient.
- On pourrait prendre plusieurs juges et retenir la majorité, et annoter à la main un petit échantillon comme référence.

**4. Le fournisseur, un facteur invisible.** Dans notre test, Llama 3.3 a été servi par Groq pour V1 et par CoreWeave pour V2, et DeepSeek par DeepInfra puis CoreWeave. OpenRouter choisit le fournisseur à chaque appel, avec des quantifications ou des réglages qui peuvent différer, et l'étude ne l'enregistre pas. On peut fixer le fournisseur et comparer.

**5. Le harnais n'est pas public.** (à mettre dans eviations and challenges) V1 a été lancé avec `bench-llm-easy`, et le dépôt `acherm/bench-llm-easy` renvoie une erreur 404. Les réglages exacts de V1 sont donc inconnus (limite de tokens, paramètres par défaut).

**6. Statistiques.**
- Aucun intervalle de confiance ni test n'est donné. Avec n = 120, la marge est d'environ ±9 points autour de 50 %.
- On pourrait ajouter des intervalles de Wilson et un test exact de Fisher pour dire si l'écart entre V1 et V2 est significatif, modèle par modèle.

**7. Conditions d'usage réelles.**
- Prompt système : le prof n'en met aucun, alors que les applications de discussion en ont toujours un. On peut tester avec un prompt système typique.
- Relance « Tu es sûr ? » : le modèle se corrige-t-il ?
- Distance graduée (50 m, 150 m, 1 km, 5 km) : à partir de quand le modèle bascule-t-il ? On verrait si c'est la distance qui déclenche la recommandation de marcher.