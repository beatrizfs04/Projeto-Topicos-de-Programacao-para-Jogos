import pygame
import sys
import os

class Resources:

    @staticmethod
    def get_sprite(relative_path):
        return pygame.image.load(Resources.full_path(relative_path)).convert_alpha()
    
    @staticmethod
    def full_path(relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)
    

    @staticmethod
    def get_sliced_sprite(path, frame_width, frame_height, num_frames):
        sheet = pygame.image.load(Resources.full_path(path)).convert_alpha()
        frames = []
        for i in range(num_frames):
            frame = sheet.subsurface(pygame.Rect(i * frame_width, 0, frame_width, frame_height))
            frames.append(frame)
        return frames
    
    @staticmethod
    def load_sound(relative_path):
        full_path = Resources.full_path(relative_path)
        try:
            return pygame.mixer.Sound(full_path)
        except pygame.error as e:
            print(f"[Resources] Error loading sound {relative_path}: {e}")
            return None
        
    @staticmethod
    def load_music(relative_path):
        full_path = Resources.full_path(relative_path)
        try:
            return tuple((pygame.mixer.music, full_path))
        except pygame.error as e:
            print(f"[Resources] Error loading sound {relative_path}: {e}")
            return None
