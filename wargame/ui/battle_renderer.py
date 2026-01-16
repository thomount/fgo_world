"""
战斗渲染器 - 负责战斗场景的所有渲染逻辑
"""

import pygame
from typing import Optional, Tuple, Dict, Set
from ..engine.game import Game
from ..base.character import Character
from ..utils.logger import get_logger
from .font_manager import get_font_manager
from ..base.damage_display import get_damage_display_manager

logger = get_logger('UI.BattleRenderer')


class BattleRenderer:
    """战斗渲染器"""
    
    def __init__(self, map_rect: pygame.Rect, grid_size: int = 50):
        """
        初始化渲染器
        
        Args:
            map_rect: 地图区域
            grid_size: 每个格子的像素大小
        """
        self.map_rect = map_rect
        self.grid_size = grid_size
        self.map_scale: float = 1.0
        self.map_offset: Tuple[int, int] = (0, 0)
        
        # 颜色定义
        self.faction_colors = [
            (100, 149, 237),  # 蓝色
            (220, 20, 60),    # 红色
            (50, 205, 50),    # 绿色
            (255, 140, 0),    # 橙色
            (147, 112, 219),  # 紫色
            (255, 105, 180),  # 粉色
        ]
        # UI辅助
        self.font_manager = get_font_manager()
        self.damage_display = get_damage_display_manager()
        
    def draw_map(self, screen: pygame.Surface, game: Game,
                 selected_character: Optional[Character],
                 movable_positions: Set[Tuple[int, int]],
                 attackable_positions: Set[Tuple[int, int]],
                 skill_target_positions: Set[Tuple[int, int]] = None) -> None:
        """
        绘制战斗地图
        
        Args:
            screen: pygame显示表面
            game: 游戏对象
            selected_character: 当前选中的角色
            movable_positions: 可移动位置
            attackable_positions: 可攻击位置
            skill_target_positions: 技能目标位置
        """
        if not game or not game.battle_map:
            return
        
        # 创建地图表面
        map_surface = pygame.Surface((self.map_rect.width, self.map_rect.height))
        map_surface.fill((200, 200, 200))
        
        # 绘制格子
        battle_map = game.battle_map
        scaled_grid_size = int(self.grid_size * self.map_scale)
        
        for y in range(battle_map.height):
            for x in range(battle_map.width):
                # 计算屏幕位置
                screen_x = int(x * scaled_grid_size + self.map_offset[0])
                screen_y = int(y * scaled_grid_size + self.map_offset[1])
                
                # 跳过不在可见区域的格子
                if (screen_x + scaled_grid_size < 0 or screen_x > self.map_rect.width or
                    screen_y + scaled_grid_size < 0 or screen_y > self.map_rect.height):
                    continue
                
                # 获取地形
                terrain = battle_map.get_terrain(x, y)
                terrain_type = terrain.terrain_type if terrain else 'grass'
                
                # 绘制地形
                terrain_color = self._get_terrain_color(terrain_type)
                pygame.draw.rect(map_surface, terrain_color,
                               (screen_x, screen_y, scaled_grid_size, scaled_grid_size))
                
                # 绘制网格线
                pygame.draw.rect(map_surface, (150, 150, 150),
                               (screen_x, screen_y, scaled_grid_size, scaled_grid_size), 1)
        
        # 绘制范围高亮（基础高亮）
        self._draw_ranges(map_surface, scaled_grid_size, 
                          movable_positions, attackable_positions, skill_target_positions)
        # 额外：通过DamageDisplayManager绘制自定义高亮（如伤害范围）
        try:
            self.damage_display.draw_ranges(map_surface, scaled_grid_size, self.map_offset)
        except Exception:
            pass
        
        # 绘制角色
        self._draw_characters(map_surface, game, scaled_grid_size, selected_character)
        
        # 绘制浮动伤害数字
        try:
            font = self.font_manager.get_font(18)
            self.damage_display.draw_damage_numbers(map_surface, font)
        except Exception:
            pass
        
        # 将地图表面绘制到主屏幕
        screen.blit(map_surface, self.map_rect.topleft)
    
    def _draw_ranges(self, surface: pygame.Surface, grid_size: int,
                     movable_positions: Set[Tuple[int, int]],
                     attackable_positions: Set[Tuple[int, int]],
                     skill_target_positions: Optional[Set[Tuple[int, int]]]) -> None:
        """绘制移动、攻击和技能范围"""
        # 绘制移动范围（蓝色）
        for pos in movable_positions:
            screen_x = int(pos[0] * grid_size + self.map_offset[0])
            screen_y = int(pos[1] * grid_size + self.map_offset[1])
            overlay = pygame.Surface((grid_size, grid_size))
            overlay.set_alpha(80)
            overlay.fill((100, 149, 237))
            surface.blit(overlay, (screen_x, screen_y))
        
        # 绘制攻击范围（红色）
        for pos in attackable_positions:
            screen_x = int(pos[0] * grid_size + self.map_offset[0])
            screen_y = int(pos[1] * grid_size + self.map_offset[1])
            overlay = pygame.Surface((grid_size, grid_size))
            overlay.set_alpha(80)
            overlay.fill((220, 20, 60))
            surface.blit(overlay, (screen_x, screen_y))
        
        # 绘制技能目标范围（黄色）
        if skill_target_positions:
            for pos in skill_target_positions:
                screen_x = int(pos[0] * grid_size + self.map_offset[0])
                screen_y = int(pos[1] * grid_size + self.map_offset[1])
                overlay = pygame.Surface((grid_size, grid_size))
                overlay.set_alpha(100)
                overlay.fill((255, 215, 0))
                surface.blit(overlay, (screen_x, screen_y))
    
    def _draw_characters(self, surface: pygame.Surface, game: Game, grid_size: int,
                        selected_character: Optional[Character]) -> None:
        """绘制所有角色"""
        if not game.character_positions:
            return
        
        for character, position in game.character_positions.items():
            screen_x = int(position[0] * grid_size + self.map_offset[0])
            screen_y = int(position[1] * grid_size + self.map_offset[1])
            
            # 根据阵营ID选择颜色
            if character.faction:
                color = self.faction_colors[(character.faction.id - 1) % len(self.faction_colors)]
            else:
                color = (128, 128, 128)
            
            # 优先绘制动画帧或头像
            frame = None
            try:
                frame = character.get_animation_frame()
            except Exception:
                frame = None
            if frame is None:
                try:
                    frame = character.get_avatar(size=(grid_size, grid_size))
                except Exception:
                    frame = None
            if frame is not None:
                # 居中绘制
                img = frame
                img_rect = img.get_rect()
                draw_x = screen_x + (grid_size - img_rect.width) // 2
                draw_y = screen_y + (grid_size - img_rect.height) // 2
                surface.blit(img, (draw_x, draw_y))
            else:
                # 回退：绘制角色圆形
                center_x = screen_x + grid_size // 2
                center_y = screen_y + grid_size // 2
                radius = min(grid_size // 3, 20)
                pygame.draw.circle(surface, color, (center_x, center_y), radius)
            
            # 选中角色高亮
            if character == selected_character:
                # 选中高亮（使用黄色边框或描边）
                pygame.draw.rect(surface, (255, 255, 0),
                                 (screen_x, screen_y, grid_size, grid_size), 2)
            
            # 绘制血条
            hp_ratio = character.current_hp / character.get_max_hp()
            bar_width = grid_size - 10
            bar_height = 4
            bar_x = screen_x + 5
            bar_y = screen_y + grid_size - 10
            
            # 背景
            pygame.draw.rect(surface, (100, 100, 100),
                           (bar_x, bar_y, bar_width, bar_height))
            # 血量
            if hp_ratio > 0:
                hp_color = (0, 255, 0) if hp_ratio > 0.5 else (255, 255, 0) if hp_ratio > 0.25 else (255, 0, 0)
                pygame.draw.rect(surface, hp_color,
                               (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))
    
    def _get_terrain_color(self, terrain_type: str) -> Tuple[int, int, int]:
        """获取地形颜色"""
        color_map = {
            'grass': (144, 238, 144),
            'forest': (34, 139, 34),
            'mountain': (139, 137, 137),
            'water': (135, 206, 250),
            'desert': (244, 164, 96),
            'snow': (255, 250, 250),
            'lava': (255, 69, 0),
            'swamp': (107, 142, 35),
        }
        return color_map.get(terrain_type, (200, 200, 200))
    
    def update_offset(self, dx: int, dy: int) -> None:
        """更新地图偏移"""
        self.map_offset = (self.map_offset[0] + dx, self.map_offset[1] + dy)
    
    def update_scale(self, delta: int) -> None:
        """更新地图缩放"""
        old_scale = self.map_scale
        self.map_scale = max(0.5, min(2.0, self.map_scale + delta * 0.1))
        
        if old_scale != self.map_scale:
            # 调整偏移以保持中心位置
            center_x = self.map_rect.width / 2
            center_y = self.map_rect.height / 2
            scale_ratio = self.map_scale / old_scale
            self.map_offset = (
                int((self.map_offset[0] - center_x) * scale_ratio + center_x),
                int((self.map_offset[1] - center_y) * scale_ratio + center_y)
            )
