#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图案配对谜题状态模块
"""

import pygame
import random
from typing import Dict, Any, List, Tuple
from .base_state import BaseState


class PuzzleMatchState(BaseState):
    """图案配对谜题状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.puzzle_data: Dict[str, Any] = {}
        self.next_state: str = 'game'
        self.transition_data: Dict[str, Any] = {}
        
        self.pairs: List[Dict[str, Any]] = []
        self.cards: List[Dict[str, Any]] = []
        self.card_rects: List[pygame.Rect] = []
        
        self.selected_cards: List[int] = []
        self.matched_cards: List[int] = []
        self.flipped_cards: List[int] = []
        
        self.back_button_rect = None
        self.reset_button_rect = None
        
        self.is_solved: bool = False
        self.show_result: bool = False
        self.result_message: str = ''
        self.result_timer: float = 0.0
        
        self.animation_timer: float = 0.0
        self.animation_cards: Tuple[int, int] = None
        self.animation_success: bool = False
    
    def _on_enter(self, transition_data=None):
        """进入谜题状态"""
        self.transition_data = transition_data or {}
        self.puzzle_data = self.transition_data.get('puzzle_data', self._get_default_puzzle())
        self.next_state = self.transition_data.get('next_state', 'game')
        
        self._setup_puzzle()
        self._setup_buttons()
        self.is_solved = False
        self.show_result = False
        self.selected_cards = []
        self.matched_cards = []
        self.flipped_cards = []
    
    def _get_default_puzzle(self) -> Dict[str, Any]:
        """获取默认谜题数据"""
        return {
            'name': '记忆配对',
            'description': '找到所有配对的卡片。',
            'pairs': [
                {'id1': 'heart', 'id2': 'memory', 'name1': '心形', 'name2': '记忆', 
                 'symbol1': 'symbol_heart', 'symbol2': 'symbol_heart'},
                {'id1': 'book', 'id2': 'knowledge', 'name1': '书本', 'name2': '知识',
                 'symbol1': 'symbol_book', 'symbol2': 'symbol_book'},
                {'id1': 'flower', 'id2': 'growth', 'name1': '花朵', 'name2': '成长',
                 'symbol1': 'symbol_flower', 'symbol2': 'symbol_flower'},
                {'id1': 'key', 'id2': 'truth', 'name1': '钥匙', 'name2': '真相',
                 'symbol1': 'symbol_key', 'symbol2': 'symbol_key'}
            ],
            'hint': '相同的符号表示配对。'
        }
    
    def _setup_puzzle(self):
        """设置谜题"""
        self.pairs = []
        self.cards = []
        
        pairs_data = self.puzzle_data.get('pairs', [])
        
        for pair_data in pairs_data:
            symbol1_name = pair_data.get('symbol1')
            symbol1_data = self.resource_manager.get_symbol(symbol1_name)
            symbol1_image = self.resource_manager.get_asset(f'symbol_{symbol1_name}')
            
            symbol2_name = pair_data.get('symbol2')
            symbol2_data = self.resource_manager.get_symbol(symbol2_name)
            symbol2_image = self.resource_manager.get_asset(f'symbol_{symbol2_name}')
            
            pair_id = len(self.pairs)
            
            card1 = {
                'id': len(self.cards),
                'pair_id': pair_id,
                'data': pair_data,
                'symbol_data': symbol1_data,
                'image': symbol1_image,
                'name': pair_data.get('name1', ''),
                'is_card1': True
            }
            
            card2 = {
                'id': len(self.cards) + 1,
                'pair_id': pair_id,
                'data': pair_data,
                'symbol_data': symbol2_data,
                'image': symbol2_image,
                'name': pair_data.get('name2', ''),
                'is_card1': False
            }
            
            self.pairs.append({'card1': card1, 'card2': card2})
            self.cards.append(card1)
            self.cards.append(card2)
        
        random.shuffle(self.cards)
        
        screen_width, screen_height = self.config.SCREEN_SIZE
        cols = 4
        rows = 2
        card_width = 120
        card_height = 150
        spacing = 40
        
        total_width = cols * card_width + (cols - 1) * spacing
        total_height = rows * card_height + (rows - 1) * spacing
        
        start_x = (screen_width - total_width) // 2
        start_y = (screen_height - total_height) // 2 + 50
        
        self.card_rects = []
        for i, card in enumerate(self.cards):
            card['position'] = i
            col = i % cols
            row = i // cols
            x = start_x + col * (card_width + spacing)
            y = start_y + row * (card_height + spacing)
            self.card_rects.append(pygame.Rect(x, y, card_width, card_height))
    
    def _setup_buttons(self):
        """设置按钮"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        self.back_button_rect = pygame.Rect(50, 50, 120, 45)
        self.reset_button_rect = pygame.Rect(screen_width - 170, 50, 120, 45)
    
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
                
                if not self.is_solved and not self.animation_cards:
                    self._handle_card_click(event.pos)
    
    def _handle_card_click(self, pos: tuple):
        """处理卡片点击"""
        for i, card_rect in enumerate(self.card_rects):
            if card_rect.collidepoint(pos):
                if i in self.matched_cards:
                    continue
                
                if i in self.selected_cards:
                    continue
                
                if len(self.selected_cards) >= 2:
                    continue
                
                self.selected_cards.append(i)
                self.flipped_cards.append(i)
                
                if len(self.selected_cards) == 2:
                    self._check_match()
                break
    
    def _check_match(self):
        """检查配对"""
        card1_idx = self.selected_cards[0]
        card2_idx = self.selected_cards[1]
        
        card1 = self.cards[card1_idx]
        card2 = self.cards[card2_idx]
        
        if card1['pair_id'] == card2['pair_id']:
            self.matched_cards.append(card1_idx)
            self.matched_cards.append(card2_idx)
            self.animation_cards = (card1_idx, card2_idx)
            self.animation_success = True
            self.animation_timer = 0.5
            
            if len(self.matched_cards) == len(self.cards):
                self.is_solved = True
        else:
            self.animation_cards = (card1_idx, card2_idx)
            self.animation_success = False
            self.animation_timer = 1.0
        
        self.selected_cards = []
    
    def _reset_puzzle(self):
        """重置谜题"""
        self.selected_cards = []
        self.matched_cards = []
        self.flipped_cards = []
        self.is_solved = False
        self.show_result = False
        self.animation_cards = None
        
        random.shuffle(self.cards)
        
        screen_width, screen_height = self.config.SCREEN_SIZE
        cols = 4
        rows = 2
        card_width = 120
        card_height = 150
        spacing = 40
        
        total_width = cols * card_width + (cols - 1) * spacing
        total_height = rows * card_height + (rows - 1) * spacing
        
        start_x = (screen_width - total_width) // 2
        start_y = (screen_height - total_height) // 2 + 50
        
        self.card_rects = []
        for i, card in enumerate(self.cards):
            col = i % cols
            row = i // cols
            x = start_x + col * (card_width + spacing)
            y = start_y + row * (card_height + spacing)
            self.card_rects.append(pygame.Rect(x, y, card_width, card_height))
    
    def _close_puzzle(self):
        """关闭谜题"""
        self.manager.set_state(self.next_state, self.transition_data)
    
    def update(self, delta_time: float):
        """更新谜题状态"""
        if self.animation_cards:
            self.animation_timer -= delta_time
            if self.animation_timer <= 0:
                if not self.animation_success:
                    if self.animation_cards[0] not in self.matched_cards:
                        self.flipped_cards.remove(self.animation_cards[0])
                    if self.animation_cards[1] not in self.matched_cards:
                        self.flipped_cards.remove(self.animation_cards[1])
                self.animation_cards = None
        
        if self.is_solved and not self.show_result:
            self.show_result = True
            self.result_message = '太棒了！所有配对都找到了！'
            self.result_timer = 2.0
            
            puzzle_name = self.puzzle_data.get('name', '未知谜题')
            if puzzle_name not in self.game_engine.game_state['solved_puzzles']:
                self.game_engine.game_state['solved_puzzles'].append(puzzle_name)
        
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
                '你找到了所有的记忆配对...'
            ],
            'next_state': self.next_state,
            'speaker': '系统'
        })
    
    def render(self, screen: pygame.Surface):
        """渲染谜题"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill((240, 230, 220))
        
        self._draw_puzzle_frame(screen, screen_width, screen_height)
        
        self._draw_title(screen, screen_width, screen_height)
        
        self._draw_buttons(screen)
        
        self._draw_cards(screen)
        
        self._draw_progress(screen, screen_width, screen_height)
        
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
        
        pygame.draw.rect(screen, (245, 235, 225), frame_rect, border_radius=15)
        pygame.draw.rect(screen, (139, 69, 19), frame_rect, 3, border_radius=15)
    
    def _draw_title(self, screen: pygame.Surface, width: int, height: int):
        """绘制标题"""
        if 'large' in self.config.fonts:
            title = self.config.fonts['large'].render(
                self.puzzle_data.get('name', '配对谜题'), 
                True, (139, 69, 19)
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
    
    def _draw_cards(self, screen: pygame.Surface):
        """绘制卡片"""
        for i, card_rect in enumerate(self.card_rects):
            card = self.cards[i]
            
            is_flipped = i in self.flipped_cards
            is_matched = i in self.matched_cards
            is_animating = self.animation_cards and i in self.animation_cards
            
            if is_flipped or is_matched:
                pygame.draw.rect(screen, (255, 255, 240), card_rect, border_radius=10)
                pygame.draw.rect(screen, (139, 69, 19), card_rect, 3, border_radius=10)
                
                if is_matched:
                    pygame.draw.rect(screen, (50, 200, 50, 100), card_rect, border_radius=10)
                
                if card['image']:
                    scaled_image = pygame.transform.scale(
                        card['image'], 
                        (card_rect.width - 30, card_rect.height - 60)
                    )
                    image_rect = scaled_image.get_rect(
                        centerx=card_rect.centerx,
                        top=card_rect.top + 20
                    )
                    screen.blit(scaled_image, image_rect)
                
                if 'tiny' in self.config.fonts:
                    name_text = card['name']
                    name_surface = self.config.fonts['tiny'].render(
                        name_text, True, (139, 69, 19)
                    )
                    name_rect = name_surface.get_rect(
                        centerx=card_rect.centerx,
                        bottom=card_rect.bottom - 15
                    )
                    screen.blit(name_surface, name_rect)
            else:
                pygame.draw.rect(screen, (100, 149, 237), card_rect, border_radius=10)
                pygame.draw.rect(screen, (65, 105, 225), card_rect, 3, border_radius=10)
                
                if 'medium' in self.config.fonts:
                    question_text = '?'
                    question_surface = self.config.fonts['medium'].render(
                        question_text, True, (255, 255, 255)
                    )
                    question_rect = question_surface.get_rect(center=card_rect.center)
                    screen.blit(question_surface, question_rect)
            
            if is_animating:
                if self.animation_success:
                    pygame.draw.rect(screen, (50, 255, 50, 150), card_rect, 5, border_radius=10)
                else:
                    pygame.draw.rect(screen, (255, 50, 50, 150), card_rect, 5, border_radius=10)
    
    def _draw_progress(self, screen: pygame.Surface, width: int, height: int):
        """绘制进度"""
        if 'small' in self.config.fonts:
            matched = len(self.matched_cards) // 2
            total = len(self.pairs)
            progress_text = f'已配对：{matched} / {total}'
            progress_surface = self.config.fonts['small'].render(
                progress_text, True, (100, 100, 100)
            )
            screen.blit(progress_surface, (width // 2 - progress_surface.get_width() // 2, 190))
    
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
