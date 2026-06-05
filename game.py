import os
import sys
import json
import threading
import math
import random
import pygame

# Import our custom components
from snake import Snake
from food import Food, GoldenFood, ParticleSystem

# Try importing winsound (Windows-specific)
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

# Sound Manager using standard python threading and winsound
class SoundManager:
    def __init__(self):
        self.muted = False

    def play_tone(self, freq, duration):
        if self.muted or not HAS_WINSOUND:
            return
        def beep_thread():
            try:
                winsound.Beep(freq, duration)
            except Exception:
                pass
        threading.Thread(target=beep_thread, daemon=True).start()

    def play_eat(self):
        self.play_tone(880, 80)  # High A note

    def play_eat_golden(self):
        def play():
            if self.muted or not HAS_WINSOUND:
                return
            try:
                winsound.Beep(1000, 60)
                winsound.Beep(1250, 60)
                winsound.Beep(1560, 100)
            except Exception:
                pass
        threading.Thread(target=play, daemon=True).start()

    def play_die(self):
        def play():
            if self.muted or not HAS_WINSOUND:
                return
            try:
                winsound.Beep(400, 120)
                winsound.Beep(300, 120)
                winsound.Beep(180, 250)
            except Exception:
                pass
        threading.Thread(target=play, daemon=True).start()

    def play_click(self):
        self.play_tone(600, 40)


