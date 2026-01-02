import arcade
from random import choice
from src.constants import ROWS, COLS, SPRITE_SIZE, MARGIN, SCREEN_TITLE
from src.constants import PLAYER1, PLAYER2
from src.environment import Environment
from src.agent import Agent
from src.learning_tracker import LearningTracker


class Connect4Window(arcade.Window):
    
    def __init__(self, agent1, agent2=None):
        width = COLS * SPRITE_SIZE + 2 * MARGIN
        height = ROWS * SPRITE_SIZE + 2 * MARGIN + 100
        super().__init__(width, height, SCREEN_TITLE)
        self.background_color = arcade.color.DARK_BLUE
        
        self.env = Environment()
        self.agent1 = agent1  #agent qui apprend = PLAYER1
        self.agent2 = agent2  #agent adversaire ou None pour aléatoire = PLAYER2

        self.training_mode = True
        self.game_speed = 0.02  # 0.01 était trop rapide
        self.time_since_move = 0
        
        self.tracker = LearningTracker(window_size=50)
        self.tracker.load_from_json()
        self.episode_reward = 0
    
    def setup(self):
        self.env.reset()
        self.episode_reward = 0
    
    def on_draw(self):
        self.clear()
        
        for row in range(ROWS):
            for col in range(COLS):
                x = MARGIN + col * SPRITE_SIZE + SPRITE_SIZE // 2
                y = self.height - (MARGIN + row * SPRITE_SIZE + SPRITE_SIZE // 2)
                
                #case de fond (rectangle bleu)
                half_size = (SPRITE_SIZE - 5) / 2
                arcade.draw_lrbt_rectangle_filled(
                    x - half_size, x + half_size,
                    y - half_size, y + half_size,
                    arcade.color.BLUE
                )
                
                #pion (cercle)
                cell = self.env.grid[row][col]
                if cell == PLAYER1:
                    arcade.draw_circle_filled(x, y, SPRITE_SIZE // 2 - 10, 
                                            arcade.color.RED)
                elif cell == PLAYER2:
                    arcade.draw_circle_filled(x, y, SPRITE_SIZE // 2 - 10,
                                            arcade.color.YELLOW)
                else:
                    arcade.draw_circle_filled(x, y, SPRITE_SIZE // 2 - 10,
                                            arcade.color.WHITE)
        
        #print stats
        stats_y = 50
        mode = "ENTRAINEMENT" if self.training_mode else "DEMONSTRATION"
        arcade.draw_text(f"Mode: {mode}", 10, stats_y + 40,
                        arcade.color.WHITE, 16, bold=True)
        arcade.draw_text(f"Parties: {self.agent1.games_played} | Eps: {self.agent1.epsilon:.4f}", 
                        10, stats_y + 20,
                        arcade.color.WHITE, 14)
        arcade.draw_text(f"V: {self.agent1.wins} | D: {self.agent1.losses} | N: {self.agent1.draws}", 
                        10, stats_y,
                        arcade.color.WHITE, 14)
        arcade.draw_text(f"États appris: {len(self.agent1.qtable)}", 10, stats_y - 20,
                        arcade.color.WHITE, 14)
        
        # Afficher le taux de victoire récent
        if len(self.tracker.games_data) > 0:
            arcade.draw_text(f"Taux victoires (derniers {self.tracker.window_size}): {self.tracker.get_win_rate():.1f}%", 
                            10, stats_y - 40,
                            arcade.color.LIGHT_GREEN, 14)
        
        if self.env.game_over:
            result_y = self.height // 2
            if self.env.winner == PLAYER1:
                text = "AGENT GAGNE!"
                color = arcade.color.GREEN
            elif self.env.winner == PLAYER2:
                text = "ADVERSAIRE GAGNE!"
                color = arcade.color.ORANGE
            else:
                text = "MATCH NUL!"
                color = arcade.color.GRAY
            
            arcade.draw_text(text, self.width // 2, result_y,
                           color, 24, anchor_x="center", bold=True)
    
    def on_update(self, delta_time):
        if self.env.game_over:
            self.time_since_move += delta_time
            if self.time_since_move > 0.5:  #petit dÃ©lai avant nouvelle partie
                self.start_new_game()
            return
        
        self.time_since_move += delta_time
        if self.time_since_move < self.game_speed:
            return
        
        self.time_since_move = 0

        state = self.env.get_state()
        valid_actions = self.env.get_valid_actions()
        
        if self.env.current_player == PLAYER1:
            action = self.agent1.choose_action(state, valid_actions, self.training_mode)
            next_state, reward, done = self.env.do(action)
            
            self.episode_reward += reward
            
            if self.training_mode:
                next_valid_actions = self.env.get_valid_actions()
                self.agent1.update_qtable(state, action, reward, next_state, next_valid_actions)
        
        else:
            if self.agent2:
            
                action = self.agent2.choose_action(state, valid_actions, self.training_mode)
            else:
                
                action = choice(valid_actions)
            
            next_state, reward, done = self.env.do(action)
            self.episode_reward += reward
            
            if self.training_mode and self.agent2:
                next_valid_actions = self.env.get_valid_actions()
                self.agent2.update_qtable(state, action, reward, next_state, next_valid_actions)
    
    def start_new_game(self):
        
        if self.env.winner == PLAYER1:
            self.agent1.wins += 1
            result = 'win'
        elif self.env.winner == PLAYER2:
            self.agent1.losses += 1
            result = 'loss'
        else:
            self.agent1.draws += 1
            result = 'draw'
        
        self.agent1.games_played += 1
        
        self.tracker.record_game(result, self.episode_reward)
        
        #ici on diminue epsilon après chaque partie
        if self.training_mode:
            self.agent1.decay_epsilon(decay_rate=0.995)
            if self.agent2:
                self.agent2.decay_epsilon(decay_rate=0.995)
        
        self.env.reset()
        self.episode_reward = 0
        self.time_since_move = 0
    
    def on_key_press(self, key, modifiers):
        
        if key == arcade.key.T:
            self.training_mode = not self.training_mode
            print(f"Mode: {'ENTRAINEMENT' if self.training_mode else 'DEMONSTRATION'}")
        
        elif key == arcade.key.S:
            self.agent1.save_qtable()
            if self.agent2:
                self.agent2.save_qtable("puissance4_qtable_agent2.pkl")
        
        elif key == arcade.key.L:
            self.agent1.load_qtable()
            if self.agent2:
                self.agent2.load_qtable("puissance4_qtable_agent2.pkl")
        
        elif key == arcade.key.P:
            self.agent1.print_qtable_summary()
        
        elif key == arcade.key.Q:
            self.agent1.print_current_state_qvalues(self.env.get_state())
        
        elif key == ord('D') or key == ord('d'):
            self.agent1.print_qtable_full(max_states=10)
        
        elif key == ord('G') or key == ord('g'):
            self.tracker.plot_learning_curves()
            print("Graphiques générés: learning_curves.png")
        
        elif key == ord('A') or key == ord('a'):
            self.tracker.print_statistics()
        
        elif key == ord('J') or key == ord('j'):
            self.tracker.save_to_json()