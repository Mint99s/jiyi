#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏配置文件
"""

import pygame


class GameConfig:
    """游戏配置类"""
    
    SCREEN_WIDTH = 1200
    SCREEN_HEIGHT = 800
    SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
    FPS = 60
    GAME_TITLE = "记忆宫殿 - Memory Palace"
    
    ROOM_BACKGROUND_COLORS = {
        'entry': (230, 230, 250),
        'library': (245, 222, 179),
        'garden': (144, 238, 144),
        'hall': (255, 248, 220),
        'secret': (72, 61, 139),
        'final': (255, 215, 0)
    }
    
    COLORS = {
        'white': (255, 255, 255),
        'black': (0, 0, 0),
        'red': (255, 0, 0),
        'green': (0, 255, 0),
        'blue': (0, 0, 255),
        'yellow': (255, 255, 0),
        'purple': (128, 0, 128),
        'orange': (255, 165, 0),
        'pink': (255, 192, 203),
        'gray': (128, 128, 128),
        'light_gray': (200, 200, 200),
        'dark_gray': (64, 64, 64),
        'gold': (255, 215, 0),
        'brown': (139, 69, 19),
        'cyan': (0, 255, 255),
        'magenta': (255, 0, 255)
    }
    
    FONT_SIZES = {
        'title': 72,
        'subtitle': 36,
        'large': 48,
        'medium': 32,
        'small': 24,
        'tiny': 18
    }
    
    def __init__(self):
        self.fonts = {}
        self._load_fonts()
    
    def _load_fonts(self):
        """加载字体"""
        font_names = ['simhei', 'simkai', 'simfang', 'simsun', 'microsoftyaheimicrosoftyaheiui', 'microsoftyaheiuilight']
        for size_name, size in self.FONT_SIZES.items():
            for font_name in font_names:
                try:
                    self.fonts[size_name] = pygame.font.SysFont(font_name, size)
                    break
                except:
                    continue
            if size_name not in self.fonts:
                self.fonts[size_name] = pygame.font.Font(None, size)
