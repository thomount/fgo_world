"""
地形系统 - 定义地形类型和属性
"""

from enum import Enum
from typing import Optional, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from ..base.character import Character
    from ..engine.game import Game


class TerrainType(Enum):
    """地形类型"""
    # 基础地形（移动消耗 = 1）
    GRASS = "grass"          # 草地
    ROAD = "road"            # 道路
    INDOOR = "indoor"        # 室内
    
    # 困难地形（移动消耗 = 2）
    SNOW = "snow"            # 雪地
    FOREST = "forest"        # 林地
    MOUNTAIN = "mountain"    # 山地
    WATER = "water"          # 水域
    
    # 极难地形（移动消耗 = 3）
    DEEP_WATER = "deep_water"  # 深水
    SWAMP = "swamp"            # 沼泽
    SNOW_MOUNTAIN = "snow_mountain"  # 雪山
    DENSE_FOREST = "dense_forest"    # 密林
    
    # 特殊地形
    ICE = "ice"              # 冰面（滑动）
    
    # 不可通行地形
    WALL = "wall"            # 墙壁
    BOULDER = "boulder"      # 巨石
    TREE = "tree"            # 树木
    PIT = "pit"              # 坑洞
    CLIFF = "cliff"          # 峭壁
    ABYSS = "abyss"          # 深渊
    FURNITURE = "furniture"  # 家具
    
    # 交互地形
    TRIGGER = "trigger"      # 交互点


