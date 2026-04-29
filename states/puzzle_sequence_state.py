#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
顺序还原谜题状态模块
"""

import pygame
import random
from typing import Dict, Any, List
from .base_state import BaseState


class PuzzleSequenceState(BaseState):
    """顺序还原谜题状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.puzzle_data: Dict[str, Any] = {}
        self.next_state: str = 'game'
        self.transition_data: Dict[str, Any] = {}
        
        self.sequence_items: List[Dict[str, Any]] = []
        self.correct_order: List[int] = []
        self.player_order: List[int] = []
        self.slots: List[pygame.Rect] = []
        self.items: List[Dict[str, Any]] = []
        
        self.selected_item: Dict[str, Any] = None
        self.back_button_rect = None
        self.reset_button_rect = None
        self.confirm_button_rect = None
        
        self.is_solved: bool = False
        self.show_result: bool = False
        self.result_message: str = ''
        self.result_timer: float = 0.0
    
    def _on_enter(self, transition_data=None):
        """进入谜题状态"""
        self.transition_data = transition_data or {}
        self.puzzle_data = self.transition_data.get('puzzle_data', self._get_default_puzzle())
        self.next_state = self.transition_data.get('next_state', 'game')
        
        self._setup_puzzle()
        self._setup_buttons()
        self.is_solved = False
        self.show_result = False
    
    def _get_default_puzzle(self) -> Dict[str, Any]:
        """获取默认谜题数据"""
        return {
            'name': '记忆顺序',
            'description': '按照正确的顺序排列这些符号。',
            'items': [
                {'symbol': 'symbol_sun', 'name': '太阳', 'order': 1},
                {'symbol': 'symbol_moon', 'name': '月亮', 'order': 2},
                {'symbol': 'symbol_star', 'name': '星星', 'order': 3},
                {'symbol': 'symbol_heart', 'name': '心形', 'order': 4}
            ],
            'hint': '太阳升起，月亮落下，星星闪烁，心在跳动。'
        }
    
    def _setup_puzzle(self):
        """设置谜题"""
        self.sequence_items = []
        items_data = self.puzzle_data.get('items', [])
        
        for i, item_data in enumerate(items_data):
            symbol_name = item_data.get('symbol')
            symbol_data = self.resource_manager.get_symbol(symbol_name)
            symbol_image = self.resource_manager.get_asset(f'symbol_{symbol_name}')
            
            self.sequence_items.append({
                'id': i,
                'data': item_data,
                'symbol_data': symbol_data,
                'image': symbol_image,
                'correct_order': item_data.get('order', i + 1)
            })
        
        self.correct_order = sorted(range(len(self.sequence_items)), 
                                     key=lambda x: self.sequence_items[x]['correct_order'])
        
        self.items = self.sequence_items.copy()
        random.shuffle(self.items)
        
        self.player_order = [-1] * len(self.sequence_items)
        
        screen_width, screen_height = self.config.SCREEN_SIZE
        slot_size = 100
        spacing = 30
        
        total_width = len(self.items) * slot_size + (len(self.items) - 1) * spacing
        start_x = (screen_width - total_width) // 2
        start_y = 250
        
        self.slots = []
        for i in range(len(self.items)):
            x = start_x + i * (slot_size + spacing)
            self.slots.append(pygame.Rect(x, start_y, slot_size, slot_size))
        
        available_start_y = 500
        self.available_positions = []
        for i in range(len(self.items)):
            x = start_x + i * (slot_size + spacing)
            self.available_positions.append((x, available_start_y))
    
    def _setup_buttons(self):
        """设置按钮"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        self.back_button_rect = pygame.Rect(50, 50, 120, 45)
        self.reset_button_rect = pygame.Rect(screen_width - 280, 50, 120, 45)
        self.confirm_button_rect = pygame.Rect(screen_width - 140, 50, 100, 45)
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._close_puzzle()
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_button_rect and self.back_button_rect.collidepoint(event.pos):
                    self._close_puzzle()
                    return
                
                if self.reset_button_rect and self.reset_button_rect.collidepoint(event.pos):
                    self._reset_puzzle()
                    return
                
                if self.confirm_button_rect and self.confirm_button_rect.collidepoint(event.pos):
                    self._check_solution()
                    return
                
                if not self.is_solved:
                    self._handle_item_click(event.pos)
    
    def _handle_item_click(self, pos: tuple):
        """处理物品点击"""
        for i, slot_rect in enumerate(self.slots):
            if slot_rect.collidepoint(pos):
                if self.player_order[i] != -1:
                    item_id = self.player_order[i]
                    self.player_order[i] = -1
                    self.selected_item = None
                return
        
        for i, item in enumerate(self.items):
            if item['id'] not in self.player_order:
                item_rect = pygame.Rect(
                    self.available_positions[i][0], 
                    self.available_positions[i][1],
                    100, 100
                )
                if item_rect.collidepoint(pos):
                    self._place_item(item)
                    return
        
        if self.selected_item:
            self.selected_item = None
    
    def _place_item(self, item: Dict[str, Any]):
        """放置物品"""
        for i, slot_rect in enumerate(self.slots):
            if self.player_order[i] == -1:
                self.player_order[i] = item['id']
                break
    
    def _reset_puzzle(self):
        """重置谜题"""
        self.player_order = [-1] * len(self.sequence_items)
        random.shuffle(self.items)
        self.show_result = False
        self.result_message = ''
    
    def _check_solution(self):
        """检查解答"""
        if -1 in self.player_order:
            self.show_result = True
            self.result_message = '请填满所有位置！'
            self.result_timer = 2.0
            return
        
        correct = True
        for i, item_id in enumerate(self.player_order):
            if item_id != self.correct_order[i]:
                correct = False
                break
        
        if correct:
            self.is_solved = True
            self.show_result = True
            self.result_message = '太棒了！谜题解开了！'
            self.result_timer = 2.0
            
            puzzle_name = self.puzzle_data.get('name', '未知谜题')
            if puzzle_name not in self.game_engine.game_state['solved_puzzles']:
                self.game_engine.game_state['solved_puzzles'].append(puzzle_name)
        else:
            self.show_result = True
            self.result_message = '顺序不对，再试一次！'
            self.result_timer = 2.0
    
    def _close_puzzle(self):
        """关闭谜题"""
        self.manager.set_state(self.next_state, self.transition_data)
    
    def update(self, delta_time: float):
        """更新谜题状态"""
        if self.result_timer > 0:
            self.result_timer -= delta_time
            if self.result_timer <= 0 and self.is_solved:
                self._show_success_dialogue()
    
    def _show_success_dialogue(self):
        """显示成功对话"""
        self.manager.set_state('dialogue', {
            'dialogues': [
                f'谜题解开：{self.puzzle_data.get("name", "未知谜题")}',
                f'{self.puzzle_data.get("description", "")}',
                '你的记忆力正在恢复...'
            ],
            'next_state': self.next_state,
            'speaker': '系统'
        })
    
    def render(self, screen: pygame.Surface):
        """渲染谜题"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill((220, 220, 240))
        
        self._draw_puzzle_frame(screen, screen_width, screen_height)
        
        self._draw_title(screen, screen_width, screen_height)
        
        self._draw_buttons(screen)
        
        self._draw_slots(screen)
        
        self._draw_available_items(screen)
        
        self._draw_hint(screen, screen_width, screen_height)
        
        self._draw_result(screen, screen_width, screen_height)
    
    def _draw_puzzle_frame(self, screen: pygame.Surface, width: int, height: int):
        """绘制谜题边框"""
        frame_rect = pygame.Rect(
            (width - 900) // 2,
            (height - 700) // 2,
            900,
            700
        )
        
        pygame.draw.rect(screen, (240, 240, 240), frame_rect, border_radius=15)
        pygame.draw.rect(screen, (100, 100, 120), frame_rect, 3, border_radius=15)
    
    def _draw_title(self, screen: pygame.Surface, width: int, height: int):
        """绘制标题"""
        if 'large' in self.config.fonts:
            title = self.config.fonts['large'].render(
                self.puzzle_data.get('name', '顺序谜题'), 
                True, (70, 70, 120)
            )
            title_rect = title.get_rect(centerx=width // 2, top=80)
            screen.blit(title, title_rect)
        
        if 'small' in self.config.fonts:
            desc = self.config.fonts['small'].render(
                self.puzzle_data.get('description', ''), 
                True, (100, 100, 100)
            )
            desc_rect = desc.get_rect(centerx=width // 2, top=150)
            screen.blit(desc, desc_rect)
    
    def _draw_buttons(self, screen: pygame.Surface):
        """绘制按钮"""
        if self.back_button_rect:
            back_hover = self.is_hovered(self.back_button_rect)
            self.draw_button(screen, '返回', 
                           (self.back_button_rect.x, self.back_button_rect.y),
                           (self.back_button_rect.width, self.back_button_rect.height),
                           hover=back_hover)
        
        if self.reset_button_rect:
            reset_hover = self.is_hovered(self.reset_button_rect)
            self.draw_button(screen, '重置', 
                           (self.reset_button_rect.x, self.reset_button_rect.y),
                           (self.reset_button_rect.width, self.reset_button_rect.height),
                           hover=reset_hover)
        
        if self.confirm_button_rect:
            confirm_hover = self.is_hovered(self.confirm_button_rect)
            self.draw_button(screen, '确认', 
                           (self.confirm_button_rect.x, self.confirm_button_rect.y),
                           (self.confirm_button_rect.width, self.confirm_button_rect.height),
                           color=(50, 150, 50),
                           hover=confirm_hover)
    
    def _draw_slots(self, screen: pygame.Surface):
        """绘制槽位"""
        if 'tiny' in self.config.fonts:
            for i, slot_rect in enumerate(self.slots):
                pygame.draw.rect(screen, (200, 200, 220), slot_rect, border_radius=10)
                pygame.draw.rect(screen, (150, 150, 180), slot_rect, 3, border_radius=10)
                
                number_text = str(i + 1)
                number_surface = self.config.fonts['tiny'].render(
                    number_text, True, (100, 100, 100)
                )
                number_rect = number_surface.get_rect(
                    centerx=slot_rect.centerx,
                    top=slot_rect.bottom + 5
                )
                screen.blit(number_surface, number_rect)
                
                if self.player_order[i] != -1:
                    item = next((item for item in self.sequence_items 
                                if item['id'] == self.player_order[i]), None)
                    if item and item['image']:
                        scaled_image = pygame.transform.scale(
                            item['image'], 
                            (slot_rect.width - 20, slot_rect.height - 20)
                        )
                        image_rect = scaled_image.get_rect(center=slot_rect.center)
                        screen.blit(scaled_image, image_rect)
    
    def _draw_available_items(self, screen: pygame.Surface):
        """绘制可用物品"""
        if 'tiny' in self.config.fonts:
            for i, item in enumerate(self.items):
                if item['id'] not in self.player_order:
                    x, y = self.available_positions[i]
                    item_rect = pygame.Rect(x, y, 100, 100)
                    
                    pygame.draw.rect(screen, (220, 220, 200), item_rect, border_radius=10)
                    pygame.draw.rect(screen, (180, 180, 150), item_rect, 3, border_radius=10)
                    
                    if item['image']:
                        scaled_image = pygame.transform.scale(
                            item['image'], 
                            (item_rect.width - 20, item_rect.height - 20)
                        )
                        image_rect = scaled_image.get_rect(center=item_rect.center)
                        screen.blit(scaled_image, image_rect)
                    
                    name_text = item['data'].get('name', '')
                    name_surface = self.config.fonts['tiny'].render(
                        name_text, True, (80, 80, 80)
                    )
                    name_rect = name_surface.get_rect(
                        centerx=item_rect.centerx,
                        top=item_rect.bottom + 5
                    )
                    screen.blit(name_surface, name_rect)
    
    def _draw_hint(self, screen: pygame.Surface, width: int, height: int):
        """绘制提示"""
        hint = self.puzzle_data.get('hint', '')
        if hint and 'tiny' in self.config.fonts:
            hint_text = self.config.fonts['tiny'].render(
                f'提示：{hint}', True, (120, 120, 150)
            )
            hint_rect = hint_text.get_rect(centerx=width // 2, bottom=height - 50)
            screen.blit(hint_text, hint_rect)
    
    def _draw_result(self, screen: pygame.Surface, width: int, height: int):
        """绘制结果"""
        if self.show_result and 'medium' in self.config.fonts:
            result_color = (0, 150, 0) if self.is_solved else (150, 0, 0)
            result_surface = self.config.fonts['medium'].render(
                self.result_message, True, result_color
            )
            
            bg_rect = pygame.Rect(
                (width - result_surface.get_width() - 40) // 2,
                (height - result_surface.get_height() - 20) // 2,
                result_surface.get_width() + 40,
                result_surface.get_height() + 20
            )
            
            pygame.draw.rect(screen, (255, 255, 255), bg_rect)
            pygame.draw.rect(screen, result_color, bg_rect, 3)
            
            result_rect = result_surface.get_rect(center=bg_rect.center)
            screen.blit(result_surface, result_rect)
