import numpy as np
from src.constants import ROWS, COLS, EMPTY, PLAYER1, PLAYER2, ACTIONS
from src.constants import REWARD_WIN, REWARD_LOSS, REWARD_DRAW, REWARD_MOVE


class Environment:
    
    def __init__(self):
        self.rows = ROWS
        self.cols = COLS
        self.reset()
    
    def reset(self): #init grille
        self.grid = np.zeros((self.rows, self.cols), dtype=int)
        self.current_player = PLAYER1
        self.game_over = False
        self.winner = None
        return self.get_state()
    
    def get_state(self):
        #représentation de l'état du jeu.
        #on utilise un tuple hashable de la grille
        #aplatie pour pouvoir l'utiliser comme clé de dictionnaire
        return tuple(self.grid.flatten())
    
    def is_valid_action(self, action):
        col = action.value
        return self.grid[0][col] == EMPTY
    
    def get_valid_actions(self):
        return [action for action in ACTIONS if self.is_valid_action(action)]
    
    def do(self, action):
        if self.game_over:
            return self.get_state(), 0, True
        
        col = action.value
        
        #coup invalide: pénalité et fin de partie
        if not self.is_valid_action(action):
            return self.get_state(), -10, True
        
        #on trouve la ligne la plus basse disponible dans cette colonne
        row = self.rows - 1
        while row >= 0 and self.grid[row][col] != EMPTY:
            row -= 1
        
        #on place le pion
        self.grid[row][col] = self.current_player
        
        if self.check_winner(row, col):
            self.game_over = True
            self.winner = self.current_player
            reward = REWARD_WIN if self.current_player == PLAYER1 else REWARD_LOSS
            return self.get_state(), reward, True
        
        if self.is_full(): #match nul
            self.game_over = True
            return self.get_state(), REWARD_DRAW, True
        
        #change de player
        self.current_player = PLAYER2 if self.current_player == PLAYER1 else PLAYER1
        
        return self.get_state(), REWARD_MOVE, False
    
    def check_winner(self, row, col):
        player = self.grid[row][col]
        
        #horizontal
        if self.count_direction(row, col, 0, 1, player) + \
           self.count_direction(row, col, 0, -1, player) >= 3:
            return True
        
        #vertical
        if self.count_direction(row, col, 1, 0, player) + \
           self.count_direction(row, col, -1, 0, player) >= 3:
            return True
        
        #/
        if self.count_direction(row, col, -1, 1, player) + \
           self.count_direction(row, col, 1, -1, player) >= 3:
            return True
        
        #\
        if self.count_direction(row, col, -1, -1, player) + \
           self.count_direction(row, col, 1, 1, player) >= 3:
            return True
        
        return False
    
    def count_direction(self, row, col, drow, dcol, player):
        count = 0
        r, c = row + drow, col + dcol
        while 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] == player:
            count += 1
            r += drow
            c += dcol
        return count
    
    def is_full(self):
        return np.all(self.grid[0] != EMPTY)