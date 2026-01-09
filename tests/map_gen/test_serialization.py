"""
序列化模块测试
"""

import unittest
import tempfile
import json
import pickle
from pathlib import Path
import sys
import numpy as np

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from map_gen.common import GeoMap, MapParameters, MapSerializer, TerrainType


class TestMapSerializer(unittest.TestCase):
    """测试地图序列化"""
    
    def setUp(self):
        """创建测试用的地图"""
        params = MapParameters(map_size=5, random_seed=1)
        self.geo_map = GeoMap(size=5, parameters=params)
        
        # 设置一些测试数据
        self.geo_map.elevation[0, 0] = 100.0
        self.geo_map.elevation[1, 1] = 200.0
        self.geo_map.precipitation[2, 2] = 500.0
        self.geo_map.settlements[0] = {
            'name': '测试城镇',
            'type': '城镇',
            'center': (2, 3),
            'population': 1000,
            'area': 10
        }
    
    def test_save_and_load_json(self):
        """测试JSON保存和加载"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / 'test_map.json'
            
            # 保存
            MapSerializer.save_json(self.geo_map, filepath)
            
            # 检查文件存在
            self.assertTrue(filepath.exists())
            
            # 加载
            loaded_map = MapSerializer.load_json(filepath)
            
            # 验证数据
            self.assertEqual(loaded_map.size, 5)
            self.assertEqual(loaded_map.parameters.map_size, 5)
            self.assertEqual(loaded_map.elevation[0, 0], 100.0)
            self.assertEqual(loaded_map.elevation[1, 1], 200.0)
            self.assertEqual(loaded_map.precipitation[2, 2], 500.0)
            self.assertEqual(len(loaded_map.settlements), 1)
            self.assertEqual(loaded_map.settlements[0]['name'], '测试城镇')
    
    def test_save_and_load_pickle(self):
        """测试Pickle保存和加载"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = Path(tmpdir) / 'test_map.pkl'
            
            # 保存
            MapSerializer.save_pickle(self.geo_map, filepath)
            
            # 检查文件存在
            self.assertTrue(filepath.exists())
            
            # 加载
            loaded_map = MapSerializer.load_pickle(filepath)
            
            # 验证数据
            self.assertEqual(loaded_map.size, 5)
            np.testing.assert_array_equal(loaded_map.elevation, self.geo_map.elevation)
            self.assertEqual(loaded_map.settlements, self.geo_map.settlements)
    
    def test_save_with_format(self):
        """测试使用format参数保存"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # JSON
            json_path = Path(tmpdir) / 'map.json'
            MapSerializer.save(self.geo_map, json_path, format='json')
            self.assertTrue(json_path.exists())
            
            # Pickle
            pkl_path = Path(tmpdir) / 'map.pkl'
            MapSerializer.save(self.geo_map, pkl_path, format='pickle')
            self.assertTrue(pkl_path.exists())
    
    def test_load_auto_detect_format(self):
        """测试自动检测格式加载"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # JSON
            json_path = Path(tmpdir) / 'map.json'
            MapSerializer.save_json(self.geo_map, json_path)
            loaded = MapSerializer.load(json_path)
            self.assertEqual(loaded.size, 5)
            
            # Pickle
            pkl_path = Path(tmpdir) / 'map.pkl'
            MapSerializer.save_pickle(self.geo_map, pkl_path)
            loaded = MapSerializer.load(pkl_path)
            self.assertEqual(loaded.size, 5)


if __name__ == '__main__':
    unittest.main()
