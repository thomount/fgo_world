"""
基础工具函数 - 通用工具和辅助函数
"""

from typing import Tuple, Set, Optional, TYPE_CHECKING
from .enums import Direction

if TYPE_CHECKING:
    from ..map.battle_map import BattleMap


def pos_to_direction(from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> Optional[Direction]:
    """
    根据相对位置计算方向
    
    Args:
        from_pos: 起始位置 (x, y)
        to_pos: 目标位置 (x, y)
    
    Returns:
        方向枚举，如果不是相邻格子则返回None
    """
    dx = to_pos[0] - from_pos[0]
    dy = to_pos[1] - from_pos[1]
    
    # 上下左右四个方向
    if dx == 0 and dy == -1:
        return Direction.Up
    elif dx == 0 and dy == 1:
        return Direction.Down
    elif dx == -1 and dy == 0:
        return Direction.Left
    elif dx == 1 and dy == 0:
        return Direction.Right
    else:
        return None


def get_circle_positions(
    center: Tuple[int, int], 
    radius: int, 
    battle_map: Optional['BattleMap'] = None
) -> Set[Tuple[int, int]]:
    """
    获取圆形范围内的所有位置（曼哈顿距离）
    
    Args:
        center: 中心位置 (x, y)
        radius: 半径（曼哈顿距离）
        battle_map: 可选的地图对象，用于验证位置有效性
    
    Returns:
        位置集合
    """
    positions = set()
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            if abs(dx) + abs(dy) <= radius:
                x, y = center[0] + dx, center[1] + dy
                # 如果提供了地图，验证位置有效性
                if battle_map:
                    if battle_map.is_valid_position(x, y):
                        positions.add((x, y))
                else:
                    positions.add((x, y))
    return positions


def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    """
    计算两个位置的曼哈顿距离
    
    Args:
        pos1: 位置1 (x, y)
        pos2: 位置2 (x, y)
    
    Returns:
        曼哈顿距离
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
