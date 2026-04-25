import pygame
from game_manager import GameManager
from confi_obj import *

def main():
    pygame.init()
    cfg = ConfObj("cfg.json")
    screen_width = cfg.get("Screen.width")
    screen_height = cfg.get("Screen.height")
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Mario clone")
    
    game = GameManager(screen, cfg)

    game.run_game()

if __name__ == "__main__":
    main()