"""
地图系统模块 - 处理地形和地图
"""

from .terrain import Terrain, TerrainType, Barrier
from .battle_map import BattleMap

__all__ = ['Terrain', 'TerrainType', 'Barrier', 'BattleMap']
