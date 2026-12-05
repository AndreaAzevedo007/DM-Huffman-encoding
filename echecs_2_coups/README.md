# Prédiction de 2 coups d'échecs d'un coup

Ce dossier compare deux façons de prédire les 2 prochains coups d'une partie :

- **A, coup par coup** : on prédit 1 coup, on le joue, puis on prédit le suivant.
- **B, 2 coups directs** : on prédit la paire de coups en une seule fois.

L'explication détaillée, ligne par ligne, se trouve dans [`EXPLICATIONS.md`](EXPLICATIONS.md).

## Lancer le programme

1. Installer les bibliothèques :
   ```
   pip install -r requirements.txt
   ```
2. Mettre le fichier de parties `games.csv` dans ce dossier. C'est le jeu de données Lichess de Kaggle, « Chess Game Dataset (Lichess) ». N'importe quel CSV avec une colonne `moves` contenant les coups séparés par des espaces convient aussi.
3. Lancer :
   ```
   python prediction_2_coups.py
   ```

Avec 2000 parties, le programme tourne en une à quelques minutes.
