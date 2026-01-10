"""
测试战斗地图
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from wargame.map.battle_map import BattleMap
from wargame.map.terrain import Terrain, TerrainType, Barrier
from wargame.base.character import Character
from wargame.base.enums import Rarity


class TestBattleMap(unittest.TestCase):
    """测试战斗地图"""
    
    def setUp(self):
        """设置测试"""
        self.map = BattleMap(10, 10, "test_map", "测试地图")
    
    def test_map_creation(self):
        """测试地图创建"""
        self.assertEqual(self.map.width, 10)
        self.assertEqual(self.map.height, 10)
        self.assertEqual(self.map.map_id, "test_map")
        self.assertEqual(self.map.name, "测试地图")
    
    def test_valid_position(self):
        """测试坐标有效性"""
        self.assertTrue(self.map.is_valid_position(0, 0))
        self.assertTrue(self.map.is_valid_position(9, 9))
        self.assertFalse(self.map.is_valid_position(-1, 0))
        self.assertFalse(self.map.is_valid_position(0, 10))
        self.assertFalse(self.map.is_valid_position(10, 0))
    
    def test_terrain_operations(self):
        """测试地形操作"""
        # 默认是草地
        terrain = self.map.get_terrain(5, 5)
        self.assertEqual(terrain.terrain_type, TerrainType.GRASS)
        
        # 设置地形
        wall = Terrain(TerrainType.WALL)
        self.assertTrue(self.map.set_terrain(3, 3, wall))
        
        terrain = self.map.get_terrain(3, 3)
        self.assertEqual(terrain.terrain_type, TerrainType.WALL)
        self.assertFalse(terrain.is_passable())
    
    def test_barrier_operations(self):
        """测试结界操作"""
        # 添加结界
        barrier1 = Barrier("火焰", duration=3)
        self.assertTrue(self.map.add_barrier(5, 5, barrier1))
        
        barriers = self.map.get_barriers(5, 5)
        self.assertEqual(len(barriers), 1)
        self.assertEqual(barriers[0].name, "火焰")
        
        # 添加第二个结界
        barrier2 = Barrier("冰霜", duration=2)
        self.map.add_barrier(5, 5, barrier2)
        
        barriers = self.map.get_barriers(5, 5)
        self.assertEqual(len(barriers), 2)
        
        # 移除结界
        self.assertTrue(self.map.remove_barrier(5, 5, "火焰"))
        barriers = self.map.get_barriers(5, 5)
        self.assertEqual(len(barriers), 1)
    
    def test_barrier_update(self):
        """测试结界更新"""
        barrier = Barrier("测试", duration=2)
        self.map.add_barrier(3, 3, barrier)
        
        # 第一次更新
        self.map.update_barriers()
        barriers = self.map.get_barriers(3, 3)
        self.assertEqual(len(barriers), 1)
        
        # 第二次更新，结界应该消失
        self.map.update_barriers()
        barriers = self.map.get_barriers(3, 3)
        self.assertEqual(len(barriers), 0)
    
    def test_trigger_system(self):
        """测试交互点系统"""
        triggered = [False]
        
        def callback(game, character, x, y):
            triggered[0] = True
        
        self.map.add_trigger(5, 5, callback)
        
        # 触发交互点
        result = self.map.trigger_at(5, 5, None, None)
        self.assertTrue(result)
        self.assertTrue(triggered[0])
        
        # 没有交互点的位置
        result = self.map.trigger_at(3, 3, None, None)
        self.assertFalse(result)
    
    def test_passable_check(self):
        """测试可通行性检查"""
        # 草地可通行
        self.assertTrue(self.map.is_passable(5, 5))
        
        # 设置墙壁
        self.map.set_terrain(3, 3, Terrain(TerrainType.WALL))
        self.assertFalse(self.map.is_passable(3, 3))
    
    def test_move_cost(self):
        """测试移动消耗"""
        # 草地消耗1
        self.assertEqual(self.map.get_move_cost(5, 5), 1)
        
        # 山地消耗2
        self.map.set_terrain(3, 3, Terrain(TerrainType.MOUNTAIN))
        self.assertEqual(self.map.get_move_cost(3, 3), 2)
        
        # 沼泽消耗3
        self.map.set_terrain(7, 7, Terrain(TerrainType.SWAMP))
        self.assertEqual(self.map.get_move_cost(7, 7), 3)
    
    def test_neighbors(self):
        """测试相邻格子"""
        # 中间位置有4个邻居
        neighbors = self.map.get_neighbors(5, 5)
        self.assertEqual(len(neighbors), 4)
        self.assertIn((5, 4), neighbors)  # 上
        self.assertIn((5, 6), neighbors)  # 下
        self.assertIn((4, 5), neighbors)  # 左
        self.assertIn((6, 5), neighbors)  # 右
        
        # 角落位置只有2个邻居
        neighbors = self.map.get_neighbors(0, 0)
        self.assertEqual(len(neighbors), 2)
    
    def test_move_range(self):
        """测试移动范围计算"""
        # 在全草地地图上，移动力3应该能到达曼哈顿距离3以内的所有格子
        move_range = self.map.calculate_move_range(5, 5, 3)
        
        # 起点应该在范围内
        self.assertIn((5, 5), move_range)
        
        # 距离1的点应该在范围内，且剩余移动力为2
        self.assertIn((5, 4), move_range)
        self.assertEqual(move_range[(5, 4)], 2)
        
        # 距离3的点应该在范围内
        self.assertIn((5, 2), move_range)
        
        # 距离4的点应该不在范围内
        self.assertNotIn((5, 1), move_range)
    
    def test_move_range_with_obstacles(self):
        """测试带障碍物的移动范围"""
        # 设置一些障碍物
        self.map.set_terrain(5, 4, Terrain(TerrainType.WALL))
        self.map.set_terrain(6, 5, Terrain(TerrainType.WALL))
        
        move_range = self.map.calculate_move_range(5, 5, 3)
        
        # 障碍物位置不应该在范围内
        self.assertNotIn((5, 4), move_range)
        self.assertNotIn((6, 5), move_range)
        
        # 但其他方向应该可以
        self.assertIn((5, 6), move_range)
        self.assertIn((4, 5), move_range)
    
    def test_move_range_with_difficult_terrain(self):
        """测试带困难地形的移动范围"""
        # 设置山地（消耗2）
        self.map.set_terrain(5, 4, Terrain(TerrainType.MOUNTAIN))
        
        move_range = self.map.calculate_move_range(5, 5, 3)
        
        # 移动到山地消耗2，剩余1
        self.assertIn((5, 4), move_range)
        self.assertEqual(move_range[(5, 4)], 1)
        
        # 从山地再往前移动消耗1，应该可以到达
        self.assertIn((5, 3), move_range)
    
    def test_path_finding(self):
        """测试路径查找"""
        # 简单路径
        path = self.map.find_path(0, 0, 3, 3)
        
        self.assertIsNotNone(path)
        self.assertEqual(path[0], (0, 0))  # 起点
        self.assertEqual(path[-1], (3, 3))  # 终点
        self.assertEqual(len(path), 7)  # 曼哈顿距离6，加起点共7个点
    
    def test_path_finding_with_obstacles(self):
        """测试带障碍物的路径查找"""
        # 设置障碍物墙
        for y in range(1, 9):
            self.map.set_terrain(5, y, Terrain(TerrainType.WALL))
        
        # 从左侧到右侧应该需要绕路
        path = self.map.find_path(0, 5, 9, 5)
        
        self.assertIsNotNone(path)
        # 路径应该绕过墙壁
        for x, y in path:
            if y >= 1 and y < 9:
                self.assertNotEqual(x, 5)  # 不应该穿过墙
    
    def test_path_finding_blocked(self):
        """测试完全阻挡的路径"""
        # 创建一个完全封闭的区域
        for x in range(3, 8):
            self.map.set_terrain(x, 3, Terrain(TerrainType.WALL))
            self.map.set_terrain(x, 7, Terrain(TerrainType.WALL))
        for y in range(3, 8):
            self.map.set_terrain(3, y, Terrain(TerrainType.WALL))
            self.map.set_terrain(7, y, Terrain(TerrainType.WALL))
        
        # 从外部到内部应该无法找到路径
        path = self.map.find_path(0, 0, 5, 5)
        
        self.assertIsNone(path)


if __name__ == '__main__':
    unittest.main()
