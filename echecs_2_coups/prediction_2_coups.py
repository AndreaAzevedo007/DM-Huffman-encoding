# =============================================================================
#  Prédire 2 coups d'échecs d'un coup, et comparer avec "coup par coup"
# =============================================================================
#
#  Méthode A, coup par coup : un modèle apprend à prédire UN coup.
#     On l'utilise deux fois : il prédit le coup 1, on le joue sur l'échiquier,
#     puis il prédit le coup 2 depuis la nouvelle position.
#
#  Méthode B, 2 coups directs : un modèle apprend à prédire la PAIRE de coups
#     (coup 1 + coup 2) en une seule fois, depuis la position de départ.
#
#  À la fin, on compte combien de fois chaque méthode trouve les 2 bons coups.
#
#  Données : un fichier CSV avec une colonne "moves" qui contient les coups
#  d'une partie séparés par des espaces, par exemple "e4 e5 Nf3 Nc6 ...".
#  C'est le format du jeu de données Lichess "games.csv" sur Kaggle.
# =============================================================================

import csv                                     # pour lire le fichier CSV
import warnings                                # pour cacher les messages d'avertissement
import random                                  # pour mélanger les parties
import chess                                   # bibliothèque python-chess : échiquier et règles
import numpy as np                             # calcul sur des tableaux de nombres
from sklearn.neural_network import MLPClassifier   # le modèle : un petit réseau de neurones

# ----------------------------------------------------------------------------
# Réglages (on peut les modifier)
# ----------------------------------------------------------------------------
FICHIER = "games.csv"       # le fichier de parties
NB_PARTIES = 2000           # nombre de parties utilisées (au maximum)
NB_COUPS_MAX = 20           # on ne garde que les 20 premiers coups de chaque partie
PART_TEST = 0.2             # 20 % des parties servent au test, 80 % à l'entraînement
random.seed(0)              # pour avoir toujours les mêmes résultats
warnings.filterwarnings("ignore")   # cache "le modèle n'a pas fini de converger"


