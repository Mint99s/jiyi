#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
声音线索状态模块
"""

import pygame
import random
import math
from typing import Dict, Any, List
from .base_state import BaseState


class SoundClueState(BaseState):
    """声音线索状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.puzzle_data: Dict[str, Any] = {}
        self.next_state: str = 'game'
        self.transition_data: Dict[str, Any] = {}
        
        self.sound_sequence: List[int] = []
        self.player_sequence: List[int] = []
        self.sound_buttons: List[Dict[str, Any]] = []
        
        self.phase: str = 'listen'
        self.playing_index: int = -1
        self.play_timer: float = 0.0
        
        self.back_button_rect = None
        self.replay_button_rect = None
        self.confirm_button_rect = None
        
        self.is_solved: bool = False
        self.show_result: bool = False
        self.result_message: str = ''
        self.result_timer: float = 0.0
    
    def _on_enter(self, transition_data=None):
        """进入声音线索状态"""
        self.transition_data = transition_data or {}
        self.puzzle_data = self.transition_data.get('puzzle_data', self._get_default_puzzle())
        self.next_state = self.transition_data.get('next_state', 'game')
        
        self._setup_puzzle()
        self._setup_buttons()
        self.is_solved = False
        self.show_result = False
        self.phase = 'listen'
        self.player_sequence = []
        
        self._start_playing_sequence()
    
    def _get_default_puzzle(self) -> Dict[str, Any]:
        """获取默认谜题数据"""
        return {
            'name': '声音记忆',
            'description': '记住声音的顺序，然后重现它。',
            'sequence': [0, 1, 2, 1, 0],
            'sounds': [
                {'name': '低音', 'frequency': 220, 'color': (100, 100, 200)},
                {'name': '中音', 'frequency': 440, 'color': (200, 100, 100)},
                {'name': '高音', 'frequency': 880, 'color': (100, 200, 100)}
            ],
            'hint': '仔细听：低音 - 中音 - 高音 - 中音 - 低音'
        }
    
    def _setup_puzzle(self):
        """设置谜题"""
        self.sound_sequence = self.puzzle_data.get('sequence', [0, 1, 2, 1, 0])
        
        sounds_data = self.puzzle_data.get('sounds', [])
        
        screen_width, screen_height = self.config.SCREEN_SIZE
        button_width = 150
        button_height = 100
        spacing = 50
        
        total_width = len(sounds_data) * button_width + (len(sounds_data) - 1) * spacing
        start_x = (screen_width - total_width) // 2
        start_y = 350
        
        self.sound_buttons = []
        for i, sound_data in enumerate(sounds_data):
            x = start_x + i * (button_width + spacing)
            y = start_y
            
            self.sound_buttons.append({
                'id': i,
                'data': sound_data,
                'rect': pygame.Rect(x, y, button_width, button_height),
                'name': sound_data.get('name', f'声音{i+1}'),
                'color': sound_data.get('color', (150, 150, 150)),
                'is_active': False,
                'active_timer': 0.0
            })
    
    def _setup_buttons(self):
        """设置按钮"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        self.back_button_rect = pygame.Rect(50, 50, 120, 45)
        self.replay_button_rect = pygame.Rect(screen_width - 280, 50, 120, 45)
        self.confirm_button_rect = pygame.Rect(screen_width - 140, 50, 100, 45)
    
    def _start_playing_sequence(self):
        """开始播放序列"""
        self.phase = 'listen'
        self.playing_index = -1
        self.play_timer = 0.5
    
    def _play_sound(self, sound_id: int):
        """播放声音"""
        if 0 <= sound_id < len(self.sound_buttons):
            sound_button = self.sound_buttons[sound_id]
            sound_button['is_active'] = True
            sound_button['active_timer'] = 0.3
            
            frequency = sound_button['data'].get('frequency', 440)
            self._generate_beep(frequency)
    
    def _generate_beep(self, frequency: int, duration: float = 0.3):
        """生成蜂鸣声"""
        try:
            sample_rate = 44100
            n_samples = int(round(duration * sample_rate))
            
            buf = bytearray()
            for i in range(n_samples):
                t = float(i) / sample_rate
                value = int(128 + 127 * math.sin(2 * 3.14159 * frequency * t))
                buf.append(value)
            
            sound = pygame.mixer.Sound(buffer=bytes(buf))
            sound.set_volume(0.3)
            sound.play()
        except:
            pass
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._close_puzzle()
                return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_button_rect and self.back_button_rect.collidepoint(event.pos):
                    self._close_puzzle()
                    return
                
                if self.replay_button_rect and self.replay_button_rect.collidepoint(event.pos):
                    self._start_playing_sequence()
                    self.player_sequence = []
                    return
                
                if self.confirm_button_rect and self.confirm_button_rect.collidepoint(event.pos):
                    if self.phase == 'repeat':
                        self._check_solution()
                    return
                
                if self.phase == 'repeat' and not self.is_solved:
                    self._handle_sound_click(event.pos)
    
    def _handle_sound_click(self, pos: tuple):
        """处理声音按钮点击"""
        for i, sound_button in enumerate(self.sound_buttons):
            if sound_button['rect'].collidepoint(pos):
                self._play_sound(i)
                self.player_sequence.append(i)
                
                if len(self.player_sequence) >= len(self.sound_sequence):
                    self._check_solution()
                break
    
    def _check_solution(self):
        """检查解答"""
        if len(self.player_sequence) < len(self.sound_sequence):
            self.show_result = True
            self.result_message = '请完成完整的序列！'
            self.result_timer = 2.0
            return
        
        correct = True
        for i, sound_id in enumerate(self.player_sequence):
            if sound_id != self.sound_sequence[i]:
                correct = False
                break
        
        if correct:
            self.is_solved = True
            self.show_result = True
            self.result_message = '太棒了！你记住了声音的顺序！'
            self.result_timer = 2.0
            
            puzzle_name = self.puzzle_data.get('name', '未知谜题')
            if puzzle_name not in self.game_engine.game_state['solved_puzzles']:
                self.game_engine.game_state['solved_puzzles'].append(puzzle_name)
        else:
            self.show_result = True
            self.result_message = '顺序不对，再听一次！'
            self.result_timer = 2.0
            self.player_sequence = []
    
    def _close_puzzle(self):
        """关闭谜题"""
        self.manager.set_state(self.next_state, self.transition_data)
    
    def update(self, delta_time: float):
        """更新状态"""
        if self.phase == 'listen':
            self.play_timer -= delta_time
            if self.play_timer <= 0:
                if self.playing_index < len(self.sound_sequence) - 1:
                    self.playing_index += 1
                    self._play_sound(self.sound_sequence[self.playing_index])
                    self.play_timer = 0.6
                else:
                    self.phase = 'repeat'
                    self.playing_index = -1
        
        for sound_button in self.sound_buttons:
            if sound_button['is_active']:
                sound_button['active_timer'] -= delta_time
                if sound_button['active_timer'] <= 0:
                    sound_button['is_active'] = False
        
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
                '你的听觉记忆正在恢复...'
            ],
            'next_state': self.next_state,
            'speaker': '系统'
        })
    
    def render(self, screen: pygame.Surface):
        """渲染声音线索"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        screen.fill((30, 30, 50))
        
        self._draw_background(screen, screen_width, screen_height)
        
        self._draw_title(screen, screen_width, screen_height)
        
        self._draw_phase_indicator(screen, screen_width, screen_height)
        
        self._draw_progress(screen, screen_width, screen_height)
        
        self._draw_buttons(screen)
        
        self._draw_sound_buttons(screen)
        
        self._draw_hint(screen, screen_width, screen_height)
        
        self._draw_result(screen, screen_width, screen_height)
    
    def _draw_background(self, screen: pygame.Surface, width: int, height: int):
        """绘制背景"""
        for i in range(50):
            x = random.randint(0, width)
            y = random.randint(0, height)
            size = random.randint(1, 3)
            alpha = random.randint(50, 150)
            
            dot_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(dot_surface, (255, 255, 255, alpha), (size, size), size)
            screen.blit(dot_surface, (x, y))
    
    def _draw_title(self, screen: pygame.Surface, width: int, height: int):
        """绘制标题"""
        if 'large' in self.config.fonts:
            title = self.config.fonts['large'].render(
                self.puzzle_data.get('name', '声音谜题'), 
                True, (200, 200, 255)
            )
            title_rect = title.get_rect(centerx=width // 2, top=60)
            screen.blit(title, title_rect)
        
        if 'small' in self.config.fonts:
            desc = self.config.fonts['small'].render(
                self.puzzle_data.get('description', ''), 
                True, (150, 150, 200)
            )
            desc_rect = desc.get_rect(centerx=width // 2, top=130)
            screen.blit(desc, desc_rect)
    
    def _draw_phase_indicator(self, screen: pygame.Surface, width: int, height: int):
        """绘制阶段指示器"""
        if 'medium' in self.config.fonts:
            if self.phase == 'listen':
                phase_text = '聆听阶段 - 请仔细听'
                color = (100, 200, 255)
            else:
                phase_text = '重现阶段 - 点击按钮'
                color = (255, 200, 100)
            
            phase_surface = self.config.fonts['medium'].render(phase_text, True, color)
            phase_rect = phase_surface.get_rect(centerx=width // 2, top=180)
            screen.blit(phase_surface, phase_rect)
    
    def _draw_progress(self, screen: pygame.Surface, width: int, height: int):
        """绘制进度"""
        if 'small' in self.config.fonts:
            if self.phase == 'listen':
                played = self.playing_index + 1 if self.playing_index >= 0 else 0
                progress_text = f'播放进度：{played} / {len(self.sound_sequence)}'
            else:
                progress_text = f'输入进度：{len(self.player_sequence)} / {len(self.sound_sequence)}'
            
            progress_surface = self.config.fonts['small'].render(
                progress_text, True, (150, 150, 150)
            )
            progress_rect = progress_surface.get_rect(centerx=width // 2, top=230)
            screen.blit(progress_surface, progress_rect)
    
    def _draw_buttons(self, screen: pygame.Surface):
        """绘制按钮"""
        if self.back_button_rect:
            back_hover = self.is_hovered(self.back_button_rect)
            self.draw_button(screen, '返回', 
                           (self.back_button_rect.x, self.back_button_rect.y),
                           (self.back_button_rect.width, self.back_button_rect.height),
                           hover=back_hover)
        
        if self.replay_button_rect:
            replay_hover = self.is_hovered(self.replay_button_rect)
            self.draw_button(screen, '重听', 
                           (self.replay_button_rect.x, self.replay_button_rect.y),
                           (self.replay_button_rect.width, self.replay_button_rect.height),
                           hover=replay_hover)
        
        if self.confirm_button_rect and self.phase == 'repeat':
            confirm_hover = self.is_hovered(self.confirm_button_rect)
            self.draw_button(screen, '确认', 
                           (self.confirm_button_rect.x, self.confirm_button_rect.y),
                           (self.confirm_button_rect.width, self.confirm_button_rect.height),
                           color=(50, 150, 50),
                           hover=confirm_hover)
    
    def _draw_sound_buttons(self, screen: pygame.Surface):
        """绘制声音按钮"""
        for sound_button in self.sound_buttons:
            is_hovered = self.is_hovered(sound_button['rect'])
            
            if sound_button['is_active']:
                color = tuple(min(255, c + 100) for c in sound_button['color'])
            elif is_hovered and self.phase == 'repeat':
                color = tuple(min(255, c + 50) for c in sound_button['color'])
            else:
                color = sound_button['color']
            
            pygame.draw.rect(screen, color, sound_button['rect'], border_radius=15)
            pygame.draw.rect(screen, (255, 255, 255), sound_button['rect'], 3, border_radius=12)
            
            if sound_button['is_active']:
                glow_surface = pygame.Surface(
                    (sound_button['rect'].width + 20, sound_button['rect'].height + 20),
                    pygame.SRCALPHA
                )
                pygame.draw.rect(
                    glow_surface, 
                    (255, 255, 255, 100),
                    (10, 10, sound_button['rect'].width, sound_button['rect'].height),
                    border_radius=15
                )
                screen.blit(glow_surface, 
                          (sound_button['rect'].x - 10, sound_button['rect'].y - 10))
            
            if 'medium' in self.config.fonts:
                name_text = sound_button['name']
                name_surface = self.config.fonts['medium'].render(
                    name_text, True, (255, 255, 255)
                )
                name_rect = name_surface.get_rect(center=sound_button['rect'].center)
                screen.blit(name_surface, name_rect)
            
            if 'tiny' in self.config.fonts:
                freq = sound_button['data'].get('frequency', 0)
                freq_text = f'{freq} Hz'
                freq_surface = self.config.fonts['tiny'].render(
                    freq_text, True, (200, 200, 200)
                )
                freq_rect = freq_surface.get_rect(
                    centerx=sound_button['rect'].centerx,
                    top=sound_button['rect'].bottom + 10
                )
                screen.blit(freq_surface, freq_rect)
    
    def _draw_hint(self, screen: pygame.Surface, width: int, height: int):
        """绘制提示"""
        hint = self.puzzle_data.get('hint', '')
        if hint and 'tiny' in self.config.fonts:
            hint_text = self.config.fonts['tiny'].render(
                f'提示：{hint}', True, (100, 100, 150)
            )
            hint_rect = hint_text.get_rect(centerx=width // 2, bottom=height - 30)
            screen.blit(hint_text, hint_rect)
    
    def _draw_result(self, screen: pygame.Surface, width: int, height: int):
        """绘制结果"""
        if self.show_result and 'medium' in self.config.fonts:
            result_color = (0, 255, 0) if self.is_solved else (255, 100, 100)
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
