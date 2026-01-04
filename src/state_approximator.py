from .constants import ROWS, COLS, PLAYER1, PLAYER2, EMPTY


class StateApproximator:

    def __init__(self):
        self.feature_cache = {}
    
    def approximate_state(self, state):
        """
        Convertis un etat complet ( 42 cases) en features approximées
        Features extraites :
        Nombre de pion du joueur 1
        Nombre de pion du joueur 2
        Nombre de menaces (2 d'affilé)
        Nombre d' (positions gagnantes)
        Contrôle du centres
        Équilibre vertical
        On return un tuple hashable pour utiliser comme clé Q-table
        """
        
        #check le cash
        if state in self.feature_cache:
            return self.feature_cache[state]
        
        #tuple en grille
        grid = list(state)
        
        #Nombre de pions par joueur
        player1_count = sum(1 for cell in grid if cell == PLAYER1)
        player2_count = sum(1 for cell in grid if cell == PLAYER2)
        
        #Menaces et opportunités
        player1_threats = self._count_threats(grid, PLAYER1)
        player2_threats = self._count_threats(grid, PLAYER2)
        
        #Opportunités (positions qui pourraient mener à une victoire)
        player1_opportunities = self._count_opportunities(grid, PLAYER1)
        player2_opportunities = self._count_opportunities(grid, PLAYER2)
        
        #Contrôle du centre (colonnes 2, 3, 4)
        center_control = self._calculate_center_control(grid)
        
        #Distribution verticale (pions en haut vs bas)
        vertical_distribution = self._calculate_vertical_distribution(grid)
        
        # On utilise des buckets (groupes) pour réduire la dimensionnalité
        features = (
            self._bucket(player1_count, 6),
            self._bucket(player2_count, 6),
            self._bucket(player1_threats, 3),
            self._bucket(player2_threats, 3),
            self._bucket(player1_opportunities, 3),
            self._bucket(player2_opportunities, 3),
            self._bucket(center_control, 5),
            self._bucket(vertical_distribution, 3),
        )
        
        self.feature_cache[state] = features
        
        return features
    
    def _count_threats(self, grid, player):
        """
        on compte le nombre de menaces (2+ pions d'affilée) une menace = une ligne de +2 pion qui pourraient devenir gagnante
        """
        threats = 0
        
        #2d
        matrix = self._to_matrix(grid)
        
        for row in range(ROWS):
            for col in range(COLS):
                if matrix[row][col] == player:
                    #check direction
                    threats += self._count_threat_direction(matrix, row, col, 0, 1, player)#H
                    threats += self._count_threat_direction(matrix, row, col, 1, 0, player)#V
                    threats += self._count_threat_direction(matrix, row, col, 1, 1, player)#/
                    threats += self._count_threat_direction(matrix, row, col, 1, -1, player)#\
        
        return min(threats, 10)
    
    def _count_threat_direction(self, matrix, row, col, drow, dcol, player):
 
        count = 0
        
        r, c = row + drow, col + dcol
        consecutive = 1
        while 0 <= r < ROWS and 0 <= c < COLS and matrix[r][c] == player:
            consecutive += 1
            r += drow
            c += dcol
        
        #Si on a +2 de suite, c'est une menace
        if consecutive >= 2:
            return 1
        
        return 0
    
    def _count_opportunities(self, grid, player):
        opportunities = 0
        matrix = self._to_matrix(grid)
        
        for col in range(COLS):
            row = ROWS - 1
            while row >= 0 and matrix[row][col] != EMPTY:
                row -= 1
            
            if row >= 0:
                matrix[row][col] = player
                
                if self._check_win(matrix, row, col, player):
                    opportunities += 1
                
                matrix[row][col] = EMPTY
        
        return min(opportunities, 7)
    
    def _calculate_center_control(self, grid):

        matrix = self._to_matrix(grid)
        score = 0
        
        center_cols = [2, 3, 4]
        for row in range(ROWS):
            for col in center_cols:
                if matrix[row][col] == PLAYER1:
                    score += 1
                elif matrix[row][col] == PLAYER2:
                    score -= 1
        
        return max(-6, min(6, score))
    
    def _calculate_vertical_distribution(self, grid):
        matrix = self._to_matrix(grid)
        top_half = 0
        bottom_half = 0
        
        for row in range(ROWS // 2):
            for col in range(COLS):
                if matrix[row][col] != EMPTY:
                    top_half += 1
        
        for row in range(ROWS // 2, ROWS):
            for col in range(COLS):
                if matrix[row][col] != EMPTY:
                    bottom_half += 1
        
        diff = top_half - bottom_half
        return max(-6, min(6, diff))
    
    def _to_matrix(self, grid):
        return [list(grid[i*COLS:(i+1)*COLS]) for i in range(ROWS)]
    
    def _check_win(self, matrix, row, col, player):
        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1),
        ]
        
        for drow, dcol in directions:
            count = 1
            
            r, c = row + drow, col + dcol
            while 0 <= r < ROWS and 0 <= c < COLS and matrix[r][c] == player:
                count += 1
                r += drow
                c += dcol
            
            r, c = row - drow, col - dcol
            while 0 <= r < ROWS and 0 <= c < COLS and matrix[r][c] == player:
                count += 1
                r -= drow
                c -= dcol
            
            if count >= 4:
                return True
        
        return False
    
    def _bucket(self, value, num_buckets):
        if value <= 0:
            return 0
        return min(num_buckets - 1, (value * (num_buckets - 1)) // (num_buckets * 2))
    
    def get_statistics(self):
        return {
            'cache_size': len(self.feature_cache),
            'approximation_ratio': f"1:{len(self.feature_cache)}" if len(self.feature_cache) > 0 else "0:0"
        }
    
    def clear_cache(self):
        self.feature_cache.clear()


if __name__ == "__main__":
    approximator = StateApproximator()
    
    empty_state = tuple([0] * 42)
    features = approximator.approximate_state(empty_state)
    print(f"État vide approximé : {features}")
    print(f"Statistiques : {approximator.get_statistics()}")