class Game:
    # State constants
    STATE_MENU = 0
    STATE_GAMEPLAY = 1
    STATE_PAUSE = 2
    STATE_GAMEOVER = 3
    STATE_SETTINGS = 4

    # Difficulty configs: (Name, Snake movement FPS)
    DIFFICULTIES = [
        ("EASY", 8),
        ("MEDIUM", 12),
        ("HARD", 16)
    ]

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("NeoSnake // Retro Arcade")
        
        # Grid layout parameters
        self.grid_size = 25
        self.grid_width = 32
        self.grid_height = 22
        self.top_bar_height = 60
        
        self.width = self.grid_width * self.grid_size
        self.height = self.grid_height * self.grid_size + self.top_bar_height
        
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()
        
        # Audio
        self.sound_mgr = SoundManager()
        
        # Game State
        self.state = self.STATE_MENU
        self.difficulty_index = 1  # Default to MEDIUM (index 1)
        self.score = 0
        self.high_score = 0
        self.high_score_file = "high_scores.json"
        self.load_high_score()
        
        # Setup objects
        self.snake = Snake(self.grid_width, self.grid_height, self.grid_size)
        self.food = Food(self.grid_width, self.grid_height, self.grid_size)
        self.golden_food = GoldenFood(self.grid_width, self.grid_height, self.grid_size)
        self.particles = ParticleSystem()
        
        # Initialize food
        self.food.spawn(self.snake.body)
        
        # Menu selections
        self.menu_index = 0
        self.menu_options = ["START GAME", "SETTINGS", "QUIT"]
        
        self.settings_index = 0
        self.settings_options = ["DIFFICULTY", "SOUND", "BACK"]
        
        # Load Fonts
        try:
            self.title_font = pygame.font.SysFont("impact", 64)
            self.menu_font = pygame.font.SysFont("consolas", 24, bold=True)
            self.ui_font = pygame.font.SysFont("consolas", 20, bold=True)
            self.large_ui_font = pygame.font.SysFont("consolas", 40, bold=True)
        except Exception:
            self.title_font = pygame.font.Font(None, 72)
            self.menu_font = pygame.font.Font(None, 32)
            self.ui_font = pygame.font.Font(None, 24)
            self.large_ui_font = pygame.font.Font(None, 48)
            
        self.menu_glow_phase = 0

    def load_high_score(self):
        if os.path.exists(self.high_score_file):
            try:
                with open(self.high_score_file, "r") as f:
                    data = json.load(f)
                    self.high_score = data.get("high_score", 0)
            except Exception:
                self.high_score = 0
        else:
            self.high_score = 0

    def save_high_score(self):
        try:
            with open(self.high_score_file, "w") as f:
                json.dump({"high_score": self.high_score}, f)
        except Exception as e:
            print("Failed to save high score:", e)

    def draw_text_glowing(self, text, font, center_x, center_y, color, glow_color, glow_radius=2):
        for dx in range(-glow_radius, glow_radius + 1):
            for dy in range(-glow_radius, glow_radius + 1):
                if dx == 0 and dy == 0:
                    continue
                glow_surf = font.render(text, True, glow_color)
                rect = glow_surf.get_rect(center=(center_x + dx, center_y + dy))
                self.screen.blit(glow_surf, rect)
        
        main_surf = font.render(text, True, color)
        rect = main_surf.get_rect(center=(center_x, center_y))
        self.screen.blit(main_surf, rect)

    def reset_game(self):
        self.score = 0
        self.snake.reset()
        self.food.spawn(self.snake.body)
        self.golden_food.is_active = False
        self.particles.particles = []

    def run(self):
        while True:
            # Check difficulty setting FPS
            fps = self.DIFFICULTIES[self.difficulty_index][1]
            
            # Event processing
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.save_high_score()
                    pygame.quit()
                    sys.exit()
                self.handle_event(event)

            # Update & Draw according to state
            if self.state == self.STATE_MENU:
                self.update_menu()
                self.draw_menu()
                self.clock.tick(30)  # Draw menu at a smooth 30fps
            elif self.state == self.STATE_SETTINGS:
                self.update_menu()
                self.draw_settings()
                self.clock.tick(30)
            elif self.state == self.STATE_GAMEPLAY:
                self.update_gameplay(fps)
                self.draw_gameplay()
                self.clock.tick(fps)
            elif self.state == self.STATE_PAUSE:
                self.draw_pause()
                self.clock.tick(30)
            elif self.state == self.STATE_GAMEOVER:
                self.draw_gameover()
                self.clock.tick(30)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return

        # STATE: MENU
        if self.state == self.STATE_MENU:
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.sound_mgr.play_click()
                self.menu_index = (self.menu_index - 1) % len(self.menu_options)
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.sound_mgr.play_click()
                self.menu_index = (self.menu_index + 1) % len(self.menu_options)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.sound_mgr.play_click()
                selected = self.menu_options[self.menu_index]
                if selected == "START GAME":
                    self.reset_game()
                    self.state = self.STATE_GAMEPLAY
                elif selected == "SETTINGS":
                    self.state = self.STATE_SETTINGS
                elif selected == "QUIT":
                    self.save_high_score()
                    pygame.quit()
                    sys.exit()

        # STATE: SETTINGS
        elif self.state == self.STATE_SETTINGS:
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.sound_mgr.play_click()
                self.settings_index = (self.settings_index - 1) % len(self.settings_options)
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.sound_mgr.play_click()
                self.settings_index = (self.settings_index + 1) % len(self.settings_options)
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self.sound_mgr.play_click()
                self.adjust_setting(-1)
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self.sound_mgr.play_click()
                self.adjust_setting(1)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.sound_mgr.play_click()
                selected = self.settings_options[self.settings_index]
                if selected == "BACK":
                    self.state = self.STATE_MENU

        # STATE: GAMEPLAY
        elif self.state == self.STATE_GAMEPLAY:
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.snake.change_direction((0, -1))
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.snake.change_direction((0, 1))
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self.snake.change_direction((-1, 0))
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self.snake.change_direction((1, 0))
            elif event.key == pygame.K_ESCAPE:
                self.sound_mgr.play_click()
                self.state = self.STATE_PAUSE

        # STATE: PAUSE
        elif self.state == self.STATE_PAUSE:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_SPACE:
                self.sound_mgr.play_click()
                self.state = self.STATE_GAMEPLAY
            elif event.key == pygame.K_q:
                self.sound_mgr.play_click()
                self.save_high_score()
                self.state = self.STATE_MENU

        # STATE: GAMEOVER
        elif self.state == self.STATE_GAMEOVER:
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.sound_mgr.play_click()
                self.reset_game()
                self.state = self.STATE_GAMEPLAY
            elif event.key == pygame.K_ESCAPE:
                self.sound_mgr.play_click()
                self.state = self.STATE_MENU

    def adjust_setting(self, dir_val):
        selected = self.settings_options[self.settings_index]
        if selected == "DIFFICULTY":
            self.difficulty_index = (self.difficulty_index + dir_val) % len(self.DIFFICULTIES)
        elif selected == "SOUND":
            self.sound_mgr.muted = not self.sound_mgr.muted

    def update_menu(self):
        self.menu_glow_phase += 0.08

    def update_gameplay(self, fps):
        # Update golden food timer
        if self.golden_food.is_active:
            self.golden_food.update()
            
        # Particle animations run on separate timescale/ticks since they are visual
        # However, for simplicity in the game loop we just update them here
        self.particles.update()
        
        # Check if snake eats standard food
        head = self.snake.body[0]
        # Next position check to see if we'll grow
        next_head = [head[0] + self.snake.next_direction[0], head[1] + self.snake.next_direction[1]]
        
        eating_standard = next_head == self.food.position
        eating_golden = self.golden_food.is_active and next_head == self.golden_food.position
        
        grow = eating_standard or eating_golden
        
        # Perform move
        self.snake.move(grow=grow)
        
        # Check collision AFTER moving
        if self.snake.check_collision():
            self.sound_mgr.play_die()
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
            self.state = self.STATE_GAMEOVER
            return
            
        # Handle food consumptions
        if eating_standard:
            self.score += 10
            self.sound_mgr.play_eat()
            
            # Spawn burst particles
            px = self.food.position[0] * self.grid_size + self.grid_size // 2
            py = self.food.position[1] * self.grid_size + self.grid_size // 2 + self.top_bar_height
            self.particles.spawn_burst(px, py, self.food.glow_color)
            
            # Spawn new regular food
            self.food.spawn(self.snake.body)
            
            # Roll chance for golden food spawning (15% chance if not already active)
            if not self.golden_food.is_active and random.randint(1, 100) <= 15:
                self.golden_food.spawn(self.snake.body, fps)
                
        elif eating_golden:
            self.score += 50
            self.sound_mgr.play_eat_golden()
            self.golden_food.is_active = False
            
            # Spawn gold burst particles
            px = self.golden_food.position[0] * self.grid_size + self.grid_size // 2
            py = self.golden_food.position[1] * self.grid_size + self.grid_size // 2 + self.top_bar_height
            self.particles.spawn_burst(px, py, self.golden_food.color, count=25)

    # Rendering helpers
    def draw_background(self):
        # Base background color
        self.screen.fill((12, 12, 22))
        
        # Draw tech grid lines inside game area
        for x in range(self.grid_width):
            pygame.draw.line(
                self.screen,
                (24, 24, 38),
                (x * self.grid_size, self.top_bar_height),
                (x * self.grid_size, self.height)
            )
        for y in range(self.grid_height):
            pygame.draw.line(
                self.screen,
                (24, 24, 38),
                (0, y * self.grid_size + self.top_bar_height),
                (self.width, y * self.grid_size + self.top_bar_height)
            )
            
        # Draw status bar border
        pygame.draw.line(
            self.screen,
            (0, 255, 127),
            (0, self.top_bar_height - 2),
            (self.width, self.top_bar_height - 2),
            width=2
        )

    def draw_status_bar(self):
        # Draw status bar background
        pygame.draw.rect(self.screen, (18, 18, 32), (0, 0, self.width, self.top_bar_height))
        
        # Text labels
        score_txt = f"SCORE: {self.score:03d}"
        high_score_txt = f"HIGH SCORE: {self.high_score:03d}"
        
        # Render score (Neon Green glow)
        self.draw_text_glowing(score_txt, self.ui_font, 100, self.top_bar_height // 2, (200, 255, 220), (0, 255, 127), glow_radius=1)
        # Render high score (Cyan glow)
        self.draw_text_glowing(high_score_txt, self.ui_font, self.width - 140, self.top_bar_height // 2, (200, 240, 255), (0, 191, 255), glow_radius=1)
        
        # Draw golden food timer progress bar if active
        if self.golden_food.is_active:
            bar_width = 160
            bar_height = 8
            bx = self.width // 2 - bar_width // 2
            by = self.top_bar_height // 2 - bar_height // 2 + 10
            
            # Label
            lbl_surf = self.ui_font.render("GOLDEN ALERT!", True, (255, 215, 0))
            lbl_rect = lbl_surf.get_rect(center=(self.width // 2, self.top_bar_height // 2 - 8))
            self.screen.blit(lbl_surf, lbl_rect)
            
            # Progress bar frame
            pygame.draw.rect(self.screen, (40, 30, 10), (bx, by, bar_width, bar_height), border_radius=4)
            # Progress fill
            percentage = self.golden_food.remaining_frames / self.golden_food.duration_frames
            fill_width = int(bar_width * percentage)
            if fill_width > 0:
                pygame.draw.rect(self.screen, (255, 200, 0), (bx, by, fill_width, bar_height), border_radius=4)

    def draw_menu(self):
        self.screen.fill((12, 12, 22))
        
        # Draw grid background lightly for atmosphere
        for x in range(0, self.width, self.grid_size):
            pygame.draw.line(self.screen, (18, 18, 30), (x, 0), (x, self.height))
        for y in range(0, self.height, self.grid_size):
            pygame.draw.line(self.screen, (18, 18, 30), (0, y), (self.width, y))
            
        # Draw pulsing glowing title
        pulse = (math.sin(self.menu_glow_phase) + 1) / 2
        glow_c = (0, int(200 + 55 * pulse), int(100 + 100 * pulse))
        self.draw_text_glowing("NEO SNAKE", self.title_font, self.width // 2, self.height // 3 - 30, (240, 255, 250), glow_c, glow_radius=3)
        
        subtitle_font = pygame.font.SysFont("consolas", 14)
        subtitle_surf = subtitle_font.render("=== RETRO FUTURISTIC ARCADE ===", True, (0, 255, 127))
        self.screen.blit(subtitle_surf, subtitle_surf.get_rect(center=(self.width // 2, self.height // 3 + 30)))
        
        # Draw Menu options
        start_y = self.height // 2 + 40
        for i, option in enumerate(self.menu_options):
            is_selected = i == self.menu_index
            color = (255, 255, 255) if is_selected else (100, 110, 130)
            
            txt = option
            if is_selected:
                txt = f"> {option} <"
                # Glowing selection text
                self.draw_text_glowing(txt, self.menu_font, self.width // 2, start_y + i * 45, (255, 255, 255), (0, 255, 127), glow_radius=1)
            else:
                surf = self.menu_font.render(txt, True, color)
                rect = surf.get_rect(center=(self.width // 2, start_y + i * 45))
                self.screen.blit(surf, rect)
                
        # Draw Footer info
        foot_font = pygame.font.SysFont("consolas", 12)
        foot_surf = foot_font.render("Controls: Arrow Keys to Navigate / Enter to Select", True, (80, 90, 110))
        self.screen.blit(foot_surf, foot_surf.get_rect(center=(self.width // 2, self.height - 30)))
        
        pygame.display.flip()

    def draw_settings(self):
        self.screen.fill((12, 12, 22))
        
        # Glowing Title
        self.draw_text_glowing("SETTINGS", self.title_font, self.width // 2, self.height // 4, (240, 250, 255), (0, 191, 255), glow_radius=3)
        
        # Draw Settings options
        start_y = self.height // 2 - 20
        for i, option in enumerate(self.settings_options):
            is_selected = i == self.settings_index
            color = (255, 255, 255) if is_selected else (100, 110, 130)
            
            # Build option value string
            if option == "DIFFICULTY":
                txt = f"DIFFICULTY: {self.DIFFICULTIES[self.difficulty_index][0]}"
            elif option == "SOUND":
                status = "MUTED" if self.sound_mgr.muted else "ON"
                txt = f"SOUND: {status}"
            else:
                txt = option
                
            if is_selected:
                txt = f"< {txt} >" if option != "BACK" else f"> {txt} <"
                self.draw_text_glowing(txt, self.menu_font, self.width // 2, start_y + i * 50, (255, 255, 255), (0, 191, 255), glow_radius=1)
            else:
                surf = self.menu_font.render(txt, True, color)
                rect = surf.get_rect(center=(self.width // 2, start_y + i * 50))
                self.screen.blit(surf, rect)
                
        # Footer
        foot_font = pygame.font.SysFont("consolas", 12)
        foot_surf = foot_font.render("Left/Right arrows to change values / Enter to go back", True, (80, 90, 110))
        self.screen.blit(foot_surf, foot_surf.get_rect(center=(self.width // 2, self.height - 30)))
        
        pygame.display.flip()

    def draw_gameplay(self):
        # Draw background and grid lines
        self.draw_background()
        
        # Draw gameplay status bar
        self.draw_status_bar()
        
        # Create game screen translation surface (to shift coordinates by top status bar offset)
        game_surf = pygame.Surface((self.width, self.height - self.top_bar_height), pygame.SRCALPHA)
        
        # Draw components relative to game_surf coordinates
        self.food.draw(game_surf)
        self.golden_food.draw(game_surf)
        self.snake.draw(game_surf)
        
        # Blit game surface onto main screen below top status bar
        self.screen.blit(game_surf, (0, self.top_bar_height))
        
        # Particles are drawn directly on screen (using offset pixel coords)
        self.particles.draw(self.screen)
        
        pygame.display.flip()

    def draw_pause(self):
        # Draw transparent overlay over the existing gameplay screen
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((8, 8, 18, 160)) # Dark tint with transparency
        self.screen.blit(overlay, (0, 0))
        
        # Pulse pause glow
        pulse = (math.sin(pygame.time.get_ticks() * 0.005) + 1) / 2
        glow_c = (255, int(150 + pulse * 105), 0)
        
        self.draw_text_glowing("PAUSED", self.large_ui_font, self.width // 2, self.height // 2 - 40, (255, 230, 200), glow_c, glow_radius=2)
        
        desc_surf = self.ui_font.render("Press ESC/SPACE to Resume", True, (180, 190, 210))
        self.screen.blit(desc_surf, desc_surf.get_rect(center=(self.width // 2, self.height // 2 + 10)))
        
        quit_surf = self.ui_font.render("Press Q to Quit to Menu", True, (120, 130, 150))
        self.screen.blit(quit_surf, quit_surf.get_rect(center=(self.width // 2, self.height // 2 + 45)))
        
        pygame.display.flip()

    def draw_gameover(self):
        # Red transparent overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((30, 0, 10, 180))  # Dark red overlay
        self.screen.blit(overlay, (0, 0))
        
        pulse = (math.sin(pygame.time.get_ticks() * 0.007) + 1) / 2
        glow_c = (255, int(pulse * 80), int(pulse * 80)) # Pulsing glowing red
        
        self.draw_text_glowing("GAME OVER", self.large_ui_font, self.width // 2, self.height // 2 - 80, (255, 210, 210), glow_c, glow_radius=3)
        
        # Display scores
        score_surf = self.ui_font.render(f"Final Score: {self.score}", True, (240, 240, 240))
        self.screen.blit(score_surf, score_surf.get_rect(center=(self.width // 2, self.height // 2 - 20)))
        
        high_surf = self.ui_font.render(f"Personal Best: {max(self.score, self.high_score)}", True, (255, 215, 0))
        self.screen.blit(high_surf, high_surf.get_rect(center=(self.width // 2, self.height // 2 + 15)))
        
        # Navigation instructions
        restart_surf = self.ui_font.render("Press ENTER to Restart", True, (0, 255, 127))
        self.screen.blit(restart_surf, restart_surf.get_rect(center=(self.width // 2, self.height // 2 + 70)))
        
        menu_surf = self.ui_font.render("Press ESC for Main Menu", True, (150, 160, 180))
        self.screen.blit(menu_surf, menu_surf.get_rect(center=(self.width // 2, self.height // 2 + 105)))
        
        pygame.display.flip()


if __name__ == "__main__":
    game = Game()
    game.run()
