#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
标题界面状态模块
"""

import pygame
from .base_state import BaseState


class TitleState(BaseState):
    """标题界面状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.title_animation = 0.0
        self.buttons = {}
        self.selected_button = None
    
    def _on_enter(self, transition_data=None):
        """进入标题界面"""
        self.title_animation = 0.0
        self._setup_buttons()
    
    def _setup_buttons(self):
        """设置按钮"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        button_width, button_height = 200, 60
        spacing = 30
        
        start_x = (screen_width - button_width) // 2
        start_y = screen_height // 2 + 50
        
        self.buttons = {
            'start': {
                'rect': pygame.Rect(start_x, start_y, button_width, button_height),
                'text': '开始游戏',
                'hover': False
            },
            'continue': {
                'rect': pygame.Rect(start_x, start_y + button_height + spacing, 
                                   button_width, button_height),
                'text': '继续游戏',
                'hover': False
            },
            'options': {
                'rect': pygame.Rect(start_x, start_y + 2 * (button_height + spacing), 
                                   button_width, button_height),
                'text': '设置',
                'hover': False
            },
            'quit': {
                'rect': pygame.Rect(start_x, start_y + 3 * (button_height + spacing), 
                                   button_width, button_height),
                'text': '退出游戏',
                'hover': False
            }
        }
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.MOUSEMOTION:
            for name, button in self.buttons.items():
                button['hover'] = button['rect'].collidepoint(event.pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                for name, button in self.buttons.items():
                    if button['rect'].collidepoint(event.pos):
                        self._handle_button_click(name)
    
    def _handle_button_click(self, button_name: str):
        """处理按钮点击"""
        if button_name == 'start':
            self.game_engine.reset_game()
            self._show_intro_dialogue()
        elif button_name == 'continue':
            if self.game_engine.load_game():
                self.manager.set_state('game')
            else:
                self._show_message('没有找到存档！')
        elif button_name == 'options':
            self._show_options()
        elif button_name == 'quit':
            pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def _show_intro_dialogue(self):
        """显示开场对话"""
        intro_text = [
            '欢迎来到记忆宫殿...',
            '这里保存着一段被遗忘的记忆。',
            '你需要收集散落在各个房间的记忆碎片，',
            '解开谜题，找到真相。',
            '记住：每一个选择都可能影响结局。',
            '准备好了吗？'
        ]
        
        self.manager.set_state('dialogue', {
            'dialogues': intro_text,
            'next_state': 'game',
            'speaker': '系统'
        })
    
    def _show_message(self, message: str):
        """显示消息"""
        self.manager.set_state('dialogue', {
            'dialogues': [message],
            'next_state': 'title',
            'speaker': '系统'
        })
    
    def _show_options(self):
        """显示设置"""
        self.manager.set_state('dialogue', {
            'dialogues': ['设置功能正在开发中...'],
            'next_state': 'title',
            'speaker': '系统'
        })
    
    def update(self, delta_time: float):
        """更新标题界面"""
        self.title_animation += delta_time * 2
    
    def render(self, screen: pygame.Surface):
        """渲染标题界面"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill((200, 220, 255))
        
        self._draw_background(screen, screen_width, screen_height)
        
        self._draw_title(screen, screen_width, screen_height)
        
        self._draw_buttons(screen)
        
        self._draw_version(screen, screen_width, screen_height)
    
    def _draw_background(self, screen: pygame.Surface, width: int, height: int):
        """绘制背景装饰"""
        for i in range(20):
            x = int((i * 120 + self.title_animation * 50) % (width + 100)) - 50
            y = int(height // 2 + pygame.math.sin(self.title_animation + i) * 50)
            pygame.draw.circle(screen, (255, 255, 255, 128), (x, y), 
                             int(10 + pygame.math.sin(self.title_animation + i * 0.5) * 5))
    
    def _draw_title(self, screen: pygame.Surface, width: int, height: int):
        """绘制标题"""
        title_y = height // 3
        subtitle_y = title_y + 100
        
        title_y_offset = int(pygame.math.sin(self.title_animation) * 10)
        
        if 'title' in self.config.fonts:
            title = self.config.fonts['title'].render('记忆宫殿', True, (70, 70, 120))
            title_shadow = self.config.fonts['title'].render('记忆宫殿', True, (100, 100, 150, 128))
            
            shadow_offset = 3
            screen.blit(title_shadow, 
                       (width // 2 - title.get_width() // 2 + shadow_offset, 
                        title_y + title_y_offset + shadow_offset))
            screen.blit(title, 
                       (width // 2 - title.get_width() // 2, 
                        title_y + title_y_offset))
        
        if 'subtitle' in self.config.fonts:
            subtitle = self.config.fonts['subtitle'].render('Memory Palace', True, (100, 100, 150))
            screen.blit(subtitle, 
                       (width // 2 - subtitle.get_width() // 2, 
                        subtitle_y + title_y_offset))
    
    def _draw_buttons(self, screen: pygame.Surface):
        """绘制按钮"""
        for name, button in self.buttons.items():
            color = (135, 206, 250) if button['hover'] else (100, 149, 237)
            self.draw_button(screen, button['text'], 
                           (button['rect'].x, button['rect'].y),
                           (button['rect'].width, button['rect'].height),
                           color, button['hover'])
    
    def _draw_version(self, screen: pygame.Surface, width: int, height: int):
        """绘制版本信息"""
        if 'tiny' in self.config.fonts:
            version = self.config.fonts['tiny'].render('版本 1.0.0', True, (150, 150, 150))
            screen.blit(version, (width - version.get_width() - 20, height - 40))
