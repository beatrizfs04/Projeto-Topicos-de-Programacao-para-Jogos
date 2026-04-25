import pygame
from spawnable import Spawnable
from service_locator import ServiceLocator
import resources

class Bullet(Spawnable):
    def __init__(self):
        super().__init__()
        self.cfg = ServiceLocator.get_service("config")
        self.owner = "player"

        path = self.cfg.get("Path.player_bullet")
        if path:
            self.frames = resources.Resources.get_sliced_sprite(path, 16, 16, 4)
        else:
            s = pygame.Surface((10, 10))
            s.fill((255, 255, 0))
            self.frames = [s]

        self.image = self.frames[0]
        self.rect = self.image.get_rect()
        self.vel = pygame.Vector2(0, 0)
        self.speed = 10
        self.direction = 1 
        self.anim_index = 0
        self.anim_speed = 0.5
        self.damage = self.cfg.get("Bullet.damage") or 25

    def set_owner(self, owner_tag):
        self.owner = owner_tag
        if self.owner == "enemy":
            path = self.cfg.get("Path.enemy_bullet")
            if path:
                img = resources.Resources.get_sprite(path)
                self.frames = [pygame.transform.scale(img, (16, 16))]
            self.speed = 6

    def set_direction(self, direction):
        self.direction = direction
        self.vel.x = self.speed * self.direction

    def update(self):
        self.rect.x += self.vel.x
        self.anim_index += self.anim_speed
        if self.anim_index >= len(self.frames):
            self.anim_index = 0
        self.image = self.frames[int(self.anim_index)]

    def clone(self) -> 'Bullet':
        return Bullet()