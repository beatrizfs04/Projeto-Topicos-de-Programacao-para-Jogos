import pygame
from spawnable import Spawnable
from service_locator import ServiceLocator
from resources import Resources

class Coin(Spawnable):
    def __init__(self):
        super().__init__()
        cfg = ServiceLocator.get_service("config")
        self.width = cfg.get("Pickups.width") or 16
        self.height = cfg.get("Pickups.height") or 16

        path = cfg.get("Path.coin")
        if path:
            self.frames = Resources.get_sliced_sprite(path, 16, 16, 4)
        else:
            s = pygame.Surface((self.width, self.height))
            s.fill((255, 215, 0))
            self.frames = [s]

        self.frames = [pygame.transform.scale(f, (self.width, self.height)) for f in self.frames]
        self.image = self.frames[0]
        self.rect = self.image.get_rect()
        self.anim_index = 0
        self.anim_speed = 0.2

    def update(self):
        self.anim_index += self.anim_speed
        if self.anim_index >= len(self.frames):
            self.anim_index = 0
        self.image = self.frames[int(self.anim_index)]

    def clone(self) -> 'Coin':
        return Coin()