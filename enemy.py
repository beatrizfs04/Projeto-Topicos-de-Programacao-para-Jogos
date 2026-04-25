import pygame
import resources
from FSM import FSM, State, Transition
from physics import Physics
from entity import LivingEntity
from service_locator import ServiceLocator
from event_system import PlayerShootsEvent


class Patrol(State):
    def __init__(self):
        super().__init__("Patrol")

    def update(self, enemy):
        enemy.vel.x = enemy.speed * enemy.direction
        
        if enemy.can_see_player():
            enemy.fsm.current.exit()
            enemy.fsm.current = enemy.state_attack
            enemy.fsm.current.enter()

class Attack(State):
    def __init__(self):
        super().__init__("Attack")
        self.timer = 0
        self.has_shot = False
        self.shoot_delay = 500
        self.recover_time = 1000

    def enter(self):
        self.timer = pygame.time.get_ticks()
        self.has_shot = False

    def update(self, enemy):
        enemy.vel.x = 0
        
        current_time = pygame.time.get_ticks()
        
        if not self.has_shot:
            if current_time - self.timer > self.shoot_delay:
                enemy.shoot()
                self.has_shot = True
        
        else:
            if current_time - self.timer > self.recover_time:
                enemy.fsm.current.exit()
                enemy.fsm.current = enemy.state_patrol
                enemy.fsm.current.enter()


class Enemy(LivingEntity):
    def __init__(self, pos, patrol_dist=150):
        cfg = ServiceLocator.get_service("config")
        max_hp = cfg.get("Enemy.health") or 50
        super().__init__(max_hp)
        
        anim_data = cfg.get("Path.enemy1_anims")[0]
        self.animations = {}
        self.animations["Patrol"] = resources.Resources.get_sliced_sprite(anim_data["Walk"], 48, 48, 12)
        self.animations["Attack"] = resources.Resources.get_sliced_sprite(anim_data["attack"], 48, 48, 7)
        
        self.current_frames = self.animations["Patrol"]
        self.image = self.current_frames[0]
        
        self.rect = self.image.get_rect(topleft=pos)

        self.patrol_min_x = pos[0] - patrol_dist
        self.patrol_max_x = pos[0] + patrol_dist
        
        self.vel = pygame.Vector2(2, 0)
        self.speed = 2
        self.gravity = 0.8
        self.direction = 1 
        self.on_ground = False
        self.facing_right = True

        self.state_patrol = Patrol()
        self.state_attack = Attack()

        self.fsm = FSM(
            states=[self.state_patrol, self.state_attack],
            transitions={} 
        )
        
        self.anim_index = 0
        self.anim_speed = 0.4
        
        self.sight_range = 300
        self.sight_height_tolerance = 50

    def update(self, walls): 
        self.fsm.update(None, self)
        
        self.vel.y += self.gravity

        self.rect.x += self.vel.x
        
        for wall in walls:
            if Physics.check_collision(self.rect, wall.rect):
                if self.vel.x > 0: 
                    self.rect.right = wall.rect.left
                elif self.vel.x < 0: 
                    self.rect.left = wall.rect.right
                
                self.reverse()

        if self.rect.right > self.patrol_max_x and self.direction == 1:
            self.rect.right = self.patrol_max_x
            self.reverse()
        
        elif self.rect.left < self.patrol_min_x and self.direction == -1:
            self.rect.left = self.patrol_min_x
            self.reverse()

        self.rect.y += self.vel.y
        self.on_ground = False
        
        for wall in walls:
            if Physics.check_collision(self.rect, wall.rect):
                if self.vel.y > 0: 
                    self.rect.bottom = wall.rect.top
                    self.vel.y = 0
                    self.on_ground = True
                elif self.vel.y < 0: 
                    self.rect.top = wall.rect.bottom
                    self.vel.y = 0

        if self.on_ground and self.vel.x != 0:
            probe_x = self.rect.right if self.direction > 0 else self.rect.left - 5
            probe_y = self.rect.bottom + 2
            
            probe_rect = pygame.Rect(probe_x, probe_y, 5, 5)
            
            ground_ahead = False
            for wall in walls:
                if Physics.check_collision(probe_rect, wall.rect):
                    ground_ahead = True
                    break
            
            if not ground_ahead:
                self.reverse()

        if self.rect.top > 2000:
            self.kill()

        self.animate()

    def reverse(self):
        self.direction *= -1
        self.facing_right = not self.facing_right

    def can_see_player(self):
        try:
            player = ServiceLocator.get_service("player")
        except:
            return False

        dy = abs(player.rect.centery - self.rect.centery)
        if dy > self.sight_height_tolerance:
            return False

        dx = player.rect.centerx - self.rect.centerx
        dist = abs(dx)

        if dist < self.sight_range:
            if self.direction == 1 and dx > 0: return True
            if self.direction == -1 and dx < 0: return True
            
        return False

    def shoot(self):
        spawner = ServiceLocator.get_service("spawner")
        
        spawn_pos = pygame.Vector2(self.rect.center)
        spawn_pos.x += 20 * self.direction 
        
        bullet = spawner.spawn("bullet", spawn_pos)
        bullet.set_owner("enemy")
        bullet.set_direction(self.direction)
        
               
        gm = ServiceLocator.get_service("game_manager")
        gm.add_enemy_bullet(bullet)

    def animate(self):
        state_name = self.fsm.current.name
        frames = self.animations.get(state_name, self.animations["Patrol"])
        
        self.anim_index += self.anim_speed
        if self.anim_index >= len(frames):
            self.anim_index = 0
            
        frame = frames[int(self.anim_index)]
        
        if self.facing_right:
            frame = pygame.transform.flip(frame, True, False)
            
        self.image = frame