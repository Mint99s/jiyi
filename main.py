#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
记忆宫殿解谜游戏 - Memory Palace Puzzle Game
主入口文件
"""

import pygame
import sys
from pathlib import Path
from game_engine import GameEngine
from resource_manager import ResourceManager
from state_manager import StateManager
from config import GameConfig


def main():
    """主游戏入口"""
    pygame.init()
    pygame.mixer.init()
    pygame.font.init()
    
    config = GameConfig()
    screen = pygame.display.set_mode(config.SCREEN_SIZE)
    pygame.display.set_caption(config.GAME_TITLE)
    clock = pygame.time.Clock()
    
    resource_manager = ResourceManager()
    resource_manager.load_resources()
    
    game_engine = GameEngine(screen, config, resource_manager)
    state_manager = StateManager(game_engine)
    
    game_engine.set_state_manager(state_manager)
    state_manager.set_state('title')
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            game_engine.handle_event(event)
        
        game_engine.update()
        game_engine.render()
        
        pygame.display.flip()
        clock.tick(config.FPS)
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
