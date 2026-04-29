#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
结局状态模块
"""

import pygame
from typing import Dict, Any, List
from .base_state import BaseState


class EndingState(BaseState):
    """结局状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.ending_type: str = ''
        self.ending_data: Dict[str, Any] = {}
        self.transition_data: Dict[str, Any] = {}
        
        self.dialogue_index: int = 0
        self.text_visible: int = 0
        self.animation_progress: float = 0.0
        self.is_complete: bool = False
        self.is_ending_complete: bool = False
        
        self.replay_button_rect = None
        self.title_button_rect = None
        self.quit_button_rect = None
        
        self.background_color: tuple = (0, 0, 0)
        self.text_color: tuple = (255, 255, 255)
    
    def _on_enter(self, transition_data=None):
        """进入结局状态"""
        self.transition_data = transition_data or {}
        self.ending_type = self.transition_data.get('ending_type', 'neutral')
        
        self._determine_ending()
        self._setup_buttons()
        
        self.dialogue_index = 0
        self.text_visible = 0
        self.animation_progress = 0.0
        self.is_complete = False
        self.is_ending_complete = False
    
    def _determine_ending(self):
        """确定结局类型"""
        fragments = len(self.game_engine.game_state['collected_fragments'])
        puzzles = len(self.game_engine.game_state['solved_puzzles'])
        
        endings = {
            'perfect': {
                'name': '完美结局',
                'background': (255, 215, 0),
                'text_color': (50, 50, 50),
                'dialogues': [
                    '所有的记忆碎片都被收集了...',
                    '每一个谜题都被解开了...',
                    '记忆宫殿完整地呈现在你面前。',
                    '',
                    '你想起了一切：',
                    '那个夏天，那片花园，那些人...',
                    '',
                    '记忆也许会褪色，但永远不会消失。',
                    '珍惜当下，因为每一刻都值得被记住。',
                    '',
                    '【完美结局】',
                    '你找到了完整的自己。'
                ]
            },
            'good': {
                'name': '好结局',
                'background': (100, 200, 100),
                'text_color': (255, 255, 255),
                'dialogues': [
                    '大部分记忆已经恢复...',
                    '你找到了那些最重要的碎片。',
                    '',
                    '也许不是所有记忆都值得被记住，',
                    '但那些珍贵的，你已经找回了。',
                    '',
                    '【好结局】',
                    '你找回了最重要的记忆。'
                ]
            },
            'neutral': {
                'name': '普通结局',
                'background': (150, 150, 150),
                'text_color': (255, 255, 255),
                'dialogues': [
                    '时间到了...',
                    '你没能找回所有的记忆。',
                    '',
                    '也许有些记忆注定要被遗忘，',
                    '这也是一种选择。',
                    '',
                    '【普通结局】',
                    '有些事，忘记也许更好。'
                ]
            },
            'bad': {
                'name': '悲伤结局',
                'background': (100, 50, 50),
                'text_color': (200, 200, 200),
                'dialogues': [
                    '记忆宫殿崩塌了...',
                    '你几乎什么都没有找回。',
                    '',
                    '也许是记忆不想被想起，',
                    '也许是你自己选择了遗忘...',
                    '',
                    '【悲伤结局】',
                    '过去的，就让它过去吧。'
                ]
            }
        }
        
        if fragments >= 6 and puzzles >= 4:
            self.ending_type = 'perfect'
        elif fragments >= 4 and puzzles >= 2:
            self.ending_type = 'good'
        elif fragments >= 2:
            self.ending_type = 'neutral'
        else:
            self.ending_type = 'bad'
        
        if self.ending_type in endings:
            self.ending_data = endings[self.ending_type]
            self.background_color = self.ending_data['background']
            self.text_color = self.ending_data['text_color']
        
        self.game_engine.game_state['ending_achieved'] = self.ending_type
    
    def _setup_buttons(self):
        """设置按钮"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        button_width = 150
        button_height = 50
        spacing = 30
        
        total_width = 3 * button_width + 2 * spacing
        start_x = (screen_width - total_width) // 2
        start_y = screen_height - 100
        
        self.replay_button_rect = pygame.Rect(
            start_x, start_y, button_width, button_height
        )
        self.title_button_rect = pygame.Rect(
            start_x + button_width + spacing, start_y, button_width, button_height
        )
        self.quit_button_rect = pygame.Rect(
            start_x + 2 * (button_width + spacing), start_y, button_width, button_height
        )
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.is_ending_complete:
                    if self.replay_button_rect and self.replay_button_rect.collidepoint(event.pos):
                        self._replay_game()
                        return
                    
                    if self.title_button_rect and self.title_button_rect.collidepoint(event.pos):
                        self._go_to_title()
                        return
                    
                    if self.quit_button_rect and self.quit_button_rect.collidepoint(event.pos):
                        self._quit_game()
                        return
                else:
                    if not self.is_complete:
                        self.is_complete = True
                        self.text_visible = len(self.ending_data.get('dialogues', [])[self.dialogue_index])
                    else:
                        self._next_dialogue()
        
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_SPACE, pygame.K_RETURN, pygame.K_RIGHT]:
                if self.is_ending_complete:
                    pass
                else:
                    if not self.is_complete:
                        self.is_complete = True
                        self.text_visible = len(self.ending_data.get('dialogues', [])[self.dialogue_index])
                    else:
                        self._next_dialogue()
    
    def _next_dialogue(self):
        """下一段对话"""
        dialogues = self.ending_data.get('dialogues', [])
        
        if self.dialogue_index < len(dialogues) - 1:
            self.dialogue_index += 1
            self.animation_progress = 0.0
            self.text_visible = 0
            self.is_complete = False
        else:
            self.is_ending_complete = True
    
    def _replay_game(self):
        """重新开始游戏"""
        self.game_engine.reset_game()
        self.manager.set_state('title')
    
    def _go_to_title(self):
        """返回标题"""
        self.manager.set_state('title')
    
    def _quit_game(self):
        """退出游戏"""
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def update(self, delta_time: float):
        """更新状态"""
        if not self.is_complete and not self.is_ending_complete:
            dialogues = self.ending_data.get('dialogues', [])
            if self.dialogue_index < len(dialogues):
                current_text = dialogues[self.dialogue_index]
                self.animation_progress += delta_time * 40
                self.text_visible = min(int(self.animation_progress), len(current_text))
                
                if self.text_visible >= len(current_text):
                    self.is_complete = True
    
    def render(self, screen: pygame.Surface):
        """渲染结局"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill(self.background_color)
        
        if not self.is_ending_complete:
            self._draw_ending_title(screen, screen_width, screen_height)
            self._draw_dialogue(screen, screen_width, screen_height)
        else:
            self._draw_ending_complete(screen, screen_width, screen_height)
            self._draw_ending_buttons(screen)
    
    def _draw_ending_title(self, screen: pygame.Surface, width: int, height: int):
        """绘制结局标题"""
        if 'large' in self.config.fonts:
            ending_name = self.ending_data.get('name', '结局')
            title = self.config.fonts['large'].render(
                ending_name, True, self.text_color
            )
            title_rect = title.get_rect(centerx=width // 2, top=80)
            screen.blit(title, title_rect)
    
    def _draw_dialogue(self, screen: pygame.Surface, width: int, height: int):
        """绘制对话"""
        dialogues = self.ending_data.get('dialogues', [])
        if self.dialogue_index >= len(dialogues):
            return
        
        current_text = dialogues[self.dialogue_index][:self.text_visible]
        
        box_width = width - 200
        box_height = 200
        box_rect = pygame.Rect(
            (width - box_width) // 2,
            height // 2 - 50,
            box_width,
            box_height
        )
        
        pygame.draw.rect(screen, (0, 0, 0, 180), box_rect, border_radius=15)
        pygame.draw.rect(screen, self.text_color, box_rect, 2, border_radius=13)
        
        if 'medium' in self.config.fonts:
            lines = []
            current_line = ''
            max_width = box_width - 60
            
            for char in current_text:
                test_line = current_line + char
                test_surface = self.config.fonts['medium'].render(test_line, True, self.text_color)
                
                if test_surface.get_width() <= max_width:
                    current_line = test_line
                else:
                    lines.append(current_line)
                    current_line = char
            
            if current_line:
                lines.append(current_line)
            
            line_spacing = 45
            total_height = len(lines) * line_spacing
            start_y = box_rect.centery - total_height // 2
            
            for i, line in enumerate(lines):
                text_surface = self.config.fonts['medium'].render(line, True, self.text_color)
                text_rect = text_surface.get_rect(
                    centerx=box_rect.centerx,
                    top=start_y + i * line_spacing
                )
                screen.blit(text_surface, text_rect)
        
        if self.is_complete:
            indicator_time = pygame.time.get_ticks() // 500
            if indicator_time % 2 == 0:
                if 'tiny' in self.config.fonts:
                    indicator = self.config.fonts['tiny'].render(
                        '点击继续...', True, self.text_color
                    )
                    screen.blit(indicator, 
                              (box_rect.right - indicator.get_width() - 20,
                               box_rect.bottom - 30))
    
    def _draw_ending_complete(self, screen: pygame.Surface, width: int, height: int):
        """绘制结局完成"""
        if 'title' in self.config.fonts:
            ending_name = self.ending_data.get('name', '结局')
            title = self.config.fonts['title'].render(
                ending_name, True, self.text_color
            )
            title_rect = title.get_rect(centerx=width // 2, y=height // 3)
            screen.blit(title, title_rect)
        
        if 'subtitle' in self.config.fonts:
            fragments = len(self.game_engine.game_state['collected_fragments'])
            puzzles = len(self.game_engine.game_state['solved_puzzles'])
            
            stats_text = f'收集碎片：{fragments}/6  |  解开谜题：{puzzles}'
            stats = self.config.fonts['subtitle'].render(
                stats_text, True, self.text_color
            )
            stats_rect = stats.get_rect(centerx=width // 2, y=height // 2)
            screen.blit(stats, stats_rect)
        
        dialogues = self.ending_data.get('dialogues', [])
        if dialogues and 'small' in self.config.fonts:
            final_text = dialogues[-1]
            final = self.config.fonts['small'].render(
                final_text, True, self.text_color
            )
            final_rect = final.get_rect(centerx=width // 2, y=height // 2 + 80)
            screen.blit(final, final_rect)
    
    def _draw_ending_buttons(self, screen: pygame.Surface):
        """绘制结局按钮"""
        if self.replay_button_rect:
            replay_hover = self.is_hovered(self.replay_button_rect)
            self.draw_button(screen, '重新开始', 
                           (self.replay_button_rect.x, self.replay_button_rect.y),
                           (self.replay_button_rect.width, self.replay_button_rect.height),
                           hover=replay_hover)
        
        if self.title_button_rect:
            title_hover = self.is_hovered(self.title_button_rect)
            self.draw_button(screen, '返回标题', 
                           (self.title_button_rect.x, self.title_button_rect.y),
                           (self.title_button_rect.width, self.title_button_rect.height),
                           hover=title_hover)
        
        if self.quit_button_rect:
            quit_hover = self.is_hovered(self.quit_button_rect)
            self.draw_button(screen, '退出游戏', 
                           (self.quit_button_rect.x, self.quit_button_rect.y),
                           (self.quit_button_rect.width, self.quit_button_rect.height),
                           color=(150, 50, 50),
                           hover=quit_hover)
