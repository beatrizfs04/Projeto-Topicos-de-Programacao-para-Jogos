import pygame

class Command:
    def execute(self, actor):
        raise NotImplementedError
    
    def undo(self, actor):
        pass

class Jump(Command):
    def execute(self, actor):
        actor.up()
    
    def undo(self, actor):
        pass

class Down(Command):
    def execute(self, actor):
        actor.down()
    
    def undo(self, actor):
        pass

class Left(Command):
    def execute(self, actor):
        actor.left()
    
    def undo(self, actor):
        actor.rect.x += actor.speed

class Right(Command):
    def execute(self, actor):
        actor.right()
    
    def undo(self, actor):
        actor.rect.x -= actor.speed

class Shoot(Command):
    def execute(self, actor):
        actor.shoot()

class UseAbility(Command):
    def execute(self, actor):
        actor.use_ability()

class InputHandler:
    def __init__(self):
        pass

    def handle_input(self):
        keys = pygame.key.get_pressed()
        active_commands = []

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            active_commands.append(Left())
        
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            active_commands.append(Right())
            
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            active_commands.append(Down())

        if keys[pygame.K_SPACE]:
            active_commands.append(Jump())

        if keys[pygame.K_z]:
            active_commands.append(Shoot())
            
        if keys[pygame.K_x]:
            active_commands.append(UseAbility())

        return active_commands