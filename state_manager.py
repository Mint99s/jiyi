#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
状态管理模块
"""

import pygame
from typing import Dict, Any
from states.base_state import BaseState


class StateManager:
    """状态管理器"""
    
    def __init__(self, game_engine):
        self.game_engine = game_engine
        self.states: Dict[str, BaseState] = {}
        self.current_state: BaseState = None
        self.transition: Dict[str, Any] = None
    
    def register_state(self, name: str, state: BaseState):
        """注册游戏状态"""
        state.set_manager(self)
        self.states[name] = state
    
    def set_state(self, name: str, transition_data: Dict[str, Any] = None):
        """切换到指定状态"""
        if self.current_state:
            self.current_state.exit()
        
        if name in self.states:
            self.current_state = self.states[name]
            self.current_state.enter(transition_data)
        else:
            self._create_state(name)
    
    def _create_state(self, name: str):
        """创建新状态"""
        if name == 'title':
            from states.title_state import TitleState
            state = TitleState(self.game_engine)
            self.register_state('title', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'game':
            from states.game_state import GameState
            state = GameState(self.game_engine)
            self.register_state('game', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'puzzle_sequence':
            from states.puzzle_sequence_state import PuzzleSequenceState
            state = PuzzleSequenceState(self.game_engine)
            self.register_state('puzzle_sequence', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'puzzle_match':
            from states.puzzle_match_state import PuzzleMatchState
            state = PuzzleMatchState(self.game_engine)
            self.register_state('puzzle_match', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'password_door':
            from states.password_door_state import PasswordDoorState
            state = PasswordDoorState(self.game_engine)
            self.register_state('password_door', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'dialogue':
            from states.dialogue_state import DialogueState
            state = DialogueState(self.game_engine)
            self.register_state('dialogue', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'inventory':
            from states.inventory_state import InventoryState
            state = InventoryState(self.game_engine)
            self.register_state('inventory', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'ending':
            from states.ending_state import EndingState
            state = EndingState(self.game_engine)
            self.register_state('ending', state)
            self.current_state = state
            self.current_state.enter()
        elif name == 'sound_clue':
            from states.sound_clue_state import SoundClueState
            state = SoundClueState(self.game_engine)
            self.register_state('sound_clue', state)
            self.current_state = state
            self.current_state.enter()
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if self.current_state:
            self.current_state.handle_event(event)
    
    def update(self, delta_time: float):
        """更新状态"""
        if self.current_state:
            self.current_state.update(delta_time)
    
    def render(self, screen: pygame.Surface):
        """渲染状态"""
        if self.current_state:
            self.current_state.render(screen)
