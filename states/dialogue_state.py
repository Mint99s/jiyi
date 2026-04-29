#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话框状态模块
"""

import pygame
from typing import Dict, Any, List
from .base_state import BaseState


class DialogueState(BaseState):
    """对话框状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.dialogues: List[str] = []
        self.current_index: int = 0
        self.next_state: str = 'title'
        self.speaker: str = '系统'
        self.transition_data: Dict[str, Any] = {}
        self.dialogue_box_rect = None
        self.animation_progress: float = 0.0
        self.text_visible: int = 0
        self.is_complete: bool = False
    
    def _on_enter(self, transition_data=None):
        """进入对话框状态"""
        self.transition_data = transition_data or {}
        self.dialogues = self.transition_data.get('dialogues', ['你好！'])
        self.next_state = self.transition_data.get('next_state', 'title')
        self.speaker = self.transition_data.get('speaker', '系统')
        self.current_index = 0
        self.animation_progress = 0.0
        self.text_visible = 0
        self.is_complete = False
        
        screen_width, screen_height = self.config.SCREEN_SIZE
        box_width = screen_width - 200
        box_height = 200
        self.dialogue_box_rect = pygame.Rect(
            (screen_width - box_width) // 2,
            screen_height - box_height - 50,
            box_width,
            box_height
        )
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if not self.is_complete:
                    self.is_complete = True
                    self.text_visible = len(self.dialogues[self.current_index])
                else:
                    self._next_dialogue()
        
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_SPACE, pygame.K_RETURN, pygame.K_RIGHT]:
                if not self.is_complete:
                    self.is_complete = True
                    self.text_visible = len(self.dialogues[self.current_index])
                else:
                    self._next_dialogue()
    
    def _next_dialogue(self):
        """下一段对话"""
        if self.current_index < len(self.dialogues) - 1:
            self.current_index += 1
            self.animation_progress = 0.0
            self.text_visible = 0
            self.is_complete = False
        else:
            self.manager.set_state(self.next_state, self.transition_data)
    
    def update(self, delta_time: float):
        """更新对话框"""
        if not self.is_complete:
            self.animation_progress += delta_time * 60
            self.text_visible = min(int(self.animation_progress), 
                                   len(self.dialogues[self.current_index]))
            
            if self.text_visible >= len(self.dialogues[self.current_index]):
                self.is_complete = True
    
    def render(self, screen: pygame.Surface):
        """渲染对话框"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill((0, 0, 0, 128))
        
        self._draw_dim_background(screen, screen_width, screen_height)
        
        self._draw_dialogue_box(screen)
        
        self._draw_speaker(screen)
        
        self._draw_text(screen)
        
        self._draw_continue_indicator(screen)
    
    def _draw_dim_background(self, screen: pygame.Surface, width: int, height: int):
        """绘制半透明背景"""
        dim_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        dim_surface.fill((0, 0, 0, 150))
        screen.blit(dim_surface, (0, 0))
    
    def _draw_dialogue_box(self, screen: pygame.Surface):
        """绘制精美对话框"""
        if self.dialogue_box_rect:
            self.draw_panel(screen, self.dialogue_box_rect, style='glass', alpha=240)
            
            if self.dialogue_box_rect.width > 40 and self.dialogue_box_rect.height > 40:
                indicator_rect = pygame.Rect(
                    self.dialogue_box_rect.centerx - 15,
                    self.dialogue_box_rect.top - 15,
                    30,
                    20
                )
                pygame.draw.polygon(screen, (150, 180, 220), 
                                   [(indicator_rect.left, indicator_rect.bottom),
                                    (indicator_rect.centerx, indicator_rect.top),
                                    (indicator_rect.right, indicator_rect.bottom)])
            
            pygame.draw.line(screen, (150, 180, 220), 
                           (self.dialogue_box_rect.left + 30, self.dialogue_box_rect.top + 55),
                           (self.dialogue_box_rect.right - 30, self.dialogue_box_rect.top + 55), 2)
            
            corner_size = 20
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.left + 10, self.dialogue_box_rect.top + 10),
                           (self.dialogue_box_rect.left + 10, self.dialogue_box_rect.top + corner_size), 3)
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.left + 10, self.dialogue_box_rect.top + 10),
                           (self.dialogue_box_rect.left + corner_size, self.dialogue_box_rect.top + 10), 3)
            
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.right - 10, self.dialogue_box_rect.top + 10),
                           (self.dialogue_box_rect.right - 10, self.dialogue_box_rect.top + corner_size), 3)
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.right - 10, self.dialogue_box_rect.top + 10),
                           (self.dialogue_box_rect.right - corner_size, self.dialogue_box_rect.top + 10), 3)
            
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.left + 10, self.dialogue_box_rect.bottom - 10),
                           (self.dialogue_box_rect.left + 10, self.dialogue_box_rect.bottom - corner_size), 3)
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.left + 10, self.dialogue_box_rect.bottom - 10),
                           (self.dialogue_box_rect.left + corner_size, self.dialogue_box_rect.bottom - 10), 3)
            
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.right - 10, self.dialogue_box_rect.bottom - 10),
                           (self.dialogue_box_rect.right - 10, self.dialogue_box_rect.bottom - corner_size), 3)
            pygame.draw.line(screen, (100, 149, 237), 
                           (self.dialogue_box_rect.right - 10, self.dialogue_box_rect.bottom - 10),
                           (self.dialogue_box_rect.right - corner_size, self.dialogue_box_rect.bottom - 10), 3)
    
    def _draw_speaker(self, screen: pygame.Surface):
        """绘制说话者"""
        if self.dialogue_box_rect and 'small' in self.config.fonts:
            speaker_text = self.config.fonts['small'].render(
                f'【{self.speaker}】', True, (70, 70, 120)
            )
            screen.blit(speaker_text, 
                       (self.dialogue_box_rect.left + 30, self.dialogue_box_rect.top + 15))
    
    def _draw_text(self, screen: pygame.Surface):
        """绘制对话文本"""
        if self.dialogue_box_rect and 'medium' in self.config.fonts:
            current_text = self.dialogues[self.current_index][:self.text_visible]
            
            words = current_text.split(' ')
            lines = []
            current_line = ''
            
            max_width = self.dialogue_box_rect.width - 60
            
            for char in current_text:
                test_line = current_line + char
                test_surface = self.config.fonts['medium'].render(test_line, True, (0, 0, 0))
                
                if test_surface.get_width() <= max_width:
                    current_line = test_line
                else:
                    lines.append(current_line)
                    current_line = char
            
            if current_line:
                lines.append(current_line)
            
            y_start = self.dialogue_box_rect.top + 70
            line_spacing = 45
            
            for i, line in enumerate(lines):
                text_surface = self.config.fonts['medium'].render(line, True, (50, 50, 50))
                screen.blit(text_surface, 
                           (self.dialogue_box_rect.left + 30, y_start + i * line_spacing))
    
    def _draw_continue_indicator(self, screen: pygame.Surface):
        """绘制继续指示"""
        if self.is_complete and self.dialogue_box_rect:
            indicator_time = pygame.time.get_ticks() // 500
            
            if indicator_time % 2 == 0:
                if 'tiny' in self.config.fonts:
                    indicator = self.config.fonts['tiny'].render('点击继续...', True, (100, 100, 100))
                    screen.blit(indicator, 
                               (self.dialogue_box_rect.right - indicator.get_width() - 20,
                                self.dialogue_box_rect.bottom - 30))
