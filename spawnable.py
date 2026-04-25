import pygame

class Spawnable(pygame.sprite.Sprite):

    def __init__(self):
        super().__init__()
        self.image = None
        self.rect = None

    def clone(self) -> 'Spawnable':
        raise NotImplementedError