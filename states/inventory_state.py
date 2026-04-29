#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
物品栏状态模块
"""

import pygame
from typing import Dict, Any, List, Tuple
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
        """绘制精美的碎片槽位"""
        for i, slot_rect in enumerate(self.fragment_slots):
            is_hovered = self.is_hovered(slot_rect)
            
            if i < len(self.collected_fragments):
                fragment = self.collected_fragments[i]
                
                if is_hovered:
                    glow_rect = pygame.Rect(
                        slot_rect.x - 5,
                        slot_rect.y - 5,
                        slot_rect.width + 10,
                        slot_rect.height + 10
                    )
                    self.draw_glow_effect(screen, glow_rect, (255, 215, 0), intensity=8)
                
                slot_surface = pygame.Surface((slot_rect.width, slot_rect.height), pygame.SRCALPHA)
                self.draw_gradient_rect(slot_surface, 
                                       pygame.Rect(0, 0, slot_rect.width, slot_rect.height),
                                       (255, 248, 200), (255, 215, 0), vertical=True)
                
                pygame.draw.rect(slot_surface, (218, 165, 32), 
                              (0, 0, slot_rect.width, slot_rect.height), 3, border_radius=10)
                
                screen.blit(slot_surface, (slot_rect.x, slot_rect.y))
                
                if fragment['image']:
                    scaled_image = pygame.transform.scale(
                        fragment['image'], 
                        (slot_rect.width - 20, slot_rect.height - 20)
                    )
                    screen.blit(scaled_image, (slot_rect.x + 10, slot_rect.y + 10))
                
                if 'tiny' in self.config.fonts:
                    seq_text = str(fragment['data'].get('sequence', i + 1))
                    seq_surface = self.config.fonts['tiny'].render(seq_text, True, (139, 69, 19))
                    
                    seq_bg_rect = pygame.Rect(
                        slot_rect.centerx - 15,
                        slot_rect.bottom + 5,
                        30,
                        25
                    )
                    pygame.draw.rect(screen, (255, 248, 200), seq_bg_rect, border_radius=5)
                    pygame.draw.rect(screen, (218, 165, 32), seq_bg_rect, 2, border_radius=5)
                    
                    seq_rect = seq_surface.get_rect(center=seq_bg_rect.center)
                    screen.blit(seq_surface, seq_rect)
            else:
                empty_slot_surface = pygame.Surface((slot_rect.width, slot_rect.height), pygame.SRCALPHA)
                self.draw_gradient_rect(empty_slot_surface, 
                                   pygame.Rect(0, 0, slot_rect.width, slot_rect.height),
                                   (220, 220, 230), (180, 180, 190), vertical=True)
                
                pygame.draw.rect(empty_slot_surface, (150, 150, 160), 
                              (0, 0, slot_rect.width, slot_rect.height), 3, border_radius=10)
                
                screen.blit(empty_slot_surface, (slot_rect.x, slot_rect.y))
                
                if 'tiny' in self.config.fonts:
                    empty_text = '?'
                    empty_surface = self.config.fonts['tiny'].render(empty_text, True, (120, 120, 130))
                    empty_rect = empty_surface.get_rect(center=slot_rect.center)
                    screen.blit(empty_surface, empty_rect)
    
    def _draw_detail_panel(self, screen: pygame.Surface):
        """绘制精美的详情面板"""
        if self.detail_panel_rect:
            self.draw_panel(screen, self.detail_panel_rect, style='gold', alpha=240)
            
            if self.selected_fragment:
                fragment = self.selected_fragment
                fragment_data = fragment['data']
                
                if 'small' in self.config.fonts:
                    panel_title = self.config.fonts['small'].render(
                        '碎片详情', True, (139, 69, 19)
                    )
                    screen.blit(panel_title, 
                               (self.detail_panel_rect.x + 25, self.detail_panel_rect.y + 20))
                
                image_bg_rect = pygame.Rect(
                    self.detail_panel_rect.centerx - 55,
                    self.detail_panel_rect.y + 60,
                    110,
                    110
                )
                
                image_bg_surface = pygame.Surface((110, 110), pygame.SRCALPHA)
                self.draw_gradient_rect(image_bg_surface, 
                                       pygame.Rect(0, 0, 110, 110),
                                       (255, 248, 220), (255, 215, 0), vertical=True)
                pygame.draw.rect(image_bg_surface, (218, 165, 32), 
                              (0, 0, 110, 110), 3, border_radius=10)
                screen.blit(image_bg_surface, (image_bg_rect.x, image_bg_rect.y))
                
                if fragment['image']:
                    scaled_image = pygame.transform.scale(
                        fragment['image'], (90, 90)
                    )
                    image_rect = scaled_image.get_rect(
                        centerx=self.detail_panel_rect.centerx,
                        centery=image_bg_rect.centery
                    )
                    screen.blit(scaled_image, image_rect)
                
                if 'tiny' in self.config.fonts:
                    separator_rect = pygame.Rect(
                        self.detail_panel_rect.x + 20,
                        self.detail_panel_rect.y + 185,
                        self.detail_panel_rect.width - 40,
                        2
                    )
                    separator_surface = pygame.Surface((separator_rect.width, separator_rect.height), pygame.SRCALPHA)
                    self.draw_gradient_rect(separator_surface,
                                           pygame.Rect(0, 0, separator_rect.width, separator_rect.height),
                                           (218, 165, 32, 50), (218, 165, 32, 255), (218, 165, 32, 50),
                                           vertical=False)
                    screen.blit(separator_surface, (separator_rect.x, separator_rect.y))
                    
                    name_text = fragment_data.get('name', '未知碎片')
                    name_surface = self.config.fonts['tiny'].render(
                        name_text, True, (139, 69, 19)
                    )
                    screen.blit(name_surface, 
                               (self.detail_panel_rect.x + 25, self.detail_panel_rect.y + 200))
                    
                    desc_text = fragment_data.get('description', '')
                    self._draw_wrapped_text(screen, desc_text,
                                           (self.detail_panel_rect.x + 25, self.detail_panel_rect.y + 230),
                                           self.detail_panel_rect.width - 50,
                                           'tiny', (100, 80, 60))
                    
                    content_label = self.config.fonts['tiny'].render(
                        '记忆内容：', True, (139, 69, 19)
                    )
                    screen.blit(content_label,
                               (self.detail_panel_rect.x + 25, self.detail_panel_rect.y + 310))
                    
                    content_text = fragment_data.get('content', '')
                    self._draw_wrapped_text(screen, content_text,
                                           (self.detail_panel_rect.x + 25, self.detail_panel_rect.y + 335),
                                           self.detail_panel_rect.width - 50,
                                           'tiny', (50, 50, 50))
            else:
                if 'tiny' in self.config.fonts:
                    hint_text = '点击碎片查看详情'
                    hint_surface = self.config.fonts['tiny'].render(
                        hint_text, True, (150, 120, 80)
                    )
                    hint_rect = hint_surface.get_rect(center=self.detail_panel_rect.center)
                    screen.blit(hint_surface, hint_rect)
    
    def draw_gradient_rect(self, screen: pygame.Surface, rect: pygame.Rect,
                          start_color: Tuple[int, int, int],
                          mid_color: Tuple[int, int, int] = None,
                          end_color: Tuple[int, int, int] = None,
                          vertical: bool = True):
        """绘制三色渐变矩形"""
        x, y, width, height = rect
        
        if mid_color is None and end_color is None:
            super().draw_gradient_rect(screen, rect, start_color, end_color or start_color, vertical)
            return
        
        if mid_color is None:
            mid_color = start_color
        
        if end_color is None:
            end_color = mid_color
        
        if vertical:
            for i in range(height):
                if i < height // 2:
                    ratio = i / (height // 2) if height // 2 > 0 else 0
                    color = tuple(
                        int(start_color[j] + ratio * (mid_color[j] - start_color[j]))
                        for j in range(3)
                    )
                else:
                    ratio = (i - height // 2) / (height // 2) if height // 2 > 0 else 0
                    color = tuple(
                        int(mid_color[j] + ratio * (end_color[j] - mid_color[j]))
                        for j in range(3)
                    )
                pygame.draw.line(screen, color, (x, y + i), (x + width, y + i))
        else:
            for i in range(width):
                if i < width // 2:
                    ratio = i / (width // 2) if width // 2 > 0 else 0
                    color = tuple(
                        int(start_color[j] + ratio * (mid_color[j] - start_color[j]))
                        for j in range(3)
                    )
                else:
                    ratio = (i - width // 2) / (width // 2) if width // 2 > 0 else 0
                    color = tuple(
                        int(mid_color[j] + ratio * (end_color[j] - mid_color[j]))
                        for j in range(3)
                    )
                pygame.draw.line(screen, color, (x + i, y), (x + i, y + height))
    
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
