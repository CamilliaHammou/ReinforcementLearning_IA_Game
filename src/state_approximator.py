"""
State Approximator pour Puissance 4
Réduit l'espace d'états en extrayant les features importantes
Au lieu de stocker 1000+ états exactes, on approxime avec ~100 features
"""

from .constants import ROWS, COLS, PLAYER1, PLAYER2, EMPTY


class StateApproximator:
    """Approxime un état complexe avec ses features principales"""
    
    def __init__(self):
        self.feature_cache = {}
    
    def approximate_state(self, state):
        """
        Convertit un état complet (42 cases) en features approximées
        
        Features extraites :
        1. Nombre de pions du joueur 1
        2. Nombre de pions du joueur 2
        3. Nombre de menaces (2 d'affilée)
        4. Nombre d'opportunités (positions gagnantes)
        5. Contrôle du centre
        6. Équilibre vertical
        
        Returns : tuple hashable pour utiliser comme clé Q-table
        """
        
        # Vérifier le cache pour éviter les recalculs
        if state in self.feature_cache:
            return self.feature_cache[state]
        
        # Convertir state tuple en grille
        grid = list(state)
        
        # Feature 1 & 2 : Nombre de pions par joueur
        player1_count = sum(1 for cell in grid if cell == PLAYER1)
        player2_count = sum(1 for cell in grid if cell == PLAYER2)
        
        # Feature 3 & 4 : Menaces et opportunités
        player1_threats = self._count_threats(grid, PLAYER1)
        player2_threats = self._count_threats(grid, PLAYER2)
        
        # Feature 5 : Opportunités (positions qui pourraient mener à une victoire)
        player1_opportunities = self._count_opportunities(grid, PLAYER1)
        player2_opportunities = self._count_opportunities(grid, PLAYER2)
        
        # Feature 6 : Contrôle du centre (colonnes 2, 3, 4)
        center_control = self._calculate_center_control(grid)
        
        # Feature 7 : Distribution verticale (pions en haut vs bas)
        vertical_distribution = self._calculate_vertical_distribution(grid)
        
        # Créer la feature approximée
        # On utilise des buckets (groupes) pour réduire la dimensionnalité
        features = (
            self._bucket(player1_count, 6),           # 0-6 pions
            self._bucket(player2_count, 6),           # 0-6 pions
            self._bucket(player1_threats, 3),         # 0-3+ menaces
            self._bucket(player2_threats, 3),         # 0-3+ menaces
            self._bucket(player1_opportunities, 3),   # 0-3+ opportunités
            self._bucket(player2_opportunities, 3),   # 0-3+ opportunités
            self._bucket(center_control, 5),          # Centre occupé ou libre
            self._bucket(vertical_distribution, 3),   # Distribution verticale
        )
        
        # Cacher le résultat
        self.feature_cache[state] = features
        
        return features
    
    def _count_threats(self, grid, player):
        """
        Compte le nombre de menaces (2+ pions d'affilée)
        Une menace = une ligne de 2+ pions qui pourraient devenir gagnante
        """
        threats = 0
        
        # Convertir grid en matrice 2D
        matrix = self._to_matrix(grid)
        
        for row in range(ROWS):
            for col in range(COLS):
                if matrix[row][col] == player:
                    # Vérifier les 4 directions
                    threats += self._count_threat_direction(matrix, row, col, 0, 1, player)   # Horizontal
                    threats += self._count_threat_direction(matrix, row, col, 1, 0, player)   # Vertical
                    threats += self._count_threat_direction(matrix, row, col, 1, 1, player)   # Diag /
                    threats += self._count_threat_direction(matrix, row, col, 1, -1, player)  # Diag \
        
        return min(threats, 10)  # Capper à 10 pour éviter les extrêmes
    
    def _count_threat_direction(self, matrix, row, col, drow, dcol, player):
        """Compte les menaces dans une direction spécifique"""
        count = 0
        
        # Compter dans la direction
        r, c = row + drow, col + dcol
        consecutive = 1
        while 0 <= r < ROWS and 0 <= c < COLS and matrix[r][c] == player:
            consecutive += 1
            r += drow
            c += dcol
        
        # Si on a 2+ de suite, c'est une menace
        if consecutive >= 2:
            return 1
        
        return 0
    
    def _count_opportunities(self, grid, player):
        """
        Compte les opportunités gagnantes
        Une opportunité = peut gagner en 1 coup
        """
        opportunities = 0
        matrix = self._to_matrix(grid)
        
        for col in range(COLS):
            # Trouver la position où le prochain pion tomberait
            row = ROWS - 1
            while row >= 0 and matrix[row][col] != EMPTY:
                row -= 1
            
            if row >= 0:
                # Simuler le coup
                matrix[row][col] = player
                
                # Vérifier si c'est gagnant
                if self._check_win(matrix, row, col, player):
                    opportunities += 1
                
                # Annuler la simulation
                matrix[row][col] = EMPTY
        
        return min(opportunities, 7)  # Max 7 colonnes
    
    def _calculate_center_control(self, grid):
        """
        Calcule qui contrôle le centre (colonnes 2, 3, 4)
        +1 par pion du joueur 1 dans le centre
        -1 par pion du joueur 2 dans le centre
        """
        matrix = self._to_matrix(grid)
        score = 0
        
        center_cols = [2, 3, 4]
        for row in range(ROWS):
            for col in center_cols:
                if matrix[row][col] == PLAYER1:
                    score += 1
                elif matrix[row][col] == PLAYER2:
                    score -= 1
        
        return max(-6, min(6, score))  # Capper entre -6 et 6
    
    def _calculate_vertical_distribution(self, grid):
        """
        Calcule la distribution verticale des pions
        Pions en haut = plus de contrôle du milieu du jeu
        """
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
        
        # Différence : positive = plus en haut
        diff = top_half - bottom_half
        return max(-6, min(6, diff))
    
    def _to_matrix(self, grid):
        """Convertit une liste aplatie en matrice 2D"""
        return [list(grid[i*COLS:(i+1)*COLS]) for i in range(ROWS)]
    
    def _check_win(self, matrix, row, col, player):
        """Vérifie si un coup est gagnant"""
        directions = [
            (0, 1),   # Horizontal
            (1, 0),   # Vertical
            (1, 1),   # Diagonal /
            (1, -1),  # Diagonal \
        ]
        
        for drow, dcol in directions:
            count = 1  # Le pion lui-même
            
            # Compter dans une direction
            r, c = row + drow, col + dcol
            while 0 <= r < ROWS and 0 <= c < COLS and matrix[r][c] == player:
                count += 1
                r += drow
                c += dcol
            
            # Compter dans la direction opposée
            r, c = row - drow, col - dcol
            while 0 <= r < ROWS and 0 <= c < COLS and matrix[r][c] == player:
                count += 1
                r -= drow
                c -= dcol
            
            if count >= 4:
                return True
        
        return False
    
    def _bucket(self, value, num_buckets):
        """
        Réduit une valeur en groupes (buckets)
        Exemple : _bucket(5, 3) = 1 (groupe du milieu)
        """
        if value <= 0:
            return 0
        return min(num_buckets - 1, (value * (num_buckets - 1)) // (num_buckets * 2))
    
    def get_statistics(self):
        """Retourne les statistiques du cache"""
        return {
            'cache_size': len(self.feature_cache),
            'approximation_ratio': f"1:{len(self.feature_cache)}" if len(self.feature_cache) > 0 else "0:0"
        }
    
    def clear_cache(self):
        """Vide le cache"""
        self.feature_cache.clear()


# Exemple d'utilisation
if __name__ == "__main__":
    approximator = StateApproximator()
    
    # État vide (42 zéros)
    empty_state = tuple([0] * 42)
    features = approximator.approximate_state(empty_state)
    print(f"État vide approximé : {features}")
    print(f"Statistiques : {approximator.get_statistics()}")