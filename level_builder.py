import pygame
from platforms import Platform 
from door import Door
from service_locator import ServiceLocator

class LevelBuilder:
    def __init__(self, map_path, tile_size, cfg):
        self.map_path = map_path
        self.tile_size = tile_size
        self.cfg = cfg
        
        raw_colors = cfg.get("ColorKey") or {}
        self.color_key = {tuple(v): k for k, v in raw_colors.items()}

    def build_level(self):
        level_sprites = pygame.sprite.Group()
        doors = pygame.sprite.Group()
        key_pos, enemy_pos, health_pos = [], [], []
        player_start = pygame.Vector2(100, 100)

        print(f"[LevelBuilder] Parsing: {self.map_path}")

        try:
            level_map = pygame.image.load(self.map_path).convert()
            width, height = level_map.get_size()

            for y in range(height):
                for x in range(width):
                    pixel_color = tuple(level_map.get_at((x, y)))[:3]

                    if pixel_color in self.color_key:
                        obj_type = self.color_key[pixel_color]
                        world_x = x * self.tile_size
                        world_y = y * self.tile_size
                        pos = pygame.Vector2(world_x, world_y)

                        if obj_type in ['wall', 'platform']:
                            p = Platform(world_x, world_y, self.tile_size, self.tile_size)
                            level_sprites.add(p)
                        elif obj_type == 'door':
                            doors.add(Door(pos, self.cfg))
                        elif obj_type == 'player_spawn':
                            player_start = pos
                        elif obj_type == 'key':
                            key_pos.append(pos)
                        elif obj_type == 'enemy':
                            enemy_pos.append(pos)
                        elif obj_type == 'health':
                            health_pos.append(pos)

        except Exception as e:
            print(f"[LevelBuilder] Critical Error: {e}")

        print(f"[LevelBuilder] Created {len(level_sprites)} platforms.")
        return level_sprites, doors, key_pos, enemy_pos, health_pos, player_start