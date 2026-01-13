"""
战斗页面屏幕 - 重构版本，拆分输入、逻辑、渲染
"""

import pygame
import pygame_gui
from pygame_gui.elements import UIButton, UILabel, UIPanel
from typing import Optional, Tuple, Dict, List, Set
from ..base_screen import BaseScreen
from ..font_manager import get_font_manager
from ..components.character_widgets import CharacterCardPanel, CharacterDetailPanel
from ..battle_input import BattleInputHandler
from ..battle_logic import BattleLogicController
from ..battle_renderer import BattleRenderer
from ...utils.i18n import tr
from ...utils.logger import get_logger
from ...engine.game import Game, Faction
from ...base.character import Character
from ...map.battle_map import BattleMap

logger = get_logger('UI.Battle')


class BattleScreen(BaseScreen):
    """战斗屏幕"""
    
    def __init__(self, ui_manager: pygame_gui.UIManager, screen_size: tuple):
        """
        初始化战斗屏幕
        
        Args:
            ui_manager: pygame_gui的UI管理器
            screen_size: 屏幕尺寸 (width, height)
        """
        super().__init__(ui_manager, screen_size)
        self.font_manager = get_font_manager()
        
        # 游戏引擎
        self.game: Optional[Game] = None
        
        # 控制器和渲染器（在game创建后初始化）
        self.logic: Optional[BattleLogicController] = None
        self.renderer: Optional[BattleRenderer] = None
        self.input_handler = BattleInputHandler()
        
        # UI组件
        self.our_card: Optional[CharacterCardPanel] = None
        self.enemy_card: Optional[CharacterCardPanel] = None
        self.detail_panel: Optional[CharacterDetailPanel] = None
        self.turn_label: Optional[UILabel] = None
        self.faction_label: Optional[UILabel] = None
        
        # 地图区域
        self.map_rect: Optional[pygame.Rect] = None
        self.grid_size: int = 50
    
    def set_data(self, data: dict) -> None:
        """
        设置战斗数据
        
        Args:
            data: 战斗配置数据
        """
        logger.info("=" * 60)
        logger.info("开始设置战斗数据")
        logger.info(f"战斗模式: {data.get('mode', 'quick')}")
        
        mode = data.get('mode', 'quick')
        
        if mode == 'quick':
            self._setup_quick_battle()
        elif mode == 'custom':
            self._setup_custom_battle(data)
        
        # 确保UI已构建（这会设置self.map_rect）
        if not self.detail_panel:
            logger.info("构建战斗UI")
            self.build_ui()
        
        # 初始化控制器和渲染器（在build_ui之后，此时map_rect已设置）
        if self.game and self.map_rect:
            logger.info("初始化逻辑控制器和渲染器")
            self.logic = BattleLogicController(self.game)
            self.renderer = BattleRenderer(self.map_rect, self.grid_size)
            
            # 绑定逻辑层回调
            self.logic.on_character_selected = self._update_character_panels
            self.logic.on_state_changed = self._update_character_panels
            
            # 绑定输入处理器回调
            self.input_handler.on_grid_click = self.logic.handle_grid_click
            self.input_handler.on_right_click = self._on_right_click
            self.input_handler.on_end_turn = self._on_end_turn
            self.input_handler.on_quit_battle = self._on_quit_battle
            self.input_handler.on_keyboard_input = self.logic.handle_keyboard
            self.input_handler.on_map_drag = lambda dx, dy: self.renderer.update_offset(dx, dy)
            self.input_handler.on_map_zoom = lambda delta: self.renderer.update_scale(delta)
            logger.info("逻辑控制器和渲染器初始化完成")
        
        logger.info("战斗数据设置完成")
        logger.info("=" * 60)
    
    def _setup_quick_battle(self) -> None:
        """设置快速战斗（测试用）"""
        logger.info("开始设置快速战斗")
        
        # 创建默认地图
        battle_map = BattleMap(10, 10, "quick_battle", "快速战斗")
        logger.info(f"创建地图: {battle_map.width}x{battle_map.height}")
        
        self.game = Game(battle_map)
        
        # 创建两个阵营（所有阵营由玩家控制）
        faction1 = Faction("我方", 1, is_player_controlled=True)
        faction2 = Faction("敌方", 2, is_player_controlled=True)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        logger.info(f"创建阵营: {faction1.name}(ID:{faction1.id}), {faction2.name}(ID:{faction2.id})")
        
        # 添加测试角色到阵营
        try:
            import random
            from ...characters import (Altria, Swordsman, Ranger, Beastmaster, 
                                      Lancer, Paladin, Ninja, Demon, Priest)
            
            # 所有可用角色类
            available_classes = [Altria, Swordsman, Ranger, Beastmaster, 
                               Lancer, Paladin, Ninja, Demon, Priest]
            
            logger.info(f"从{len(available_classes)}个角色类中随机选择")
            
            # 我方添加3个随机角色
            selected_classes = random.sample(available_classes, 3)
            for i, char_class in enumerate(selected_classes):
                char = char_class()
                faction1.add_character(char)
                # 设置初始位置
                pos = (i, 5)
                self.game.character_positions[char] = pos
                logger.info(f"添加我方角色: {char.name} at {pos}, HP:{char.current_hp}/{char.get_max_hp()}")
            
            # 敌方添加3个随机角色
            selected_classes = random.sample(available_classes, 3)
            for i, char_class in enumerate(selected_classes):
                char = char_class()
                faction2.add_character(char)
                # 设置初始位置
                pos = (i + 6, 5)
                self.game.character_positions[char] = pos
                logger.info(f"添加敌方角色: {char.name} at {pos}, HP:{char.current_hp}/{char.get_max_hp()}")
            
            logger.info(f"我方角色数: {len(faction1.characters)}")
            logger.info(f"敌方角色数: {len(faction2.characters)}")
            logger.info(f"总角色位置记录: {len(self.game.character_positions)}")
            
        except Exception as e:
            logger.error(f"添加测试角色失败: {e}", exc_info=True)
    
    def _setup_custom_battle(self, data: dict) -> None:
        """设置自定义战斗"""
        logger.info("开始设置自定义战斗")
        logger.info(f"配置数据: {data}")
        
        # 获取阵营数据
        factions_data = data.get('factions', [])
        logger.info(f"阵营数量: {len(factions_data)}")
        
        if not factions_data:
            logger.warning("自定义战斗没有阵营数据，使用快速战斗作为备选")
            self._setup_quick_battle()
            return
        
        # 创建默认地图
        battle_map = BattleMap(10, 10, "custom_battle", "自定义战斗")
        logger.info(f"创建地图: {battle_map.width}x{battle_map.height}")
        
        self.game = Game(battle_map)
        
        # 创建阵营
        for i, faction_data in enumerate(factions_data):
            faction_id = i + 1
            faction_name = faction_data.get('name', f'阵营{faction_id}')
            # 所有阵营都由玩家控制
            is_player = True
            
            faction = Faction(faction_name, faction_id, is_player_controlled=is_player)
            
            # 设置敌对阵营（除了自己以外的所有阵营）
            for j in range(len(factions_data)):
                if j != i:
                    faction.enemy_factions.append(j + 1)
            
            self.game.add_faction(faction)
            logger.info(f"创建阵营: {faction.name}(ID:{faction.id}), 玩家控制:{is_player}, 敌对:{faction.enemy_factions}")
            
            # 添加角色
            char_names = faction_data.get('characters', [])
            logger.info(f"  阵营 {faction_name} 需要添加 {len(char_names)} 个角色")
            
            for j, char_name in enumerate(char_names):
                # 根据角色名创建角色实例
                char = self._create_character_by_name(char_name)
                if char:
                    faction.add_character(char)
                    # 设置初始位置（简单排列）
                    pos = (j + i * 5, 5)
                    self.game.character_positions[char] = pos
                    logger.info(f"  添加角色: {char.name} at {pos}, HP:{char.current_hp}/{char.get_max_hp()}")
            
            logger.info(f"阵营 {faction_name} 最终角色数: {len(faction.characters)}")
        
        logger.info(f"总角色位置记录: {len(self.game.character_positions)}")
    
    def _create_character_by_name(self, char_name: str) -> Optional[Character]:
        """根据角色名创建角色实例"""
        try:
            # 导入所有可用角色
            from ...characters import Altria
            from ...characters import Swordsman, Ranger, Beastmaster, Lancer
            from ...characters import Paladin, Ninja, Demon, Priest
            
            # 角色名称映射
            character_map = {
                "阿尔托莉雅·潘德拉贡": Altria,
                "剑士": Swordsman,
                "游侠": Ranger,
                "驯兽师": Beastmaster,
                "枪兵": Lancer,
                "圣骑士": Paladin,
                "忍者": Ninja,
                "恶魔": Demon,
                "牧师": Priest
            }
            
            char_class = character_map.get(char_name)
            if char_class:
                return char_class()
            else:
                logger.warning(f"未找到角色类: {char_name}")
                return None
        except Exception as e:
            logger.error(f"创建角色失败 {char_name}: {e}", exc_info=True)
            return None
    
    def build_ui(self) -> None:
        """构建UI元素"""
        width, height = self.screen_size
        
        # 布局参数
        left_panel_width = 250
        right_panel_width = 250
        detail_panel_height = height // 2
        card_panel_height = (height - detail_panel_height) // 2
        
        # 左上：详细数据面板
        detail_rect = pygame.Rect(0, 0, left_panel_width, detail_panel_height)
        self.detail_panel = CharacterDetailPanel(
            detail_rect,
            None,  # 初始为空，选中角色后更新
            manager=self.ui_manager
        )
        
        # 左下上：我方数据
        our_rect = pygame.Rect(0, detail_panel_height, left_panel_width, card_panel_height)
        our_panel = UIPanel(our_rect, manager=self.ui_manager)
        
        our_title_rect = pygame.Rect(10, 5, left_panel_width - 20, 25)
        UILabel(our_title_rect, tr('our_side'), manager=self.ui_manager, container=our_panel)
        
        our_card_rect = pygame.Rect(5, 35, left_panel_width - 10, card_panel_height - 40)
        self.our_card = CharacterCardPanel(
            our_card_rect,
            None,
            manager=self.ui_manager,
            container=our_panel
        )
        
        # 左下下：敌方数据
        enemy_rect = pygame.Rect(0, detail_panel_height + card_panel_height, 
                                left_panel_width, card_panel_height)
        enemy_panel = UIPanel(enemy_rect, manager=self.ui_manager)
        
        enemy_title_rect = pygame.Rect(10, 5, left_panel_width - 20, 25)
        UILabel(enemy_title_rect, tr('enemy_side'), manager=self.ui_manager, container=enemy_panel)
        
        enemy_card_rect = pygame.Rect(5, 35, left_panel_width - 10, card_panel_height - 40)
        self.enemy_card = CharacterCardPanel(
            enemy_card_rect,
            None,
            manager=self.ui_manager,
            container=enemy_panel
        )
        
        # 中间：地图区域（不使用UI组件，直接绘制）
        self.map_rect = pygame.Rect(left_panel_width, 0, 
                                    width - left_panel_width - right_panel_width, height)
        
        # 如果已经有game和map_rect，重新创建renderer以使用新的map_rect
        if self.game and self.renderer:
            self.renderer = BattleRenderer(self.map_rect, self.grid_size)
            # 重新绑定输入处理器的地图操作回调
            if self.input_handler:
                self.input_handler.on_map_drag = lambda dx, dy: self.renderer.update_offset(dx, dy)
                self.input_handler.on_map_zoom = lambda delta: self.renderer.update_scale(delta)
        
        # 右侧：控制面板
        control_panel_rect = pygame.Rect(width - right_panel_width, 0, right_panel_width, height)
        control_panel = UIPanel(control_panel_rect, manager=self.ui_manager)
        
        # 回合信息
        turn_rect = pygame.Rect(10, 10, right_panel_width - 20, 30)
        turn_text = f"{tr('turn')}: {self.game.current_turn if self.game else 0}"
        self.turn_label = UILabel(turn_rect, turn_text, manager=self.ui_manager, container=control_panel)
        
        # 当前阵营信息
        faction_rect = pygame.Rect(10, 45, right_panel_width - 20, 30)
        self.faction_label = UILabel(faction_rect, "", manager=self.ui_manager, container=control_panel)
        
        # 结束回合按钮
        end_turn_rect = pygame.Rect(10, 85, right_panel_width - 20, 50)
        self.end_turn_btn = UIButton(
            end_turn_rect,
            tr('end_turn'),
            manager=self.ui_manager,
            container=control_panel
        )
        
        # 退出战斗按钮
        quit_rect = pygame.Rect(10, height - 70, right_panel_width - 20, 50)
        self.quit_btn = UIButton(
            quit_rect,
            tr('quit_battle'),
            manager=self.ui_manager,
            container=control_panel
        )
    
    def _screen_to_grid(self, screen_x: int, screen_y: int) -> Optional[Tuple[int, int]]:
        """将屏幕坐标转换为地图格子坐标"""
        if not self.renderer or not self.game or not self.game.battle_map:
            return None
        
        # 转换为地图相对坐标
        map_x = screen_x - self.renderer.map_rect.x
        map_y = screen_y - self.renderer.map_rect.y
        
        # 检查是否在地图区域内
        if map_x < 0 or map_y < 0 or map_x >= self.renderer.map_rect.width or map_y >= self.renderer.map_rect.height:
            return None
        
        # 应用偏移和缩放
        grid_x = int((map_x - self.renderer.map_offset[0]) / (self.renderer.grid_size * self.renderer.map_scale))
        grid_y = int((map_y - self.renderer.map_offset[1]) / (self.renderer.grid_size * self.renderer.map_scale))
        
        # 检查是否在地图范围内
        if not self.game.battle_map.is_valid_position(grid_x, grid_y):
            return None
        
        return (grid_x, grid_y)
    
    def _on_end_turn(self) -> None:
        """结束回合回调"""
        if self.logic:
            self.logic.end_turn()
            self._update_character_panels()
    
    def _on_quit_battle(self) -> None:
        """退出战斗回调"""
        logger.info("退出战斗")
        self.switch_to_screen('main_menu')
    
    def _on_right_click(self) -> bool:
        """
        右键点击回调：取消当前技能选择或角色选择
        
        Returns:
            True 表示处理了取消选择，False 表示没有需要取消的选择
        """
        if not self.logic:
            return False
        
        # 如果当前有技能选择，取消技能选择
        if self.logic.ui_state.is_skill_targeting():
            logger.info("右键取消技能选择")
            self.logic.ui_state.cancel_skill_targeting()
            self.logic.skill_target_positions.clear()
            return True
        
        # 否则如果有角色选择，取消角色选择
        if self.logic.ui_state.is_character_selected():
            character = self.logic.ui_state.selected_character
            logger.info(f"右键取消角色选择: {character.name if character else 'Unknown'}")
            self.logic.ui_state.deselect_character()
            self.logic.movable_positions.clear()
            self.logic.attackable_positions.clear()
            return True
        
        # 没有需要取消的选择
        return False
    
    def activate(self) -> None:
        """激活屏幕 - 重写以避免重复构建UI"""
        self.is_active = True
        self.next_screen = None
        self.screen_data = None
        # 不调用build_ui()，因为set_data中已经调用过了
        # 如果需要构建UI，set_data会处理
    
    def deactivate(self) -> None:
        """停用屏幕，清理UI元素和游戏状态"""
        logger.info("清理战斗屏幕")
        
        # 先kill UI组件再清空引用
        if self.our_card:
            self.our_card.kill()
        if self.enemy_card:
            self.enemy_card.kill()
        if self.detail_panel:
            self.detail_panel.kill()
        if self.turn_label:
            self.turn_label.kill()
        if self.faction_label:
            self.faction_label.kill()
        if self.end_turn_btn:
            self.end_turn_btn.kill()
        if self.quit_btn:
            self.quit_btn.kill()
        
        # 清空游戏状态
        self.game = None
        self.logic = None
        self.renderer = None
        
        # 清空UI组件引用
        self.our_card = None
        self.enemy_card = None
        self.detail_panel = None
        self.turn_label = None
        self.faction_label = None
        self.end_turn_btn = None
        self.quit_btn = None
        
        # 调用父类的deactivate清理pygame_gui组件
        super().deactivate()
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """处理事件 - 委托给输入处理器"""
        if self.input_handler:
            self.input_handler.handle_event(
                event, 
                self.end_turn_btn, 
                self.quit_btn,
                self._screen_to_grid,
                self.detail_panel  # 传入详情面板用于滚轮事件检查
            )
    
    def _update_character_panels(self) -> None:
        """更新角色信息面板"""
        if not self.logic or not self.logic.ui_state.selected_character:
            logger.debug("无法更新面板：logic或selected_character为空")
            return
        
        character = self.logic.ui_state.selected_character
        logger.debug(f"更新面板：{character.name}")
        
        # 更新详情面板
        if self.detail_panel:
            self.detail_panel.update_character(character)
            logger.debug("详情面板已更新")
        else:
            logger.warning("detail_panel为None")
        
        # 根据当前回合阵营判断显示位置
        current_faction = self.logic.game.get_current_faction()
        if character.faction and current_faction:
            if character.faction.id == current_faction.id:
                # 当前回合阵营 - 显示在我方
                if self.our_card:
                    self.our_card.update_character(character)
                    logger.debug("我方卡片已更新")
            else:
                # 其他阵营 - 显示在敌方
                if self.enemy_card:
                    self.enemy_card.update_character(character)
                    logger.debug("敌方卡片已更新")
    
    def update(self, time_delta: float) -> None:
        """更新逻辑"""
        if not self.game or not self.logic:
            return
        
        # 更新回合显示
        turn_text = f"{tr('turn')}: {self.game.current_turn}"
        self.turn_label.set_text(turn_text)
        
        # 更新当前阵营显示
        current_faction = self.logic.game.get_current_faction()
        if current_faction:
            faction_text = f"{tr('current_faction')}: {current_faction.name}"
            self.faction_label.set_text(faction_text)
    
    def draw(self, screen: pygame.Surface) -> None:
        """绘制屏幕"""
        # 绘制背景
        screen.fill((220, 220, 230))
        
        # 绘制地图（委托给renderer）
        if self.renderer and self.game and self.logic:
            self.renderer.draw_map(
                screen, 
                self.game,
                self.logic.ui_state.selected_character,
                self.logic.movable_positions,
                self.logic.attackable_positions,
                self.logic.skill_target_positions
            )


