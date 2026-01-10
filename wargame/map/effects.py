"""
特殊地形效果 - 处理冰面滑动等特殊机制
"""

from typing import Tuple, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..base.character import Character
    from ..engine.game import Game
    from .battle_map import BattleMap


class TerrainEffects:
    """地形效果处理器"""
    
    @staticmethod
    def apply_ice_slide(
        game: 'Game',
        battle_map: 'BattleMap',
        character: 'Character',
        from_pos: Tuple[int, int],
        to_pos: Tuple[int, int]
    ) -> Tuple[int, int]:
        """
        应用冰面滑动效果
        
        当角色移动到冰面时，会沿移动方向继续滑动，直到遇到障碍物或地形结束
        
        Args:
            game: 游戏实例
            battle_map: 战斗地图
            character: 角色
            from_pos: 来源位置
            to_pos: 目标位置（冰面）
        
        Returns:
            最终滑动到的位置
        """
        from .terrain import TerrainType
        
        # 计算移动方向
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]
        
        # 如果没有移动方向，不滑动
        if dx == 0 and dy == 0:
            return to_pos
        
        # 归一化方向（只保留一个方向）
        if abs(dx) > abs(dy):
            dx = 1 if dx > 0 else -1
            dy = 0
        else:
            dy = 1 if dy > 0 else -1
            dx = 0
        
        # 获取已占用的位置
        occupied = set(game.character_positions.values())
        occupied.discard(from_pos)  # 移除起始位置
        
        current_x, current_y = to_pos
        
        # 持续滑动
        while True:
            next_x = current_x + dx
            next_y = current_y + dy
            
            # 检查是否超出地图
            if not battle_map.is_valid_position(next_x, next_y):
                break
            
            # 检查是否被占用
            if (next_x, next_y) in occupied:
                break
            
            # 检查是否可通行
            if not battle_map.is_passable(next_x, next_y, character):
                break
            
            # 获取下一个位置的地形
            next_terrain = battle_map.get_terrain(next_x, next_y)
            
            # 移动到下一个位置
            current_x, current_y = next_x, next_y
            
            # 如果不再是冰面，停止滑动
            if next_terrain.terrain_type != TerrainType.ICE:
                break
        
        return (current_x, current_y)
    
    @staticmethod
    def apply_trigger_event(
        game: 'Game',
        battle_map: 'BattleMap',
        character: 'Character',
        x: int,
        y: int
    ) -> None:
        """
        触发交互点事件
        
        Args:
            game: 游戏实例
            battle_map: 战斗地图
            character: 角色
            x, y: 交互点位置
        """
        battle_map.trigger_at(x, y, game, character)
