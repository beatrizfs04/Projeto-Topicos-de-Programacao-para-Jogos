import pygame
from spawnable import Spawnable

class Spawner:
    
    def __init__(self):
        self.prototypes = {}

    def register_prototype(self, name: str, prototype: Spawnable):
        if not isinstance(prototype, Spawnable):
            raise ValueError("Prototype must be an instance of Spawnable.")
        self.prototypes[name] = prototype
        print(f"Registered prototype: {name}")

    def spawn(self, name: str, pos: pygame.Vector2) -> Spawnable:

        prototype = self.prototypes.get(name)
        if not prototype:
            raise ValueError(f"No prototype registered with name: {name}")
            
        new_object = prototype.clone()
        new_object.rect.center = pos
                
        return new_object