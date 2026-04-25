import pygame

class PlayerBody(pygame.sprite.Sprite):
     def __init__(self, pos, image):
        super().__init__()
        self.pos = pygame.Vector2(pos)
        self.image = image
        
        self.rect = self.image.get_rect(center=self.pos)
        
     def update_rect(self):
        self.rect.center = self.pos