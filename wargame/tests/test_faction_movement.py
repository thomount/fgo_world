"""
测试同阵营穿透移动机制
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import unittest
from wargame.engine.game import Game, Faction
from wargame.base.character import Character
from wargame.map.battle_map import BattleMap
from wargame.base.enums import Rarity


class TestFactionMovement(unittest.TestCase):
    """测试阵营移动机制"""
    
    def setUp(self):
        """设置测试环境"""
        self.game = Game()
        # 创建10x10的地图
        self.game.battle_map = BattleMap(10, 10)
        
        # 创建两个阵营
        self.faction_a = Faction("阵营A", faction_id=1)
        self.faction_b = Faction("阵营B", faction_id=2)
        self.game.factions = [self.faction_a, self.faction_b]
        
        # 设置敌对关系
        self.faction_a.enemy_factions.append(2)
        self.faction_b.enemy_factions.append(1)
        
    def create_test_character(self, name: str):
        """创建测试角色"""
        char = Character(
            name, 
            f"test_{name}", 
            Rarity.N,
            base_stats={
                'HP': 100,
                'ATK': 10,
                'DEF': 10,
                'SPD': 5,  # 移动力为5
                'RNG': 1,
                'LUK': 10
            }
        )
        return char
    
    def test_same_faction_can_pass_through(self):
        """测试同阵营角色可以互相穿过"""
        # 创建两个同阵营角色
        char1 = self.create_test_character("角色1")
        char2 = self.create_test_character("角色2")
        
        self.faction_a.add_character(char1)
        self.faction_a.add_character(char2)
        
        # 角色1在(2, 2)，角色2在(4, 2)
        self.game.character_positions = {
            char1: (2, 2),
            char2: (4, 2)
        }
        
        # 角色1应该能穿过角色2移动到(6, 2)
        path = self.game.find_path_to(char1, 6, 2)
        self.assertIsNotNone(path, "同阵营角色应该可以穿过")
        
        # 移动范围也应该包括角色2后面的位置
        move_range = self.game.get_move_range(char1)
        # 角色2的位置不应该阻挡移动范围计算
        self.assertTrue(len(move_range) > 0, "应该能计算出移动范围")
        
    def test_enemy_faction_blocked(self):
        """测试敌对阵营角色会阻挡移动"""
        # 创建两个敌对阵营角色
        char1 = self.create_test_character("角色1")
        char2 = self.create_test_character("角色2")
        
        self.faction_a.characters = [char1]
        self.faction_b.characters = [char2]
        
        # 把角色加入阵营
        self.faction_a.add_character(char1)
        self.faction_b.add_character(char2)
        
        # 角色1在(2, 2)，敌方角色2在(4, 2)
        self.game.character_positions = {
            char1: (2, 2),
            char2: (4, 2)
        }
        
        # 角色1不能穿过敌方角色2移动到(6, 2)
        path = self.game.find_path_to(char1, 6, 2)
        if path is not None:
            # 如果有路径，应该是绕过去的，不是直线穿过
            # 检查路径是否包含(4, 2)
            self.assertNotIn((4, 2), path, "不应该直接穿过敌方角色")
    
    def test_cannot_stop_on_same_faction(self):
        """测试不能停在同阵营角色所在位置"""
        # 创建两个同阵营角色
        char1 = self.create_test_character("角色1")
        char2 = self.create_test_character("角色2")
        
        self.faction_a.add_character(char1)
        self.faction_a.add_character(char2)
        
        # 角色1在(2, 2)，角色2在(4, 2)
        self.game.character_positions = {
            char1: (2, 2),
            char2: (4, 2)
        }
        
        # 角色1不能移动到角色2的位置
        can_move = self.game.can_move_to(char1, 4, 2)
        self.assertFalse(can_move, "不能停在同阵营角色所在位置")
    
    def test_cannot_stop_on_enemy_faction(self):
        """测试不能停在敌对阵营角色所在位置"""
        # 创建两个敌对阵营角色
        char1 = self.create_test_character("角色1")
        char2 = self.create_test_character("角色2")
        
        self.faction_a.add_character(char1)
        self.faction_b.add_character(char2)
        
        # 角色1在(2, 2)，敌方角色2在(3, 2)
        self.game.character_positions = {
            char1: (2, 2),
            char2: (3, 2)
        }
        
        # 角色1不能移动到敌方角色2的位置
        can_move = self.game.can_move_to(char1, 3, 2)
        self.assertFalse(can_move, "不能停在敌对阵营角色所在位置")
    
    def test_path_through_multiple_allies(self):
        """测试穿过多个同阵营角色"""
        # 创建多个同阵营角色
        char1 = self.create_test_character("角色1")
        char2 = self.create_test_character("角色2")
        char3 = self.create_test_character("角色3")
        
        self.faction_a.add_character(char1)
        self.faction_a.add_character(char2)
        self.faction_a.add_character(char3)
        
        # 角色1在(1, 2)，角色2在(3, 2)，角色3在(5, 2)
        self.game.character_positions = {
            char1: (1, 2),
            char2: (3, 2),
            char3: (5, 2)
        }
        
        # 角色1应该能穿过多个同阵营角色移动到(7, 2)
        # 但速度是5，从(1,2)到(7,2)距离是6，可能移动不到
        # 先测试移动到(6, 2)，距离是5
        path = self.game.find_path_to(char1, 6, 2)
        self.assertIsNotNone(path, "应该能穿过多个同阵营角色")
        

if __name__ == '__main__':
    unittest.main()
