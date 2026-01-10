"""
测试地形系统
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from wargame.map.terrain import Terrain, TerrainType, Barrier


class TestTerrain(unittest.TestCase):
    """测试地形类"""
    
    def test_basic_terrain(self):
        """测试基础地形"""
        grass = Terrain(TerrainType.GRASS)
        
        self.assertEqual(grass.terrain_type, TerrainType.GRASS)
        self.assertEqual(grass.name, '草地')
        self.assertEqual(grass.move_cost, 1)
        self.assertTrue(grass.passable)
        self.assertIsNone(grass.special_effect)
    
    def test_difficult_terrain(self):
        """测试困难地形"""
        mountain = Terrain(TerrainType.MOUNTAIN)
        
        self.assertEqual(mountain.move_cost, 2)
        self.assertTrue(mountain.is_passable())
        
        swamp = Terrain(TerrainType.SWAMP)
        self.assertEqual(swamp.move_cost, 3)
    
    def test_impassable_terrain(self):
        """测试不可通行地形"""
        wall = Terrain(TerrainType.WALL)
        
        self.assertFalse(wall.is_passable())
        self.assertEqual(wall.move_cost, 999)
    
    def test_special_terrain(self):
        """测试特殊地形"""
        ice = Terrain(TerrainType.ICE)
        
        self.assertEqual(ice.special_effect, 'ice_slide')
        self.assertTrue(ice.is_passable())
    
    def test_custom_terrain(self):
        """测试自定义地形"""
        custom = Terrain(
            TerrainType.GRASS,
            name="特殊草地",
            move_cost=2,
            passable=True
        )
        
        self.assertEqual(custom.name, "特殊草地")
        self.assertEqual(custom.move_cost, 2)


class TestBarrier(unittest.TestCase):
    """测试结界类"""
    
    def test_barrier_creation(self):
        """测试结界创建"""
        barrier = Barrier("火焰结界", duration=3)
        
        self.assertEqual(barrier.name, "火焰结界")
        self.assertEqual(barrier.duration, 3)
        self.assertFalse(barrier.is_stackable)
    
    def test_barrier_update(self):
        """测试结界更新"""
        barrier = Barrier("测试结界", duration=3)
        
        self.assertTrue(barrier.update())
        self.assertEqual(barrier.duration, 2)
        
        barrier.update()
        barrier.update()
        self.assertFalse(barrier.update())  # 持续时间用完
    
    def test_permanent_barrier(self):
        """测试永久结界"""
        barrier = Barrier("永久结界", duration=-1)
        
        for _ in range(10):
            self.assertTrue(barrier.update())
        self.assertEqual(barrier.duration, -1)
    
    def test_barrier_effect(self):
        """测试结界效果"""
        effect_called = [False]
        
        def test_effect(game, character, x, y):
            effect_called[0] = True
        
        barrier = Barrier("效果结界", effect=test_effect)
        barrier.apply_effect(None, None, 0, 0)
        
        self.assertTrue(effect_called[0])


if __name__ == '__main__':
    unittest.main()
