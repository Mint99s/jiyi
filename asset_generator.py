#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资产生成器模块 - 自动生成所有PNG素材
"""

import pygame
import random
import math
from pathlib import Path
from typing import Dict, Any, Tuple, List
from config import GameConfig


class AssetGenerator:
    """资产生成器类"""
    
    def __init__(self):
        self.config = GameConfig()
        pygame.init()
        pygame.font.init()
        
        self.rooms: Dict[str, Any] = {}
        self.fragments: Dict[str, Any] = {}
        self.doors: Dict[str, Any] = {}
        self.symbols: Dict[str, Any] = {}
        self.clues: Dict[str, Any] = {}
        self.buttons: Dict[str, Any] = {}
        
        self._setup_fonts()
    
    def _setup_fonts(self):
        """设置字体"""
        font_names = ['simhei', 'simkai', 'simfang', 'simsun', 'microsoftyaheimicrosoftyaheiui', 'microsoftyaheiuilight']
        self.fonts = {}
        for size_name, size in self.config.FONT_SIZES.items():
            for font_name in font_names:
                try:
                    self.fonts[size_name] = pygame.font.SysFont(font_name, size)
                    break
                except:
                    continue
            if size_name not in self.fonts:
                self.fonts[size_name] = pygame.font.Font(None, size)
    
    def generate_all_assets(self):
        """生成所有资产"""
        self._generate_rooms()
        self._generate_fragments()
        self._generate_doors()
        self._generate_symbols()
        self._generate_clues()
        self._generate_buttons()
        self._generate_ui_elements()
    
    def _generate_rooms(self):
        """生成房间"""
        rooms_data = {
            'entry': {
                'name': '入口大厅',
                'description': '记忆宫殿的入口，空气中弥漫着古老的气息。',
                'background_color': self.config.ROOM_BACKGROUND_COLORS['entry'],
                'exits': ['hall', 'library'],
                'fragments': ['fragment_1'],
                'puzzles': [],
                'clues': ['clue_entry_1']
            },
            'library': {
                'name': '古老图书馆',
                'description': '堆满书籍的房间，书页泛黄，空气中有淡淡的墨香。',
                'background_color': self.config.ROOM_BACKGROUND_COLORS['library'],
                'exits': ['entry', 'garden'],
                'fragments': ['fragment_2'],
                'puzzles': ['puzzle_sequence_1'],
                'clues': ['clue_library_1', 'clue_library_2']
            },
            'garden': {
                'name': '记忆花园',
                'description': '繁花似锦的花园，但花朵似乎都承载着某种记忆。',
                'background_color': self.config.ROOM_BACKGROUND_COLORS['garden'],
                'exits': ['library', 'hall'],
                'fragments': ['fragment_3'],
                'puzzles': ['puzzle_match_1'],
                'clues': ['clue_garden_1', 'clue_garden_2']
            },
            'hall': {
                'name': '时间长廊',
                'description': '墙上挂满了画像，每幅画都讲述着一个故事。',
                'background_color': self.config.ROOM_BACKGROUND_COLORS['hall'],
                'exits': ['entry', 'garden', 'secret'],
                'fragments': ['fragment_4'],
                'puzzles': ['sound_clue_1'],
                'clues': ['clue_hall_1', 'clue_hall_2']
            },
            'secret': {
                'name': '秘密密室',
                'description': '这里隐藏着最核心的记忆，需要密码才能进入。',
                'background_color': self.config.ROOM_BACKGROUND_COLORS['secret'],
                'exits': ['hall', 'final'],
                'fragments': ['fragment_5'],
                'puzzles': ['password_door_1'],
                'clues': ['clue_secret_1', 'clue_secret_2', 'clue_secret_3']
            },
            'final': {
                'name': '记忆核心',
                'description': '所有记忆汇聚之处，真相即将揭晓。',
                'background_color': self.config.ROOM_BACKGROUND_COLORS['final'],
                'exits': ['secret'],
                'fragments': ['fragment_6'],
                'puzzles': ['puzzle_sequence_final'],
                'clues': ['clue_final_1']
            }
        }
        
        for room_name, room_data in rooms_data.items():
            self._generate_room_image(room_name, room_data)
            self.rooms[room_name] = room_data
    
    def _generate_room_image(self, room_name: str, room_data: Dict[str, Any]):
        """生成房间背景图像"""
        width, height = self.config.SCREEN_SIZE
        surface = pygame.Surface((width, height))
        surface.fill(room_data['background_color'])
        
        self._draw_room_decorations(surface, room_name, room_data)
        
        image_path = f'assets/rooms/{room_name}.png'
        pygame.image.save(surface, image_path)
        room_data['image_path'] = image_path
    
    def _draw_room_decorations(self, surface: pygame.Surface, room_name: str, room_data: Dict[str, Any]):
        """绘制房间装饰"""
        width, height = self.config.SCREEN_SIZE
        
        if room_name == 'entry':
            self._draw_entry_decorations(surface, width, height)
        elif room_name == 'library':
            self._draw_library_decorations(surface, width, height)
        elif room_name == 'garden':
            self._draw_garden_decorations(surface, width, height)
        elif room_name == 'hall':
            self._draw_hall_decorations(surface, width, height)
        elif room_name == 'secret':
            self._draw_secret_decorations(surface, width, height)
        elif room_name == 'final':
            self._draw_final_decorations(surface, width, height)
        
        self._draw_room_name(surface, room_data['name'], width, height)
    
    def _draw_entry_decorations(self, surface: pygame.Surface, width: int, height: int):
        """绘制入口大厅装饰"""
        pygame.draw.rect(surface, (180, 180, 200), (50, 50, width-100, height-100), 5)
        pygame.draw.rect(surface, (160, 160, 180), (80, 80, width-160, height-160), 3)
        
        center_x, center_y = width // 2, height // 2
        pygame.draw.circle(surface, (255, 215, 0), (center_x, center_y), 100, 10)
        
        for i in range(8):
            angle = i * (3.14159 / 4)
            x = center_x + int(120 * math.cos(angle))
            y = center_y + int(120 * math.sin(angle))
            pygame.draw.circle(surface, (255, 255, 220), (x, y), 15)
    
    def _draw_library_decorations(self, surface: pygame.Surface, width: int, height: int):
        """绘制图书馆装饰"""
        for i in range(5):
            pygame.draw.rect(surface, (139, 69, 19), (100 + i * 200, 100, 180, 30))
            pygame.draw.rect(surface, (101, 67, 33), (100 + i * 200, 130, 180, 400))
            
            for j in range(8):
                book_colors = [(178, 34, 34), (0, 100, 0), (0, 0, 139), (148, 0, 211)]
                pygame.draw.rect(surface, book_colors[j % 4], 
                               (110 + i * 200, 140 + j * 50, 20, 45))
                pygame.draw.rect(surface, book_colors[(j + 1) % 4], 
                               (135 + i * 200, 140 + j * 50, 25, 45))
                pygame.draw.rect(surface, book_colors[(j + 2) % 4], 
                               (165 + i * 200, 140 + j * 50, 20, 45))
        
        pygame.draw.rect(surface, (139, 69, 19), (width // 2 - 150, 500, 300, 150))
        pygame.draw.rect(surface, (101, 67, 33), (width // 2 - 150, 500, 300, 10), 5)
    
    def _draw_garden_decorations(self, surface: pygame.Surface, width: int, height: int):
        """绘制花园装饰"""
        pygame.draw.rect(surface, (34, 139, 34), (0, height - 200, width, 200))
        
        for i in range(20):
            x = random.randint(0, width)
            y = random.randint(height - 200, height - 50)
            pygame.draw.line(surface, (0, 100, 0), (x, height - 50), (x, y), 2)
            
            flower_colors = [(255, 192, 203), (255, 255, 0), (255, 165, 0), (148, 0, 211)]
            pygame.draw.circle(surface, random.choice(flower_colors), (x, y), 8)
        
        pygame.draw.rect(surface, (160, 82, 45), (200, 400, 200, 250))
        pygame.draw.polygon(surface, (34, 139, 34), [(200, 400), (300, 350), (400, 400)])
        
        pygame.draw.rect(surface, (160, 82, 45), (800, 350, 250, 300))
        pygame.draw.polygon(surface, (34, 139, 34), [(800, 350), (925, 300), (1050, 350)])
    
    def _draw_hall_decorations(self, surface: pygame.Surface, width: int, height: int):
        """绘制长廊装饰"""
        pygame.draw.rect(surface, (210, 180, 140), (100, 100, width-200, 300), 5)
        
        for i in range(5):
            x = 150 + i * 200
            y = 150
            pygame.draw.rect(surface, (139, 69, 19), (x, y, 160, 200), 10)
            
            portrait_colors = [(255, 200, 200), (200, 255, 200), (200, 200, 255), (255, 255, 200), (255, 200, 255)]
            pygame.draw.rect(surface, portrait_colors[i], (x + 10, y + 10, 140, 180))
            
            pygame.draw.circle(surface, (255, 255, 255), (x + 70, y + 60), 25)
            pygame.draw.ellipse(surface, (100, 100, 100), (x + 35, y + 90, 70, 80))
        
        pygame.draw.rect(surface, (139, 69, 19), (100, height - 200, width-200, 150))
        for i in range(3):
            pygame.draw.rect(surface, (160, 82, 45), (150 + i * 400, height - 180, 120, 30))
    
    def _draw_secret_decorations(self, surface: pygame.Surface, width: int, height: int):
        """绘制秘密密室装饰"""
        center_x, center_y = width // 2, height // 2
        for i in range(5):
            pygame.draw.circle(surface, (80 + i * 15, 70 + i * 10, 160 + i * 15), 
                             (center_x, center_y), 250 - i * 40)
        
        pygame.draw.rect(surface, (0, 0, 0), (center_x - 80, center_y - 80, 160, 160))
        pygame.draw.rect(surface, (255, 215, 0), (center_x - 80, center_y - 80, 160, 160), 5)
        
        for i in range(4):
            angle = i * (3.14159 / 2)
            x = center_x + int(300 * math.cos(angle))
            y = center_y + int(300 * math.sin(angle))
            pygame.draw.rect(surface, (255, 215, 0), (x - 20, y - 20, 40, 40), 3)
        
        pygame.draw.rect(surface, (60, 60, 100), (0, height - 150, width, 150))
    
    def _draw_final_decorations(self, surface: pygame.Surface, width: int, height: int):
        """绘制记忆核心装饰"""
        center_x, center_y = width // 2, height // 2
        for i in range(10):
            alpha = 255 - i * 25
            radius = 350 - i * 30
            pygame.draw.circle(surface, (255, 215, 0), (center_x, center_y), radius, 5)
        
        pygame.draw.circle(surface, (255, 255, 255), (center_x, center_y), 100)
        pygame.draw.circle(surface, (255, 215, 0), (center_x, center_y), 80, 5)
        
        for i in range(6):
            angle = i * (3.14159 / 3)
            x = center_x + int(180 * math.cos(angle))
            y = center_y + int(180 * math.sin(angle))
            pygame.draw.circle(surface, (255, 255, 200), (x, y), 30)
            pygame.draw.circle(surface, (255, 215, 0), (x, y), 25, 3)
        
        for i in range(20):
            angle = i * (3.14159 / 10)
            x = center_x + int(320 * math.cos(angle))
            y = center_y + int(320 * math.sin(angle))
            pygame.draw.circle(surface, (255, 255, 255), (x, y), 10)
    
    def _draw_room_name(self, surface: pygame.Surface, room_name: str, width: int, height: int):
        """绘制房间名称"""
        if 'large' in self.fonts:
            text = self.fonts['large'].render(room_name, True, self.config.COLORS['dark_gray'])
            text_rect = text.get_rect(center=(width // 2, 60))
            surface.blit(text, text_rect)
    
    def _generate_fragments(self):
        """生成记忆碎片"""
        fragments_data = {
            'fragment_1': {
                'name': '记忆碎片 - 起源',
                'description': '这块碎片中包含着最初的记忆...',
                'content': '一切都从那个夏天开始，阳光明媚，微风轻拂。',
                'sequence': 1,
                'room': 'entry',
                'position': (400, 500)
            },
            'fragment_2': {
                'name': '记忆碎片 - 知识',
                'description': '这块碎片中包含着重要的信息...',
                'content': '书中记载着古老的秘密：时间是最好的答案。',
                'sequence': 2,
                'room': 'library',
                'position': (600, 450)
            },
            'fragment_3': {
                'name': '记忆碎片 - 成长',
                'description': '这块碎片中包含着珍贵的回忆...',
                'content': '花园里的花朵每年都会盛开，就像我们的友谊。',
                'sequence': 3,
                'room': 'garden',
                'position': (700, 550)
            },
            'fragment_4': {
                'name': '记忆碎片 - 时间',
                'description': '这块碎片中包含着时间的痕迹...',
                'content': '长廊里的画像记录着每一个重要的时刻。',
                'sequence': 4,
                'room': 'hall',
                'position': (500, 500)
            },
            'fragment_5': {
                'name': '记忆碎片 - 秘密',
                'description': '这块碎片中包含着最深的秘密...',
                'content': '秘密的背后是真相，真相的背后是选择。',
                'sequence': 5,
                'room': 'secret',
                'position': (450, 450)
            },
            'fragment_6': {
                'name': '记忆碎片 - 核心',
                'description': '这块碎片中包含着一切的答案...',
                'content': '记忆宫殿的核心是：珍惜当下，因为每一刻都值得被记住。',
                'sequence': 6,
                'room': 'final',
                'position': (600, 500)
            }
        }
        
        for fragment_name, fragment_data in fragments_data.items():
            self._generate_fragment_image(fragment_name, fragment_data)
            self.fragments[fragment_name] = fragment_data
    
    def _generate_fragment_image(self, fragment_name: str, fragment_data: Dict[str, Any]):
        """生成记忆碎片图像"""
        size = (80, 80)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.polygon(surface, (255, 215, 0, 200), 
                           [(40, 5), (65, 25), (60, 60), (35, 75), (10, 60), (15, 25)])
        
        pygame.draw.polygon(surface, (255, 255, 255, 150), 
                           [(40, 15), (55, 30), (50, 50), (40, 60), (30, 50), (25, 30)])
        
        if 'tiny' in self.fonts:
            text = self.fonts['tiny'].render(str(fragment_data['sequence']), True, (139, 69, 19))
            text_rect = text.get_rect(center=(40, 40))
            surface.blit(text, text_rect)
        
        image_path = f'assets/fragments/{fragment_name}.png'
        pygame.image.save(surface, image_path)
        fragment_data['image_path'] = image_path
    
    def _generate_doors(self):
        """生成门"""
        doors_data = {
            'door_entry_hall': {
                'name': '通往时间长廊的门',
                'from_room': 'entry',
                'to_room': 'hall',
                'position': (1000, 300),
                'locked': False,
                'description': '一扇古老的木门，通向时间长廊。'
            },
            'door_entry_library': {
                'name': '通往图书馆的门',
                'from_room': 'entry',
                'to_room': 'library',
                'position': (100, 300),
                'locked': False,
                'description': '藏着无数知识的门。'
            },
            'door_library_entry': {
                'name': '返回入口大厅的门',
                'from_room': 'library',
                'to_room': 'entry',
                'position': (100, 300),
                'locked': False,
                'description': '返回入口大厅的门。'
            },
            'door_library_garden': {
                'name': '通往花园的门',
                'from_room': 'library',
                'to_room': 'garden',
                'position': (1000, 350),
                'locked': False,
                'description': '通往记忆花园的玻璃门。'
            },
            'door_garden_library': {
                'name': '返回图书馆的门',
                'from_room': 'garden',
                'to_room': 'library',
                'position': (100, 350),
                'locked': False,
                'description': '返回图书馆的门。'
            },
            'door_garden_hall': {
                'name': '通往长廊的门',
                'from_room': 'garden',
                'to_room': 'hall',
                'position': (1000, 350),
                'locked': False,
                'description': '从花园通往长廊的木门。'
            },
            'door_hall_entry': {
                'name': '返回入口大厅的门',
                'from_room': 'hall',
                'to_room': 'entry',
                'position': (100, 300),
                'locked': False,
                'description': '返回入口大厅的门。'
            },
            'door_hall_garden': {
                'name': '通往记忆花园的门',
                'from_room': 'hall',
                'to_room': 'garden',
                'position': (550, 350),
                'locked': False,
                'description': '通往记忆花园的门。'
            },
            'door_hall_secret': {
                'name': '通往秘密密室的门',
                'from_room': 'hall',
                'to_room': 'secret',
                'position': (1000, 350),
                'locked': True,
                'password': '1842',
                'description': '需要密码才能打开的神秘之门。'
            },
            'door_secret_hall': {
                'name': '返回时间长廊的门',
                'from_room': 'secret',
                'to_room': 'hall',
                'position': (100, 350),
                'locked': False,
                'description': '返回时间长廊的门。'
            },
            'door_secret_final': {
                'name': '通往记忆核心的门',
                'from_room': 'secret',
                'to_room': 'final',
                'position': (1000, 350),
                'locked': True,
                'requires_fragments': 5,
                'description': '需要收集足够记忆碎片才能打开。'
            },
            'door_final_secret': {
                'name': '返回秘密密室的门',
                'from_room': 'final',
                'to_room': 'secret',
                'position': (100, 350),
                'locked': False,
                'description': '返回秘密密室的门。'
            }
        }
        
        for door_name, door_data in doors_data.items():
            self._generate_door_image(door_name, door_data)
            self.doors[door_name] = door_data
    
    def _generate_door_image(self, door_name: str, door_data: Dict[str, Any]):
        """生成门图像"""
        size = (80, 160)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        if door_data['locked']:
            pygame.draw.rect(surface, (100, 80, 60), (0, 0, 80, 160))
            pygame.draw.rect(surface, (80, 60, 40), (5, 5, 70, 150), 3)
            pygame.draw.rect(surface, (160, 82, 45), (10, 10, 60, 140), 2)
            
            pygame.draw.rect(surface, (212, 175, 55), (35, 75, 10, 15))
            pygame.draw.circle(surface, (212, 175, 55), (40, 70), 8)
        else:
            pygame.draw.rect(surface, (139, 69, 19), (0, 0, 80, 160))
            pygame.draw.rect(surface, (160, 82, 45), (5, 5, 70, 150), 3)
            pygame.draw.rect(surface, (101, 67, 33), (10, 10, 60, 140), 2)
            
            pygame.draw.circle(surface, (255, 215, 0), (65, 80), 6)
        
        image_path = f'assets/doors/{door_name}.png'
        pygame.image.save(surface, image_path)
        door_data['image_path'] = image_path
    
    def _generate_symbols(self):
        """生成符号"""
        symbols_data = {
            'symbol_sun': {
                'name': '太阳',
                'meaning': '光明、希望、开始',
                'color': (255, 215, 0)
            },
            'symbol_moon': {
                'name': '月亮',
                'meaning': '神秘、变化、结束',
                'color': (200, 200, 255)
            },
            'symbol_star': {
                'name': '星星',
                'meaning': '指引、梦想、未来',
                'color': (255, 255, 200)
            },
            'symbol_heart': {
                'name': '心形',
                'meaning': '爱、情感、记忆',
                'color': (255, 100, 100)
            },
            'symbol_clock': {
                'name': '时钟',
                'meaning': '时间、流逝、永恒',
                'color': (150, 150, 150)
            },
            'symbol_key': {
                'name': '钥匙',
                'meaning': '答案、解锁、真相',
                'color': (212, 175, 55)
            },
            'symbol_book': {
                'name': '书本',
                'meaning': '知识、学习、智慧',
                'color': (139, 69, 19)
            },
            'symbol_flower': {
                'name': '花朵',
                'meaning': '成长、生命、美丽',
                'color': (255, 192, 203)
            }
        }
        
        for symbol_name, symbol_data in symbols_data.items():
            self._generate_symbol_image(symbol_name, symbol_data)
            self.symbols[symbol_name] = symbol_data
    
    def _generate_symbol_image(self, symbol_name: str, symbol_data: Dict[str, Any]):
        """生成符号图像"""
        size = (60, 60)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        color = symbol_data['color']
        
        if symbol_name == 'symbol_sun':
            pygame.draw.circle(surface, color, (30, 30), 20)
            for i in range(8):
                angle = i * (3.14159 / 4)
                x1 = 30 + int(22 * math.cos(angle))
                y1 = 30 + int(22 * math.sin(angle))
                x2 = 30 + int(28 * math.cos(angle))
                y2 = 30 + int(28 * math.sin(angle))
                pygame.draw.line(surface, color, (x1, y1), (x2, y2), 3)
        
        elif symbol_name == 'symbol_moon':
            pygame.draw.circle(surface, color, (30, 30), 20)
            pygame.draw.circle(surface, (0, 0, 0, 0), (20, 25), 15)
        
        elif symbol_name == 'symbol_star':
            points = []
            for i in range(5):
                angle = i * (2 * 3.14159 / 5) - 3.14159 / 2
                x = 30 + int(25 * math.cos(angle))
                y = 30 + int(25 * math.sin(angle))
                points.append((x, y))
                angle = angle + (3.14159 / 5)
                x = 30 + int(12 * math.cos(angle))
                y = 30 + int(12 * math.sin(angle))
                points.append((x, y))
            pygame.draw.polygon(surface, color, points)
        
        elif symbol_name == 'symbol_heart':
            pygame.draw.polygon(surface, color, 
                               [(30, 45), (15, 30), (15, 20), (22, 15), (30, 20), 
                                (38, 15), (45, 20), (45, 30)])
        
        elif symbol_name == 'symbol_clock':
            pygame.draw.circle(surface, (255, 255, 255), (30, 30), 25)
            pygame.draw.circle(surface, color, (30, 30), 25, 3)
            pygame.draw.line(surface, (0, 0, 0), (30, 30), (30, 15), 2)
            pygame.draw.line(surface, (0, 0, 0), (30, 30), (40, 30), 2)
            pygame.draw.circle(surface, (0, 0, 0), (30, 30), 3)
        
        elif symbol_name == 'symbol_key':
            pygame.draw.circle(surface, color, (18, 20), 10)
            pygame.draw.rect(surface, color, (15, 28, 6, 25))
            for i in range(3):
                pygame.draw.rect(surface, color, (21, 35 + i * 7, 8, 3))
        
        elif symbol_name == 'symbol_book':
            pygame.draw.rect(surface, color, (10, 10, 40, 40))
            pygame.draw.rect(surface, (255, 255, 255), (15, 15, 30, 30))
            pygame.draw.line(surface, color, (30, 15), (30, 45), 2)
        
        elif symbol_name == 'symbol_flower':
            pygame.draw.circle(surface, color, (30, 30), 8)
            for i in range(6):
                angle = i * (3.14159 / 3)
                x = 30 + int(15 * math.cos(angle))
                y = 30 + int(15 * math.sin(angle))
                pygame.draw.circle(surface, color, (x, y), 10)
        
        image_path = f'assets/symbols/{symbol_name}.png'
        pygame.image.save(surface, image_path)
        symbol_data['image_path'] = image_path
    
    def _generate_clues(self):
        """生成线索卡片"""
        clues_data = {
            'clue_entry_1': {
                'name': '入口大厅的线索',
                'content': '欢迎来到记忆宫殿。这里的每一个物品都承载着一段记忆。收集记忆碎片，解开谜题，找到真相。',
                'room': 'entry',
                'position': (300, 600)
            },
            'clue_library_1': {
                'name': '古老图书的线索',
                'content': '书中记载：顺序是理解记忆的关键。记住：太阳升起，月亮落下，星星闪烁。',
                'room': 'library',
                'position': (500, 600)
            },
            'clue_library_2': {
                'name': '密码提示',
                'content': '时间长廊中的第一幅画是18，第二幅是42。也许这就是答案？',
                'room': 'library',
                'position': (800, 550)
            },
            'clue_garden_1': {
                'name': '花园的线索',
                'content': '花园中的每一朵花都对应着一段记忆。找到配对的花朵，它们会告诉你更多。',
                'room': 'garden',
                'position': (400, 600)
            },
            'clue_garden_2': {
                'name': '配对提示',
                'content': '心形对应记忆，书本对应知识，花朵对应成长，钥匙对应真相。',
                'room': 'garden',
                'position': (900, 550)
            },
            'clue_hall_1': {
                'name': '长廊的线索',
                'content': '聆听记忆的声音。第一声是开始，第二声是变化，第三声是结束。',
                'room': 'hall',
                'position': (300, 600)
            },
            'clue_hall_2': {
                'name': '声音序列',
                'content': '记住这个序列：低音 - 中音 - 高音 - 中音 - 低音。',
                'room': 'hall',
                'position': (800, 550)
            },
            'clue_secret_1': {
                'name': '密室的线索',
                'content': '这里的一切都指向最终的答案。收集所有记忆碎片，按照正确的顺序排列它们。',
                'room': 'secret',
                'position': (300, 600)
            },
            'clue_secret_2': {
                'name': '碎片顺序',
                'content': '记忆的顺序是：起源、知识、成长、时间、秘密、核心。',
                'room': 'secret',
                'position': (600, 550)
            },
            'clue_secret_3': {
                'name': '结局提示',
                'content': '你的选择将决定结局。是保留所有记忆，还是只保留最重要的？',
                'room': 'secret',
                'position': (900, 550)
            },
            'clue_final_1': {
                'name': '记忆核心的线索',
                'content': '这是最后一道谜题。按照正确的顺序放置所有记忆碎片，一切将真相大白。',
                'room': 'final',
                'position': (600, 650)
            }
        }
        
        for clue_name, clue_data in clues_data.items():
            self._generate_clue_image(clue_name, clue_data)
            self.clues[clue_name] = clue_data
    
    def _generate_clue_image(self, clue_name: str, clue_data: Dict[str, Any]):
        """生成线索卡片图像"""
        size = (100, 120)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.rect(surface, (255, 253, 208), (5, 5, 90, 110), border_radius=5)
        pygame.draw.rect(surface, (139, 69, 19), (5, 5, 90, 110), 3, border_radius=5)
        
        pygame.draw.line(surface, (139, 69, 19), (10, 25), (90, 25), 2)
        pygame.draw.line(surface, (139, 69, 19), (10, 100), (90, 100), 2)
        
        if 'small' in self.fonts:
            text = self.fonts['small'].render('线索', True, (139, 69, 19))
            text_rect = text.get_rect(center=(50, 15))
            surface.blit(text, text_rect)
        
        pygame.draw.rect(surface, (255, 215, 0), (40, 50, 20, 20))
        
        image_path = f'assets/clues/{clue_name}.png'
        pygame.image.save(surface, image_path)
        clue_data['image_path'] = image_path
    
    def _generate_buttons(self):
        """生成按钮"""
        buttons_data = {
            'button_start': {
                'name': '开始游戏',
                'text': '开始游戏',
                'size': (200, 60)
            },
            'button_continue': {
                'name': '继续',
                'text': '继续',
                'size': (150, 50)
            },
            'button_options': {
                'name': '设置',
                'text': '设置',
                'size': (150, 50)
            },
            'button_back': {
                'name': '返回',
                'text': '返回',
                'size': (120, 45)
            },
            'button_inventory': {
                'name': '背包',
                'text': '背包',
                'size': (100, 40)
            },
            'button_interact': {
                'name': '互动',
                'text': '互动',
                'size': (120, 45)
            },
            'button_confirm': {
                'name': '确认',
                'text': '确认',
                'size': (100, 45)
            },
            'button_cancel': {
                'name': '取消',
                'text': '取消',
                'size': (100, 45)
            },
            'button_next': {
                'name': '下一个',
                'text': '→',
                'size': (60, 60)
            },
            'button_prev': {
                'name': '上一个',
                'text': '←',
                'size': (60, 60)
            }
        }
        
        for button_name, button_data in buttons_data.items():
            self._generate_button_image(button_name, button_data)
            self.buttons[button_name] = button_data
    
    def _generate_button_image(self, button_name: str, button_data: Dict[str, Any]):
        """生成按钮图像"""
        size = button_data['size']
        width, height = size
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.rect(surface, (100, 149, 237), (0, 0, width, height), border_radius=10)
        pygame.draw.rect(surface, (65, 105, 225), (2, 2, width-4, height-4), border_radius=8)
        pygame.draw.rect(surface, (30, 144, 255), (4, 4, width-8, height-8), 2, border_radius=6)
        
        if 'medium' in self.fonts:
            text = self.fonts['medium'].render(button_data['text'], True, (255, 255, 255))
            text_rect = text.get_rect(center=(width // 2, height // 2))
            surface.blit(text, text_rect)
        
        image_path = f'assets/buttons/{button_name}.png'
        pygame.image.save(surface, image_path)
        button_data['image_path'] = image_path
        button_data['hover_image_path'] = self._generate_hover_button(button_name, button_data)
    
    def _generate_hover_button(self, button_name: str, button_data: Dict[str, Any]) -> str:
        """生成悬停状态按钮"""
        size = button_data['size']
        width, height = size
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.rect(surface, (135, 206, 250), (0, 0, width, height), border_radius=10)
        pygame.draw.rect(surface, (100, 149, 237), (2, 2, width-4, height-4), border_radius=8)
        pygame.draw.rect(surface, (65, 105, 225), (4, 4, width-8, height-8), 2, border_radius=6)
        
        if 'medium' in self.fonts:
            text = self.fonts['medium'].render(button_data['text'], True, (255, 255, 255))
            text_rect = text.get_rect(center=(width // 2, height // 2))
            surface.blit(text, text_rect)
        
        hover_image_path = f'assets/buttons/{button_name}_hover.png'
        pygame.image.save(surface, hover_image_path)
        return hover_image_path
    
    def _generate_ui_elements(self):
        """生成UI元素"""
        self._generate_inventory_slot()
        self._generate_dialogue_box()
        self._generate_puzzle_frame()
        self._generate_cursor()
    
    def _generate_inventory_slot(self):
        """生成物品栏槽位"""
        size = (80, 80)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.rect(surface, (200, 200, 200, 180), (5, 5, 70, 70), border_radius=5)
        pygame.draw.rect(surface, (150, 150, 150, 200), (5, 5, 70, 70), 3, border_radius=5)
        
        pygame.draw.rect(surface, (220, 220, 220, 100), (10, 10, 60, 60))
        
        pygame.image.save(surface, 'assets/ui/inventory_slot.png')
    
    def _generate_dialogue_box(self):
        """生成对话框"""
        size = (1000, 200)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.rect(surface, (240, 240, 240, 240), (0, 0, 1000, 200), border_radius=10)
        pygame.draw.rect(surface, (100, 100, 100, 200), (0, 0, 1000, 200), 3, border_radius=10)
        
        pygame.draw.line(surface, (100, 100, 100, 200), (20, 60), (980, 60), 2)
        
        pygame.image.save(surface, 'assets/ui/dialogue_box.png')
    
    def _generate_puzzle_frame(self):
        """生成谜题边框"""
        size = (800, 600)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.rect(surface, (139, 69, 19, 230), (0, 0, 800, 600), border_radius=15)
        pygame.draw.rect(surface, (245, 222, 179, 230), (10, 10, 780, 580), border_radius=12)
        pygame.draw.rect(surface, (139, 69, 19, 200), (20, 20, 760, 560), 5, border_radius=10)
        
        for i in range(4):
            pygame.draw.rect(surface, (212, 175, 55), (20 + i * 240, 10, 50, 5))
            pygame.draw.rect(surface, (212, 175, 55), (20 + i * 240, 585, 50, 5))
        
        pygame.image.save(surface, 'assets/ui/puzzle_frame.png')
    
    def _generate_cursor(self):
        """生成光标"""
        size = (32, 32)
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        pygame.draw.polygon(surface, (0, 0, 0), 
                           [(5, 5), (25, 15), (15, 15), (15, 25)])
        pygame.draw.polygon(surface, (255, 255, 255), 
                           [(7, 7), (23, 15), (15, 15), (15, 23)])
        
        pygame.image.save(surface, 'assets/ui/cursor.png')
