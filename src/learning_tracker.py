import json
import matplotlib.pyplot as plt
from collections import deque
from datetime import datetime


class LearningTracker:
    
    def __init__(self, window_size=50):
        self.window_size = window_size
        self.games_data = []
        self.wins_history = deque(maxlen=window_size)
        self.losses_history = deque(maxlen=window_size)
        self.draws_history = deque(maxlen=window_size)
        self.avg_reward_history = deque(maxlen=window_size)
        
    def record_game(self, result, episode_reward=0):
        game_num = len(self.games_data) + 1
        
        if result == 'win':
            self.wins_history.append(1)
            self.losses_history.append(0)
            self.draws_history.append(0)
        elif result == 'loss':
            self.wins_history.append(0)
            self.losses_history.append(1)
            self.draws_history.append(0)
        else:  #null
            self.wins_history.append(0)
            self.losses_history.append(0)
            self.draws_history.append(1)
        
        self.avg_reward_history.append(episode_reward)
        
        self.games_data.append({
            'game': game_num,
            'result': result,
            'episode_reward': episode_reward,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_win_rate(self):
        if not self.wins_history:
            return 0
        return sum(self.wins_history) / len(self.wins_history) * 100
    
    def get_loss_rate(self):
        if not self.losses_history:
            return 0
        return sum(self.losses_history) / len(self.losses_history) * 100
    
    def get_draw_rate(self):
        if not self.draws_history:
            return 0
        return sum(self.draws_history) / len(self.draws_history) * 100
    
    def get_avg_reward(self):
        if not self.avg_reward_history:
            return 0
        return sum(self.avg_reward_history) / len(self.avg_reward_history)
    
    def plot_learning_curves(self, filename="learning_curves.png"):
        if len(self.games_data) == 0:
            print("Pas de données à affichee")
            return
        
        win_rates = []
        loss_rates = []
        draw_rates = []
        rewards = []
        
        for i in range(len(self.games_data)):
            end_idx = i + 1
            start_idx = max(0, end_idx - self.window_size)
            window = self.games_data[start_idx:end_idx]
            
            wins = sum(1 for g in window if g['result'] == 'win')
            losses = sum(1 for g in window if g['result'] == 'loss')
            draws = sum(1 for g in window if g['result'] == 'draw')
            avg_reward = sum(g['episode_reward'] for g in window) / len(window)
            
            win_rates.append(wins / len(window) * 100)
            loss_rates.append(losses / len(window) * 100)
            draw_rates.append(draws / len(window) * 100)
            rewards.append(avg_reward)
        
        games_nums = list(range(1, len(self.games_data) + 1))
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Courbes d\'Apprentissage - Puissance 4 Q-Learning', fontsize=16, fontweight='bold')
        # Graphique 1: Taux de victoire
        ax1.plot(games_nums, win_rates, label='Taux de victoire', color='green', linewidth=2)
        ax1.set_xlabel('Numéro de partie')
        ax1.set_ylabel('Taux de victoire (%)')
        ax1.set_title(f'Évolution du taux de victoire (fenêtre: {self.window_size})')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_ylim(0, 100)
        
        # Graphique 2: Taux de défaite
        ax2.plot(games_nums, loss_rates, label='Taux de défaite', color='red', linewidth=2)
        ax2.set_xlabel('Numéro de partie')
        ax2.set_ylabel('Taux de défaite (%)')
        ax2.set_title(f'Évolution du taux de défaite (fenêtre: {self.window_size})')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.set_ylim(0, 100)
        
        # Graphique 3: Récompenses moyennes
        ax3.plot(games_nums, rewards, label='Récompense moyenne', color='blue', linewidth=2)
        ax3.set_xlabel('Numéro de partie')
        ax3.set_ylabel('Récompense moyenne')
        ax3.set_title(f'Évolution de la récompense moyenne (fenêtre: {self.window_size})')
        ax3.grid(True, alpha=0.3)
        ax3.legend()
        
        # Graphique 4: Résultats cumulés (stacked)
        ax4.plot(games_nums, win_rates, label='Victoires', color='green', linewidth=2)
        ax4.plot(games_nums, loss_rates, label='Défaites', color='red', linewidth=2)
        ax4.plot(games_nums, draw_rates, label='Nuls', color='gray', linewidth=2)
        ax4.set_xlabel('Numéro de partie')
        ax4.set_ylabel('Taux (%)')
        ax4.set_title(f'Résumé des résultats (fenêtre: {self.window_size})')
        ax4.grid(True, alpha=0.3)
        ax4.legend()
        ax4.set_ylim(0, 100)
        
        plt.tight_layout()
        plt.savefig(filename, dpi=100)
        print(f"Graphiques sauvegardés dans {filename}")
        
        return filename
    
    def print_statistics(self):
        print("\n" + "="*60)
        print("STATISTIQUES D'APPRENTISSAGE")
        print("="*60)
        print(f"Nombre total de parties: {len(self.games_data)}")
        
        if len(self.games_data) == 0:
            print("Aucune donnée!")
            print("="*60 + "\n")
            return
        
        total_wins = sum(1 for g in self.games_data if g['result'] == 'win')
        total_losses = sum(1 for g in self.games_data if g['result'] == 'loss')
        total_draws = sum(1 for g in self.games_data if g['result'] == 'draw')
        
        print(f"\nRésultats cumulés:")
        print(f"  Victoires: {total_wins} ({total_wins/len(self.games_data)*100:.1f}%)")
        print(f"  Défaites:  {total_losses} ({total_losses/len(self.games_data)*100:.1f}%)")
        print(f"  Nuls:      {total_draws} ({total_draws/len(self.games_data)*100:.1f}%)")
        
        print(f"\nMoyennes mobiles (fenêtre: {self.window_size}):")
        print(f"  Taux de victoire: {self.get_win_rate():.1f}%")
        print(f"  Taux de défaite:  {self.get_loss_rate():.1f}%")
        print(f"  Taux de nul:      {self.get_draw_rate():.1f}%")
        print(f"  Récompense moyenne: {self.get_avg_reward():.4f}")
        
        print("="*60 + "\n")
    
    def save_to_json(self, filename="data/learning_data.json"):
        with open(filename, 'w') as f:
            json.dump(self.games_data, f, indent=2)
        print(f"Données sauvegardées dans {filename}")
    
    def load_from_json(self, filename="data/learning_data.json"):
        try:
            with open(filename, 'r') as f:
                self.games_data = json.load(f)
            print(f"Données chargées depuis {filename} ({len(self.games_data)} parties)")
            return True
        except FileNotFoundError:
            print(f"Fichier {filename} non trouvé")
            return False