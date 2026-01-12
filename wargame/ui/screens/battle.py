"""
战斗页面屏幕
"""

import pygame
import pygame_gui
from pygame_gui.elements import UIButton, UILabel, UIPanel
from typing import Optional, Tuple, Dict, List
from ..base_screen import BaseScreen
from ..font_manager import get_font_manager
from ..components.character_widgets import CharacterCardPanel, CharacterDetailPanel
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
        
        # 地图渲染
        self.map_offset: Tuple[int, int] = (0, 0)  # 地图偏移（用于拖拽）
        self.map_scale: float = 1.0  # 地图缩放
        self.grid_size: int = 50  # 每个格子的像素大小
        
        # 选中的角色
        self.selected_character: Optional[Character] = None
        self.selected_position: Optional[Tuple[int, int]] = None
        
        # 鼠标拖拽
        self.is_dragging: bool = False
        self.drag_start_pos: Optional[Tuple[int, int]] = None
        
        # UI组件
        self.our_card: Optional[CharacterCardPanel] = None
        self.enemy_card: Optional[CharacterCardPanel] = None
        self.detail_panel: Optional[CharacterDetailPanel] = None
        
        # 地图区域
        self.map_rect: Optional[pygame.Rect] = None
        
        # 日志打印控制（每60帧打印一次）
        self.frame_count: int = 0
        self.log_interval: int = 60
    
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
        
        logger.info("战斗数据设置完成")
        logger.info("=" * 60)
    
    def _setup_quick_battle(self) -> None:
        """设置快速战斗（测试用）"""
        logger.info("开始设置快速战斗")
        
        # 创建默认地图
        battle_map = BattleMap(10, 10, "quick_battle", "快速战斗")
        logger.info(f"创建地图: {battle_map.width}x{battle_map.height}")
        
        self.game = Game(battle_map)
        
        # 创建两个阵营
        faction1 = Faction("我方", 1, is_player_controlled=True)
        faction2 = Faction("敌方", 2, is_player_controlled=False)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        logger.info(f"创建阵营: {faction1.name}(ID:{faction1.id}), {faction2.name}(ID:{faction2.id})")
        
        # 添加测试角色到阵营
        try:
            from ...characters import Altria
            logger.info("成功导入Altria角色类")
            
            # 我方添加3个角色
            for i in range(3):
                char = Altria()
                faction1.add_character(char)
                # 设置初始位置
                pos = (i, 5)
                self.game.character_positions[char] = pos
                logger.info(f"添加我方角色: {char.name} at {pos}, HP:{char.current_hp}/{char.get_max_hp()}")
            
            # 敌方添加3个角色
            for i in range(3):
                char = Altria()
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
            is_player = faction_data.get('is_player', i == 0)  # 第一个阵营默认为玩家
            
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
            self.selected_character,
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
        
        # 右侧：控制面板
        control_panel_rect = pygame.Rect(width - right_panel_width, 0, right_panel_width, height)
        control_panel = UIPanel(control_panel_rect, manager=self.ui_manager)
        
        # 回合信息
        turn_rect = pygame.Rect(10, 10, right_panel_width - 20, 40)
        turn_text = f"{tr('turn')}: {self.game.current_turn if self.game else 0}"
        self.turn_label = UILabel(turn_rect, turn_text, manager=self.ui_manager, container=control_panel)
        
        # 结束回合按钮
        end_turn_rect = pygame.Rect(10, 60, right_panel_width - 20, 50)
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
        """
        将屏幕坐标转换为地图格子坐标
        
        Args:
            screen_x, screen_y: 屏幕坐标
        
        Returns:
            格子坐标 (x, y)，如果不在地图区域则返回None
        """
        if not self.map_rect or not self.game or not self.game.battle_map:
            return None
        
        # 转换为地图相对坐标
        map_x = screen_x - self.map_rect.x
        map_y = screen_y - self.map_rect.y
        
        # 检查是否在地图区域内
        if map_x < 0 or map_y < 0 or map_x >= self.map_rect.width or map_y >= self.map_rect.height:
            return None
        
        # 应用偏移和缩放
        grid_x = int((map_x - self.map_offset[0]) / (self.grid_size * self.map_scale))
        grid_y = int((map_y - self.map_offset[1]) / (self.grid_size * self.map_scale))
        
        # 检查是否在地图范围内
        if not self.game.battle_map.is_valid_position(grid_x, grid_y):
            return None
        
        return (grid_x, grid_y)
    
    def _grid_to_screen(self, grid_x: int, grid_y: int) -> Tuple[int, int]:
        """
        将地图格子坐标转换为屏幕坐标
        
        Args:
            grid_x, grid_y: 格子坐标
        
        Returns:
            屏幕坐标 (x, y)
        """
        if not self.map_rect:
            return (0, 0)
        
        screen_x = self.map_rect.x + int(grid_x * self.grid_size * self.map_scale + self.map_offset[0])
        screen_y = self.map_rect.y + int(grid_y * self.grid_size * self.map_scale + self.map_offset[1])
        
        return (screen_x, screen_y)
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """
        处理事件
        
        Args:
            event: pygame事件
        """
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.quit_btn:
                # 退出战斗
                self.switch_to_screen('main_menu')
            
            elif event.ui_element == self.end_turn_btn:
                # 结束回合
                if self.game:
                    # TODO: 执行回合结束逻辑
                    pass
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # 左键
                grid_pos = self._screen_to_grid(event.pos[0], event.pos[1])
                if grid_pos:
                    self._handle_grid_click(grid_pos)
            
            elif event.button == 3:  # 右键
                if self.map_rect and self.map_rect.collidepoint(event.pos):
                    self.is_dragging = True
                    self.drag_start_pos = event.pos
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 3:  # 右键
                self.is_dragging = False
                self.drag_start_pos = None
        
        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging and self.drag_start_pos:
                # 拖拽地图
                dx = event.pos[0] - self.drag_start_pos[0]
                dy = event.pos[1] - self.drag_start_pos[1]
                self.map_offset = (self.map_offset[0] + dx, self.map_offset[1] + dy)
                self.drag_start_pos = event.pos
        
        elif event.type == pygame.MOUSEWHEEL:
            # 缩放地图
            if self.map_rect and self.map_rect.collidepoint(pygame.mouse.get_pos()):
                if event.y > 0:  # 向上滚动，放大
                    self.map_scale = min(self.map_scale * 1.1, 3.0)
                elif event.y < 0:  # 向下滚动，缩小
                    self.map_scale = max(self.map_scale / 1.1, 0.5)
    
    def _handle_grid_click(self, grid_pos: Tuple[int, int]) -> None:
        """
        处理格子点击
        
        Args:
            grid_pos: 格子坐标
        """
        if not self.game:
            return
        
        # 检查该位置是否有角色
        clicked_character = None
        for character, pos in self.game.character_positions.items():
            if pos == grid_pos and character.is_alive:
                clicked_character = character
                break
        
        if clicked_character:
            # 选中角色
            self.selected_character = clicked_character
            self.selected_position = grid_pos
            logger.info(f"选中角色: {clicked_character.name} at {grid_pos}, HP:{clicked_character.current_hp}/{clicked_character.get_max_hp()}")
            
            # TODO: 更新角色详情面板
            # if self.detail_panel:
            #     self.detail_panel.set_character(clicked_character)
        else:
            # 点击空地
            if self.selected_character:
                logger.info(f"点击空格子: {grid_pos}")
                # TODO: 如果已选中角色，可以执行移动
            else:
                # 取消选择
                self.selected_character = None
                self.selected_position = None
    
    def update(self, time_delta: float) -> None:
        """
        更新逻辑
        
        Args:
            time_delta: 距离上一帧的时间增量（秒）
        """
        # 增加帧计数
        self.frame_count += 1
        
        # 更新回合显示
        if self.game:
            turn_text = f"{tr('turn')}: {self.game.current_turn}"
            self.turn_label.set_text(turn_text)
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        绘制屏幕
        
        Args:
            screen: pygame显示表面
        """
        # 绘制背景
        screen.fill((220, 220, 230))
        
        # 绘制地图
        if self.map_rect and self.game and self.game.battle_map:
            self._draw_map(screen)
    
    def _draw_map(self, screen: pygame.Surface) -> None:
        """
        绘制战斗地图
        
        Args:
            screen: pygame显示表面
        """
        if not self.game or not self.game.battle_map or not self.map_rect:
            return
        
        # 创建地图表面
        map_surface = pygame.Surface((self.map_rect.width, self.map_rect.height))
        map_surface.fill((200, 200, 200))
        
        # 绘制格子
        battle_map = self.game.battle_map
        scaled_grid_size = int(self.grid_size * self.map_scale)
        
        for y in range(battle_map.height):
            for x in range(battle_map.width):
                screen_x, screen_y = self._grid_to_screen(x, y)
                
                # 只绘制可见区域
                if (screen_x < self.map_rect.x or screen_x > self.map_rect.right or
                    screen_y < self.map_rect.y or screen_y > self.map_rect.bottom):
                    continue
                
                # 转换为地图表面坐标
                local_x = screen_x - self.map_rect.x
                local_y = screen_y - self.map_rect.y
                
                # 绘制地形
                terrain = battle_map.get_terrain(x, y)
                if terrain:
                    color = self._get_terrain_color(terrain.terrain_type.value)
                else:
                    color = (150, 150, 150)
                
                pygame.draw.rect(
                    map_surface,
                    color,
                    (local_x, local_y, scaled_grid_size, scaled_grid_size)
                )
                
                # 绘制格子边框
                pygame.draw.rect(
                    map_surface,
                    (100, 100, 100),
                    (local_x, local_y, scaled_grid_size, scaled_grid_size),
                    1
                )
        
        # 绘制角色
        if self.game and self.game.character_positions:
            char_count = 0
            for character, pos in self.game.character_positions.items():
                if character.is_alive:
                    grid_x, grid_y = pos
                    screen_x, screen_y = self._grid_to_screen(grid_x, grid_y)
                    
                    # 只绘制可见区域
                    if (screen_x < self.map_rect.x or screen_x > self.map_rect.right or
                        screen_y < self.map_rect.y or screen_y > self.map_rect.bottom):
                        continue
                    
                    # 转换为地图表面坐标
                    local_x = screen_x - self.map_rect.x
                    local_y = screen_y - self.map_rect.y
                    
                    # 绘制角色（简单的圆圈表示）
                    center_x = local_x + scaled_grid_size // 2
                    center_y = local_y + scaled_grid_size // 2
                    radius = scaled_grid_size // 3
                    
                    # 根据阵营选择颜色
                    if character.faction and character.faction.is_player_controlled:
                        color = (0, 100, 255)  # 蓝色表示我方
                    else:
                        color = (255, 50, 50)  # 红色表示敌方
                    
                    pygame.draw.circle(map_surface, color, (center_x, center_y), radius)
                    pygame.draw.circle(map_surface, (0, 0, 0), (center_x, center_y), radius, 2)
                    
                    # 如果是选中的角色，绘制高亮边框
                    if self.selected_character == character:
                        pygame.draw.circle(map_surface, (255, 255, 0), (center_x, center_y), radius + 3, 3)
                    
                    char_count += 1
            
            # 只在特定间隔打印日志，避免刷屏
            if char_count > 0 and self.frame_count % self.log_interval == 0:
                logger.debug(f"已绘制 {char_count} 个角色")
        
        # 将地图表面绘制到主屏幕
        screen.blit(map_surface, self.map_rect.topleft)
    
    def _get_terrain_color(self, terrain_type: str) -> Tuple[int, int, int]:
        """
        获取地形颜色
        
        Args:
            terrain_type: 地形类型
        
        Returns:
            RGB颜色
        """
        color_map = {
            'grass': (144, 238, 144),    # 浅绿色
            'forest': (34, 139, 34),     # 深绿色
            'mountain': (139, 137, 137), # 灰色
            'water': (135, 206, 250),    # 浅蓝色
            'desert': (244, 164, 96),    # 沙色
            'snow': (255, 250, 250),     # 白色
            'lava': (255, 69, 0),        # 橙红色
            'swamp': (107, 142, 35),     # 橄榄绿
        }
        return color_map.get(terrain_type, (200, 200, 200))
