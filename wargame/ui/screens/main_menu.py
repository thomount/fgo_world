"""
主页面屏幕
"""

import pygame
import pygame_gui
from pygame_gui.elements import UIButton, UILabel
from ..base_screen import BaseScreen
from ..font_manager import get_font_manager
from ...utils.i18n import tr
from ...utils.logger import get_logger

logger = get_logger('UI.MainMenu')


class MainMenuScreen(BaseScreen):
    """主菜单屏幕"""
    
    def __init__(self, ui_manager: pygame_gui.UIManager, screen_size: tuple):
        """
        初始化主菜单屏幕
        
        Args:
            ui_manager: pygame_gui的UI管理器
            screen_size: 屏幕尺寸 (width, height)
        """
        super().__init__(ui_manager, screen_size)
        self.font_manager = get_font_manager()
        self.buttons = {}
    
    def build_ui(self) -> None:
        """构建UI元素"""
        width, height = self.screen_size
        
        # 标题
        title_rect = pygame.Rect(width // 2 - 200, 50, 400, 80)
        self.title_label = UILabel(
            title_rect,
            tr('main_title'),
            manager=self.ui_manager
        )
        
        # 左侧功能按钮列表
        button_width = 300
        button_height = 60
        button_spacing = 20
        start_x = 50
        start_y = 200
        
        menu_items = [
            ('quick_battle', 'quick_battle', False),
            ('custom_battle', 'custom_battle', False),
            ('enter_world', 'enter_world', True),
            ('character_development', 'character_development', True),
            ('gacha', 'gacha', True),
            ('shop', 'shop', True),
            ('settings', 'settings', True),
        ]
        
        for i, (button_id, text_key, is_disabled) in enumerate(menu_items):
            y_pos = start_y + i * (button_height + button_spacing)
            button_rect = pygame.Rect(start_x, y_pos, button_width, button_height)
            
            text = tr(text_key)
            if is_disabled:
                text += " " + tr('under_development')
            
            button = UIButton(
                relative_rect=button_rect,
                text=text,
                manager=self.ui_manager
            )
            
            if is_disabled:
                button.disable()
            
            self.buttons[button_id] = button
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """
        处理事件
        
        Args:
            event: pygame事件
        """
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.buttons['quick_battle']:
                # 快速战斗 - 直接进入战斗
                logger.info("用户点击: 快速战斗")
                self.switch_to_screen('battle', {'mode': 'quick'})
            
            elif event.ui_element == self.buttons['custom_battle']:
                # 自定义战斗 - 进入自定义战斗页面
                logger.info("用户点击: 自定义战斗")
                self.switch_to_screen('custom_battle')
    
    def update(self, time_delta: float) -> None:
        """
        更新逻辑
        
        Args:
            time_delta: 距离上一帧的时间增量（秒）
        """
        pass
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        绘制屏幕
        
        Args:
            screen: pygame显示表面
        """
        # 绘制背景
        screen.fill((240, 240, 250))
