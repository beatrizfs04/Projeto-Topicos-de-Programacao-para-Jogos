import pygame
from resources import Resources

class Parallax:
    def __init__(self, image_path, speed_factor, screen_height):
        self.image = Resources.get_sprite(image_path)

        self.width = self.image.get_width()
        self.height = screen_height
        self.speed_factor = speed_factor
        self.scroll_x = 0

    def update(self, velocity_x):
        self.scroll_x -= velocity_x * self.speed_factor
        
        if self.scroll_x <= -self.width:
            self.scroll_x = 0
        elif self.scroll_x >= self.width:
            self.scroll_x = 0

    def draw(self, surface):
        surface.blit(self.image, (self.scroll_x, 0))
        
        if self.scroll_x < 0:
            surface.blit(self.image, (self.scroll_x + self.width, 0))
        elif self.scroll_x > 0:
            surface.blit(self.image, (self.scroll_x - self.width, 0))

class Background:
    def __init__(self, cfg, screen_height, path):
        path = cfg.get(path)
        self.layer = None
        
        speed = cfg.get("Multipliers.background_speed")
                
        layer = Parallax(path, speed, screen_height)
        self.layer = layer

    def update(self, velocity_x):
            self.layer.update(velocity_x)

    def draw(self, surface):
            surface.fill((135, 206, 235))
            self.layer.draw(surface)