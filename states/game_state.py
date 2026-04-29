#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏主状态模块
"""

import pygame
from typing import Dict, Any, List
from .base_state import BaseState


class GameState(BaseState):
    """游戏主状态"""
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.current_room_data: Dict[str, Any] = {}
        self.interactables: List[Dict[str, Any]] = []
        self.selected_interactable: Dict[str, Any] = None
        self.hovered_interactable: Dict[str, Any] = None
        self.show_inventory_button = True
        self.inventory_button_rect = None
        self.save_button_rect = None
        self.message_text: str = None
        self.message_timer: float = 0.0
    
    def _on_enter(self, transition_data=None):
        """进入游戏状态"""
        self._load_current_room()
        self._setup_interactables()
        self._setup_ui_buttons()
        self.message_text = None
        self.message_timer = 0.0
    
    def _load_current_room(self):
        """加载当前房间"""
        room_name = self.game_engine.game_state['current_room']
        self.current_room_data = self.resource_manager.get_room(room_name)
    
    def _setup_interactables(self):
        """设置可交互物品"""
        self.interactables = []
        room_name = self.game_engine.game_state['current_room']
        
        doors = [d for d in self.resource_manager.doors.values() 
                if d['from_room'] == room_name]
        
        for door in doors:
            door_name = [k for k, v in self.resource_manager.doors.items() if v == door][0]
            is_locked = door['locked']
            if 'password' in door and door['password']:
                is_locked = door_name not in self.game_engine.game_state['unlocked_doors']
            if 'requires_fragments' in door:
                collected = len(self.game_engine.game_state['collected_fragments'])
                is_locked = collected < door['requires_fragments']
            
            self.interactables.append({
                'type': 'door',
                'name': door_name,
                'data': door,
                'position': door['position'],
                'size': (80, 160),
                'locked': is_locked,
                'image': self.resource_manager.get_asset(f'door_{door_name}')
            })
        
        fragments = [f for f in self.resource_manager.fragments.values() 
                    if f['room'] == room_name]
        
        for fragment in fragments:
            fragment_name = [k for k, v in self.resource_manager.fragments.items() if v == fragment][0]
            if fragment_name not in self.game_engine.game_state['collected_fragments']:
                self.interactables.append({
                    'type': 'fragment',
                    'name': fragment_name,
                    'data': fragment,
                    'position': fragment['position'],
                    'size': (80, 80),
                    'image': self.resource_manager.get_asset(f'fragment_{fragment_name}')
                })
        
        clues = [c for c in self.resource_manager.clues.values() 
                if c['room'] == room_name]
        
        for clue in clues:
            clue_name = [k for k, v in self.resource_manager.clues.items() if v == clue][0]
            self.interactables.append({
                'type': 'clue',
                'name': clue_name,
                'data': clue,
                'position': clue['position'],
                'size': (100, 120),
                'image': self.resource_manager.get_asset(f'clue_{clue_name}')
            })
        
        puzzles = self.current_room_data.get('puzzles', [])
        for i, puzzle_id in enumerate(puzzles):
            puzzle_data = self._get_puzzle_data(puzzle_id)
            if puzzle_data:
                position = (350 + i * 200, 400)
                self.interactables.append({
                    'type': 'puzzle',
                    'name': puzzle_id,
                    'data': puzzle_data,
                    'position': position,
                    'size': (100, 100),
                    'image': self._get_puzzle_image(puzzle_id)
                })
    
    def _get_puzzle_data(self, puzzle_id: str) -> Dict[str, Any]:
        """获取谜题数据"""
        puzzle_map = {
            'puzzle_sequence_1': {
                'name': '记忆顺序',
                'state': 'puzzle_sequence',
                'description': '按照正确的顺序排列这些符号。',
                'hint': '太阳升起，月亮落下，星星闪烁，心在跳动。',
                'items': [
                    {'symbol': 'symbol_sun', 'name': '太阳', 'order': 1},
                    {'symbol': 'symbol_moon', 'name': '月亮', 'order': 2},
                    {'symbol': 'symbol_star', 'name': '星星', 'order': 3},
                    {'symbol': 'symbol_heart', 'name': '心形', 'order': 4}
                ]
            },
            'puzzle_match_1': {
                'name': '记忆配对',
                'state': 'puzzle_match',
                'description': '找到所有配对的卡片。',
                'hint': '相同的符号表示配对。',
                'pairs': [
                    {'id1': 'heart', 'id2': 'memory', 'name1': '心形', 'name2': '记忆', 
                     'symbol1': 'symbol_heart', 'symbol2': 'symbol_heart'},
                    {'id1': 'book', 'id2': 'knowledge', 'name1': '书本', 'name2': '知识',
                     'symbol1': 'symbol_book', 'symbol2': 'symbol_book'},
                    {'id1': 'flower', 'id2': 'growth', 'name1': '花朵', 'name2': '成长',
                     'symbol1': 'symbol_flower', 'symbol2': 'symbol_flower'},
                    {'id1': 'key', 'id2': 'truth', 'name1': '钥匙', 'name2': '真相',
                     'symbol1': 'symbol_key', 'symbol2': 'symbol_key'}
                ]
            },
            'sound_clue_1': {
                'name': '声音记忆',
                'state': 'sound_clue',
                'description': '记住声音的顺序，然后重现它。',
                'hint': '仔细听：低音 - 中音 - 高音 - 中音 - 低音',
                'sequence': [0, 1, 2, 1, 0],
                'sounds': [
                    {'name': '低音', 'frequency': 220, 'color': (100, 100, 200)},
                    {'name': '中音', 'frequency': 440, 'color': (200, 100, 100)},
                    {'name': '高音', 'frequency': 880, 'color': (100, 200, 100)}
                ]
            },
            'password_door_1': {
                'name': '密码谜题',
                'state': 'password_door',
                'description': '输入正确的密码。',
                'hint': '时间长廊中的第一幅画是18，第二幅是42。'
            },
            'puzzle_sequence_final': {
                'name': '记忆核心',
                'state': 'puzzle_sequence',
                'description': '按照正确的顺序排列记忆碎片。',
                'hint': '记忆的顺序是：起源、知识、成长、时间、秘密、核心。',
                'items': [
                    {'symbol': 'symbol_sun', 'name': '起源', 'order': 1},
                    {'symbol': 'symbol_book', 'name': '知识', 'order': 2},
                    {'symbol': 'symbol_flower', 'name': '成长', 'order': 3},
                    {'symbol': 'symbol_clock', 'name': '时间', 'order': 4},
                    {'symbol': 'symbol_key', 'name': '秘密', 'order': 5},
                    {'symbol': 'symbol_heart', 'name': '核心', 'order': 6}
                ]
            }
        }
        return puzzle_map.get(puzzle_id, {})
    
    def _get_puzzle_image(self, puzzle_id: str):
        """获取谜题图像"""
        if 'final' in puzzle_id:
            return self.resource_manager.get_asset('symbol_heart')
        elif 'sequence' in puzzle_id:
            return self.resource_manager.get_asset('symbol_clock')
        elif 'match' in puzzle_id:
            return self.resource_manager.get_asset('symbol_star')
        elif 'sound' in puzzle_id:
            return self.resource_manager.get_asset('symbol_moon')
        else:
            return None
    
    def _setup_ui_buttons(self):
        """设置UI按钮"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        self.inventory_button_rect = pygame.Rect(
            screen_width - 120, 20, 100, 40
        )
        
        self.save_button_rect = pygame.Rect(
            screen_width - 240, 20, 100, 40
        )
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_i:
                self._open_inventory()
            elif event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                self._save_game()
        
        if event.type == pygame.MOUSEMOTION:
            self.hovered_interactable = None
            for item in self.interactables:
                rect = pygame.Rect(item['position'][0], item['position'][1], 
                                  item['size'][0], item['size'][1])
                if rect.collidepoint(event.pos):
                    self.hovered_interactable = item
                    break
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.inventory_button_rect and self.inventory_button_rect.collidepoint(event.pos):
                    self._open_inventory()
                    return
                
                if self.save_button_rect and self.save_button_rect.collidepoint(event.pos):
                    self._save_game()
                    return
                
                if self.hovered_interactable:
                    self._interact_with(self.hovered_interactable)
    
    def _interact_with(self, item: Dict[str, Any]):
        """与物品互动"""
        item_type = item['type']
        
        if item_type == 'door':
            self._handle_door_interaction(item)
        elif item_type == 'fragment':
            self._handle_fragment_interaction(item)
        elif item_type == 'clue':
            self._handle_clue_interaction(item)
        elif item_type == 'puzzle':
            self._handle_puzzle_interaction(item)
    
    def _handle_puzzle_interaction(self, puzzle: Dict[str, Any]):
        """处理谜题互动"""
        puzzle_data = puzzle['data']
        puzzle_name = puzzle_data.get('name', '未知谜题')
        
        if puzzle_name in self.game_engine.game_state['solved_puzzles']:
            self._show_message(f'{puzzle_name} 已经解开了！')
            return
        
        state_name = puzzle_data.get('state', 'puzzle_sequence')
        
        self.manager.set_state(state_name, {
            'puzzle_data': puzzle_data,
            'next_state': 'game'
        })
    
    def _handle_door_interaction(self, door: Dict[str, Any]):
        """处理门互动"""
        door_data = door['data']
        
        if door['locked']:
            if 'password' in door_data and door_data['password']:
                self.manager.set_state('password_door', {
                    'door_name': door['name'],
                    'door_data': door_data,
                    'next_state': 'game'
                })
            elif 'requires_fragments' in door_data:
                collected = len(self.game_engine.game_state['collected_fragments'])
                required = door_data['requires_fragments']
                self._show_message(f'需要收集 {required} 个记忆碎片才能打开此门（当前：{collected}）')
            else:
                self._show_message('这扇门被锁住了...')
        else:
            self.game_engine.game_state['current_room'] = door_data['to_room']
            self._load_current_room()
            self._setup_interactables()
            self._show_message(f'进入：{self.current_room_data["name"]}')
    
    def _handle_fragment_interaction(self, fragment: Dict[str, Any]):
        """处理记忆碎片互动"""
        fragment_name = fragment['name']
        fragment_data = fragment['data']
        
        if fragment_name not in self.game_engine.game_state['collected_fragments']:
            self.game_engine.game_state['collected_fragments'].append(fragment_name)
            
            self.manager.set_state('dialogue', {
                'dialogues': [
                    f'发现记忆碎片：{fragment_data["name"]}',
                    f'{fragment_data["description"]}',
                    f'内容：{fragment_data["content"]}'
                ],
                'next_state': 'game',
                'speaker': '系统'
            })
            
            self._setup_interactables()
    
    def _handle_clue_interaction(self, clue: Dict[str, Any]):
        """处理线索互动"""
        clue_data = clue['data']
        
        self.manager.set_state('dialogue', {
            'dialogues': [
                f'发现线索：{clue_data["name"]}',
                f'{clue_data["content"]}'
            ],
            'next_state': 'game',
            'speaker': '系统'
        })
    
    def _open_inventory(self):
        """打开物品栏"""
        self.manager.set_state('inventory')
    
    def _save_game(self):
        """保存游戏"""
        if self.game_engine.save_game():
            self._show_message('游戏已保存！')
        else:
            self._show_message('保存失败...')
    
    def _show_message(self, message: str):
        """显示消息"""
        self.message_text = message
        self.message_timer = 3.0
    
    def update(self, delta_time: float):
        """更新游戏状态"""
        if self.message_timer > 0:
            self.message_timer -= delta_time
            if self.message_timer <= 0:
                self.message_text = None
    
    def render(self, screen: pygame.Surface):
        """渲染游戏"""
        screen_width, screen_height = self.config.SCREEN_SIZE
        
        room_asset = self.resource_manager.get_asset(f'room_{self.game_engine.game_state["current_room"]}')
        if room_asset:
            screen.blit(room_asset, (0, 0))
        else:
            screen.fill(self.current_room_data.get('background_color', (200, 200, 200)))
        
        self._draw_interactables(screen)
        self._draw_ui(screen, screen_width, screen_height)
        self._draw_room_info(screen, screen_width, screen_height)
        self._draw_message(screen, screen_width, screen_height)
        self._draw_hover_info(screen, screen_width, screen_height)
    
    def _draw_interactables(self, screen: pygame.Surface):
        """绘制可交互物品"""
        for item in self.interactables:
            x, y = item['position']
            
            if item['image']:
                if item == self.hovered_interactable:
                    scale = 1.1
                    scaled_image = pygame.transform.scale(
                        item['image'], 
                        (int(item['size'][0] * scale), int(item['size'][1] * scale))
                    )
                    offset_x = int((item['size'][0] * scale - item['size'][0]) / 2)
                    offset_y = int((item['size'][1] * scale - item['size'][1]) / 2)
                    screen.blit(scaled_image, (x - offset_x, y - offset_y))
                else:
                    screen.blit(item['image'], (x, y))
            else:
                color = (255, 255, 0) if item == self.hovered_interactable else (200, 200, 200)
                pygame.draw.rect(screen, color, (x, y, item['size'][0], item['size'][1]))
    
    def _draw_ui(self, screen: pygame.Surface, width: int, height: int):
        """绘制UI"""
        if self.inventory_button_rect:
            inventory_hover = self.is_hovered(self.inventory_button_rect)
            self.draw_button(screen, '背包', 
                           (self.inventory_button_rect.x, self.inventory_button_rect.y),
                           (self.inventory_button_rect.width, self.inventory_button_rect.height),
                           hover=inventory_hover)
        
        if self.save_button_rect:
            save_hover = self.is_hovered(self.save_button_rect)
            self.draw_button(screen, '保存', 
                           (self.save_button_rect.x, self.save_button_rect.y),
                           (self.save_button_rect.width, self.save_button_rect.height),
                           hover=save_hover)
        
        fragment_count = len(self.game_engine.game_state['collected_fragments'])
        if 'small' in self.config.fonts:
            text = self.config.fonts['small'].render(f'记忆碎片：{fragment_count}/6', True, 
                                                     self.config.COLORS['dark_gray'])
            screen.blit(text, (20, 20))
    
    def _draw_room_info(self, screen: pygame.Surface, width: int, height: int):
        """绘制房间信息"""
        if 'description' in self.current_room_data and 'tiny' in self.config.fonts:
            text = self.config.fonts['tiny'].render(
                self.current_room_data['description'], 
                True, self.config.COLORS['dark_gray']
            )
            text_rect = text.get_rect(center=(width // 2, height - 30))
            screen.blit(text, text_rect)
    
    def _draw_message(self, screen: pygame.Surface, width: int, height: int):
        """绘制消息"""
        if self.message_text and 'medium' in self.config.fonts:
            alpha = min(255, int(self.message_timer * 100))
            text = self.config.fonts['medium'].render(self.message_text, True, (0, 0, 0))
            
            bg_surface = pygame.Surface((text.get_width() + 40, text.get_height() + 20), pygame.SRCALPHA)
            bg_surface.fill((255, 255, 255, alpha))
            bg_rect = bg_surface.get_rect(center=(width // 2, height // 4))
            screen.blit(bg_surface, bg_rect)
            
            text_surface = pygame.Surface((text.get_width(), text.get_height()), pygame.SRCALPHA)
            text_surface.blit(text, (0, 0))
            text_rect = text_surface.get_rect(center=(width // 2, height // 4))
            screen.blit(text_surface, text_rect)
    
    def _draw_hover_info(self, screen: pygame.Surface, width: int, height: int):
        """绘制悬停信息"""
        if self.hovered_interactable and 'tiny' in self.config.fonts:
            item_type = self.hovered_interactable['type']
            item_data = self.hovered_interactable['data']
            
            if item_type == 'door':
                text = f'{item_data["name"]}'
                if self.hovered_interactable['locked']:
                    text += ' (已锁定)'
            elif item_type == 'fragment':
                text = f'{item_data["name"]}'
            elif item_type == 'clue':
                text = f'{item_data["name"]}'
            else:
                text = f'{item_data.get("name", "未知物品")}'
            
            text_surface = self.config.fonts['tiny'].render(text, True, (0, 0, 0))
            
            mouse_pos = pygame.mouse.get_pos()
            x = mouse_pos[0] + 15
            y = mouse_pos[1] - 30
            
            if x + text_surface.get_width() > width:
                x = mouse_pos[0] - text_surface.get_width() - 15
            if y < 0:
                y = mouse_pos[1] + 15
            
            bg_rect = pygame.Rect(x - 5, y - 5, 
                                 text_surface.get_width() + 10, 
                                 text_surface.get_height() + 10)
            pygame.draw.rect(screen, (255, 255, 255), bg_rect)
            pygame.draw.rect(screen, (100, 100, 100), bg_rect, 2)
            
            screen.blit(text_surface, (x, y))
