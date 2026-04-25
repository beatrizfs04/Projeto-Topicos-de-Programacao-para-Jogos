import pygame
from service_locator import ServiceLocator
from resources import Resources
from event_system import (
    EventQueue, 
    GameOverEvent
)

class AudioManager:
    def __init__(self):
        self.event_queue = ServiceLocator.get_service("event_queue")
        self.cfg = ServiceLocator.get_service("config")
        self.music = pygame.mixer.music
        self.event_queue.add_listener(GameOverEvent, self.on_game_over)
        
        try:
            pygame.mixer.init()
            self.music_volume = self.cfg.get("Multipliers.music_volume")
        except Exception:
            print("Audio Init Failed")

    def play_music(self, bgm_key="level_theme"):
        path = self.cfg.get(f"Path.Music.{bgm_key}")
        if path:
            self.music.load(Resources.full_path(path))
            self.music.play(-1)

    def on_game_over(self, event: GameOverEvent):
        self.music.stop()