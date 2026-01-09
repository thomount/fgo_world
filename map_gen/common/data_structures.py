"""
地理信息地图的核心数据结构定义
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
import numpy as np


class TerrainType(Enum):
    """地形类型"""
    PLAIN = "平原"
    HILL = "丘陵"
    MOUNTAIN = "高山"
    SHALLOW_WATER = "浅水"
    DEEP_WATER = "深水"


class TemperatureZone(Enum):
    """温度带"""
    FRIGID = "寒带"
    TEMPERATE = "温带"
    TROPICAL = "热带"


class VegetationType(Enum):
    """植被类型"""
    DESERT = "荒漠"
    SPARSE = "稀疏"
    DENSE = "茂密"


class SettlementType(Enum):
    """城镇类型"""
    NONE = "无人"
    VILLAGE = "村庄"
    TOWN = "城镇"
    CAPITAL = "首都"


class RoadType(Enum):
    """道路类型"""
    NONE = "无"
    TRAIL = "小路"
    ROAD = "大路"


class LatitudeDistribution(Enum):
    """维度分布"""
    UNIFORM = "不变"
    COLD_NORTH = "上冷下热"
    COLD_SOUTH = "上热下冷"
    COLD_POLES = "上下冷中间热"


class TerrainTemplate(Enum):
    """地形模版"""
    PANGAEA = "盘古大陆"
    ARCHIPELAGO = "群岛"
    INLAND = "内陆"
    LARGE_ISLAND = "大岛"
    EARTH_LIKE = "类地球"


@dataclass
class GridCell:
    """
    地图网格单元，存储单个格子的地理信息
    """
    # 标签化信息
    terrain: TerrainType = TerrainType.PLAIN
    temperature_zone: TemperatureZone = TemperatureZone.TEMPERATE
    vegetation: VegetationType = VegetationType.SPARSE
    settlement_type: SettlementType = SettlementType.NONE
    road_type: RoadType = RoadType.NONE
    
    # 原始数值信息
    elevation: float = 0.0  # 海拔（米）
    min_temperature: float = 15.0  # 最低温（摄氏度）
    max_temperature: float = 25.0  # 最高温（摄氏度）
    precipitation: float = 0.0  # 降水量（mm/年）
    evaporation: float = 0.0  # 蒸发量（mm/年）
    soil_moisture: float = 0.0  # 土壤含水量
    surface_water: float = 0.0  # 地表积水量
    vegetation_amount: float = 0.0  # 植物量
    habitability: float = 0.0  # 宜居度（0-100）
    
    # 城镇和道路信息
    settlement_id: Optional[int] = None  # 城镇ID
    settlement_population: int = 0  # 居住人口
    road_traffic: int = 0  # 道路流量
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式用于序列化"""
        return {
            'terrain': self.terrain.name,
            'temperature_zone': self.temperature_zone.name,
            'vegetation': self.vegetation.name,
            'settlement_type': self.settlement_type.name,
            'road_type': self.road_type.name,
            'elevation': float(self.elevation),
            'min_temperature': float(self.min_temperature),
            'max_temperature': float(self.max_temperature),
            'precipitation': float(self.precipitation),
            'evaporation': float(self.evaporation),
            'soil_moisture': float(self.soil_moisture),
            'surface_water': float(self.surface_water),
            'vegetation_amount': float(self.vegetation_amount),
            'habitability': float(self.habitability),
            'settlement_id': self.settlement_id,
            'settlement_population': int(self.settlement_population),
            'road_traffic': int(self.road_traffic),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GridCell':
        """从字典格式恢复"""
        return cls(
            terrain=TerrainType[data['terrain']],
            temperature_zone=TemperatureZone[data['temperature_zone']],
            vegetation=VegetationType[data['vegetation']],
            settlement_type=SettlementType[data['settlement_type']],
            road_type=RoadType[data['road_type']],
            elevation=data['elevation'],
            min_temperature=data['min_temperature'],
            max_temperature=data['max_temperature'],
            precipitation=data['precipitation'],
            evaporation=data['evaporation'],
            soil_moisture=data['soil_moisture'],
            surface_water=data['surface_water'],
            vegetation_amount=data['vegetation_amount'],
            habitability=data['habitability'],
            settlement_id=data['settlement_id'],
            settlement_population=data['settlement_population'],
            road_traffic=data['road_traffic'],
        )


@dataclass
class MapParameters:
    """
    地图生成参数
    """
    # 基础参数
    map_size: int = 100  # 地图尺寸（100表示100x100）
    random_seed: int = 42  # 随机种子
    
    # 地形参数
    terrain_template: TerrainTemplate = TerrainTemplate.PANGAEA
    latitude_distribution: LatitudeDistribution = LatitudeDistribution.COLD_NORTH
    average_temperature: float = 15.0  # 平均温度（摄氏度）
    precipitation_level: float = 1000.0  # 降水量水平（mm/年）
    civilization_density: float = 0.5  # 文明密度（0-1）
    
    # 版块漂移参数
    num_plates: int = 20  # 版块数量
    plate_min_size: int = 10  # 版块最小尺寸
    plate_max_size: int = 40  # 版块最大尺寸
    mountain_height: float = 3000.0  # 山脉高度（米）
    plain_min_height: float = -200.0   # 平原高度（米）
    plain_max_height: float = 1000.0  # 平原最大高度（米）
    ocean_depth: float = -2000.0  # 海洋深度（米）
    
    # 气候模拟参数
    climate_iterations: int = 20  # 气候迭代次数
    climate_convergence_threshold: float = 0.01  # 气候收敛阈值
    
    # 城镇生成参数
    min_habitability_for_settlement: float = 30.0  # 最低宜居度阈值
    settlement_cluster_distance: int = 5  # 城镇聚类距离
    
    # 道路生成参数（蚁群算法）
    ant_count: int = 50  # 蚂蚁数量
    road_iterations: int = 100  # 道路迭代次数
    pheromone_decay: float = 0.95  # 信息素衰减
    pheromone_strength: float = 10.0  # 信息素强度
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'map_size': self.map_size,
            'random_seed': self.random_seed,
            'terrain_template': self.terrain_template.name,
            'latitude_distribution': self.latitude_distribution.name,
            'average_temperature': self.average_temperature,
            'precipitation_level': self.precipitation_level,
            'civilization_density': self.civilization_density,
            'num_plates': self.num_plates,
            'plate_min_size': self.plate_min_size,
            'plate_max_size': self.plate_max_size,
            'mountain_height': self.mountain_height,
            'plain_min_height': self.plain_min_height,
            'plain_max_height': self.plain_max_height,
            'ocean_depth': self.ocean_depth,
            'climate_iterations': self.climate_iterations,
            'climate_convergence_threshold': self.climate_convergence_threshold,
            'min_habitability_for_settlement': self.min_habitability_for_settlement,
            'settlement_cluster_distance': self.settlement_cluster_distance,
            'ant_count': self.ant_count,
            'road_iterations': self.road_iterations,
            'pheromone_decay': self.pheromone_decay,
            'pheromone_strength': self.pheromone_strength,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MapParameters':
        """从字典格式恢复"""
        return cls(
            map_size=data['map_size'],
            random_seed=data['random_seed'],
            terrain_template=TerrainTemplate[data['terrain_template']],
            latitude_distribution=LatitudeDistribution[data['latitude_distribution']],
            average_temperature=data['average_temperature'],
            precipitation_level=data['precipitation_level'],
            civilization_density=data['civilization_density'],
            num_plates=data['num_plates'],
            plate_min_size=data['plate_min_size'],
            plate_max_size=data['plate_max_size'],
            mountain_height=data['mountain_height'],
            plain_min_height=data['plain_min_height'],
            plain_max_height=data['plain_max_height'],
            ocean_depth=data['ocean_depth'],
            climate_iterations=data['climate_iterations'],
            climate_convergence_threshold=data['climate_convergence_threshold'],
            min_habitability_for_settlement=data['min_habitability_for_settlement'],
            settlement_cluster_distance=data['settlement_cluster_distance'],
            ant_count=data['ant_count'],
            road_iterations=data['road_iterations'],
            pheromone_decay=data['pheromone_decay'],
            pheromone_strength=data['pheromone_strength'],
        )


@dataclass
class GeoMap:
    """
    地理信息地图
    使用numpy数组高效存储，同时提供GridCell访问接口
    """
    size: int  # 地图尺寸
    parameters: MapParameters  # 生成参数
    
    # 使用numpy数组存储各类数据，提高性能
    elevation: np.ndarray = field(default=None)  # 海拔
    min_temp: np.ndarray = field(default=None)  # 最低温
    max_temp: np.ndarray = field(default=None)  # 最高温
    precipitation: np.ndarray = field(default=None)  # 降水量
    evaporation: np.ndarray = field(default=None)  # 蒸发量
    soil_moisture: np.ndarray = field(default=None)  # 土壤含水量
    surface_water: np.ndarray = field(default=None)  # 地表积水量
    vegetation_amount: np.ndarray = field(default=None)  # 植物量
    habitability: np.ndarray = field(default=None)  # 宜居度
    
    # 标签数据（使用整数编码）
    terrain: np.ndarray = field(default=None)
    temperature_zone: np.ndarray = field(default=None)
    vegetation: np.ndarray = field(default=None)
    settlement_type: np.ndarray = field(default=None)
    road_type: np.ndarray = field(default=None)
    
    # 城镇和道路
    settlement_id: np.ndarray = field(default=None)
    settlement_population: np.ndarray = field(default=None)
    road_traffic: np.ndarray = field(default=None)
    
    # 城镇元数据
    settlements: Dict[int, Dict[str, Any]] = field(default_factory=dict)
    
    def __post_init__(self):
        """初始化numpy数组"""
        if self.elevation is None:
            self.elevation = np.zeros((self.size, self.size), dtype=np.float32)
        if self.min_temp is None:
            self.min_temp = np.zeros((self.size, self.size), dtype=np.float32)
        if self.max_temp is None:
            self.max_temp = np.zeros((self.size, self.size), dtype=np.float32)
        if self.precipitation is None:
            self.precipitation = np.zeros((self.size, self.size), dtype=np.float32)
        if self.evaporation is None:
            self.evaporation = np.zeros((self.size, self.size), dtype=np.float32)
        if self.soil_moisture is None:
            self.soil_moisture = np.zeros((self.size, self.size), dtype=np.float32)
        if self.surface_water is None:
            self.surface_water = np.zeros((self.size, self.size), dtype=np.float32)
        if self.vegetation_amount is None:
            self.vegetation_amount = np.zeros((self.size, self.size), dtype=np.float32)
        if self.habitability is None:
            self.habitability = np.zeros((self.size, self.size), dtype=np.float32)
        
        if self.terrain is None:
            self.terrain = np.zeros((self.size, self.size), dtype=np.int8)
        if self.temperature_zone is None:
            self.temperature_zone = np.ones((self.size, self.size), dtype=np.int8)
        if self.vegetation is None:
            self.vegetation = np.ones((self.size, self.size), dtype=np.int8)
        if self.settlement_type is None:
            self.settlement_type = np.zeros((self.size, self.size), dtype=np.int8)
        if self.road_type is None:
            self.road_type = np.zeros((self.size, self.size), dtype=np.int8)
        
        if self.settlement_id is None:
            self.settlement_id = np.full((self.size, self.size), -1, dtype=np.int32)
        if self.settlement_population is None:
            self.settlement_population = np.zeros((self.size, self.size), dtype=np.int32)
        if self.road_traffic is None:
            self.road_traffic = np.zeros((self.size, self.size), dtype=np.int32)
    
    def get_cell(self, x: int, y: int) -> GridCell:
        """获取指定位置的格子信息"""
        return GridCell(
            terrain=TerrainType(list(TerrainType)[self.terrain[y, x]]),
            temperature_zone=TemperatureZone(list(TemperatureZone)[self.temperature_zone[y, x]]),
            vegetation=VegetationType(list(VegetationType)[self.vegetation[y, x]]),
            settlement_type=SettlementType(list(SettlementType)[self.settlement_type[y, x]]),
            road_type=RoadType(list(RoadType)[self.road_type[y, x]]),
            elevation=float(self.elevation[y, x]),
            min_temperature=float(self.min_temp[y, x]),
            max_temperature=float(self.max_temp[y, x]),
            precipitation=float(self.precipitation[y, x]),
            evaporation=float(self.evaporation[y, x]),
            soil_moisture=float(self.soil_moisture[y, x]),
            surface_water=float(self.surface_water[y, x]),
            vegetation_amount=float(self.vegetation_amount[y, x]),
            habitability=float(self.habitability[y, x]),
            settlement_id=int(self.settlement_id[y, x]) if self.settlement_id[y, x] >= 0 else None,
            settlement_population=int(self.settlement_population[y, x]),
            road_traffic=int(self.road_traffic[y, x]),
        )
    
    def set_cell(self, x: int, y: int, cell: GridCell):
        """设置指定位置的格子信息"""
        self.terrain[y, x] = list(TerrainType).index(cell.terrain)
        self.temperature_zone[y, x] = list(TemperatureZone).index(cell.temperature_zone)
        self.vegetation[y, x] = list(VegetationType).index(cell.vegetation)
        self.settlement_type[y, x] = list(SettlementType).index(cell.settlement_type)
        self.road_type[y, x] = list(RoadType).index(cell.road_type)
        self.elevation[y, x] = cell.elevation
        self.min_temp[y, x] = cell.min_temperature
        self.max_temp[y, x] = cell.max_temperature
        self.precipitation[y, x] = cell.precipitation
        self.evaporation[y, x] = cell.evaporation
        self.soil_moisture[y, x] = cell.soil_moisture
        self.surface_water[y, x] = cell.surface_water
        self.vegetation_amount[y, x] = cell.vegetation_amount
        self.habitability[y, x] = cell.habitability
        self.settlement_id[y, x] = cell.settlement_id if cell.settlement_id is not None else -1
        self.settlement_population[y, x] = cell.settlement_population
        self.road_traffic[y, x] = cell.road_traffic
