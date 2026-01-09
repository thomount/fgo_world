"""
地图生成通用模块
包含数据结构定义、枚举类型、工具函数等
"""

from .data_structures import (
    TerrainType,
    TemperatureZone,
    VegetationType,
    SettlementType,
    RoadType,
    LatitudeDistribution,
    TerrainTemplate,
    GridCell,
    GeoMap,
    MapParameters,
)

from .serialization import MapSerializer

__all__ = [
    'TerrainType',
    'TemperatureZone',
    'VegetationType',
    'SettlementType',
    'RoadType',
    'LatitudeDistribution',
    'TerrainTemplate',
    'GridCell',
    'GeoMap',
    'MapParameters',
    'MapSerializer',
]
