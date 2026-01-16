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
from ...characters import get_character_loader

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
        self.factions: List[Dict] = []  # {id: int, name: str, is_player: bool, characters: List[str]}
        self.selected_faction_index: Optional[int] = None
        self.next_faction_id: int = 1  # 下一个可用的阵营ID
        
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
        self.next_faction_id = 1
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
        add_btn_rect = pygame.Rect(10, btn_y, 100, 40)
        self.add_faction_btn = UIButton(
            add_btn_rect,
            tr('add_faction'),
            manager=self.ui_manager,
            container=self.faction_panel
        )
        
        remove_btn_rect = pygame.Rect(120, btn_y, 100, 40)
        self.remove_faction_btn = UIButton(
            remove_btn_rect,
            tr('remove_faction'),
            manager=self.ui_manager,
            container=self.faction_panel
        )
        
        # 玩家控制切换按钮
        toggle_btn_rect = pygame.Rect(230, btn_y, 140, 40)
        self.toggle_player_btn = UIButton(
            toggle_btn_rect,
            tr('toggle_control'),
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
        loader = get_character_loader()
        # 获取所有角色的显示名称（从角色实例的name属性）
        names = []
        for info in loader.get_all_characters():
            # 尝试创建实例获取显示名称，失败则使用类名
            try:
                char = info.class_type()
                names.append(char.name)
            except:
                names.append(info.name)
        return names
    
    def _update_faction_list(self) -> None:
        """更新阵营列表显示"""
        faction_items = []
        for i, faction in enumerate(self.factions):
            player_mark = "★" if faction['is_player'] else "☆"
            # 格式必须和事件处理中的格式一致
            display_text = f"{player_mark}[{faction['id']}] {faction['name']} ({len(faction['characters'])})人"
            faction_items.append(display_text)
            logger.debug(f"[DEBUG] _update_faction_list 生成项目 {i}: '{display_text}'")
        
        logger.info(f"[DEBUG] _update_faction_list: 更新{len(faction_items)}个阵营")
        self.faction_list.set_item_list(faction_items)    
    def _recalculate_next_id(self) -> None:
        """重新计算下一个可用ID（找到最小未使用的ID）"""
        if not self.factions:
            self.next_faction_id = 1
            return
        
        used_ids = {f['id'] for f in self.factions}
        # 找到最小未使用的ID
        next_id = 1
        while next_id in used_ids:
            next_id += 1
        self.next_faction_id = next_id    
    def _update_character_selection(self) -> None:
        """根据当前选中的阵营更新角色选择状态"""
        logger.info(f"[DEBUG] ===== _update_character_selection 被调用 =====")
        logger.info(f"[DEBUG] selected_faction_index = {self.selected_faction_index}, factions长度 = {len(self.factions)}")
        
        if self.selected_faction_index is None:
            logger.warning(f"[DEBUG] ✗ selected_faction_index为None，无法更新角色选择")
            return
        
        if self.selected_faction_index >= len(self.factions):
            logger.error(f"[DEBUG] ✗ selected_faction_index越界: {self.selected_faction_index} >= {len(self.factions)}")
            return
        
        # 获取当前阵营已选角色
        current_faction = self.factions[self.selected_faction_index]
        selected_chars = current_faction.get('characters', [])
        
        logger.info(f"[DEBUG] 当前阵营: {current_faction['name']} (ID:{current_faction['id']})")
        logger.info(f"[DEBUG] 当前阵营中已选角色: {selected_chars}")
        logger.info(f"[DEBUG] 当前阵营中已选角色数: {len(selected_chars)}")
        
        # 刷新角色列表
        logger.info(f"[DEBUG] 正在刷新角色列表...")
        try:
            current_item_list = self._get_available_character_names()
            self.character_list.set_item_list(current_item_list)
            logger.info(f"[DEBUG] ✓ 角色列表已刷新")
            
            # 尝试恢复选中状态
            if selected_chars:
                logger.info(f"[DEBUG] ℹ️ 当前阵营已有{len(selected_chars)}个角色: {selected_chars}")
                logger.info(f"[DEBUG] 💡 正在恢复这些角色的选中状态...")
                
                # 方法1: 尝试通过UISelectionList的内部容器设置选中状态
                try:
                    if hasattr(self.character_list, 'item_list_container'):
                        container = self.character_list.item_list_container
                        if hasattr(container, 'elements'):
                            for item_index, element in enumerate(container.elements):
                                # 获取元素的文本内容
                                element_text = None
                                if hasattr(element, 'text'):
                                    element_text = element.text
                                elif hasattr(element, 'get_text'):
                                    element_text = element.get_text()
                                
                                # 如果这个元素对应的角色在selected_chars中，选中它
                                if element_text and element_text in selected_chars:
                                    if hasattr(element, 'select'):
                                        element.select()
                                        logger.info(f"[DEBUG]   ✓ 已选中 '{element_text}' (位置 #{item_index})")
                                    elif hasattr(element, 'held_down'):
                                        element.held_down = True
                                        logger.info(f"[DEBUG]   ✓ 已标记 '{element_text}' 为held_down (位置 #{item_index})")
                except Exception as e:
                    logger.warning(f"[DEBUG] ⚠ 通过内部容器恢复选中状态时出错: {e}")
                
                # 方法2: 方法1失败时，记录应该被选中的位置供参考
                for char_name in selected_chars:
                    if char_name in current_item_list:
                        index = current_item_list.index(char_name)
                        logger.info(f"[DEBUG]   - '{char_name}' (列表位置 #{index})")
            else:
                logger.info(f"[DEBUG] 当前阵营无角色，列表处于未选中状态")
        except Exception as e:
            logger.warning(f"[DEBUG] ⚠ 刷新角色列表时出错: {e}")
        
        logger.info(f"[DEBUG] ✓ 阵营切换完成，等待用户交互...")
    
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
                # 添加阵营，使用自动分配ID
                new_faction = {
                    'id': self.next_faction_id,
                    'name': f'阵营{self.next_faction_id}',
                    'is_player': True,  # 默认为玩家控制
                    'characters': []
                }
                self.factions.append(new_faction)
                logger.info(f"[DEBUG] 添加阵营: {new_faction}")
                logger.info(f"[DEBUG] factions列表现在有 {len(self.factions)} 个阵营: {self.factions}")
                self.next_faction_id += 1
                self._update_faction_list()
            
            elif event.ui_element == self.remove_faction_btn:
                # 移除选中的阵营
                if self.selected_faction_index is not None and 0 <= self.selected_faction_index < len(self.factions):
                    removed = self.factions.pop(self.selected_faction_index)
                    logger.info(f"移除阵营: {removed['name']} (ID:{removed['id']})")
                    self.selected_faction_index = None
                    # 重新计算下一个ID（找到最小ID缺口）
                    self._recalculate_next_id()
                    self._update_faction_list()
            
            elif event.ui_element == self.toggle_player_btn:
                # 切换玩家控制
                if self.selected_faction_index is not None and 0 <= self.selected_faction_index < len(self.factions):
                    faction = self.factions[self.selected_faction_index]
                    faction['is_player'] = not faction['is_player']
                    status = "玩家控制" if faction['is_player'] else "AI控制"
                    logger.info(f"阵营 {faction['name']} 切换为: {status}")
                    self._update_faction_list()
        
        elif event.type == pygame_gui.UI_SELECTION_LIST_NEW_SELECTION:
            if event.ui_element == self.faction_list:
                # 选中阵营
                selected = event.text
                logger.info(f"[DEBUG] 点击阵营列表: '{selected}'")
                logger.info(f"[DEBUG] 当前factions: {self.factions}")
                
                matched = False
                for i, faction in enumerate(self.factions):
                    player_mark = "★" if faction['is_player'] else "☆"
                    display_text = f"{player_mark}[{faction['id']}] {faction['name']} ({len(faction['characters'])})人"
                    logger.debug(f"[DEBUG] 对比: '{display_text}' vs '{selected}'")
                    
                    if display_text == selected:
                        self.selected_faction_index = i
                        matched = True
                        logger.info(f"[DEBUG] ✓ 匹配成功！选中阵营索引: {self.selected_faction_index}, 阵营: {faction['name']}")
                        self._update_character_selection()
                        break
                
                if not matched:
                    logger.warning(f"[DEBUG] ✗ 未找到匹配的阵营: '{selected}'")
            
            elif event.ui_element == self.character_list:
                # 角色列表单击选择 - 立即保存选择
                selected_char = event.text  # 当前点击的角色
                selected_chars = self.character_list.get_multi_selection()  # 所有选中的角色
                logger.info(f"[DEBUG] ===== 角色列表选择事件 =====")
                logger.info(f"[DEBUG] 单击的角色: '{selected_char}'")
                logger.info(f"[DEBUG] 当前所有选中的角色: {selected_chars}")
                logger.info(f"[DEBUG] 当前选中的阵营索引: {self.selected_faction_index}")
                
                if self.selected_faction_index is not None and 0 <= self.selected_faction_index < len(self.factions):
                    current_faction = self.factions[self.selected_faction_index]
                    logger.info(f"[DEBUG] 当前阵营: {current_faction['name']} (ID:{current_faction['id']})")
                    
                    # 立即保存选择到当前阵营
                    current_faction['characters'] = selected_chars
                    logger.info(f"[DEBUG] ✓ 已保存选择! 当前阵营角色列表: {current_faction['characters']}")
                    
                    # 更新界面显示
                    self._update_faction_list()
                else:
                    logger.warning(f"[DEBUG] ✗ 未选中任何阵营，无法关联角色！")
    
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
