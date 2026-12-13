# Texte de l'oral : 7 min 30

À lire à voix haute pour t'entraîner. Le temps cumulé est indiqué à la fin de chaque slide. Rythme visé : calme, environ 130 mots par minute.

---

## Slide 1 : Titre (0:30)

Bonjour à tous. Mon camarade, Mohamed Kebaili, a construit un bot d'échecs qui apprend à jouer comme lui en prédisant **le prochain coup**. De mon côté, je me suis posé une question simple : si l'on veut prévoir **les deux prochains coups** d'une partie, vaut-il mieux les prédire **un par un**, ou **les deux d'un seul coup** ? C'est ce que je vais vous présenter aujourd'hui.

*Temps cumulé : 0:30*

---

## Slide 2 : Deux façons de prévoir la suite (1:15)

Il y a donc deux méthodes.

La **méthode A**, en vert, c'est le **coup par coup**. Le modèle regarde la position et prédit le premier coup. On joue ce coup sur l'échiquier, ce qui donne une nouvelle position. À partir de cette nouvelle position, le même modèle prédit le deuxième coup.

La **méthode B**, en orange, prédit **les deux coups d'un seul coup**. Le modèle regarde la position et donne directement une paire, par exemple « e2e4 e7e5 », c'est-à-dire le pion du roi qui avance de deux cases et la réponse symétrique des noirs. Pour ce modèle, la paire est **une seule réponse**.

Pour que la comparaison soit honnête, tout est identique entre les deux méthodes : les mêmes parties, la même façon de décrire l'échiquier et le même type de modèle. **La seule chose qui change, c'est ce qu'on demande au modèle de prédire.**

*Temps cumulé : 1:45*

---

## Slide 3 : Les données (0:50)

Les données sont les **317 parties** que mon camarade a jouées sur Chess.com, exportées au format PGN, le format standard des parties d'échecs.

On mélange ces parties, puis on en garde **80 %**, soit 253 parties, pour l'**entraînement**, et **20 %**, soit 64 parties, pour le **test**. Cela représente environ 14 500 positions pour apprendre et 3 900 pour tester.

Un point important : on sépare **par parties entières**, et non par positions. Sinon, deux positions presque identiques d'une même partie pourraient se retrouver des deux côtés, et le score serait faussement bon. Ainsi, le modèle est testé sur des parties qu'il **n'a jamais vues**.

*Temps cumulé : 2:35*

---

## Slide 4 : L'échiquier devient 65 nombres (1:15)

Un modèle de machine learning ne comprend que des nombres. Il faut donc traduire l'échiquier en nombres. Pour cela, j'ai repris la fonction de mon camarade, `get_board_numbers`.

Elle parcourt les **64 cases** de l'échiquier. Une case vide vaut **0**. Une pièce vaut son numéro : **1 pour le pion, 2 le cavalier, 3 le fou, 4 la tour, 5 la dame et 6 le roi**. Le nombre est **positif pour les pièces blanches** et **négatif pour les noires**. On ajoute un **65e nombre** qui indique qui a le trait : 1 pour les blancs, 0 pour les noirs.

Le modèle utilisé est une **forêt aléatoire**, ou *Random Forest*. C'est un ensemble de **50 arbres de décision**. Chaque arbre pose une série de questions sur les cases, par exemple « y a-t-il un pion blanc en e4 ? », et propose un coup. À la fin, **les arbres votent**, et le coup le plus choisi l'emporte. J'ai gardé les mêmes réglages que mon camarade.

*Temps cumulé : 3:50*

---

## Slide 5 : L'astuce (1:15)

Voici le cœur de mon travail. Pour chaque position des parties, j'enregistre **deux réponses**.

Pour la méthode A, c'est simplement le coup joué, par exemple « e2e4 ». Pour la méthode B, je **colle** ce coup et le coup suivant dans un seul texte : « e2e4 e7e5 ». C'est ça, l'astuce : le modèle B traite une paire de coups comme **une seule étiquette** à reconnaître.

J'entraîne ensuite les deux modèles **sur exactement les mêmes positions**, chacun avec sa cible.

Deux précisions. D'abord, le modèle ne connaît pas les règles des échecs. S'il propose un coup impossible, on le remplace par un **coup légal au hasard**, comme dans le bot de mon camarade, et de la même manière pour les deux méthodes. Ensuite, pour l'évaluation, une paire n'est comptée juste que si **les deux coups** prédits correspondent exactement aux deux coups réellement joués.

*Temps cumulé : 5:05*

---

## Slide 6 : Les résultats (1:15)

Voici les résultats, sur près de **3 900 positions de test**.

Pour le **premier coup**, la méthode coup par coup trouve le bon coup dans **16 %** des cas, contre **12,9 %** pour la méthode des deux coups.

Pour les **deux coups justes**, la méthode A atteint **3,4 %**, contre **2,9 %** pour la méthode B.

Ces chiffres peuvent paraître faibles. Mais en jouant complètement au hasard, on trouverait le bon coup environ **8 %** du temps : c'est la ligne en pointillés. Ce chiffre est assez élevé parce que certaines positions, comme un roi en échec, n'ont qu'un ou deux coups possibles. Notre modèle fait donc environ **deux fois mieux que le hasard**, avec seulement 317 parties.

Et surtout, sur les deux critères, **le coup par coup l'emporte**.

*Temps cumulé : 6:20*

---

## Slide 7 : Conclusion (1:10)

Pourquoi le coup par coup est-il plus fiable ? Il y a trois raisons.

**Premièrement**, il y a **neuf fois plus** de paires différentes que de coups différents : 14 660 contre 1 617. Le modèle B a donc beaucoup plus de réponses possibles.

**Deuxièmement**, **89 % des paires n'apparaissent qu'une seule fois** dans les données. Or un modèle ne peut pas apprendre une réponse qu'il n'a vue qu'une fois.

**Troisièmement**, la méthode A **voit** la position après le premier coup, alors que la méthode B doit deviner le deuxième coup **à l'aveugle**.

Pour aller plus loin, on pourrait utiliser beaucoup plus de parties, décrire l'échiquier de façon plus riche, ou se concentrer sur l'ouverture, où les enchaînements de coups sont très connus.

Merci de votre attention. Avez-vous des questions ?

*Temps cumulé : 7:30*

---

## Conseils pour le jour J

- **Chronomètre-toi** au moins deux fois. Si tu dépasses, raccourcis d'abord la slide 4 (le détail des numéros de pièces).
- **Ne lis pas** : connais par cœur la **première phrase** de chaque slide, le reste viendra.
- Les **chiffres à retenir** : 317 parties, 80/20, 65 nombres, 50 arbres, 16 % contre 12,9 %, 3,4 % contre 2,9 %, hasard environ 8 %, 89 % des paires vues une seule fois.
- Pour les questions du prof, révise la partie 5 de `EXPLICATIONS.md`.
