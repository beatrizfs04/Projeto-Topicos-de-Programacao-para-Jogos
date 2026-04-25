import pygame
from resources import Resources
from service_locator import ServiceLocator

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height):
        super().__init__()
        
        try:
            cfg = ServiceLocator.get_service("config")
            path = cfg.get("Path.platform")
            
            if path:
                original = Resources.get_sprite(path)
                self.image = pygame.transform.scale(original, (width, height))
            else:
                raise ValueError("No platform path")
        except:
            self.image = pygame.Surface((width, height))
            self.image.fill((0, 255, 0)) 
            
        self.rect = self.image.get_rect(topleft=(x, y))

    def update(self):
        pass