from enum import Enum

SPRITE_SIZE = 80
MARGIN = 10
SCREEN_TITLE = "Puissance 4"

#on a reduit la taille de la grille pour diminuer l'espace d'Ã©tat
ROWS = 6
COLS = 7

#constantes du jeu
EMPTY = 0
PLAYER1 = 1
PLAYER2 = 2

REWARD_WIN = 1.0 
REWARD_LOSS = -1.0
REWARD_DRAW = 0.0
REWARD_MOVE = -0.01


class Action(Enum):
    COL0 = 0
    COL1 = 1
    COL2 = 2
    COL3 = 3
    COL4 = 4
    COL5 = 5
    COL6 = 6

ACTIONS = list(Action)


def arg_max(table):
    return max(table, key=table.get)

#espace qui ce represente jamais a lui meme, qui pause probleme, trouver une strategie, proposition :  reduire la taille de la grille / puissance 3 - essayer d'approximer les etats, table par comparaison, kppv. table addressage probabilis , jouer contre lui meme
#la qtable devient enorme,l'espace a parcourir devient enorme, courbe victoire/recompense identique, courbe du nombre d'etat, grosse augmentation, table a adresse probabiliste, kppv, approximation des etats, 3 etat la plus proche , adresse la table avec un etat approximatif.