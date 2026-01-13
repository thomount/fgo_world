"""
战斗输入处理器 - 负责处理所有用户输入
"""

import pygame
import pygame_gui
from typing import Optional, Tuple, Callable
from ..utils.logger import get_logger

logger = get_logger('UI.BattleInput')


class BattleInputHandler:
    """战斗输入处理器"""
    
    def __init__(self):
        """初始化输入处理器"""
        # 鼠标拖拽状态
        self.is_dragging: bool = False
        self.drag_start_pos: Optional[Tuple[int, int]] = None
        
        # 回调函数
        self.on_grid_click: Optional[Callable[[Tuple[int, int]], None]] = None
        self.on_right_click: Optional[Callable[[], bool]] = None  # 返回True表示已处理取消选择
        self.on_end_turn: Optional[Callable[[], None]] = None
        self.on_quit_battle: Optional[Callable[[], None]] = None
        self.on_keyboard_input: Optional[Callable[[pygame.event.Event], None]] = None
        self.on_map_drag: Optional[Callable[[int, int], None]] = None
        self.on_map_zoom: Optional[Callable[[int], None]] = None
        
    def handle_event(self, event: pygame.event.Event, 
                     end_turn_btn, quit_btn,
                     screen_to_grid: Callable[[int, int], Optional[Tuple[int, int]]],
                     detail_panel: Optional = None) -> None:
        """
        处理输入事件
        
        Args:
            event: pygame事件
            end_turn_btn: 结束回合按钮
            quit_btn: 退出按钮
            screen_to_grid: 屏幕坐标转格子坐标的函数
            detail_panel: 详情面板（可选）
        """
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            self._handle_button_press(event, end_turn_btn, quit_btn)
        
        elif event.type == pygame.KEYDOWN:
            self._handle_keyboard(event)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_mouse_down(event, screen_to_grid)
        
        elif event.type == pygame.MOUSEBUTTONUP:
            self._handle_mouse_up(event)
        
        elif event.type == pygame.MOUSEMOTION:
            self._handle_mouse_motion(event)
        
        elif event.type == pygame.MOUSEWHEEL:
            self._handle_mouse_wheel(event, detail_panel)
    
    def _handle_button_press(self, event, end_turn_btn, quit_btn) -> None:
        """处理按钮点击"""
        if event.ui_element == end_turn_btn:
            if self.on_end_turn:
                self.on_end_turn()
        
        elif event.ui_element == quit_btn:
            if self.on_quit_battle:
                self.on_quit_battle()
    
    def _handle_keyboard(self, event: pygame.event.Event) -> None:
        """处理键盘输入"""
        if self.on_keyboard_input:
            self.on_keyboard_input(event)
    
    def _handle_mouse_down(self, event: pygame.event.Event,
                          screen_to_grid: Callable[[int, int], Optional[Tuple[int, int]]]) -> None:
        """处理鼠标按下"""
        if event.button == 1:  # 左键
            grid_pos = screen_to_grid(event.pos[0], event.pos[1])
            if grid_pos and self.on_grid_click:
                self.on_grid_click(grid_pos)
        
        elif event.button == 3:  # 右键
            # 右键点击：尝试取消选择，如果没有选择则开始拖拽
            if self.on_right_click:
                # 如果on_right_click返回True，表示处理了取消选择，不开始拖拽
                if self.on_right_click():
                    return
            # 没有处理取消选择，开始拖拽地图
            self.is_dragging = True
            self.drag_start_pos = event.pos
    
    def _handle_mouse_up(self, event: pygame.event.Event) -> None:
        """处理鼠标释放"""
        if event.button == 3:
            self.is_dragging = False
            self.drag_start_pos = None
    
    def _handle_mouse_motion(self, event: pygame.event.Event) -> None:
        """处理鼠标移动"""
        if self.is_dragging and self.drag_start_pos and self.on_map_drag:
            dx = event.pos[0] - self.drag_start_pos[0]
            dy = event.pos[1] - self.drag_start_pos[1]
            self.on_map_drag(dx, dy)
            self.drag_start_pos = event.pos
    
    def _handle_mouse_wheel(self, event: pygame.event.Event, 
                           detail_panel: Optional = None) -> None:
        """处理鼠标滤轮"""
        # 检查鼠标是否位于详情面板上
        if detail_panel and detail_panel.rect.collidepoint(pygame.mouse.get_pos()):
            # 鼠标在详情面板上，不执行地图缩放
            # 详情面板会自动处理滤轮事件
            return
        
        # 鼠标不在详情面板上，执行地图缩放
        if self.on_map_zoom:
            self.on_map_zoom(event.y)
