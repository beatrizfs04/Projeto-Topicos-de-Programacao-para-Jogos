import pygame
import sys
import random 
from confi_obj import *
from command import InputHandler
from player import Player
from enemy import Enemy

from spawner import Spawner
from level_builder import LevelBuilder
from key_pickup import Key
from health_pickup import Heart
from coin_pickup import Coin
from bullet import Bullet
from event_system import (
    EventQueue, 
    ScoreUpdatedEvent, 
    GamePausedEvent, 
    PlayerShootsEvent, 
    EnemyDiedEvent,
    KeyCollectedEvent,
    HealthChangedEvent,
    GameOverEvent
)
from ui_manager import UIManager
from physics import Physics
from parallax_background import Background
from service_locator import ServiceLocator
from audio_manager import AudioManager

STATE_MAIN_MENU = "MAIN_MENU"
STATE_PLAYING = "PLAYING"
STATE_PAUSED = "PAUSED"
STATE_GAME_OVER = "GAME_OVER"

class GameManager:
    __instance = None

    @staticmethod
    def get_instance(screen=None, cfg=None):
        if GameManager.__instance is None:
            if screen is None or cfg is None:
                raise ValueError("Screen and cfg are required.")
            GameManager(screen, cfg)
        return GameManager.__instance

    def __init__(self, screen, cfg):
        if GameManager.__instance is not None:
            raise Exception("Singleton!")
        GameManager.__instance = self

        self.screen = screen
        self.cfg = cfg
        self.clock = pygame.time.Clock()
        
        self.current_state = STATE_MAIN_MENU
        self.game_over = False 
        
        self.score = 0
        self.keys_collected = 0
        self.current_level_index = 0
        self.levels = cfg.get("Path.levels") or ["resources/levels/1.png"]

        self.screen_width = cfg.get("Screen.width")
        self.screen_height = cfg.get("Screen.height")

        self.event_queue = EventQueue.get_instance()
        self.ui_manager = UIManager.get_instance(self.screen_width, self.screen_height)
        self.input_handler = InputHandler()
        self.spawner = Spawner()
        self.background = Background(cfg, self.screen_height, "Path.backgrounds")
        
        ServiceLocator.register_service("event_queue", self.event_queue)
        ServiceLocator.register_service("ui_manager", self.ui_manager)
        ServiceLocator.register_service("input_handler", self.input_handler)
        ServiceLocator.register_service("spawner", self.spawner)
        ServiceLocator.register_service("config", self.cfg)
        ServiceLocator.register_service("game_manager", self)

        self.audio_manager = AudioManager()
        ServiceLocator.register_service("audio_manager", self.audio_manager)

        self.event_queue.add_listener(PlayerShootsEvent, self.on_player_shoot)
        self.event_queue.add_listener(EnemyDiedEvent, self.on_enemy_died)
        self.event_queue.add_listener(GameOverEvent, self.on_game_over_event)

        self.all_sprites = pygame.sprite.Group()
        self.player_object = pygame.sprite.GroupSingle()
        self.enemy_object = pygame.sprite.Group()
        self.pickup_objects = pygame.sprite.Group()
        self.walls = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.doors = pygame.sprite.Group()

    def on_game_over_event(self, event: GameOverEvent):
        if event.is_game_over:
            self.current_state = STATE_GAME_OVER

    def start_game(self):
        self.current_state = STATE_PLAYING
        self.audio_manager.play_music("background")
        self.reset_game_level()

    def reset_game_level(self):
        self.score = 0
        self.keys_collected = 0
        self.ui_manager.reset()
        self.event_queue.post(ScoreUpdatedEvent(0))
        self.event_queue.post(HealthChangedEvent(100)) 
        self.setup_level()

    def setup_level(self):
        self.walls.empty()
        self.doors.empty()
        self.pickup_objects.empty()
        self.enemy_object.empty()
        self.player_object.empty()
        self.all_sprites.empty()
        self.bullets.empty()

        self.spawner.register_prototype("key", Key())
        self.spawner.register_prototype("heart", Heart())
        self.spawner.register_prototype("coin", Coin())
        self.spawner.register_prototype("bullet", Bullet())

        try:
            map_path = self.levels[self.current_level_index]
        except IndexError:
            map_path = self.levels[0]
            
        print(f"[GameManager] Loading Map: {map_path}")
        
        builder = LevelBuilder(map_path, tile_size=20, cfg=self.cfg)
                
        results = builder.build_level()
        level_sprites, doors, key_pos, enemy_pos, health_pos, player_start = results
        
        self.walls.add(level_sprites)
        self.all_sprites.add(level_sprites)
        self.doors.add(doors)
        self.all_sprites.add(doors)

        for pos in key_pos:
            key = self.spawner.spawn("key", pos + pygame.Vector2(2, 2))
            self.pickup_objects.add(key)
            self.all_sprites.add(key)

        for pos in enemy_pos:
            enemy = Enemy(pos)
            self.enemy_object.add(enemy)
            self.all_sprites.add(enemy)

        for pos in health_pos:
            heart = self.spawner.spawn("heart", pos + pygame.Vector2(2, 2))
            self.pickup_objects.add(heart)
            self.all_sprites.add(heart)

        self.controlled_player = Player(player_start)
        ServiceLocator.register_service("player", self.controlled_player)
        self.player_object.add(self.controlled_player)
        self.all_sprites.add(self.controlled_player)

    def on_player_shoot(self, event: PlayerShootsEvent):
        bullet = self.spawner.spawn("bullet", event.pos)
        bullet.set_owner("player")
        bullet.set_direction(event.direction)
        self.bullets.add(bullet)
        self.all_sprites.add(bullet)

    def add_enemy_bullet(self, bullet):
        self.bullets.add(bullet)
        self.all_sprites.add(bullet)

    def on_enemy_died(self, event: EnemyDiedEvent):
        self.score += 50
        self.event_queue.post(ScoreUpdatedEvent(self.score))
        
        spawn_pos = pygame.Vector2(event.pos)
        
        coin = self.spawner.spawn("coin", spawn_pos)
        self.pickup_objects.add(coin)
        self.all_sprites.add(coin)

        if random.random() < 0.3:
            heart = self.spawner.spawn("heart", spawn_pos + pygame.Vector2(10, -10))
            self.pickup_objects.add(heart)
            self.all_sprites.add(heart)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game_over = True
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: 
                    pos = pygame.mouse.get_pos()
                    
                    if self.current_state == STATE_MAIN_MENU:
                        action = self.ui_manager.handle_main_menu_click(pos)
                        if action == "PLAY":
                            self.start_game()
                        elif action == "QUIT":
                            self.game_over = True
                            
                    elif self.current_state == STATE_PAUSED:
                        action = self.ui_manager.handle_pause_menu_click(pos)
                        if action == "RESET":
                            self.reset_game_level()
                            self.current_state = STATE_PLAYING
                            self.event_queue.post(GamePausedEvent(False))
                        elif action == "MAIN_MENU":
                            self.current_state = STATE_MAIN_MENU
                            self.event_queue.post(GamePausedEvent(False))

                    elif self.current_state == STATE_GAME_OVER:
                        action = self.ui_manager.handle_game_over_click(pos)
                        if action == "RESET":
                            self.reset_game_level()
                            self.current_state = STATE_PLAYING
                        elif action == "MAIN_MENU":
                            self.current_state = STATE_MAIN_MENU
                            self.ui_manager.reset()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    if self.current_state == STATE_PLAYING:
                        self.current_state = STATE_PAUSED
                        self.event_queue.post(GamePausedEvent(True))
                    elif self.current_state == STATE_PAUSED:
                        self.current_state = STATE_PLAYING
                        self.event_queue.post(GamePausedEvent(False))

    def update_game_state(self):
        self.event_queue.process()

        if self.current_state != STATE_PLAYING:
            return

        if not self.controlled_player:
            return

        if self.controlled_player.wall_jump_timer == 0:
            self.controlled_player.vel.x = 0
            
        commands = self.input_handler.handle_input()
        for command in commands:
            command.execute(self.controlled_player)

        self.background.update(self.controlled_player.vel.x)

        self.controlled_player.apply_gravity()
        self.apply_physics(self.controlled_player)
        self.controlled_player.update([]) 

        self.enemy_object.update(self.walls) 
        self.bullets.update()
        self.pickup_objects.update()

        self.handle_bullet_collisions()
        self.handle_pickup_collisions()
        
        if self.keys_collected > 0:
            for door in self.doors:
                if Physics.check_collision(self.controlled_player.rect, door.rect):
                    print(f"[GameManager] Key used! Entering Level {self.current_level_index + 2}...")
                    self.load_next_level()
                    break

        if self.controlled_player.rect.top > self.screen_height:
             self.controlled_player.take_damage(9999)

    def apply_physics(self, entity):
        entity.wall_contact = 0 
        
        entity.rect.x += entity.vel.x
        for wall in self.walls:
            if Physics.check_collision(entity.rect, wall.rect):
                if entity.vel.x > 0: 
                    entity.rect.right = wall.rect.left
                    entity.wall_contact = 1
                elif entity.vel.x < 0: 
                    entity.rect.left = wall.rect.right
                    entity.wall_contact = -1
        
        entity.rect.y += entity.vel.y
        entity.on_ground = False 
        for wall in self.walls:
            if Physics.check_collision(entity.rect, wall.rect):
                if entity.vel.y > 0:
                    entity.rect.bottom = wall.rect.top
                    entity.vel.y = 0
                    entity.on_ground = True
                elif entity.vel.y < 0:
                    entity.rect.top = wall.rect.bottom
                    entity.vel.y = 0

    def handle_bullet_collisions(self):
        for bullet in list(self.bullets):
            if (bullet.rect.right < 0 or bullet.rect.left > self.screen_width or bullet.rect.bottom < 0 or bullet.rect.top > self.screen_height):
                bullet.kill(); continue
            
            hit = False
            for wall in self.walls:
                if Physics.check_collision(bullet.rect, wall.rect):
                    bullet.kill(); hit=True; break
            if hit: continue
            
            if bullet.owner == "player":
                for enemy in list(self.enemy_object):
                    if Physics.check_collision(bullet.rect, enemy.rect):
                        if enemy.take_damage(bullet.damage):
                            enemy.kill()
                            self.event_queue.post(EnemyDiedEvent(enemy.rect.center))
                        bullet.kill(); break
            elif bullet.owner == "enemy":
                if Physics.check_collision(bullet.rect, self.controlled_player.rect):
                    self.controlled_player.take_damage(10); bullet.kill()

    def handle_pickup_collisions(self):
        for pickup in list(self.pickup_objects):
            if Physics.check_collision(self.controlled_player.rect, pickup.rect):
                if isinstance(pickup, Heart): 
                    self.controlled_player.heal(25)
                elif isinstance(pickup, Coin): 
                    self.score += 10
                    self.event_queue.post(ScoreUpdatedEvent(self.score))
                elif isinstance(pickup, Key):
                    self.keys_collected += 1
                    self.event_queue.post(KeyCollectedEvent(self.keys_collected))
                
                pickup.kill()

    def load_next_level(self):
        self.current_level_index += 1
        
        if self.current_level_index >= len(self.levels):
            print("YOU WIN! ALL LEVELS COMPLETE.")
            self.current_state = STATE_MAIN_MENU 
            self.ui_manager.reset()
            self.current_level_index = 0
        else:
            self.setup_level()
            
            self.keys_collected = 0 
            self.event_queue.post(KeyCollectedEvent(self.keys_collected))

    def draw_elements(self):
        if self.current_state == STATE_MAIN_MENU:
            self.ui_manager.draw_main_menu(self.screen)
        else:
            self.background.draw(self.screen)
            self.walls.draw(self.screen)
            self.doors.draw(self.screen)
            self.pickup_objects.draw(self.screen)
            self.enemy_object.draw(self.screen)
            self.bullets.draw(self.screen)
            self.player_object.draw(self.screen)
            self.ui_manager.draw(self.screen)

        pygame.display.flip()

    def run_game(self):
        while not self.game_over:
            self.handle_events()
            self.update_game_state()
            self.draw_elements()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()