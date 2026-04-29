#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏引擎核心模块
"""

import pygame
from typing import Optional, Dict, Any


class GameEngine:
    """游戏引擎核心类"""
    
    def __init__(self, screen: pygame.Surface, config, resource_manager):
        self.screen = screen
        self.config = config
        self.resource_manager = resource_manager
        self.state_manager: Optional['StateManager'] = None
        self.game_state: Dict[str, Any] = {
            'current_room': 'entry',
            'collected_fragments': [],
            'solved_puzzles': [],
            'unlocked_doors': [],
            'current_fragment_index': 0,
            'ending_achieved': None,
            'plot_progress': 0,
            'inventory': []
        }
        self.clock = pygame.time.Clock()
        self.delta_time = 0.0
    
    def set_state_manager(self, state_manager):
        """设置状态管理器"""
        self.state_manager = state_manager
    
    def handle_event(self, event: pygame.event.Event):
        """处理游戏事件"""
        if self.state_manager:
            self.state_manager.handle_event(event)
    
    def update(self):
        """更新游戏状态"""
        self.delta_time = self.clock.tick(self.config.FPS) / 1000.0
        if self.state_manager:
            self.state_manager.update(self.delta_time)
    
    def render(self):
        """渲染游戏画面"""
        self.screen.fill(self.config.COLORS['black'])
        if self.state_manager:
            self.state_manager.render(self.screen)
    
    def save_game(self, filename: str = "savegame.dat"):
        """保存游戏状态"""
        import pickle
        try:
            with open(filename, 'wb') as f:
                pickle.dump(self.game_state, f)
            return True
        except:
            return False
    
    def load_game(self, filename: str = "savegame.dat"):
        """加载游戏状态"""
        import pickle
        try:
            with open(filename, 'rb') as f:
                self.game_state = pickle.load(f)
            return True
        except:
            return False
    
    def reset_game(self):
        """重置游戏状态"""
        self.game_state = {
            'current_room': 'entry',
            'collected_fragments': [],
            'solved_puzzles': [],
            'unlocked_doors': [],
            'current_fragment_index': 0,
            'ending_achieved': None,
            'plot_progress': 0,
            'inventory': []
        }
