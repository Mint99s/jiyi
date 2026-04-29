#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
物品栏状态模块
"""

import pygame
from typing import Dict, Any, List
from .base_state import BaseState


class InventoryState(BaseState):
    """物品栏状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.collected_fragments: List[Dict[str, Any]] = []
        self.selected_fragment: Dict[str, Any] = None
        self.fragment_slots: List[pygame.Rect] = []
        self.back_button_rect = None
        self.detail_panel_rect = None
    
    def _on_enter(self, transition_data=None):
        """进入物品栏状态"""
        self._load_collected_fragments()
        self._setup_ui()
        self.selected_fragment = None
    
    def _load_collected_fragments(self):
        """加载收集到的记忆碎片"""
        self.collected_fragments = []
        
        for fragment_name in self.game_engine.game_state['collected_fragments']:
            fragment_data = self.resource_manager.get_fragment(fragment_name)
            if fragment_data:
                fragment_image = self.resource_manager.get_asset(f'fragment_{fragment_name}')
                self.collected_fragments.append({
                    'name': fragment_name,
                    'data': fragment_data,
                    'image': fragment_image
                })
        
        self.collected_fragments.sort(key=lambda x: x['data'].get('sequence', 0))
    
    def _setup_ui(self):
        """设置UI"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        self.back_button_rect = pygame.Rect(50, 50, 120, 45)
        
        self.detail_panel_rect = pygame.Rect(
            screen_width - 350, 150, 300, 500
        )
        
        self.fragment_slots = []
        slots_per_row = 3
        slot_size = 100
        spacing = 30
        
        start_x = (screen_width - 400) // 2
        start_y = 200
        
        for i in range(6):
            row = i // slots_per_row
            col = i % slots_per_row
            x = start_x + col * (slot_size + spacing)
            y = start_y + row * (slot_size + spacing + 50)
            self.fragment_slots.append(pygame.Rect(x, y, slot_size, slot_size))
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_i:
                self._close_inventory()
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_button_rect and self.back_button_rect.collidepoint(event.pos):
                    self._close_inventory()
                    return
                
                for i, slot_rect in enumerate(self.fragment_slots):
                    if slot_rect.collidepoint(event.pos):
                        if i < len(self.collected_fragments):
                            self.selected_fragment = self.collected_fragments[i]
                        break
    
    def _close_inventory(self):
        """关闭物品栏"""
        self.manager.set_state('game')
    
    def update(self, delta_time: float):
        """更新物品栏"""
        pass
    
    def render(self, screen: pygame.Surface):
        """渲染物品栏"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill((200, 220, 255))
        
        self._draw_dim_background(screen, screen_width, screen_height)
        
        self._draw_title(screen, screen_width, screen_height)
        
        self._draw_back_button(screen)
        
        self._draw_fragment_slots(screen)
        
        self._draw_detail_panel(screen)
    
    def _draw_dim_background(self, screen: pygame.Surface, width: int, height: int):
        """绘制半透明背景"""
        dim_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        dim_surface.fill((0, 0, 0, 100))
        screen.blit(dim_surface, (0, 0))
    
    def _draw_title(self, screen: pygame.Surface, width: int, height: int):
        """绘制标题"""
        if 'large' in self.config.fonts:
            title = self.config.fonts['large'].render('记忆碎片收集', True, (255, 255, 255))
            title_shadow = self.config.fonts['large'].render('记忆碎片收集', True, (0, 0, 0, 128))
            
            x = (width - title.get_width()) // 2
            y = 80
            
            screen.blit(title_shadow, (x + 3, y + 3))
            screen.blit(title, (x, y))
        
        if 'small' in self.config.fonts:
            count_text = f'已收集：{len(self.collected_fragments)} / 6'
            count = self.config.fonts['small'].render(count_text, True, (200, 200, 200))
            screen.blit(count, ((width - count.get_width()) // 2, 140))
    
    def _draw_back_button(self, screen: pygame.Surface):
        """绘制返回按钮"""
        if self.back_button_rect:
            back_hover = self.is_hovered(self.back_button_rect)
            self.draw_button(screen, '返回', 
                           (self.back_button_rect.x, self.back_button_rect.y),
                           (self.back_button_rect.width, self.back_button_rect.height),
                           hover=back_hover)
    
    def _draw_fragment_slots(self, screen: pygame.Surface):
        """绘制碎片槽位"""
        for i, slot_rect in enumerate(self.fragment_slots):
            if i < len(self.collected_fragments):
                fragment = self.collected_fragments[i]
                
                pygame.draw.rect(screen, (255, 215, 0, 150), slot_rect, border_radius=10)
                pygame.draw.rect(screen, (200, 170, 0), slot_rect, 3, border_radius=10)
                
                if fragment['image']:
                    scaled_image = pygame.transform.scale(
                        fragment['image'], 
                        (slot_rect.width - 20, slot_rect.height - 20)
                    )
                    screen.blit(scaled_image, (slot_rect.x + 10, slot_rect.y + 10))
                
                if 'tiny' in self.config.fonts:
                    seq_text = str(fragment['data'].get('sequence', i + 1))
                    seq_surface = self.config.fonts['tiny'].render(seq_text, True, (139, 69, 19))
                    seq_rect = seq_surface.get_rect(
                        center=(slot_rect.centerx, slot_rect.bottom + 20)
                    )
                    screen.blit(seq_surface, seq_rect)
            else:
                pygame.draw.rect(screen, (180, 180, 180, 150), slot_rect, border_radius=10)
                pygame.draw.rect(screen, (120, 120, 120), slot_rect, 3, border_radius=10)
                
                if 'tiny' in self.config.fonts:
                    empty_text = '?'
                    empty_surface = self.config.fonts['tiny'].render(empty_text, True, (100, 100, 100))
                    empty_rect = empty_surface.get_rect(center=slot_rect.center)
                    screen.blit(empty_surface, empty_rect)
    
    def _draw_detail_panel(self, screen: pygame.Surface):
        """绘制详情面板"""
        if self.detail_panel_rect:
            pygame.draw.rect(screen, (240, 240, 240), self.detail_panel_rect, border_radius=15)
            pygame.draw.rect(screen, (100, 100, 100), self.detail_panel_rect, 3, border_radius=15)
            
            if self.selected_fragment:
                fragment = self.selected_fragment
                fragment_data = fragment['data']
                
                if 'small' in self.config.fonts:
                    panel_title = self.config.fonts['small'].render(
                        '碎片详情', True, (70, 70, 120)
                    )
                    screen.blit(panel_title, 
                               (self.detail_panel_rect.x + 20, self.detail_panel_rect.y + 20))
                
                if fragment['image']:
                    scaled_image = pygame.transform.scale(
                        fragment['image'], (100, 100)
                    )
                    image_rect = scaled_image.get_rect(
                        centerx=self.detail_panel_rect.centerx,
                        top=self.detail_panel_rect.y + 70
                    )
                    screen.blit(scaled_image, image_rect)
                
                if 'tiny' in self.config.fonts:
                    name_text = fragment_data.get('name', '未知碎片')
                    name_surface = self.config.fonts['tiny'].render(
                        name_text, True, (50, 50, 50)
                    )
                    screen.blit(name_surface, 
                               (self.detail_panel_rect.x + 20, self.detail_panel_rect.y + 190))
                    
                    desc_text = fragment_data.get('description', '')
                    self._draw_wrapped_text(screen, desc_text,
                                           (self.detail_panel_rect.x + 20, self.detail_panel_rect.y + 220),
                                           self.detail_panel_rect.width - 40,
                                           'tiny', (80, 80, 80))
                    
                    content_text = fragment_data.get('content', '')
                    self._draw_wrapped_text(screen, content_text,
                                           (self.detail_panel_rect.x + 20, self.detail_panel_rect.y + 300),
                                           self.detail_panel_rect.width - 40,
                                           'tiny', (50, 50, 50))
            else:
                if 'tiny' in self.config.fonts:
                    hint_text = '点击碎片查看详情'
                    hint_surface = self.config.fonts['tiny'].render(
                        hint_text, True, (100, 100, 100)
                    )
                    hint_rect = hint_surface.get_rect(center=self.detail_panel_rect.center)
                    screen.blit(hint_surface, hint_rect)
    
    def _draw_wrapped_text(self, screen: pygame.Surface, text: str, position: tuple, 
                           max_width: int, size: str, color: tuple):
        """绘制换行文本"""
        if size not in self.config.fonts:
            return
        
        font = self.config.fonts[size]
        x, y = position
        lines = []
        current_line = ''
        
        for char in text:
            test_line = current_line + char
            test_surface = font.render(test_line, True, color)
            
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = char
        
        if current_line:
            lines.append(current_line)
        
        line_spacing = font.get_height() + 5
        for i, line in enumerate(lines):
            text_surface = font.render(line, True, color)
            screen.blit(text_surface, (x, y + i * line_spacing))
