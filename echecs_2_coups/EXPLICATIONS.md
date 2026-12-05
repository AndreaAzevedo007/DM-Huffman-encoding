# Prédire 2 coups d'échecs d'un coup : explication ligne par ligne

## L'idée en 30 secondes (à savoir par cœur pour l'oral)

On veut savoir s'il vaut mieux :

- **Méthode A, coup par coup** : un modèle prédit **1 coup**. On le joue, puis on redemande au même modèle le coup suivant. On l'appelle donc 2 fois.
- **Méthode B, 2 coups directs** : un modèle prédit **directement la paire** « mon coup + la réponse de l'adversaire » (ex. `e2e4 e7e5`). On l'appelle 1 seule fois.

Les deux modèles sont **identiques** (même réseau de neurones, mêmes données, mêmes réglages). La seule différence, c'est **ce qu'on leur demande de prédire**. La comparaison est donc juste.

**Le plan du programme :**

1. Lire les parties.
2. Transformer chaque échiquier en 769 nombres.
3. Fabriquer les exemples : position → bonne réponse.
4. Entraîner les 2 modèles.
5. Tester sur des parties que les modèles n'ont **jamais vues** et compter les bonnes réponses.

---

## En-tête et imports (lignes 1 à 24)

Lignes 1 à 17 : ce sont des **commentaires** (tout ce qui suit `#`). Python les ignore. Ils résument le projet.

| Ligne | Code | Explication |
|---|---|---|
| 19 | `import csv` | Module de Python pour lire les fichiers CSV (un tableau dont les colonnes sont séparées par des virgules). |
| 20 | `import warnings` | Module pour gérer les messages d'avertissement. |
| 21 | `import random` | Module pour le hasard : on s'en sert pour mélanger les parties. |
| 22 | `import chess` | Bibliothèque **python-chess**. Elle connaît les règles : elle sait jouer un coup, vérifier qu'il est légal, etc. |
| 23 | `import numpy as np` | **NumPy** sert à manipuler des tableaux de nombres. `as np` donne un surnom plus court. |
| 24 | `from sklearn.neural_network import MLPClassifier` | On importe le **modèle** de scikit-learn : un *MLP* (Multi-Layer Perceptron), c'est-à-dire un petit réseau de neurones. « Classifier » veut dire qu'il choisit une réponse parmi une liste. |

## Réglages (lignes 29 à 34)

| Ligne | Code | Explication |
|---|---|---|
| 29 | `FICHIER = "games.csv"` | Nom du fichier qui contient les parties. |
| 30 | `NB_PARTIES = 2000` | On utilise au plus 2000 parties, pour que ça ne soit pas trop long. |
| 31 | `NB_COUPS_MAX = 20` | On garde seulement les 20 premiers coups de chaque partie. En ouverture, les coups se ressemblent d'une partie à l'autre, donc le modèle peut apprendre quelque chose. Plus loin dans la partie, chaque position est presque unique. |
| 32 | `PART_TEST = 0.2` | 20 % des parties sont mises de côté pour le **test**. Le modèle ne les voit pas pendant l'entraînement. |
| 33 | `random.seed(0)` | « Graine » du hasard : le mélange est toujours le même, donc les résultats sont **reproductibles**. |
| 34 | `warnings.filterwarnings("ignore")` | Cache le message « le modèle n'a pas fini de converger ». Il apparaît parce qu'on limite l'entraînement à 30 tours (voir ligne 138). |

## 1. Lire les parties (lignes 40 à 46)

```python
def lire_parties(fichier):
```
On définit une **fonction** (un bloc de code réutilisable) qui prend le nom du fichier.

