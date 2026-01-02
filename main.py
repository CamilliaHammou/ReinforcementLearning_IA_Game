import arcade
from src.environment import Environment
from src.agent import Agent
from src.game_window import Connect4Window
import os


def main():

    print("\n" + "="*60)
    print("CONNECT 4 - Q-LEARNING")
    print("="*60)
    print("\nCOMMANDES:")
    print("  T : Basculer Mode Entraînement/Démonstration")
    print("  S : Sauvegarder la Q-table")
    print("  L : Charger la Q-table")
    print("  P : Afficher résumé de la Q-table")
    print("  Q : Afficher Q-values de l'état actuel")
    print("  D : Afficher Q-table détaillée (10 premiers états)")
    print("  G : Générer et afficher les courbes d'apprentissage")
    print("  A : Afficher les statistiques d'apprentissage")
    print("  J : Sauvegarder les données d'apprentissage (JSON)")
    print("="*60 + "\n")
    
    env = Environment()
    

    agent1 = Agent(env, player=1, epsilon=0.25, alpha=0.5, gamma=0.99)
    agent2 = Agent(env, player=2, epsilon=0.25, alpha=0.5, gamma=0.99)
    
    print("Chargement des Q-tables existantes...")
    agent1.load_qtable("puissance4_qtable.pkl")
    agent2.qtable = agent1.qtable.copy() 

    print(f"\nAgent1: {len(agent1.qtable)} états")
    print(f"Agent2: {len(agent2.qtable)} états")
    print(f"Epsilon initial Agent1: {agent1.epsilon:.4f}\n")
    
    # CHANGE CETTE LIGNE :
    window = Connect4Window(agent1, agent2=agent2)
    #window = Connect4Window(agent1, agent2=None)  # ← agent2=None pour aléatoire
    window.setup()
    arcade.run()


if __name__ == '__main__':
    main()