class Terrain:
    """地形类"""
    
    # 预定义地形配置
    TERRAIN_CONFIG = {
        # 基础地形
        TerrainType.GRASS: {
            'name': '草地',
            'move_cost': 1,
            'passable': True,
            'special_effect': None
        },
        TerrainType.ROAD: {
            'name': '道路',
            'move_cost': 1,
            'passable': True,
            'special_effect': None
        },
        TerrainType.INDOOR: {
            'name': '室内',
            'move_cost': 1,
            'passable': True,
            'special_effect': None
        },
        
        # 困难地形
        TerrainType.SNOW: {
            'name': '雪地',
            'move_cost': 2,
            'passable': True,
            'special_effect': None
        },
        TerrainType.FOREST: {
            'name': '林地',
            'move_cost': 2,
            'passable': True,
            'special_effect': None
        },
        TerrainType.MOUNTAIN: {
            'name': '山地',
            'move_cost': 2,
            'passable': True,
            'special_effect': None
        },
        TerrainType.WATER: {
            'name': '水域',
            'move_cost': 2,
            'passable': True,
            'special_effect': None
        },
        
        # 极难地形
        TerrainType.DEEP_WATER: {
            'name': '深水',
            'move_cost': 3,
            'passable': True,
            'special_effect': None
        },
        TerrainType.SWAMP: {
            'name': '沼泽',
            'move_cost': 3,
            'passable': True,
            'special_effect': None
        },
        TerrainType.SNOW_MOUNTAIN: {
            'name': '雪山',
            'move_cost': 3,
            'passable': True,
            'special_effect': None
        },
        TerrainType.DENSE_FOREST: {
            'name': '密林',
            'move_cost': 3,
            'passable': True,
            'special_effect': None
        },
        
        # 特殊地形
        TerrainType.ICE: {
            'name': '冰面',
            'move_cost': 1,
            'passable': True,
            'special_effect': 'ice_slide'  # 滑动效果
        },
        
        # 不可通行地形
        TerrainType.WALL: {
            'name': '墙壁',
            'move_cost': 999,
            'passable': False,
            'special_effect': None
        },
        TerrainType.BOULDER: {
            'name': '巨石',
            'move_cost': 999,
            'passable': False,
            'special_effect': None
        },
        TerrainType.TREE: {
            'name': '树木',
            'move_cost': 999,
            'passable': False,
            'special_effect': None
        },
        TerrainType.PIT: {
            'name': '坑洞',
            'move_cost': 999,
            'passable': False,
            'special_effect': None
        },
        TerrainType.CLIFF: {
            'name': '峭壁',
            'move_cost': 999,
            'passable': False,
            'special_effect': None
        },
        TerrainType.ABYSS: {
            'name': '深渊',
            'move_cost': 999,
            'passable': False,
            'special_effect': None
        },
        TerrainType.FURNITURE: {
            'name': '家具',
            'move_cost': 999,
            'passable': False,
            'special_effect': None
        },
        
        # 交互地形
        TerrainType.TRIGGER: {
            'name': '交互点',
            'move_cost': 1,
            'passable': True,
            'special_effect': 'trigger_event'
        }
    }
    
    def __init__(
        self,
        terrain_type: TerrainType,
        name: Optional[str] = None,
        move_cost: Optional[int] = None,
        passable: Optional[bool] = None,
        special_effect: Optional[str] = None
    ):
        """
        初始化地形
        
        Args:
            terrain_type: 地形类型
            name: 地形名称（可选，默认使用预设）
            move_cost: 移动消耗（可选，默认使用预设）
            passable: 是否可通行（可选，默认使用预设）
            special_effect: 特殊效果标识（可选，默认使用预设）
        """
        self.terrain_type = terrain_type
        
        # 获取预设配置
        config = self.TERRAIN_CONFIG.get(terrain_type, {})
        
        # 使用提供的值或预设值
        self.name = name if name is not None else config.get('name', terrain_type.value)
        self.move_cost = move_cost if move_cost is not None else config.get('move_cost', 1)
        self.passable = passable if passable is not None else config.get('passable', True)
        self.special_effect = special_effect if special_effect is not None else config.get('special_effect')
    
    def is_passable(self, character: Optional['Character'] = None) -> bool:
        """
        判断是否可通行
        
        Args:
            character: 角色（可用于特殊判断，如飞行单位）
        
        Returns:
            是否可通行
        """
        # 未来可以根据角色的特殊能力判断（如飞行）
        return self.passable
    
    def get_move_cost(self, character: Optional['Character'] = None) -> int:
        """
        获取移动消耗
        
        Args:
            character: 角色（可用于特殊判断）
        
        Returns:
            移动消耗
        """
        # 未来可以根据角色的特殊能力调整移动消耗
        return self.move_cost
    
    def on_enter(self, game: 'Game', character: 'Character', x: int, y: int) -> None:
        """
        角色进入地形时触发
        
        Args:
            game: 游戏实例
            character: 进入的角色
            x, y: 进入的位置
        """
        # 可以在这里处理特殊效果
        pass
    
    def on_leave(self, game: 'Game', character: 'Character', x: int, y: int) -> None:
        """
        角色离开地形时触发
        
        Args:
            game: 游戏实例
            character: 离开的角色
            x, y: 离开的位置
        """
        pass
    
    def __repr__(self) -> str:
        return f"<Terrain {self.name} cost={self.move_cost} passable={self.passable}>"


class Barrier:
    """结界类 - 可叠加在地形上的效果"""
    
    def __init__(
        self,
        name: str,
        duration: int = -1,
        is_stackable: bool = False,
        effect: Optional[Callable] = None
    ):
        """
        初始化结界
        
        Args:
            name: 结界名称
            duration: 持续回合数（-1表示永久）
            is_stackable: 是否可叠加
            effect: 效果回调函数
        """
        self.name = name
        self.duration = duration
        self.is_stackable = is_stackable
        self.effect = effect
    
    def update(self) -> bool:
        """
        更新结界（每回合调用）
        
        Returns:
            结界是否仍然有效
        """
        if self.duration > 0:
            self.duration -= 1
        return self.duration != 0
    
    def apply_effect(self, game: 'Game', character: 'Character', x: int, y: int) -> None:
        """
        应用结界效果
        
        Args:
            game: 游戏实例
            character: 受影响的角色
            x, y: 位置
        """
        if self.effect:
            self.effect(game, character, x, y)
    
    def __repr__(self) -> str:
        duration_str = "永久" if self.duration == -1 else f"{self.duration}回合"
        return f"<Barrier {self.name} duration={duration_str}>"