| Ligne | Code | Explication |
|---|---|---|
| 41 | `parties = []` | Liste vide qui va recevoir toutes les parties. |
| 42 | `with open(fichier, ...) as f:` | Ouvre le fichier. Le `with` le referme automatiquement à la fin. `encoding="utf-8"` sert à bien lire les accents. |
| 43 | `for ligne in csv.DictReader(f):` | Parcourt le CSV ligne par ligne. Chaque ligne devient un **dictionnaire** : on accède à une colonne par son nom. |
| 44 | `coups = ligne["moves"].split()` | Prend la colonne `moves` (ex. `"e4 e5 Nf3"`) et la découpe aux espaces : `["e4", "e5", "Nf3"]`. |
| 45 | `parties.append(coups[:NB_COUPS_MAX])` | `[:20]` garde les 20 premiers coups. On ajoute la partie à la liste. |
| 46 | `return parties` | La fonction renvoie la liste de toutes les parties. |

## 2. Transformer l'échiquier en nombres (lignes 56 à 64)

**Pourquoi ?** Un réseau de neurones ne comprend que des nombres, pas une image d'échiquier.

**L'idée :** on imagine **12 calques** de 64 cases, un par type de pièce : pion, cavalier, fou, tour, dame, roi, en blanc puis en noir. Sur chaque calque, on met 1 là où se trouve cette pièce et 0 ailleurs. 12 × 64 = 768 nombres, plus 1 nombre pour dire qui doit jouer, soit **769 nombres**. Ce codage s'appelle le *one-hot encoding*.

| Ligne | Code | Explication |
|---|---|---|
| 57 | `x = np.zeros(769, dtype=np.float32)` | Tableau de 769 zéros. |
| 58 | `for case, piece in plateau.piece_map().items():` | `piece_map()` donne toutes les pièces présentes avec leur case (numérotée de 0 = a1 à 63 = h8). On les parcourt une par une. |
| 59 | `calque = piece.piece_type - 1` | python-chess numérote les pièces de 1 (pion) à 6 (roi). On enlève 1 pour aller de 0 à 5. |
| 60-61 | `if piece.color == chess.BLACK: calque += 6` | Les pièces noires vont dans les calques 6 à 11. |
| 62 | `x[calque * 64 + case] = 1` | Le calque n°`calque` commence à la position `calque × 64`. On ajoute le numéro de la case et on met un 1 à cet endroit. |
| 63 | `x[768] = 1 if plateau.turn == chess.WHITE else 0` | Dernière case : 1 si c'est aux blancs de jouer, 0 sinon. |
| 64 | `return x` | On renvoie les 769 nombres. |

## 3. Fabriquer les exemples (lignes 74 à 91)

Pour apprendre, un modèle a besoin d'**exemples** : une question (la position) et sa bonne réponse.

