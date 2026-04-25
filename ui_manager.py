import pygame
from event_system import (
    EventQueue, 
    ScoreUpdatedEvent, 
    HealthChangedEvent,
    GamePausedEvent,
    GameOverEvent,
    KeyCollectedEvent
)

class UIManager:
    _instance = None

    @staticmethod
    def get_instance(screen_width=None, screen_height=None):
        if UIManager._instance is None:
            if screen_width is None or screen_height is None:
                raise ValueError("Dimensions required.")
            UIManager._instance = UIManager(screen_width, screen_height)
        return UIManager._instance

    def __init__(self, screen_width, screen_height):
        if UIManager._instance is not None:
            raise Exception("Singleton!")
        
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        self.current_score = 0
        self.current_health = 100 
        self.current_keys = 0
        
        self.is_paused = False
        self.is_game_over = False

        try:
            self.font = pygame.font.Font(None, 36)
            self.title_font = pygame.font.Font(None, 74)
        except Exception:
            self.font = pygame.font.SysFont('Arial', 24)
            self.title_font = pygame.font.SysFont('Arial', 48)

        center_x = self.screen_width // 2
        
        self.btn_play = pygame.Rect(0, 0, 200, 50)
        self.btn_play.center = (center_x, 250)
        
        self.btn_quit_game = pygame.Rect(0, 0, 200, 50)
        self.btn_quit_game.center = (center_x, 320)

        self.btn_reset = pygame.Rect(0, 0, 200, 50)
        self.btn_reset.center = (center_x, 250)

        self.btn_to_main = pygame.Rect(0, 0, 200, 50)
        self.btn_to_main.center = (center_x, 320)

        self.event_queue = EventQueue.get_instance()
        self.event_queue.add_listener(ScoreUpdatedEvent, self.on_score_updated)
        self.event_queue.add_listener(HealthChangedEvent, self.on_health_changed)
        self.event_queue.add_listener(GamePausedEvent, self.on_game_paused)
        self.event_queue.add_listener(GameOverEvent, self.on_game_over)
        self.event_queue.add_listener(KeyCollectedEvent, self.on_key_collected)

    def on_score_updated(self, event: ScoreUpdatedEvent):
        self.current_score = event.score

    def on_health_changed(self, event: HealthChangedEvent):
        self.current_health = event.health

    def on_key_collected(self, event: KeyCollectedEvent):
        self.current_keys = event.total_keys

    def on_game_paused(self, event: GamePausedEvent):
        self.is_paused = event.is_paused
    
    def on_game_over(self, event: GameOverEvent):
        self.is_game_over = event.is_game_over
        
    def reset(self):
        self.current_score = 0
        self.current_health = 100
        self.current_keys = 0
        self.is_paused = False
        self.is_game_over = False

    def handle_main_menu_click(self, pos):
        if self.btn_play.collidepoint(pos): return "PLAY"
        if self.btn_quit_game.collidepoint(pos): return "QUIT"
        return None

    def handle_pause_menu_click(self, pos):
        if self.btn_reset.collidepoint(pos): return "RESET"
        if self.btn_to_main.collidepoint(pos): return "MAIN_MENU"
        return None
    
    def handle_game_over_click(self, pos):
        if self.btn_reset.collidepoint(pos): return "RESET"
        if self.btn_to_main.collidepoint(pos): return "MAIN_MENU"
        return None

    def draw_button(self, screen, rect, text, hover_pos):
        color = (100, 100, 100)
        if rect.collidepoint(hover_pos):
            color = (150, 150, 150)
        
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, (255, 255, 255), rect, 2)
        
        text_surf = self.font.render(text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=rect.center)
        screen.blit(text_surf, text_rect)

    def draw_main_menu(self, screen):
        screen.fill((30, 30, 30))
        title = self.title_font.render("GAME TITLE", True, (255, 215, 0))
        rect = title.get_rect(center=(self.screen_width // 2, 100))
        screen.blit(title, rect)

        mx, my = pygame.mouse.get_pos()
        self.draw_button(screen, self.btn_play, "Play Game", (mx, my))
        self.draw_button(screen, self.btn_quit_game, "Quit", (mx, my))

    def draw_pause_menu(self, screen):
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        title = self.title_font.render("PAUSED", True, (255, 255, 255))
        rect = title.get_rect(center=(self.screen_width // 2, 100))
        screen.blit(title, rect)

        mx, my = pygame.mouse.get_pos()
        self.draw_button(screen, self.btn_reset, "Reset Level", (mx, my))
        self.draw_button(screen, self.btn_to_main, "Main Menu", (mx, my))

    def draw_game_over_menu(self, screen):
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(180)
        overlay.fill((50, 0, 0)) 
        screen.blit(overlay, (0, 0))

        title = self.title_font.render("GAME OVER", True, (255, 0, 0))
        rect = title.get_rect(center=(self.screen_width // 2, 100))
        screen.blit(title, rect)

        mx, my = pygame.mouse.get_pos()
        self.draw_button(screen, self.btn_reset, "Try Again", (mx, my))
        self.draw_button(screen, self.btn_to_main, "Main Menu", (mx, my))

    def draw(self, screen):
        score_text = self.font.render(f"Score: {self.current_score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))
        health_text = self.font.render(f"Health: {self.current_health}", True, (255, 100, 100))
        screen.blit(health_text, (10, 40))
        key_text = self.font.render(f"Keys: {self.current_keys}", True, (255, 215, 0))
        screen.blit(key_text, (10, 70))

        if self.is_game_over:
            self.draw_game_over_menu(screen)
        elif self.is_paused:
            self.draw_pause_menu(screen)