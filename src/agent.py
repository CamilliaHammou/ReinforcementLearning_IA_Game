import pickle
from random import choice, random
from .constants import PLAYER1, ACTIONS
from .state_approximator import StateApproximator


class Agent:
    
    def __init__(self, env, player=PLAYER1, epsilon=0.1, alpha=0.5, gamma=0.95):
        self.env = env
        self.player = player
        self.epsilon = epsilon
        self.epsilon_initial = epsilon
        self.alpha = alpha
        self.gamma = gamma
        self.qtable = {}
        self.approximator = StateApproximator()  # ← AJOUTE : Approximateur d'états
        self.reset_stats()
    
    def reset_stats(self):
        self.games_played = 0
        self.wins = 0
        self.losses = 0
        self.draws = 0
    
    def approximate_state(self, state):
        """
        Approxime un état complexe avec ses features importantes
        Réduit la dimensionnalité de l'espace d'états
        """
        return self.approximator.approximate_state(state)
    
    def get_q_value(self, state, action):
        #ici on recupere la Q-valeur pour un état-action
        if state not in self.qtable:
            self.qtable[state] = {a: 0.0 for a in ACTIONS}
        return self.qtable[state][action]
    
    def get_best_action(self, state, valid_actions):
        #on retourne la la meilleure action selon la Q-table
        if not valid_actions:
            return choice(ACTIONS)
        
        if state not in self.qtable:
            return choice(valid_actions)
        
        best_action = max(valid_actions, key=lambda a: self.qtable[state][a])
        return best_action
    
    def choose_action(self, state, valid_actions, training=True):
        if not valid_actions:
            return choice(ACTIONS)
        
        # MODIFICATION : Approximer l'état avant de l'utiliser
        approx_state = self.approximate_state(state)
        
        # N'utilise pas decay_epsilon ici - seulement après chaque partie
        if training and random() < self.epsilon:
            return choice(valid_actions)
        else:
            return self.get_best_action(approx_state, valid_actions)
    
    def update_qtable(self, state, action, reward, next_state, valid_next_actions):
        # MODIFICATION : Approximer les états avant de les utiliser
        state = self.approximate_state(state)
        next_state = self.approximate_state(next_state)

        if state not in self.qtable:
            self.qtable[state] = {a: 0.0 for a in ACTIONS}
        if next_state not in self.qtable:
            self.qtable[next_state] = {a: 0.0 for a in ACTIONS}
        
        #calcule la meilleure Q-value du prochain état
        if valid_next_actions:
            max_next_q = max([self.qtable[next_state][a] for a in valid_next_actions])
        else:
            max_next_q = 0
        
        current_q = self.qtable[state][action]
        new_q = current_q + self.alpha * (reward + self.gamma * max_next_q - current_q)
        self.qtable[state][action] = new_q
    
    def decay_epsilon(self, decay_rate=0.9997):
        #reduit epsilon apres chaque partie - très graduellement pour stabilité
        self.epsilon = max(0.01, self.epsilon * decay_rate)
    
    def save_qtable(self, filename="puissance4_qtable.pkl"):
        with open(filename, 'wb') as f:
            pickle.dump(self.qtable, f)
        print(f"Q-table sauvegardé dans {filename} ({len(self.qtable)} états)")
    
    def load_qtable(self, filename="puissance4_qtable.pkl"):
        try:
            with open(filename, 'rb') as f:
                self.qtable = pickle.load(f)
            print(f"Q-table chargé depuis {filename} ({len(self.qtable)} états)")
            return True
        except FileNotFoundError:
            print(f"Fichier {filename} non trouvé (démarrage avec Q-table vide)")
            return False
    
    def print_qtable_summary(self):
        print("\n" + "="*60)
        print("RÉSUMÉ DE LA Q-TABLE")
        print("="*60)
        print(f"Nombre d'états appris: {len(self.qtable)}")
        
        # MODIFICATION : Afficher les statistiques d'approximation
        approx_stats = self.approximator.get_statistics()
        print(f"Approximation ratio: {approx_stats['approximation_ratio']}")
        
        if len(self.qtable) == 0:
            print("La Q-table est vide!")
            print("="*60 + "\n")
            return
        
        all_qvalues = []
        for state_qvalues in self.qtable.values():
            all_qvalues.extend(state_qvalues.values())
        
        if all_qvalues:
            print(f"Q-value min: {min(all_qvalues):.4f}")
            print(f"Q-value max: {max(all_qvalues):.4f}")
            print(f"Q-value moyenne: {sum(all_qvalues)/len(all_qvalues):.4f}")
        
        print("\n--- Premiers états de la Q-table ---")
        for i, (state, qvalues) in enumerate(list(self.qtable.items())[:5]):
            print(f"\nétat {i+1}:")
            for action, qvalue in qvalues.items():
                print(f"  {action.name}: {qvalue:.4f}")
        
        print("="*60 + "\n")
    
    def print_current_state_qvalues(self, state):
        # MODIFICATION : Approximer l'état avant de l'afficher
        approx_state = self.approximate_state(state)
        
        print("\n" + "="*60)
        print("Q-VALUES POUR L'ÉTAT ACTUEL")
        print("="*60)
        
        if approx_state not in self.qtable:
            print("Cet état n'est pas encore dans la Q-table!")
            print("="*60 + "\n")
            return
        
        qvalues = self.qtable[approx_state]
        sorted_actions = sorted(qvalues.items(), key=lambda x: x[1], reverse=True)
        
        print("\nActions triées par Q-value (meilleure au pire):\n")
        for action, qvalue in sorted_actions:
            bar_length = int((qvalue + 1) * 20)
            bar = "█" * max(0, bar_length)
            print(f"{action.name:6s}: {qvalue:7.4f} {bar}")
        
        best_action = sorted_actions[0][0]
        print(f"\nMeilleure action recommandé: {best_action.name}")
        print("="*60 + "\n")