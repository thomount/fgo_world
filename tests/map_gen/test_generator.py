"""
地图生成器测试
"""

import unittest
import sys
from pathlib import Path
import numpy as np

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from map_gen.common import MapParameters, TerrainTemplate, LatitudeDistribution
from map_gen.global_map import GlobalMapGenerator


class TestGlobalMapGenerator(unittest.TestCase):
    """测试全局地图生成器"""
    
    def test_basic_generation(self):
        """测试基础地图生成"""
        params = MapParameters(
            map_size=20,
            random_seed=42
        )
        
        generator = GlobalMapGenerator(params)
        geo_map = generator.generate(verbose=False)
        
        # 验证地图创建成功
        self.assertEqual(geo_map.size, 20)
        self.assertEqual(geo_map.parameters.map_size, 20)
        
        # 验证数据已生成（非全零）
        self.assertFalse(np.all(geo_map.elevation == 0))
        self.assertFalse(np.all(geo_map.precipitation == 0))
    
    def test_different_templates(self):
        """测试不同地形模版"""
        templates = [
            TerrainTemplate.PANGAEA,
            TerrainTemplate.ARCHIPELAGO,
            TerrainTemplate.INLAND,
        ]
        
        for template in templates:
            params = MapParameters(
                map_size=15,
                random_seed=100,
                terrain_template=template
            )
            
            generator = GlobalMapGenerator(params)
            geo_map = generator.generate(verbose=False)
            
            # 确保生成成功
            self.assertEqual(geo_map.size, 15)
            self.assertIsNotNone(geo_map.elevation)
    
    def test_reproducibility(self):
        """测试随机种子的可重复性"""
        params1 = MapParameters(map_size=15, random_seed=123)
        params2 = MapParameters(map_size=15, random_seed=123)
        
        gen1 = GlobalMapGenerator(params1)
        gen2 = GlobalMapGenerator(params2)
        
        map1 = gen1.generate(verbose=False)
        map2 = gen2.generate(verbose=False)
        
        # 相同种子应该产生相同结果
        np.testing.assert_array_almost_equal(map1.elevation, map2.elevation, decimal=2)
    
    def test_partial_generation(self):
        """测试部分生成功能"""
        params = MapParameters(map_size=10, random_seed=50)
        geo_map = GlobalMapGenerator(params).generate(verbose=False)
        
        # 只生成前两步
        generator = GlobalMapGenerator(params)
        partial_map = generator.generate_partial(geo_map, 1, 2, verbose=False)
        
        self.assertIsNotNone(partial_map)


if __name__ == '__main__':
    unittest.main()
