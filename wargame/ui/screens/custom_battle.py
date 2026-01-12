"""
自定义战斗页面屏幕
"""

import pygame
import pygame_gui
from pygame_gui.elements import UIButton, UILabel, UIPanel, UISelectionList, UIDropDownMenu
from typing import List, Optional, Dict
from ..base_screen import BaseScreen
from ..font_manager import get_font_manager
from ...utils.i18n import tr
from ...utils.logger import get_logger
from ...engine.game import Faction
from ...base.character import Character

logger = get_logger('UI.CustomBattle')


class CustomBattleScreen(BaseScreen):
    """自定义战斗配置屏幕"""
    
    def __init__(self, ui_manager: pygame_gui.UIManager, screen_size: tuple):
        """
        初始化自定义战斗屏幕
        
        Args:
            ui_manager: pygame_gui的UI管理器
            screen_size: 屏幕尺寸 (width, height)
        """
        super().__init__(ui_manager, screen_size)
        self.font_manager = get_font_manager()
        
        # 阵营配置
        self.factions: List[Dict] = []  # {name: str, is_player: bool, characters: List[str]}
        self.selected_faction_index: Optional[int] = None
        
        # 地图配置
        self.selected_map: Optional[str] = None
        
        # 可用角色列表（示例）
        self.available_characters: List[str] = []
        
        # UI元素
        self.faction_list: Optional[UISelectionList] = None
        self.character_list: Optional[UISelectionList] = None
        self.detail_panel: Optional[UIPanel] = None
    
    def activate(self) -> None:
        """激活屏幕时重置数据"""
        # 清空阵营数据
        self.factions = []
        self.selected_faction_index = None
        self.selected_map = None
        super().activate()
    
    def build_ui(self) -> None:
        """构建UI元素"""
        width, height = self.screen_size
        
        # 标题
        title_rect = pygame.Rect(width // 2 - 200, 20, 400, 50)
        UILabel(title_rect, tr('custom_battle_title'), manager=self.ui_manager)
        
        # 上半部分布局
        top_height = height // 2 - 40
        
        # 左上：阵营列表
        faction_panel_rect = pygame.Rect(20, 80, width // 2 - 30, top_height)
        self.faction_panel = UIPanel(faction_panel_rect, manager=self.ui_manager)
        
        faction_title_rect = pygame.Rect(10, 10, faction_panel_rect.width - 20, 30)
        UILabel(faction_title_rect, tr('factions'), manager=self.ui_manager, container=self.faction_panel)
        
        # 阵营列表
        faction_list_rect = pygame.Rect(10, 50, faction_panel_rect.width - 20, top_height - 120)
        self.faction_list = UISelectionList(
            faction_list_rect,
            item_list=[],
            manager=self.ui_manager,
            container=self.faction_panel
        )
        
        # 阵营操作按钮
        btn_y = top_height - 60
        add_btn_rect = pygame.Rect(10, btn_y, 120, 40)
        self.add_faction_btn = UIButton(
            add_btn_rect,
            tr('add_faction'),
            manager=self.ui_manager,
            container=self.faction_panel
        )
        
        remove_btn_rect = pygame.Rect(140, btn_y, 120, 40)
        self.remove_faction_btn = UIButton(
            remove_btn_rect,
            tr('remove_faction'),
            manager=self.ui_manager,
            container=self.faction_panel
        )
        
        # 右上：地图选择
        map_panel_rect = pygame.Rect(width // 2 + 10, 80, width // 2 - 30, top_height)
        self.map_panel = UIPanel(map_panel_rect, manager=self.ui_manager)
        
        map_title_rect = pygame.Rect(10, 10, map_panel_rect.width - 20, 30)
        UILabel(map_title_rect, tr('map_selection'), manager=self.ui_manager, container=self.map_panel)
        
        # 地图下拉选择
        map_select_rect = pygame.Rect(10, 50, map_panel_rect.width - 20, 40)
        self.map_dropdown = UIDropDownMenu(
            ['默认地图', '小型地图', '大型地图'],
            '默认地图',
            map_select_rect,
            manager=self.ui_manager,
            container=self.map_panel
        )
        
        # 地图预览区域
        map_preview_rect = pygame.Rect(10, 100, map_panel_rect.width - 20, top_height - 120)
        self.map_preview_panel = UIPanel(map_preview_rect, manager=self.ui_manager, container=self.map_panel)
        
        # 下半部分布局
        bottom_y = height // 2 + 40
        bottom_height = height - bottom_y - 80
        
        # 左下：角色选择
        char_panel_rect = pygame.Rect(20, bottom_y, width * 2 // 3 - 20, bottom_height)
        self.char_panel = UIPanel(char_panel_rect, manager=self.ui_manager)
        
        char_title_rect = pygame.Rect(10, 10, char_panel_rect.width - 20, 30)
        UILabel(char_title_rect, tr('character_selection'), manager=self.ui_manager, container=self.char_panel)
        
        # 角色选择列表
        char_list_rect = pygame.Rect(10, 50, char_panel_rect.width - 20, bottom_height - 60)
        self.character_list = UISelectionList(
            char_list_rect,
            item_list=self._get_available_character_names(),
            manager=self.ui_manager,
            container=self.char_panel,
            allow_multi_select=True
        )
        
        # 右下：角色详情
        detail_panel_rect = pygame.Rect(width * 2 // 3 + 10, bottom_y, width // 3 - 30, bottom_height)
        self.detail_panel = UIPanel(detail_panel_rect, manager=self.ui_manager)
        
        detail_title_rect = pygame.Rect(10, 10, detail_panel_rect.width - 20, 30)
        UILabel(detail_title_rect, tr('character_detail'), manager=self.ui_manager, container=self.detail_panel)
        
        # 底部按钮
        button_y = height - 70
        back_btn_rect = pygame.Rect(20, button_y, 150, 50)
        self.back_btn = UIButton(back_btn_rect, tr('back'), manager=self.ui_manager)
        
        start_btn_rect = pygame.Rect(width - 170, button_y, 150, 50)
        self.start_btn = UIButton(start_btn_rect, tr('start_battle'), manager=self.ui_manager)
    
    def _get_available_character_names(self) -> List[str]:
        """获取可用角色名称列表"""
        # 这里应该从角色数据库加载，暂时使用示例数据
        return [
            "阿尔托莉雅·潘德拉贡",
            "剑士",
            "游侠",
            "驯兽师",
            "枪兵",
            "圣骑士",
            "忍者",
            "恶魔",
            "牧师"
        ]
    
    def _update_faction_list(self) -> None:
        """更新阵营列表显示"""
        faction_items = []
        for i, faction in enumerate(self.factions):
            player_mark = "★" if faction['is_player'] else ""
            faction_items.append(f"{player_mark}{faction['name']} ({len(faction['characters'])})")
        
        self.faction_list.set_item_list(faction_items)
    
    def _update_character_selection(self) -> None:
        """根据当前选中的阵营更新角色选择状态"""
        if self.selected_faction_index is None or self.selected_faction_index >= len(self.factions):
            # 没有选中阵营，清空选择
            self.character_list.set_item_list(self._get_available_character_names())
            return
        
        # 获取当前阵营已选角色
        current_faction = self.factions[self.selected_faction_index]
        selected_chars = current_faction.get('characters', [])
        
        # 重新创建角色列表以更新选中状态
        all_chars = self._get_available_character_names()
        self.character_list.set_item_list(all_chars)
        
        # 设置选中状态
        for char_name in selected_chars:
            if char_name in all_chars:
                # 找到对应项并选中
                for item in self.character_list.item_list:
                    if item['text'] == char_name:
                        item['selected'] = True
                        break
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """
        处理事件
        
        Args:
            event: pygame事件
        """
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.back_btn:
                # 返回主菜单
                logger.info("用户点击: 返回")
                self.switch_to_screen('main_menu')
            
            elif event.ui_element == self.start_btn:
                # 开始战斗
                logger.info("用户点击: 开始战斗")
                logger.info(f"当前配置 - 阵营数: {len(self.factions)}")
                for i, faction in enumerate(self.factions):
                    logger.info(f"  阵营{i+1}: {faction['name']}, 玩家控制: {faction['is_player']}, 角色数: {len(faction['characters'])}")
                
                battle_data = {
                    'mode': 'custom',
                    'factions': self.factions,
                    'map': self.selected_map
                }
                self.switch_to_screen('battle', battle_data)
            
            elif event.ui_element == self.add_faction_btn:
                # 添加阵营
                faction_id = len(self.factions) + 1
                new_faction = {
                    'name': f'阵营{faction_id}',
                    'is_player': faction_id == 1,  # 第一个阵营默认为玩家控制
                    'characters': []
                }
                self.factions.append(new_faction)
                logger.info(f"添加阵营: {new_faction['name']}")
                self._update_faction_list()
            
            elif event.ui_element == self.remove_faction_btn:
                # 移除选中的阵营
                if self.selected_faction_index is not None and 0 <= self.selected_faction_index < len(self.factions):
                    removed = self.factions.pop(self.selected_faction_index)
                    logger.info(f"移除阵营: {removed['name']}")
                    self.selected_faction_index = None
                    self._update_faction_list()
        
        elif event.type == pygame_gui.UI_SELECTION_LIST_NEW_SELECTION:
            if event.ui_element == self.faction_list:
                # 选中阵营
                selected = event.text
                for i, faction in enumerate(self.factions):
                    player_mark = "★" if faction['is_player'] else ""
                    if f"{player_mark}{faction['name']} ({len(faction['characters'])})" == selected:
                        self.selected_faction_index = i
                        self._update_character_selection()
                        break
            
            elif event.ui_element == self.character_list:
                # 角色选择变化
                if self.selected_faction_index is not None:
                    # 更新当前阵营的角色列表
                    selected_chars = self.character_list.get_multi_selection()
                    self.factions[self.selected_faction_index]['characters'] = selected_chars
                    # 更新阵营列表显示（显示角色数量）
                    self._update_faction_list()
    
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
        screen.fill((240, 245, 250))
