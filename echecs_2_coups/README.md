# Prédire 2 coups d'échecs d'un coup

Ce dossier compare deux façons de prédire les 2 prochains coups d'une partie, à partir du bot de mon camarade :

- **Coup par coup** : on prédit 1 coup, on le joue, puis on prédit le suivant.
- **2 coups d'un coup** : on prédit la paire de coups en une seule fois.

L'explication ligne par ligne et les questions possibles du prof sont dans [`EXPLICATIONS.md`](EXPLICATIONS.md).

## Lancer le programme

1. Installer les bibliothèques : `pip install -r requirements.txt`
2. Mettre le fichier `my_games.pgn` de mon camarade dans ce dossier. Il n'est pas dans ce dépôt parce que ses parties sont privées.
3. Lancer : `python two_moves.py` (environ 1 minute).
