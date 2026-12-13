# two_moves.py : explication ligne par ligne + questions du prof

## 1. L'idée à savoir par cœur

Le bot de mon camarade (`app.py`) prédit **un seul coup** à partir d'une position.
Ma partie, qui correspond à la ligne *« MODEL PREDICTS ONE OR TWO MOVES IN ADVANCE »* du fichier PROTOOL, répond à cette question :

> **Vaut-il mieux prédire 2 coups à la suite coup par coup, ou les 2 coups d'un seul coup ?**

- **Méthode A, coup par coup** (`model_one`) : le modèle prédit le coup 1. On le joue sur l'échiquier, puis on redemande au même modèle le coup 2.
- **Méthode B, 2 coups d'un coup** (`model_two`) : le modèle prédit directement la **paire** « coup 1 + coup 2 », par exemple `"e2e4 e7e5"`. Pour lui, cette paire est **une seule réponse**.

**Pour que la comparaison soit juste, tout est identique** : mêmes parties (`my_games.pgn`), même encodage de l'échiquier (`get_board_numbers`, la fonction de mon camarade), même modèle (`RandomForestClassifier`, avec les réglages de son notebook) et même règle si le coup est illégal (coup au hasard, comme dans `app.py`). **La seule différence, c'est ce qu'on demande de prédire.**

**Le plan du programme, en 5 étapes :**
1. Lire les parties du fichier PGN.
2. Séparer les parties : 80 % pour l'entraînement, 20 % pour le test.
3. Fabriquer les exemples : position → coup suivant (A), position → 2 coups suivants (B).
4. Entraîner les 2 modèles.
5. Tester sur les parties jamais vues et compter les bonnes réponses.

## 2. Résultats obtenus

```
Train games: 253 Test games: 64
Train positions: 14558 Test positions: 3885

Results on 3885 test positions
Move by move   -> first move: 16.0 %  both moves: 3.4 %
Two at once    -> first move: 12.9 %  both moves: 2.9 %
```

| | 1er coup juste | Les 2 coups justes |
|---|---|---|
| A : coup par coup | **16,0 %** | **3,4 %** |
| B : 2 coups d'un coup | 12,9 % | 2,9 % |

**Conclusion : le coup par coup est meilleur**, sur le premier coup comme sur la paire.

---

## 3. Explication ligne par ligne

### Lignes 1 à 8 : imports et réglages