# ----------------------------------------------------------------------------
# 1. Lire les parties
# ----------------------------------------------------------------------------
def lire_parties(fichier):
    parties = []
    with open(fichier, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            coups = ligne["moves"].split()
            parties.append(coups[:NB_COUPS_MAX])
    return parties


# ----------------------------------------------------------------------------
# 2. Transformer un échiquier en une liste de nombres
# ----------------------------------------------------------------------------
#  Un modèle ne comprend que des nombres. On fait 12 "calques" de 64 cases :
#  un calque par type de pièce (6 blanches et 6 noires). Une case vaut 1
#  si la pièce s'y trouve, 0 sinon. On ajoute 1 nombre pour dire qui joue.
#  Total : 12 x 64 + 1 = 769 nombres.
def echiquier_en_nombres(plateau):
    x = np.zeros(769, dtype=np.float32)
    for case, piece in plateau.piece_map().items():
        calque = piece.piece_type - 1          # pion=0, cavalier=1, ..., roi=5
        if piece.color == chess.BLACK:
            calque += 6                        # les pièces noires vont dans les calques 6 à 11
        x[calque * 64 + case] = 1
    x[768] = 1 if plateau.turn == chess.WHITE else 0
    return x


# ----------------------------------------------------------------------------
# 3. Fabriquer les exemples d'apprentissage
# ----------------------------------------------------------------------------
#  Pour chaque position d'une partie, on note :
#    - la position (en nombres),
#    - le coup qui a été joué ensuite (réponse de la méthode A),
#    - les 2 coups joués ensuite (réponse de la méthode B), ex. "e2e4 e7e5".
def fabriquer_exemples(parties):
    X, y_1coup, y_2coups, positions = [], [], [], []
    for coups in parties:
        plateau = chess.Board()
        try:
            coups_uci = []
            for c in coups:
                coups_uci.append(plateau.push_san(c).uci())   # "Nf3" -> "g1f3"
        except ValueError:
            continue                           # partie mal écrite : on l'ignore
        plateau = chess.Board()
        for i in range(len(coups_uci) - 1):    # -1 : il faut encore 2 coups après
            X.append(echiquier_en_nombres(plateau))
            y_1coup.append(coups_uci[i])
            y_2coups.append(coups_uci[i] + " " + coups_uci[i + 1])
            positions.append(plateau.fen())
            plateau.push_uci(coups_uci[i])
    return np.array(X), y_1coup, y_2coups, positions


# ----------------------------------------------------------------------------
# 4. Choisir le meilleur coup LÉGAL proposé par un modèle
# ----------------------------------------------------------------------------
#  Le modèle donne une probabilité pour chaque réponse connue. On les parcourt
#  de la plus probable à la moins probable et on garde la première légale.
def meilleur_coup(modele, plateau):
    probas = modele.predict_proba([echiquier_en_nombres(plateau)])[0]
    for k in np.argsort(probas)[::-1]:         # indices, du plus probable au moins probable
        coup = chess.Move.from_uci(modele.classes_[k])
        if coup in plateau.legal_moves:
            return modele.classes_[k]
    return None                                # aucun coup légal (ex. échec et mat)


def meilleure_paire(modele, plateau):
    probas = modele.predict_proba([echiquier_en_nombres(plateau)])[0]
    for k in np.argsort(probas)[::-1]:
        c1, c2 = modele.classes_[k].split()
        coup1 = chess.Move.from_uci(c1)
        if coup1 in plateau.legal_moves:
            apres = plateau.copy()
            apres.push(coup1)
            if chess.Move.from_uci(c2) in apres.legal_moves:
                return c1, c2
    return None, None                          # aucune paire légale trouvée


# ----------------------------------------------------------------------------
# 5. Programme principal
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    # --- Données ---
    parties = lire_parties(FICHIER)
    random.shuffle(parties)
    parties = parties[:NB_PARTIES]
    coupure = int(len(parties) * (1 - PART_TEST))
    train, test = parties[:coupure], parties[coupure:]   # on sépare par PARTIES
    print(f"{len(train)} parties d'entraînement, {len(test)} parties de test")

    X_train, y1_train, y2_train, _ = fabriquer_exemples(train)
    X_test, _, y2_test, pos_test = fabriquer_exemples(test)
    print(f"{len(X_train)} positions d'entraînement, {len(X_test)} positions de test")

    # --- Entraînement des deux modèles ---
    modele_A = MLPClassifier(hidden_layer_sizes=(256,), max_iter=30, random_state=0)
    modele_A.fit(X_train, y1_train)            # apprend : position -> 1 coup

    modele_B = MLPClassifier(hidden_layer_sizes=(256,), max_iter=30, random_state=0)
    modele_B.fit(X_train, y2_train)            # apprend : position -> 2 coups

    # --- Évaluation ---
    bons_A_coup1 = bons_A_paire = 0
    bons_B_coup1 = bons_B_paire = 0
    for fen, vrais in zip(pos_test, y2_test):
        vrai_c1, vrai_c2 = vrais.split()       # les 2 vrais coups joués dans la partie

        # Méthode A : coup par coup
        plateau = chess.Board(fen)
        a1 = meilleur_coup(modele_A, plateau)
        plateau.push_uci(a1)                    # on joue le coup prédit
        a2 = meilleur_coup(modele_A, plateau)   # on prédit la réponse

        # Méthode B : les 2 coups d'un coup
        b1, b2 = meilleure_paire(modele_B, chess.Board(fen))

        bons_A_coup1 += (a1 == vrai_c1)
        bons_A_paire += (a1 == vrai_c1 and a2 == vrai_c2)
        bons_B_coup1 += (b1 == vrai_c1)
        bons_B_paire += (b1 == vrai_c1 and b2 == vrai_c2)

    n = len(pos_test)
    print()
    print("                         1er coup juste   les 2 coups justes")
    print(f"Méthode A (coup/coup) :      {100*bons_A_coup1/n:5.1f} %            {100*bons_A_paire/n:5.1f} %")
    print(f"Méthode B (2 directs) :      {100*bons_B_coup1/n:5.1f} %            {100*bons_B_paire/n:5.1f} %")
    print()
    print(f"Nombre de réponses différentes possibles : A = {len(modele_A.classes_)}, B = {len(modele_B.classes_)}")
