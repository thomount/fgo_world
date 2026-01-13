"""
UI管理器 - 管理所有UI屏幕的切换和生命周期
"""

import pygame
import pygame_gui
import os
from typing import Dict, Optional, Type
from .base_screen import BaseScreen
from .font_manager import get_font_manager


class UIScreenManager:
    """UI屏幕管理器"""
    
    def __init__(self, screen_size: tuple, theme_path: Optional[str] = None):
        """
        初始化UI管理器
        
        Args:
            screen_size: 屏幕尺寸 (width, height)
            theme_path: pygame_gui主题文件路径
        """
        self.screen_size = screen_size
        
        # 如果没有指定主题路径，使用默认主题
        if theme_path is None:
            theme_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'assets',
                'theme.json'
            )
        
        # 预加载字体管理器以确保字体可用
        font_manager = get_font_manager()
        
        # 创建pygame_gui管理器
        self.pygame_gui_manager = pygame_gui.UIManager(screen_size, theme_path)
        
        # 注册的屏幕类 {screen_name: ScreenClass}
        self.screen_classes: Dict[str, Type[BaseScreen]] = {}
        
        # 屏幕实例缓存 {screen_name: screen_instance}
        self.screens: Dict[str, BaseScreen] = {}
        
        # 当前活动屏幕
        self.current_screen: Optional[BaseScreen] = None
        self.current_screen_name: Optional[str] = None
    
    def register_screen(self, screen_name: str, screen_class: Type[BaseScreen]) -> None:
        """
        注册屏幕类
        
        Args:
            screen_name: 屏幕名称（唯一标识）
            screen_class: 屏幕类（BaseScreen的子类）
        """
        self.screen_classes[screen_name] = screen_class
    
    def switch_to_screen(self, screen_name: str, data: Optional[dict] = None) -> None:
        """
        切换到指定屏幕
        
        Args:
            screen_name: 目标屏幕名称
            data: 传递给目标屏幕的数据
        """
        if screen_name not in self.screen_classes:
            raise ValueError(f"Screen '{screen_name}' not registered")
        
        # 停用当前屏幕
        if self.current_screen:
            self.current_screen.deactivate()
        
        # 创建或获取目标屏幕实例
        if screen_name not in self.screens:
            screen_class = self.screen_classes[screen_name]
            self.screens[screen_name] = screen_class(self.pygame_gui_manager, self.screen_size)
        
        # 激活目标屏幕
        self.current_screen = self.screens[screen_name]
        self.current_screen_name = screen_name
        
        # 传递数据（如果有）
        if data and hasattr(self.current_screen, 'set_data'):
            self.current_screen.set_data(data)
        
        self.current_screen.activate()
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """
        处理事件
        
        Args:
            event: pygame事件
        """
        # 先让pygame_gui处理
        self.pygame_gui_manager.process_events(event)
        
        # 再传递给当前屏幕
        if self.current_screen:
            self.current_screen.handle_event(event)
    
    def update(self, time_delta: float) -> None:
        """
        更新逻辑
        
        Args:
            time_delta: 距离上一帧的时间增量（秒）
        """
        # 更新pygame_gui
        self.pygame_gui_manager.update(time_delta)
        
        # 更新当前屏幕
        if self.current_screen:
            self.current_screen.update(time_delta)
            
            # 检查是否需要切换屏幕
            if self.current_screen.next_screen:
                next_screen = self.current_screen.next_screen
                screen_data = self.current_screen.screen_data
                self.switch_to_screen(next_screen, screen_data)
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        绘制UI
        
        Args:
            screen: pygame显示表面
        """
        # 绘制当前屏幕
        if self.current_screen:
            self.current_screen.draw(screen)
        
        # 绘制pygame_gui元素
        self.pygame_gui_manager.draw_ui(screen)
    
    def set_theme(self, theme_path: str) -> None:
        """
        设置UI主题
        
        Args:
            theme_path: 主题文件路径
        """
        self.pygame_gui_manager.get_theme().load_theme(theme_path)
