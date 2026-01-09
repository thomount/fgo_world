"""
数据结构模块测试
"""

import unittest
import numpy as np
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from map_gen.common import (
    GridCell, GeoMap, MapParameters,
    TerrainType, TemperatureZone, VegetationType,
    SettlementType, RoadType,
    TerrainTemplate, LatitudeDistribution
)


class TestEnums(unittest.TestCase):
    """测试枚举类型"""
    
    def test_terrain_type(self):
        self.assertEqual(TerrainType.PLAIN.value, "平原")
        self.assertEqual(len(TerrainType), 5)
    
    def test_temperature_zone(self):
        self.assertEqual(TemperatureZone.TEMPERATE.value, "温带")
        self.assertEqual(len(TemperatureZone), 3)
    
    def test_vegetation_type(self):
        self.assertEqual(VegetationType.SPARSE.value, "稀疏")
        self.assertEqual(len(VegetationType), 3)


class TestGridCell(unittest.TestCase):
    """测试格子单元"""
    
    def test_default_creation(self):
        cell = GridCell()
        self.assertEqual(cell.terrain, TerrainType.PLAIN)
        self.assertEqual(cell.elevation, 0.0)
        self.assertIsNone(cell.settlement_id)
    
    def test_to_dict(self):
        cell = GridCell(
            terrain=TerrainType.MOUNTAIN,
            elevation=2000.0,
            min_temperature=5.0,
            max_temperature=15.0
        )
        data = cell.to_dict()
        
        self.assertEqual(data['terrain'], 'MOUNTAIN')
        self.assertEqual(data['elevation'], 2000.0)
        self.assertEqual(data['min_temperature'], 5.0)
    
    def test_from_dict(self):
        data = {
            'terrain': 'HILL',
            'temperature_zone': 'TEMPERATE',
            'vegetation': 'DENSE',
            'settlement_type': 'VILLAGE',
            'road_type': 'TRAIL',
            'elevation': 500.0,
            'min_temperature': 10.0,
            'max_temperature': 20.0,
            'precipitation': 800.0,
            'evaporation': 400.0,
            'soil_moisture': 0.5,
            'surface_water': 0.1,
            'vegetation_amount': 60.0,
            'habitability': 70.0,
            'settlement_id': None,
            'settlement_population': 0,
            'road_traffic': 0,
        }
        
        cell = GridCell.from_dict(data)
        
        self.assertEqual(cell.terrain, TerrainType.HILL)
        self.assertEqual(cell.elevation, 500.0)
        self.assertEqual(cell.vegetation, VegetationType.DENSE)


class TestMapParameters(unittest.TestCase):
    """测试地图参数"""
    
    def test_default_parameters(self):
        params = MapParameters()
        self.assertEqual(params.map_size, 100)
        self.assertEqual(params.random_seed, 42)
        self.assertEqual(params.terrain_template, TerrainTemplate.PANGAEA)
    
    def test_to_dict_and_from_dict(self):
        params1 = MapParameters(
            map_size=50,
            random_seed=123,
            terrain_template=TerrainTemplate.ARCHIPELAGO,
            average_temperature=20.0
        )
        
        data = params1.to_dict()
        params2 = MapParameters.from_dict(data)
        
        self.assertEqual(params2.map_size, 50)
        self.assertEqual(params2.random_seed, 123)
        self.assertEqual(params2.terrain_template, TerrainTemplate.ARCHIPELAGO)
        self.assertEqual(params2.average_temperature, 20.0)


class TestGeoMap(unittest.TestCase):
    """测试地理信息地图"""
    
    def test_creation(self):
        params = MapParameters(map_size=10)
        geo_map = GeoMap(size=10, parameters=params)
        
        self.assertEqual(geo_map.size, 10)
        self.assertEqual(geo_map.elevation.shape, (10, 10))
        self.assertEqual(geo_map.terrain.shape, (10, 10))
    
    def test_get_set_cell(self):
        params = MapParameters(map_size=5)
        geo_map = GeoMap(size=5, parameters=params)
        
        # 设置一个格子
        cell = GridCell(
            terrain=TerrainType.HILL,
            elevation=300.0,
            min_temperature=12.0,
            max_temperature=22.0
        )
        
        geo_map.set_cell(2, 3, cell)
        
        # 读取并验证
        retrieved_cell = geo_map.get_cell(2, 3)
        
        self.assertEqual(retrieved_cell.terrain, TerrainType.HILL)
        self.assertEqual(retrieved_cell.elevation, 300.0)
        self.assertEqual(retrieved_cell.min_temperature, 12.0)
    
    def test_numpy_arrays_initialized(self):
        params = MapParameters(map_size=5)
        geo_map = GeoMap(size=5, parameters=params)
        
        # 检查所有数组都已初始化
        self.assertIsNotNone(geo_map.elevation)
        self.assertIsNotNone(geo_map.precipitation)
        self.assertIsNotNone(geo_map.terrain)
        self.assertIsNotNone(geo_map.settlement_id)
        
        # 检查初始值
        self.assertTrue(np.all(geo_map.elevation == 0))
        self.assertTrue(np.all(geo_map.settlement_id == -1))


if __name__ == '__main__':
    unittest.main()
