#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
状态基类模块
"""

import pygame
import math
import random
from typing import Dict, Any, Optional, Tuple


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
    
    def draw_gradient_rect(self, screen: pygame.Surface, rect: pygame.Rect, 
                           start_color: Tuple[int, int, int], 
                           end_color: Tuple[int, int, int],
                           vertical: bool = True,
                           border_radius: int = 0):
        """绘制渐变矩形"""
        x, y, width, height = rect
        
        if vertical:
            for i in range(height):
                ratio = i / height
                color = tuple(
                    int(start_color[j] + ratio * (end_color[j] - start_color[j]))
                    for j in range(3)
                )
                pygame.draw.line(screen, color, (x, y + i), (x + width, y + i))
        else:
            for i in range(width):
                ratio = i / width
                color = tuple(
                    int(start_color[j] + ratio * (end_color[j] - start_color[j]))
                    for j in range(3)
                )
                pygame.draw.line(screen, color, (x + i, y), (x + i, y + height))
    
    def draw_button(self, screen: pygame.Surface, text: str, position: tuple, 
                   size: tuple = (150, 50), color: tuple = None, 
                   hover: bool = False,
                   button_type: str = 'primary') -> pygame.Rect:
        """绘制精美按钮"""
        x, y = position
        width, height = size
        
        color_themes = {
            'primary': {
                'start': (70, 130, 180),
                'end': (30, 144, 255),
                'hover_start': (100, 149, 237),
                'hover_end': (135, 206, 250),
                'border': (25, 25, 112)
            },
            'success': {
                'start': (34, 139, 34),
                'end': (50, 205, 50),
                'hover_start': (60, 179, 113),
                'hover_end': (144, 238, 144),
                'border': (0, 100, 0)
            },
            'danger': {
                'start': (178, 34, 34),
                'end': (220, 20, 60),
                'hover_start': (205, 92, 92),
                'hover_end': (240, 128, 128),
                'border': (139, 0, 0)
            },
            'warning': {
                'start': (205, 133, 0),
                'end': (255, 165, 0),
                'hover_start': (218, 165, 32),
                'hover_end': (238, 232, 170),
                'border': (139, 69, 19)
            },
            'info': {
                'start': (95, 158, 160),
                'end': (32, 178, 170),
                'hover_start': (72, 209, 204),
                'hover_end': (127, 255, 212),
                'border': (0, 139, 139)
            },
            'default': {
                'start': (105, 105, 105),
                'end': (169, 169, 169),
                'hover_start': (128, 128, 128),
                'hover_end': (192, 192, 192),
                'border': (64, 64, 64)
            }
        }
        
        if color:
            theme = {
                'start': color,
                'end': tuple(min(255, c + 40) for c in color),
                'hover_start': tuple(min(255, c + 30) for c in color),
                'hover_end': tuple(min(255, c + 60) for c in color),
                'border': tuple(max(0, c - 50) for c in color)
            }
        else:
            theme = color_themes.get(button_type, color_themes['primary'])
        
        if hover:
            start_color = theme['hover_start']
            end_color = theme['hover_end']
            offset_y = -2
        else:
            start_color = theme['start']
            end_color = theme['end']
            offset_y = 0
        
        button_rect = pygame.Rect(x, y + offset_y, width, height)
        
        shadow_surface = pygame.Surface((width + 10, height + 10), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 80), 
                        (5, 8, width, height), border_radius=10)
        screen.blit(shadow_surface, (x - 5, y + offset_y - 3))
        
        button_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        self.draw_gradient_rect(button_surface, pygame.Rect(0, 0, width, height),
                               start_color, end_color, vertical=True)
        
        highlight_surface = pygame.Surface((width - 10, height // 3), pygame.SRCALPHA)
        highlight_rect = pygame.Rect(0, 0, width - 10, height // 3)
        self.draw_gradient_rect(highlight_surface, highlight_rect,
                               (255, 255, 255, 80), (255, 255, 255, 0), vertical=True)
        button_surface.blit(highlight_surface, (5, 3))
        
        screen.blit(button_surface, (x, y + offset_y))
        
        pygame.draw.rect(screen, theme['border'], 
                        (x, y + offset_y, width, height), 2, border_radius=10)
        
        if 'small' in self.config.fonts:
            text_color = (255, 255, 255)
            text_surface = self.config.fonts['small'].render(text, True, text_color)
            
            shadow_text = self.config.fonts['small'].render(text, True, (0, 0, 0, 128))
            screen.blit(shadow_text, 
                       (x + width // 2 - text_surface.get_width() // 2 + 1,
                        y + offset_y + height // 2 - text_surface.get_height() // 2 + 1))
            
            screen.blit(text_surface,
                       (x + width // 2 - text_surface.get_width() // 2,
                        y + offset_y + height // 2 - text_surface.get_height() // 2))
        
        return pygame.Rect(x, y, width, height)
    
    def draw_panel(self, screen: pygame.Surface, rect: pygame.Rect, 
                  style: str = 'default',
                  alpha: int = 230) -> pygame.Surface:
        """绘制精美面板"""
        panel_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        
        styles = {
            'default': {
                'bg': (240, 240, 245),
                'border': (180, 180, 200),
                'highlight': (255, 255, 255)
            },
            'dark': {
                'bg': (50, 50, 70),
                'border': (80, 80, 100),
                'highlight': (100, 100, 120)
            },
            'glass': {
                'bg': (200, 220, 255),
                'border': (150, 180, 220),
                'highlight': (255, 255, 255)
            },
            'gold': {
                'bg': (255, 248, 220),
                'border': (218, 165, 32),
                'highlight': (255, 255, 200)
            }
        }
        
        theme = styles.get(style, styles['default'])
        
        bg_color = (*theme['bg'], alpha)
        pygame.draw.rect(panel_surface, bg_color, 
                        (0, 0, rect.width, rect.height), border_radius=15)
        
        border_color = (*theme['border'], 255)
        pygame.draw.rect(panel_surface, border_color,
                        (0, 0, rect.width, rect.height), 3, border_radius=15)
        
        highlight_surface = pygame.Surface((rect.width - 20, rect.height // 4), pygame.SRCALPHA)
        highlight_rect = pygame.Rect(0, 0, rect.width - 20, rect.height // 4)
        self.draw_gradient_rect(highlight_surface, highlight_rect,
                               (*theme['highlight'], 100), (*theme['highlight'], 0), vertical=True)
        panel_surface.blit(highlight_surface, (10, 5))
        
        screen.blit(panel_surface, (rect.x, rect.y))
        
        return panel_surface
    
    def draw_glow_effect(self, screen: pygame.Surface, rect: pygame.Rect, 
                         color: Tuple[int, int, int],
                         intensity: int = 5):
        """绘制发光效果"""
        for i in range(intensity, 0, -1):
            alpha = int(50 * (1 - i / intensity))
            glow_rect = pygame.Rect(
                rect.x - i,
                rect.y - i,
                rect.width + i * 2,
                rect.height + i * 2
            )
            glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (*color, alpha), 
                           (0, 0, glow_rect.width, glow_rect.height), 
                           border_radius=10 + i)
            screen.blit(glow_surface, (glow_rect.x, glow_rect.y))
    
    def draw_particle_effect(self, screen: pygame.Surface, position: Tuple[int, int],
                            color: Tuple[int, int, int],
                            count: int = 10):
        """绘制粒子效果"""
        for i in range(count):
            angle = (2 * math.pi * i) / count
            distance = 20 + random.randint(0, 10)
            x = position[0] + int(distance * math.cos(angle))
            y = position[1] + int(distance * math.sin(angle))
            size = random.randint(2, 5)
            pygame.draw.circle(screen, (*color, random.randint(100, 200)), (x, y), size)
    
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