| Ligne | Code | Explication |
|---|---|---|
| 1 | `import random` | Module du hasard. On s'en sert pour mélanger les parties et pour jouer un coup au hasard quand la prédiction est illégale. |
| 2 | `import warnings` | Module qui gère les messages d'avertissement. |
| 3 | `import chess` | Bibliothèque **python-chess**. Elle connaît l'échiquier et les règles : coups légaux, échec et mat, etc. |
| 4 | `import chess.pgn` | La partie de python-chess qui lit les fichiers **PGN** (le format standard des parties, celui qu'exporte Chess.com). |
| 5 | `from sklearn.ensemble import RandomForestClassifier` | Le modèle de machine learning, une **forêt aléatoire**. C'est le même que dans le code de mon camarade. |
| 7 | `random.seed(42)` | On fixe la « graine » du hasard : le mélange est toujours le même, donc les **résultats sont reproductibles**. |
| 8 | `warnings.filterwarnings("ignore")` | Cache un avertissement de scikit-learn qui dit « il y a beaucoup de réponses différentes ». On le sait déjà, et ça inondait l'écran. |

### Lignes 11 à 27 : `get_board_numbers`, l'échiquier en nombres

C'est **exactement la fonction de mon camarade**. Un modèle ne comprend que des nombres, donc on transforme l'échiquier en une liste de **65 nombres**.

| Ligne | Code | Explication |
|---|---|---|
| 11 | `def get_board_numbers(board):` | On définit une fonction qui reçoit un échiquier. |
| 12 | `numbers = []` | Liste vide qui va contenir les nombres. |
| 13 | `for square in range(64):` | On parcourt les 64 cases, de 0 (a1) à 63 (h8). |
| 14 | `piece = board.piece_at(square)` | On regarde quelle pièce est sur cette case. |
| 15-16 | `if piece is None: numbers.append(0)` | Case vide → 0. |
| 18 | `val = piece.piece_type` | Numéro de la pièce : pion = 1, cavalier = 2, fou = 3, tour = 4, dame = 5, roi = 6. |
| 19-22 | `if piece.color == chess.WHITE: ... else: -val` | Pièce blanche → nombre **positif**, pièce noire → nombre **négatif**. Par exemple, une dame noire vaut -5. |
| 23-26 | `if board.turn == chess.WHITE: ...` | On ajoute un 65e nombre : 1 si c'est aux blancs de jouer, 0 sinon. |
| 27 | `return numbers` | On renvoie la liste des 65 nombres. |

### Lignes 30 à 37 : lire les parties

| Ligne | Code | Explication |
|---|---|---|
| 30 | `games = []` | Liste vide qui va contenir toutes les parties. |
| 31 | `f = open("my_games.pgn")` | On ouvre le fichier des parties de mon camarade. |
| 32 | `while True:` | Boucle « infinie » : on lit tant qu'il reste des parties. |
| 33 | `game = chess.pgn.read_game(f)` | Lit **la partie suivante** du fichier. |
| 34-35 | `if game is None: break` | Plus de partie → on sort de la boucle. |
| 36 | `games.append(list(game.mainline_moves()))` | On garde la **liste des coups** de la partie. |
| 37 | `f.close()` | On ferme le fichier. |

### Lignes 39 à 43 : séparer entraînement et test

C'est le point « **PROTOCOL TRAIN TEST** » de la liste PROTOOL.

| Ligne | Code | Explication |
|---|---|---|
| 39 | `random.shuffle(games)` | On mélange les parties. Sinon, le test contiendrait seulement les parties les plus récentes. |
| 40 | `cut = int(len(games) * 0.8)` | 80 % de 317 parties = 253. `int` arrondit à un nombre entier. |
| 41 | `train_games = games[:cut]` | Les 253 premières parties servent à l'**entraînement**. |
| 42 | `test_games = games[cut:]` | Les 64 autres servent au **test**. Le modèle ne les voit jamais pendant l'apprentissage. |
| 43 | `print(...)` | Affiche combien il y a de parties de chaque côté. |

### Lignes 46 à 59 : `make_data`, fabriquer les exemples

Pour apprendre, un modèle a besoin d'exemples **question → bonne réponse**.

| Ligne | Code | Explication |
|---|---|---|
| 47 | `X = []` | Les **questions** : les positions, en nombres. |
| 48 | `y_one = []` | Les réponses de la méthode A : **1 coup**, par exemple `"e2e4"`. |
| 49 | `y_two = []` | Les réponses de la méthode B : **2 coups**, par exemple `"e2e4 e7e5"`. |
| 50 | `boards = []` | Les échiquiers eux-mêmes. On les garde pour le test. |
| 51 | `for moves in games_list:` | Pour chaque partie… |
| 52 | `board = chess.Board()` | …on part de la position de départ. |
| 53 | `for i in range(len(moves) - 1):` | On parcourt les coups. Le `- 1` sert à ce qu'il reste toujours **un coup suivant** pour faire la paire. |
| 54 | `X.append(get_board_numbers(board))` | La question : la position actuelle. |
| 55 | `y_one.append(moves[i].uci())` | Réponse A : le coup joué, en notation **UCI** (case de départ + case d'arrivée, par exemple `g1f3`). |
| 56 | `y_two.append(moves[i].uci() + " " + moves[i + 1].uci())` | Réponse B : le coup **et le coup suivant**, collés avec un espace. **C'est l'astuce principale de mon code.** |
| 57 | `boards.append(board.copy())` | On garde une **copie** de l'échiquier. `copy()` est nécessaire, sinon toutes les cases de la liste désigneraient le même échiquier, qui continue de bouger. |
| 58 | `board.push(moves[i])` | On joue le coup pour passer à la position suivante. |
| 59 | `return X, y_one, y_two, boards` | On renvoie les 4 listes. |

### Lignes 62 à 64 : préparer les données

| Ligne | Explication |
|---|---|
| 62 | Exemples d'entraînement. `_` veut dire « je ne garde pas cette valeur » : ici, les échiquiers ne servent pas pour l'entraînement. |
| 63 | Exemples de test. On garde la vraie paire de coups (`y_two_test`) et les échiquiers. |
| 64 | Affiche le nombre de positions : 14 558 pour l'entraînement, 3 885 pour le test. |

### Lignes 66 à 72 : entraîner les deux modèles

| Ligne | Code | Explication |
|---|---|---|
| 66 | `RandomForestClassifier(n_estimators=50, max_depth=15, random_state=42)` | Forêt de **50 arbres de décision**, avec une profondeur maximum de 15 questions par arbre. `random_state=42` rend les résultats reproductibles. Ce sont les réglages du notebook de mon camarade. |
| 67 | `model_one.fit(X_train, y_one_train)` | `fit` = **entraîner**. Le modèle A apprend position → 1 coup. |
| 70-71 | idem | Le modèle B apprend position → 2 coups. **Même modèle, mêmes réglages.** |

### Lignes 75 à 81 : `predict_one`, méthode A

| Ligne | Code | Explication |
|---|---|---|
| 76 | `pred_uci = model_one.predict([get_board_numbers(board)])[0]` | On demande au modèle son coup. Les `[ ]` autour de la position sont là parce que `predict` attend une **liste** de positions. `[0]` reprend la réponse de la seule position donnée. |
| 77 | `pred_move = chess.Move.from_uci(pred_uci)` | On transforme le texte `"e2e4"` en objet coup de python-chess. |
| 78 | `legal_moves = list(board.legal_moves)` | Liste des coups légaux dans cette position. |
| 79-80 | `if pred_move in legal_moves: return pred_move` | Si le coup prédit est légal, on le renvoie. |
| 81 | `return random.choice(legal_moves)` | Sinon, on joue un coup légal **au hasard**, comme dans `app.py`. Le modèle ne connaît pas les règles, il peut donc proposer un coup impossible. |

### Lignes 84 à 96 : `predict_two`, méthode B

| Ligne | Code | Explication |
|---|---|---|
| 85 | `pred = model_two.predict(...)[0]` | Le modèle B renvoie une paire, par exemple `"e2e4 e7e5"`. |
| 86-87 | `pred.split()[0]`, `pred.split()[1]` | `split()` coupe le texte à l'espace : `[0]` est le 1er coup, `[1]` le 2e. |
| 88-89 | `if move1 not in board.legal_moves: ...` | 1er coup illégal → coup au hasard. |
| 90-91 | `next_board = board.copy(); next_board.push(move1)` | On joue le 1er coup sur une **copie**, pour ne pas abîmer l'échiquier de départ. |
| 92-93 | `if next_board.is_game_over(): return move1, None` | Si le 1er coup termine la partie (mat ou pat), il n'y a pas de 2e coup. |
| 94-95 | `if move2 not in next_board.legal_moves: ...` | 2e coup illégal **après** le 1er → coup au hasard. |
| 96 | `return move1, move2` | On renvoie les 2 coups. |

### Lignes 99 à 125 : le test

| Ligne | Code | Explication |
|---|---|---|
| 99-102 | `good_... = 0` | Quatre **compteurs** de bonnes réponses : 1er coup et paire, pour A et pour B. |
| 104 | `for board, real in zip(test_boards, y_two_test):` | Pour chaque position de test et sa vraie paire. `zip` permet de parcourir les deux listes en même temps. |
| 105-106 | `real1 = ...`, `real2 = ...` | Les 2 coups **vraiment joués** dans la partie. |
| 108 | `a1 = predict_one(board)` | Méthode A : coup 1. |
| 109-110 | `board_after = board.copy(); board_after.push(a1)` | On **joue** le coup prédit. |
| 111-114 | `if board_after.is_game_over(): a2 = None else: a2 = predict_one(board_after)` | Puis on prédit le coup 2 **depuis la nouvelle position**. C'est ça, le « coup par coup ». |
| 116 | `b1, b2 = predict_two(board)` | Méthode B : les 2 coups en un seul appel. |
| 118-119 | `if a1.uci() == real1: good_one_first += 1` | 1er coup juste → +1. |
| 120-121 | `if a2 is not None and a2.uci() == real2:` | Ce test est placé **à l'intérieur** du précédent : la paire n'est juste que si **les deux** coups sont justes. |
| 122-125 | idem pour B | |

### Lignes 127 à 131 : affichage

| Ligne | Explication |
|---|---|
| 127 | `count` = nombre de positions de test (3 885). |
| 130-131 | Pourcentage = bonnes réponses ÷ total × 100. `round(..., 1)` arrondit à 1 chiffre après la virgule. |

---

## 4. Pourquoi le coup par coup gagne (l'interprétation)

1. **Trop de réponses possibles pour B.** Dans les parties, il y a **1 617 coups différents**, mais **14 660 paires différentes**, soit 9 fois plus. Et **89 % des paires n'apparaissent qu'une seule fois**, contre 18 % pour les coups seuls. Le modèle ne peut pas apprendre une réponse qu'il n'a vue qu'une fois. À l'inverse, un coup comme `e2e4` ou `g1f3` revient des centaines de fois.
2. **A s'adapte.** Après avoir joué le coup 1, A **regarde la nouvelle position** pour choisir le coup 2. B doit deviner le coup 2 « à l'aveugle », sans voir la position d'après.
3. **Peu de données.** 317 parties, c'est peu. B aurait besoin de beaucoup plus de parties pour voir chaque paire plusieurs fois.
4. **Ordre de grandeur.** Si chaque coup est juste environ 16 % du temps, deux coups justes de suite arrivent à peu près 16 % × 16 % ≈ 3 %. C'est ce qu'on observe (3,4 %).

---

## 5. Questions que le prof pourrait poser (avec les réponses)

**Q : Quelle est la différence entre ton code et celui de ton camarade ?**
R : Son modèle prédit 1 coup pour faire jouer un bot. Le mien compare deux façons de prédire **2 coups** : coup par coup ou en une fois. J'ai repris sa fonction `get_board_numbers` et son modèle, et j'ai ajouté une séparation **entraînement / test** pour **mesurer** la précision.

**Q : Pourquoi ton modèle apprend les coups des deux joueurs, alors que celui de ton camarade apprend seulement les coups de KebailiM ?**
R : Pour prédire 2 coups à la suite, il faut prédire **la réponse de l'adversaire**. Le 2e coup est joué par l'autre joueur. Le modèle doit donc aussi apprendre les coups des adversaires.

**Q : Pourquoi séparer par parties et pas par positions ?**
R : Deux positions d'une même partie se ressemblent beaucoup. Si l'une est dans l'entraînement et l'autre dans le test, le modèle « triche » et le score est trop optimiste. En séparant par parties, le test mesure vraiment la capacité à prédire des **parties nouvelles**.

**Q : Pourquoi 80 / 20 ?**
R : C'est un partage classique. Il garde assez d'exemples pour apprendre, et assez pour que le test soit fiable.

**Q : C'est quoi une forêt aléatoire ?**
R : C'est un ensemble de **plusieurs arbres de décision**, 50 ici. Chaque arbre pose une suite de questions sur les cases (« la case e4 est-elle vide ? »…) et arrive à une réponse. Chaque arbre est entraîné sur une partie un peu différente des données. À la fin, **ils votent** et la réponse la plus votée gagne. C'est plus fiable qu'un seul arbre.

**Q : À quoi servent `n_estimators=50` et `max_depth=15` ?**
R : `n_estimators` est le nombre d'arbres. `max_depth` est le nombre maximum de questions par arbre. Cette limite évite que l'arbre **apprenne par cœur** les exemples (le surapprentissage, *overfitting*).

**Q : Que se passe-t-il si le modèle prédit un coup illégal ?**
R : On joue un coup légal au hasard, comme dans le bot de mon camarade. Le modèle ne connaît pas les règles des échecs : il a seulement appris des associations position → coup.

**Q : Le hasard ne fausse-t-il pas la comparaison ?**
R : Le hasard est appliqué **de la même façon** aux deux méthodes, et la graine est fixée (`random.seed(42)`). C'est donc équitable et reproductible. Un coup au hasard tombe très rarement juste.

**Q : 16 %, c'est faible, non ?**
R : Une position a en moyenne **27 coups légaux**. En jouant au hasard, on aurait environ **8 %** de bons coups : c'est plus que 1/27, parce que certaines positions n'ont que 1 ou 2 coups possibles (par exemple, pour sortir d'un échec). Avec 16 %, le modèle fait donc **2 fois mieux que le hasard**, alors qu'il n'a que 317 parties et un encodage très simple.

**Q : Pourquoi la méthode B est-elle moins bonne ?**
R : Il y a 14 660 paires différentes contre 1 617 coups, et 89 % des paires n'apparaissent qu'une seule fois. Le modèle a donc trop peu d'exemples par réponse. Et B ne voit pas la position après le 1er coup.

**Q : Dans quel cas la méthode B pourrait-elle être meilleure ?**
R : Avec **beaucoup** plus de parties, et surtout dans **l'ouverture**, où les enchaînements sont très connus (`e4 e5`, `d4 d5`…). B les apprend comme un tout.

**Q : Pourquoi encoder les pièces avec des nombres de 1 à 6 ?**
R : C'est simple et compact : 65 nombres. La limite, c'est que le modèle peut croire qu'une dame (5) « vaut » 5 pions (1), alors que ce sont juste des numéros. Une amélioration possible est le *one-hot* : 12 × 64 = 768 cases à 0 ou 1.

**Q : C'est quoi la notation UCI ?**
R : La case de départ suivie de la case d'arrivée, par exemple `g1f3` pour le cavalier en f3. C'est plus simple pour un ordinateur que la notation habituelle (`Nf3`).

**Q : Comment améliorer le projet ?**
R : Plus de parties. Un meilleur encodage (*one-hot*). Ne prédire que parmi les coups légaux, avec `predict_proba`. Tester d'autres modèles, comme un réseau de neurones. Se limiter à l'ouverture.

**Q : C'est quoi l'overfitting ?**
R : C'est quand le modèle apprend **par cœur** les exemples d'entraînement au lieu de comprendre des règles générales. Il est alors très bon sur l'entraînement et mauvais sur le test. C'est pour le repérer qu'on garde des parties de test.