| Ligne | Code | Explication |
|---|---|---|
| 75 | `X, y_1coup, y_2coups, positions = [], [], [], []` | 4 listes vides : `X` contient les positions en nombres (les questions), `y_1coup` les réponses de la méthode A, `y_2coups` celles de la méthode B, `positions` les positions en texte (FEN), utiles pour le test. |
| 76 | `for coups in parties:` | Pour chaque partie… |
| 77 | `plateau = chess.Board()` | …on crée un échiquier en position de départ. |
| 78-83 | `try: ... except ValueError: continue` | On convertit chaque coup de la notation **SAN** (`Nf3`, lisible par un humain) vers la notation **UCI** (`g1f3` : case de départ puis case d'arrivée). `push_san` joue le coup et renvoie l'objet coup ; `.uci()` le met en UCI. Si un coup est illisible, Python lève une `ValueError`. On passe alors à la partie suivante (`continue`). |
| 84 | `plateau = chess.Board()` | On remet l'échiquier au départ, car on vient de jouer toute la partie. |
| 85 | `for i in range(len(coups_uci) - 1):` | On parcourt les coups. Le `- 1` sert à toujours avoir un coup **suivant** pour former la paire. |
| 86 | `X.append(echiquier_en_nombres(plateau))` | La question : la position actuelle, en nombres. |
| 87 | `y_1coup.append(coups_uci[i])` | Réponse A : le coup joué, ex. `"e2e4"`. |
| 88 | `y_2coups.append(coups_uci[i] + " " + coups_uci[i + 1])` | Réponse B : le coup **et** la réponse de l'adversaire, collés en un seul texte, ex. `"e2e4 e7e5"`. **C'est l'astuce principale** : pour le modèle B, une paire est une seule « étiquette ». |
| 89 | `positions.append(plateau.fen())` | On garde la position en texte FEN, pour pouvoir la recréer au test. |
| 90 | `plateau.push_uci(coups_uci[i])` | On joue le coup pour passer à la position suivante. |
| 91 | `return np.array(X), ...` | On renvoie tout. `np.array` transforme la liste en un tableau NumPy, ce qu'attend scikit-learn. |

## 4. Choisir un coup légal (lignes 99 à 118)

**Problème :** le modèle ne connaît pas les règles. Il peut proposer un coup impossible dans la position.
**Solution :** il donne une probabilité pour chaque réponse possible. On les classe de la plus probable à la moins probable, et on garde **la première qui est légale**.

### `meilleur_coup` (méthode A)

| Ligne | Code | Explication |
|---|---|---|
| 100 | `probas = modele.predict_proba([...])[0]` | Le modèle donne une probabilité pour chaque coup qu'il connaît. `[...]` met la position dans une liste, car scikit-learn attend une liste de positions. `[0]` reprend le résultat de la seule position donnée. |
| 101 | `for k in np.argsort(probas)[::-1]:` | `argsort` donne les indices triés de la plus petite proba à la plus grande. `[::-1]` inverse l'ordre pour commencer par la plus grande. |
| 102 | `coup = chess.Move.from_uci(modele.classes_[k])` | `classes_` est la liste des réponses connues. On transforme le texte `"e2e4"` en objet coup. |
| 103-104 | `if coup in plateau.legal_moves: return ...` | Si le coup est légal, on le renvoie et la fonction s'arrête. |
| 105 | `return None` | Aucun coup légal, par exemple si la position est un échec et mat. |

### `meilleure_paire` (méthode B)

Même principe, mais on vérifie **les deux coups** :

| Ligne | Code | Explication |
|---|---|---|
| 111 | `c1, c2 = modele.classes_[k].split()` | On redécoupe `"e2e4 e7e5"` en `"e2e4"` et `"e7e5"`. |
| 113 | `if coup1 in plateau.legal_moves:` | Le 1er coup doit être légal… |
| 114-115 | `apres = plateau.copy(); apres.push(coup1)` | …on le joue sur une **copie**, pour ne pas abîmer l'échiquier d'origine… |
| 116-117 | `if ... in apres.legal_moves: return c1, c2` | …et le 2e coup doit être légal **après** le 1er. |
| 118 | `return None, None` | Aucune paire légale trouvée. |

## 5. Programme principal (lignes 124 à 170)

`if __name__ == "__main__":` veut dire : « exécute ce bloc seulement si on lance ce fichier directement ».

### Préparer les données (126 à 135)

| Ligne | Explication |
|---|---|
| 126 | On lit les parties. |
| 127 | On les mélange. |
| 128 | On garde au plus `NB_PARTIES` parties. |
| 129-130 | On coupe : 80 % pour l'entraînement (`train`), 20 % pour le test. **Important :** on coupe par *parties* et non par *positions*. Sinon, des positions d'une même partie se retrouveraient des deux côtés et le test serait truqué. |
| 133-134 | On fabrique les exemples. Pour le test, on n'a pas besoin des réponses à 1 coup : la vraie paire suffit. Le `_` veut dire « je ne garde pas cette valeur ». |

### Entraîner (138 à 142)

| Ligne | Explication |
|---|---|
| 138 | On crée le modèle A : un réseau avec **une couche cachée de 256 neurones**. `max_iter=30` : il parcourt les données au plus 30 fois. `random_state=0` : résultats reproductibles. |
| 139 | `fit` = **entraîner**. Le modèle ajuste ses poids pour qu'à partir de `X_train` il retrouve `y1_train` (1 coup). |
| 141-142 | Pareil pour le modèle B, mais avec `y2_train` (2 coups). |

### Évaluer (145 à 162)

| Ligne | Explication |
|---|---|
| 145-146 | Quatre compteurs à 0. |
| 147 | Pour chaque position de test… |
| 148 | …on récupère les 2 vrais coups joués dans la partie. |
| 151-154 | **Méthode A** : on recrée la position, le modèle A prédit le coup 1, **on le joue**, puis le modèle A prédit le coup 2 depuis la nouvelle position. |
| 157 | **Méthode B** : un seul appel donne directement les 2 coups. |
| 159-162 | On compte les bonnes réponses. En Python, `True` vaut 1 et `False` vaut 0, donc `+= (a1 == vrai_c1)` ajoute 1 quand c'est juste. Pour la paire, **les deux** coups doivent être justes (`and`). |

### Afficher (164 à 170)

On divise par le nombre de positions de test `n` et on multiplie par 100 pour avoir des **pourcentages**. La dernière ligne affiche le nombre de réponses différentes que chaque modèle connaît.

---

## Résultats obtenus pendant mon test

Test fait sur un **petit** échantillon de 699 parties Lichess, soit environ 10 000 positions d'entraînement et 2 600 de test :

```
                         1er coup juste   les 2 coups justes
Méthode A (coup/coup) :       35.9 %             14.5 %
Méthode B (2 directs) :       30.5 %             13.7 %

Nombre de réponses différentes possibles : A = 634, B = 4452
```

Avec le vrai fichier complet (20 000 parties), les chiffres changeront.

## Comment interpréter (pour la conclusion de l'oral)

- **Le problème de la méthode B :** il y a beaucoup plus de réponses possibles (4452 paires contre 634 coups seuls). Chaque paire apparaît donc **moins souvent** dans les données, et le modèle a moins d'exemples pour l'apprendre. C'est pour ça qu'elle est moins bonne sur le 1er coup.
- **L'avantage de la méthode B :** elle apprend directement des **enchaînements connus** (ex. `e4 e5`) et ne cumule pas les erreurs. Dans la méthode A, si le 1er coup est faux, le 2e part d'une mauvaise position.
- **L'avantage de la méthode A :** elle a plus d'exemples par réponse et elle s'adapte à la position réellement atteinte après le 1er coup.
- **Ordre de grandeur :** si chaque coup est juste environ 1 fois sur 3, deux coups justes de suite arrivent environ 1 fois sur 9 à 1 fois sur 7. C'est cohérent avec les ~14 % observés.
- **Conclusion sur ce test :** les deux méthodes sont proches, et le coup par coup est un peu meilleur. Plus on a de données, plus la méthode B peut rattraper son retard, car ses paires sont mieux représentées.

## Questions qu'on pourrait te poser

- **Pourquoi seulement 20 coups ?** Après l'ouverture, chaque position est presque unique. Le modèle ne peut plus s'appuyer sur des positions déjà vues.
- **Pourquoi séparer train/test par partie ?** Pour que le test mesure vraiment la capacité à prédire sur des parties nouvelles.
- **Pourquoi filtrer les coups légaux ?** Le modèle ne connaît pas les règles. Sans filtre, il proposerait parfois des coups impossibles.
- **Qu'est-ce qu'un MLP ?** Un réseau de neurones « classique » : une couche d'entrée (769 nombres), une couche cachée (256 neurones) et une couche de sortie (un neurone par réponse possible). Pendant l'entraînement, il ajuste ses poids pour donner une forte probabilité à la bonne réponse.
- **Comment améliorer ?** Plus de parties, plus de neurones ou de couches, plus d'itérations (`max_iter`), ou ajouter les classements Elo des joueurs.
