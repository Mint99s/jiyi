#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
状态基类模块
"""

import pygame
from typing import Dict, Any, Optional


class BaseState:
    """游戏状态基类"""
    
    def __init__(self, game_engine):
        self.game_engine = game_engine
        self.config = game_engine.config
        self.resource_manager = game_engine.resource_manager
        self.manager: Optional['StateManager'] = None
        self.is_active = False
    
    def set_manager(self, manager):
        """设置状态管理器"""
        self.manager = manager
    
    def enter(self, transition_data: Dict[str, Any] = None):
        """进入状态"""
        self.is_active = True
        self._on_enter(transition_data)
    
    def exit(self):
        """退出状态"""
        self.is_active = False
        self._on_exit()
    
    def _on_enter(self, transition_data: Dict[str, Any] = None):
        """进入状态时的回调"""
        pass
    
    def _on_exit(self):
        """退出状态时的回调"""
        pass
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        pass
    
    def update(self, delta_time: float):
        """更新状态"""
        pass
    
    def render(self, screen: pygame.Surface):
        """渲染状态"""
        pass
    
    def draw_text(self, screen: pygame.Surface, text: str, position: tuple, 
                  size: str = 'medium', color: tuple = None, center: bool = False):
        """绘制文本"""
        if color is None:
            color = self.config.COLORS['black']
        
        if size in self.config.fonts:
            font = self.config.fonts[size]
            text_surface = font.render(text, True, color)
            
            if center:
                text_rect = text_surface.get_rect(center=position)
            else:
                text_rect = text_surface.get_rect(topleft=position)
            
            screen.blit(text_surface, text_rect)
    
    def draw_button(self, screen: pygame.Surface, text: str, position: tuple, 
                   size: tuple = (150, 50), color: tuple = None, 
                   hover: bool = False) -> pygame.Rect:
        """绘制按钮"""
        if color is None:
            color = (100, 149, 237)
        
        x, y = position
        width, height = size
        
        if hover:
            button_color = (135, 206, 250)
        else:
            button_color = color
        
        pygame.draw.rect(screen, button_color, (x, y, width, height), border_radius=10)
        pygame.draw.rect(screen, (65, 105, 225), (x + 2, y + 2, width - 4, height - 4), 
                        2, border_radius=8)
        
        if 'small' in self.config.fonts:
            text_surface = self.config.fonts['small'].render(text, True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(x + width // 2, y + height // 2))
            screen.blit(text_surface, text_rect)
        
        return pygame.Rect(x, y, width, height)
    
    def is_hovered(self, rect: pygame.Rect) -> bool:
        """检查鼠标是否悬停"""
        mouse_pos = pygame.mouse.get_pos()
        return rect.collidepoint(mouse_pos)
    
    def is_clicked(self, rect: pygame.Rect, event: pygame.event.Event) -> bool:
        """检查是否点击"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                return rect.collidepoint(event.pos)
        return False
