import pygame
from FSM import *
import resources
from event_system import PlayerShootsEvent, HealthChangedEvent, GameOverEvent
from entity import LivingEntity
from service_locator import ServiceLocator


class WallSlide(State):
    def __init__(self):
        super().__init__("WallSlide")

class Player(LivingEntity):
    def __init__(self, pos):
        cfg = ServiceLocator.get_service("config")
        
        max_hp = cfg.get("Player.health") or 100
        super().__init__(max_hp)

        self.width = cfg.get("Player.width")
        self.height = cfg.get("Player.height")
        self.color = cfg.get("Player.color") or (255, 0, 0)
        self.facing_right = True

        self.coyote_time = cfg.get("Player.coyote_time") or 100
        self.max_jumps = cfg.get("Player.max_jumps") or 2
        self.last_ground_time = 0
        self.jump_count = 0

        self.snd_shoot = resources.Resources.load_sound(cfg.get("Path.Sounds.atk"))
        self.snd_jump = resources.Resources.load_sound(cfg.get("Path.Sounds.jump"))

        self.anim_paths = cfg.get("Path.player_anims")[0]
        self.animations = self.load_animations()
        self.current_frames = self.animations["Idle"]
        self.animations["WallSlide"] = self.animations["Idle"]
        self.anim_index = 0
        self.frame_speed = 0.65
        self.image = self.current_frames[int(self.anim_index)]
        self.rect = self.image.get_rect(topleft=pos)

        self.vel = pygame.Vector2(0, 0)
        self.speed = 5
        self.gravity = 0.8
        self.jump_strength = 15
        self.on_ground = False 

        self.last_shot_time = 0
        self.shoot_cooldown = 400 
        self.wall_contact = 0
        self.wall_jump_timer = 0
        self.has_wall_jumped = False
        
        self.fsm = FSM(
            states=[Idle(), Walk(), Jump(), Dead()],
            transitions={
                "move": Transition(Idle(), Walk()),
                "jump": Transition(Idle(), Jump()),
                "jump_walk": Transition(Walk(), Jump()),
                "stop": Transition(Walk(), Idle()),
                "land_idle": Transition(Jump(), Idle()),
                "land_walk": Transition(Jump(), Walk()),
                "die": Transition(Idle(), Dead()),
                "wall_slide": Transition(Jump(), WallSlide()),
                "wall_jump": Transition(WallSlide(), Jump()),
                "slide_stop": Transition(WallSlide(), Idle()),
            },
        )

    def take_damage(self, amount):
        is_dead = super().take_damage(amount)
        ServiceLocator.get_service("event_queue").post(HealthChangedEvent(self.current_health))
        if is_dead:
            self.fsm.update("die", self)
            print("Player died! Sending GameOverEvent...")
            ServiceLocator.get_service("event_queue").post(GameOverEvent(True))
        return is_dead

    def heal(self, amount):
        super().heal(amount)
        ServiceLocator.get_service("event_queue").post(HealthChangedEvent(self.current_health))

    def load_animations(self):
        animations = {}
        animations["Idle"] = resources.Resources.get_sliced_sprite(
            self.anim_paths["idle"], frame_width=32, frame_height=32, num_frames=11
        )
        animations["Walk"] = resources.Resources.get_sliced_sprite(
            self.anim_paths["Walk"], frame_width=32, frame_height=32, num_frames=12
        )
        animations["Jump"] = resources.Resources.get_sliced_sprite(
            self.anim_paths["jump"], frame_width=32, frame_height=32, num_frames=1
        )
        animations["Dead"] = resources.Resources.get_sliced_sprite(
            self.anim_paths["dead"], frame_width=32, frame_height=32, num_frames=7
        )
        return animations

    def update(self, keys=None): 
        if self.wall_jump_timer > 0:
            self.wall_jump_timer -= 1
        current_time = pygame.time.get_ticks()
     
        if self.on_ground:
            self.last_ground_time = current_time
            self.jump_count = 0
            if self.vel.x != 0:
                self.fsm.update("move", self)
            else:
                self.fsm.update("stop", self)
        else:
            if self.wall_contact != 0 and self.vel.y > 0:
                self.fsm.update("wall_slide", self)
                self.facing_right = (self.wall_contact == -1) 
            elif self.fsm.current.name == "WallSlide" and self.wall_contact == 0:
                self.fsm.update("wall_jump", self)

        self.update_animation()

        self.update_animation()

    def apply_gravity(self):
        if self.wall_contact != 0 and self.vel.y > 0:
            self.vel.y += 0.2
            if self.vel.y > 3: self.vel.y = 3
        else:
            self.vel.y += self.gravity

    def left(self):
        if self.wall_jump_timer > 0: return 
        
        self.vel.x = -self.speed
        self.facing_right = False

    def right(self):
        if self.wall_jump_timer > 0: return 

        self.vel.x = self.speed
        self.facing_right = True

    def up(self):
        current_time = pygame.time.get_ticks()
        can_coyote_jump = (current_time - self.last_ground_time < self.coyote_time) and self.jump_count == 0

        jumped = False

        if self.on_ground or can_coyote_jump:
            self.perform_jump()
            self.last_ground_time = 0
            jumped = True
            
        elif self.wall_contact != 0 and not self.has_wall_jumped:
            self.vel.y = -self.jump_strength 
            
            kick_force = 1.5 
            self.vel.x = -self.wall_contact * self.speed * kick_force
            
            self.wall_jump_timer = 15 
            
            self.jump_count = 1 
            self.fsm.update("wall_jump", self)
            self.has_wall_jumped = True
            jumped = True

        elif self.jump_count < self.max_jumps:
            self.perform_jump()
            jumped = True
        
        if jumped and self.snd_jump:
            self.snd_jump.play()

    def perform_jump(self):
        self.vel.y = -self.jump_strength
        self.on_ground = False
        self.jump_count += 1
        
        if self.fsm.current.name == "Walk":
            self.fsm.update("jump_walk", self)
        else:
            self.fsm.update("jump", self)

    def update_animation(self):
        state_name = self.fsm.current.name
        frames = self.animations.get(state_name, self.animations["Idle"])
        
        self.anim_index += self.frame_speed
        if self.anim_index >= len(frames):
            self.anim_index = 0

        frame = frames[int(self.anim_index)]
        if not self.facing_right:
            frame = pygame.transform.flip(frame, True, False)
        self.image = frame

    def down(self):
        pass 

    def shoot(self):
        current_time = pygame.time.get_ticks()



        if current_time - self.last_shot_time > self.shoot_cooldown:
            if self.snd_shoot:
                self.snd_shoot.play()
            self.last_shot_time = current_time
            direction = 1 if self.facing_right else -1
            ServiceLocator.get_service("event_queue").post(PlayerShootsEvent(self.rect.center, direction))