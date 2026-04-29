#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资源管理器模块 - 包含自动生成PNG素材功能
"""

import pygame
import os
from pathlib import Path
from typing import Dict, Any, Tuple, List
from asset_generator import AssetGenerator


class ResourceManager:
    """资源管理器类"""
    
    def __init__(self):
        self.assets: Dict[str, Any] = {}
        self.rooms: Dict[str, Any] = {}
        self.fragments: Dict[str, Any] = {}
        self.doors: Dict[str, Any] = {}
        self.symbols: Dict[str, Any] = {}
        self.clues: Dict[str, Any] = {}
        self.buttons: Dict[str, Any] = {}
        self.sounds: Dict[str, Any] = {}
        self.fonts: Dict[str, Any] = {}
        
        self.asset_generator = AssetGenerator()
        
        self._create_directories()
    
    def _create_directories(self):
        """创建资源目录"""
        directories = [
            'assets/rooms',
            'assets/fragments',
            'assets/doors',
            'assets/symbols',
            'assets/clues',
            'assets/buttons',
            'assets/sounds',
            'assets/fonts',
            'assets/ui'
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def load_resources(self):
        """加载所有资源"""
        self._generate_assets()
        self._load_rooms()
        self._load_fragments()
        self._load_doors()
        self._load_symbols()
        self._load_clues()
        self._load_buttons()
        self._load_ui_elements()
    
    def _generate_assets(self):
        """自动生成所有PNG素材"""
        self.asset_generator.generate_all_assets()
        
        for name, data in self.asset_generator.rooms.items():
            self.rooms[name] = data
        
        for name, data in self.asset_generator.fragments.items():
            self.fragments[name] = data
        
        for name, data in self.asset_generator.doors.items():
            self.doors[name] = data
        
        for name, data in self.asset_generator.symbols.items():
            self.symbols[name] = data
        
        for name, data in self.asset_generator.clues.items():
            self.clues[name] = data
        
        for name, data in self.asset_generator.buttons.items():
            self.buttons[name] = data
    
    def _load_rooms(self):
        """加载房间资源"""
        for room_name, room_data in self.rooms.items():
            image_path = room_data.get('image_path')
            if image_path and Path(image_path).exists():
                try:
                    self.assets[f'room_{room_name}'] = pygame.image.load(image_path).convert_alpha()
                except:
                    pass
    
    def _load_fragments(self):
        """加载记忆碎片资源"""
        for fragment_name, fragment_data in self.fragments.items():
            image_path = fragment_data.get('image_path')
            if image_path and Path(image_path).exists():
                try:
                    self.assets[f'fragment_{fragment_name}'] = pygame.image.load(image_path).convert_alpha()
                except:
                    pass
    
    def _load_doors(self):
        """加载门资源"""
        for door_name, door_data in self.doors.items():
            image_path = door_data.get('image_path')
            if image_path and Path(image_path).exists():
                try:
                    self.assets[f'door_{door_name}'] = pygame.image.load(image_path).convert_alpha()
                except:
                    pass
    
    def _load_symbols(self):
        """加载符号资源"""
        for symbol_name, symbol_data in self.symbols.items():
            image_path = symbol_data.get('image_path')
            if image_path and Path(image_path).exists():
                try:
                    self.assets[f'symbol_{symbol_name}'] = pygame.image.load(image_path).convert_alpha()
                except:
                    pass
    
    def _load_clues(self):
        """加载线索资源"""
        for clue_name, clue_data in self.clues.items():
            image_path = clue_data.get('image_path')
            if image_path and Path(image_path).exists():
                try:
                    self.assets[f'clue_{clue_name}'] = pygame.image.load(image_path).convert_alpha()
                except:
                    pass
    
    def _load_buttons(self):
        """加载按钮资源"""
        for button_name, button_data in self.buttons.items():
            image_path = button_data.get('image_path')
            if image_path and Path(image_path).exists():
                try:
                    self.assets[f'button_{button_name}'] = pygame.image.load(image_path).convert_alpha()
                except:
                    pass
    
    def _load_ui_elements(self):
        """加载UI元素"""
        ui_assets = [
            ('inventory_slot', 'assets/ui/inventory_slot.png'),
            ('dialogue_box', 'assets/ui/dialogue_box.png'),
            ('puzzle_frame', 'assets/ui/puzzle_frame.png'),
            ('cursor', 'assets/ui/cursor.png')
        ]
        
        for name, path in ui_assets:
            if Path(path).exists():
                try:
                    self.assets[name] = pygame.image.load(path).convert_alpha()
                except:
                    pass
    
    def get_asset(self, name: str) -> pygame.Surface:
        """获取资源"""
        return self.assets.get(name)
    
    def get_room(self, name: str) -> Dict[str, Any]:
        """获取房间数据"""
        return self.rooms.get(name, {})
    
    def get_fragment(self, name: str) -> Dict[str, Any]:
        """获取记忆碎片数据"""
        return self.fragments.get(name, {})
    
    def get_door(self, name: str) -> Dict[str, Any]:
        """获取门数据"""
        return self.doors.get(name, {})
    
    def get_symbol(self, name: str) -> Dict[str, Any]:
        """获取符号数据"""
        return self.symbols.get(name, {})
    
    def get_clue(self, name: str) -> Dict[str, Any]:
        """获取线索数据"""
        return self.clues.get(name, {})
    
    def get_button(self, name: str) -> Dict[str, Any]:
        """获取按钮数据"""
        return self.buttons.get(name, {})
