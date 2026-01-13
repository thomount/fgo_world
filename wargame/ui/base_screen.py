"""
基础屏幕类 - 所有UI页面的基类
"""

import pygame
import pygame_gui
from abc import ABC, abstractmethod
from typing import Optional


class BaseScreen(ABC):
    """UI屏幕基类"""
    
    def __init__(self, ui_manager: pygame_gui.UIManager, screen_size: tuple):
        """
        初始化屏幕
        
        Args:
            ui_manager: pygame_gui的UI管理器
            screen_size: 屏幕尺寸 (width, height)
        """
        self.ui_manager = ui_manager
        self.screen_size = screen_size
        self.is_active = False
        self.next_screen: Optional[str] = None  # 下一个要切换的屏幕名称
        self.screen_data: Optional[dict] = None  # 传递给下一个屏幕的数据
    
    @abstractmethod
    def build_ui(self) -> None:
        """构建UI元素 - 子类必须实现"""
        pass
    
    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """
        处理事件 - 子类必须实现
        
        Args:
            event: pygame事件
        """
        pass
    
    @abstractmethod
    def update(self, time_delta: float) -> None:
        """
        更新逻辑 - 子类必须实现
        
        Args:
            time_delta: 距离上一帧的时间增量（秒）
        """
        pass
    
    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """
        绘制屏幕 - 子类必须实现
        
        Args:
            screen: pygame显示表面
        """
        pass
    
    def activate(self) -> None:
        """激活屏幕"""
        self.is_active = True
        self.next_screen = None
        self.screen_data = None
        self.build_ui()
    
    def deactivate(self) -> None:
        """停用屏幕，清理UI元素"""
        self.is_active = False
        self.ui_manager.clear_and_reset()
    
    def switch_to_screen(self, screen_name: str, data: Optional[dict] = None) -> None:
        """
        请求切换到另一个屏幕
        
        Args:
            screen_name: 目标屏幕名称
            data: 传递给目标屏幕的数据
        """
        self.next_screen = screen_name
        self.screen_data = data
