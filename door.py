import pygame
from resources import Resources
from confi_obj import ConfObj

class Door(pygame.sprite.Sprite):
    def __init__(self, pos, cfg: ConfObj):
        super().__init__()
        self.cfg = cfg

        path = cfg.get("Path.door")
        if path:
            self.image = Resources.get_sprite(path)
        else:
            s = pygame.Surface((self.image.width, self.image.height))
            s.fill((255, 255, 0))
            
        self.rect = self.image.get_rect(topleft=pos)