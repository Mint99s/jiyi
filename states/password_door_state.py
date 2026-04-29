#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
密码门状态模块
"""

import pygame
from typing import Dict, Any, List
from .base_state import BaseState


class PasswordDoorState(BaseState):
    """密码门状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.door_name: str = ''
        self.door_data: Dict[str, Any] = {}
        self.next_state: str = 'game'
        self.transition_data: Dict[str, Any] = {}
        
        self.password: str = ''
        self.input_password: str = ''
        self.max_length: int = 4
        
        self.number_buttons: List[Dict[str, Any]] = []
        self.back_button_rect = None
        self.clear_button_rect = None
        self.confirm_button_rect = None
        
        self.is_unlocked: bool = False
        self.show_result: bool = False
        self.result_message: str = ''
        self.result_timer: float = 0.0
    
    def _on_enter(self, transition_data=None):
        """进入密码门状态"""
        self.transition_data = transition_data or {}
        self.door_name = self.transition_data.get('door_name', '')
        self.door_data = self.transition_data.get('door_data', {})
        self.next_state = self.transition_data.get('next_state', 'game')
        
        self.password = self.door_data.get('password', '0000')
        self.max_length = len(self.password) if self.password else 4
        
        self.input_password = ''
        self.is_unlocked = False
        self.show_result = False
        
        self._setup_buttons()
    
    def _setup_buttons(self):
        """设置按钮"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        self.back_button_rect = pygame.Rect(50, 50, 120, 45)
        self.clear_button_rect = pygame.Rect(screen_width - 280, 50, 120, 45)
        self.confirm_button_rect = pygame.Rect(screen_width - 140, 50, 100, 45)
        
        button_size = 80
        spacing = 20
        start_x = (screen_width - 3 * button_size - 2 * spacing) // 2
        start_y = 350
        
        self.number_buttons = []
        for row in range(3):
            for col in range(3):
                number = row * 3 + col + 1
                x = start_x + col * (button_size + spacing)
                y = start_y + row * (button_size + spacing)
                
                self.number_buttons.append({
                    'number': str(number),
                    'rect': pygame.Rect(x, y, button_size, button_size)
                })
        
        zero_x = start_x + button_size + spacing
        zero_y = start_y + 3 * (button_size + spacing)
        self.number_buttons.append({
            'number': '0',
            'rect': pygame.Rect(zero_x, zero_y, button_size, button_size)
        })
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._close_door()
                return
            
            if event.key == pygame.K_BACKSPACE:
                self.input_password = self.input_password[:-1]
                return
            
            if event.key == pygame.K_RETURN:
                self._try_unlock()
                return
            
            if pygame.K_0 <= event.key <= pygame.K_9:
                if len(self.input_password) < self.max_length:
                    self.input_password += str(event.key - pygame.K_0)
                return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_button_rect and self.back_button_rect.collidepoint(event.pos):
                    self._close_door()
                    return
                
                if self.clear_button_rect and self.clear_button_rect.collidepoint(event.pos):
                    self.input_password = ''
                    self.show_result = False
                    return
                
                if self.confirm_button_rect and self.confirm_button_rect.collidepoint(event.pos):
                    self._try_unlock()
                    return
                
                for button in self.number_buttons:
                    if button['rect'].collidepoint(event.pos):
                        if len(self.input_password) < self.max_length:
                            self.input_password += button['number']
                        return
    
    def _try_unlock(self):
        """尝试解锁"""
        if len(self.input_password) < self.max_length:
            self.show_result = True
            self.result_message = f'请输入 {self.max_length} 位密码！'
            self.result_timer = 2.0
            return
        
        if self.input_password == self.password:
            self.is_unlocked = True
            self.show_result = True
            self.result_message = '密码正确！门已打开！'
            self.result_timer = 2.0
            
            if self.door_name not in self.game_engine.game_state['unlocked_doors']:
                self.game_engine.game_state['unlocked_doors'].append(self.door_name)
        else:
            self.show_result = True
            self.result_message = '密码错误！再试一次。'
            self.result_timer = 2.0
            self.input_password = ''
    
    def _close_door(self):
        """关闭密码门"""
        self.manager.set_state(self.next_state, self.transition_data)
    
    def update(self, delta_time: float):
        """更新状态"""
        if self.result_timer > 0:
            self.result_timer -= delta_time
            if self.result_timer <= 0 and self.is_unlocked:
                self._show_success_dialogue()
    
    def _show_success_dialogue(self):
        """显示成功对话"""
        self.manager.set_state('dialogue', {
            'dialogues': [
                f'{self.door_data.get("name", "这扇门")}已打开！',
                f'通往：{self.resource_manager.get_room(self.door_data.get("to_room", "")).get("name", "未知区域")}'
            ],
            'next_state': self.next_state,
            'speaker': '系统'
        })
    
    def render(self, screen: pygame.Surface):
        """渲染密码门"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill((50, 50, 70))
        
        self._draw_background(screen, screen_width, screen_height)
        
        self._draw_title(screen, screen_width, screen_height)
        
        self._draw_password_display(screen, screen_width, screen_height)
        
        self._draw_buttons(screen)
        
        self._draw_number_buttons(screen)
        
        self._draw_hint(screen, screen_width, screen_height)
        
        self._draw_result(screen, screen_width, screen_height)
    
    def _draw_background(self, screen: pygame.Surface, width: int, height: int):
        """绘制背景"""
        dim_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        dim_surface.fill((0, 0, 0, 180))
        screen.blit(dim_surface, (0, 0))
        
        door_rect = pygame.Rect(
            (width - 200) // 2,
            (height - 350) // 2,
            200,
            350
        )
        
        pygame.draw.rect(screen, (80, 60, 40), door_rect)
        pygame.draw.rect(screen, (60, 40, 20), door_rect, 5)
        
        pygame.draw.circle(screen, (212, 175, 55), 
                         (door_rect.right - 25, door_rect.centery), 12)
        
        pygame.draw.rect(screen, (100, 100, 100), 
                        (door_rect.centerx - 30, door_rect.centery - 10, 60, 20))
    
    def _draw_title(self, screen: pygame.Surface, width: int, height: int):
        """绘制标题"""
        if 'large' in self.config.fonts:
            title = self.config.fonts['large'].render(
                '密码门', True, (255, 215, 0)
            )
            title_rect = title.get_rect(centerx=width // 2, top=60)
            screen.blit(title, title_rect)
        
        if 'small' in self.config.fonts:
            door_name = self.door_data.get('name', '神秘之门')
            desc = self.config.fonts['small'].render(
                door_name, True, (200, 200, 200)
            )
            desc_rect = desc.get_rect(centerx=width // 2, top=130)
            screen.blit(desc, desc_rect)
        
        if self.back_button_rect:
            back_hover = self.is_hovered(self.back_button_rect)
            self.draw_button(screen, '返回', 
                           (self.back_button_rect.x, self.back_button_rect.y),
                           (self.back_button_rect.width, self.back_button_rect.height),
                           hover=back_hover)
        
        if self.clear_button_rect:
            clear_hover = self.is_hovered(self.clear_button_rect)
            self.draw_button(screen, '清除', 
                           (self.clear_button_rect.x, self.clear_button_rect.y),
                           (self.clear_button_rect.width, self.clear_button_rect.height),
                           hover=clear_hover)
        
        if self.confirm_button_rect:
            confirm_hover = self.is_hovered(self.confirm_button_rect)
            self.draw_button(screen, '确认', 
                           (self.confirm_button_rect.x, self.confirm_button_rect.y),
                           (self.confirm_button_rect.width, self.confirm_button_rect.height),
                           color=(50, 150, 50),
                           hover=confirm_hover)
    
    def _draw_password_display(self, screen: pygame.Surface, width: int, height: int):
        """绘制密码显示"""
        display_width = 300
        display_height = 80
        display_rect = pygame.Rect(
            (width - display_width) // 2,
            200,
            display_width,
            display_height
        )
        
        pygame.draw.rect(screen, (0, 0, 0), display_rect, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 100), display_rect, 3, border_radius=10)
        
        digit_width = display_width // self.max_length
        for i in range(self.max_length):
            digit_rect = pygame.Rect(
                display_rect.x + i * digit_width + 10,
                display_rect.y + 10,
                digit_width - 20,
                display_height - 20
            )
            
            pygame.draw.rect(screen, (30, 30, 50), digit_rect, border_radius=5)
            
            if i < len(self.input_password):
                if 'large' in self.config.fonts:
                    digit_text = self.config.fonts['large'].render(
                        self.input_password[i], True, (0, 255, 0)
                    )
                    digit_rect = digit_text.get_rect(center=digit_rect.center)
                    screen.blit(digit_text, digit_rect)
            else:
                if 'large' in self.config.fonts:
                    digit_text = self.config.fonts['large'].render(
                        '_', True, (50, 50, 50)
                    )
                    digit_rect = digit_text.get_rect(center=digit_rect.center)
                    screen.blit(digit_text, digit_rect)
    
    def _draw_buttons(self, screen: pygame.Surface):
        """绘制按钮"""
        pass
    
    def _draw_number_buttons(self, screen: pygame.Surface):
        """绘制数字按钮"""
        for button in self.number_buttons:
            is_hovered = self.is_hovered(button['rect'])
            
            if is_hovered:
                color = (100, 149, 237)
            else:
                color = (70, 130, 180)
            
            pygame.draw.rect(screen, color, button['rect'], border_radius=10)
            pygame.draw.rect(screen, (30, 144, 255), button['rect'], 3, border_radius=8)
            
            if 'large' in self.config.fonts:
                number_text = self.config.fonts['large'].render(
                    button['number'], True, (255, 255, 255)
                )
                number_rect = number_text.get_rect(center=button['rect'].center)
                screen.blit(number_text, number_rect)
    
    def _draw_hint(self, screen: pygame.Surface, width: int, height: int):
        """绘制提示"""
        hint = self.door_data.get('description', '')
        if hint and 'tiny' in self.config.fonts:
            hint_text = self.config.fonts['tiny'].render(
                f'提示：{hint}', True, (150, 150, 150)
            )
            hint_rect = hint_text.get_rect(centerx=width // 2, bottom=height - 30)
            screen.blit(hint_text, hint_rect)
    
    def _draw_result(self, screen: pygame.Surface, width: int, height: int):
        """绘制结果"""
        if self.show_result and 'medium' in self.config.fonts:
            result_color = (0, 255, 0) if self.is_unlocked else (255, 100, 100)
            result_surface = self.config.fonts['medium'].render(
                self.result_message, True, result_color
            )
            
            bg_rect = pygame.Rect(
                (width - result_surface.get_width() - 40) // 2,
                280,
                result_surface.get_width() + 40,
                result_surface.get_height() + 20
            )
            
            pygame.draw.rect(screen, (0, 0, 0, 200), bg_rect, border_radius=10)
            pygame.draw.rect(screen, result_color, bg_rect, 2, border_radius=10)
            
            result_rect = result_surface.get_rect(center=bg_rect.center)
            screen.blit(result_surface, result_rect)
