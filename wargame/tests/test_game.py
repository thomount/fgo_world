"""
测试游戏引擎
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from wargame.engine.game import Game, Faction, BattleResult
from wargame.base.character import Character
from wargame.base.enums import Rarity
from wargame.base.buff import StatsBuff
from wargame.base.area import Rectangle, Circle


class TestGame(unittest.TestCase):
    """测试游戏引擎"""
    
    def setUp(self):
        """设置测试"""
        self.game = Game()
        
        # 创建两个阵营
        self.faction1 = Faction("玩家", 1, is_player_controlled=True)
        self.faction2 = Faction("敌人", 2, is_player_controlled=False)
        
        # 设置敌对关系
        self.faction1.enemy_factions.append(2)
        self.faction2.enemy_factions.append(1)
        
        # 创建角色
        self.char1 = Character(
            name="角色1",
            id="char_001",
            rarity=Rarity.SSR,
            base_stats={'HP': 100, 'ATK': 15, 'DEF': 5, 'SPD': 3, 'RNG': 1}
        )
        
        self.char2 = Character(
            name="角色2",
            id="char_002",
            rarity=Rarity.SSR,
            base_stats={'HP': 80, 'ATK': 12, 'DEF': 3, 'SPD': 4, 'RNG': 1}
        )
        
        # 添加角色到阵营
        self.faction1.add_character(self.char1)
        self.faction2.add_character(self.char2)
        
        # 添加阵营到游戏
        self.game.add_faction(self.faction1)
        self.game.add_faction(self.faction2)
        
        # 放置角色
        self.game.place_character(self.char1, 0, 0)
        self.game.place_character(self.char2, 5, 5)
    
    def test_faction(self):
        """测试阵营"""
        self.assertEqual(len(self.faction1.characters), 1)
        self.assertEqual(len(self.faction2.characters), 1)
        self.assertTrue(self.faction1.is_enemy(self.faction2))
        self.assertTrue(self.faction2.is_enemy(self.faction1))
    
    def test_position(self):
        """测试位置系统"""
        pos1 = self.game.get_character_position(self.char1)
        pos2 = self.game.get_character_position(self.char2)
        
        self.assertEqual(pos1, (0, 0))
        self.assertEqual(pos2, (5, 5))
        
        # 测试移动
        self.assertTrue(self.game.move_character(self.char1, 1, 1))
        self.assertEqual(self.game.get_character_position(self.char1), (1, 1))
        
        # 测试获取指定位置角色
        char = self.game.get_character_at(1, 1)
        self.assertEqual(char, self.char1)
    
    def test_distance(self):
        """测试距离计算"""
        distance = self.game.get_distance(self.char1, self.char2)
        self.assertEqual(distance, 10)  # |5-0| + |5-0| = 10
    
    def test_area_query(self):
        """测试区域查询"""
        # 创建包含char1的区域
        area = Rectangle(0, 0, 2, 2)
        chars = self.game.get_characters_in_area(area)
        
        self.assertEqual(len(chars), 1)
        self.assertIn(self.char1, chars)
        
        # 测试敌人查询
        enemies = self.game.get_enemies_in_area(area, self.faction2)
        self.assertEqual(len(enemies), 1)
        self.assertIn(self.char1, enemies)
    
    def test_buff_operations(self):
        """测试Buff操作"""
        # 添加Buff
        buff = StatsBuff(stats={'ATK': 5}, duration=2, is_beneficial=True)
        self.game.give_buff("攻击提升", self.char1, 2, buff)
        
        self.assertEqual(len(self.char1.buffs), 1)
        self.assertEqual(self.char1.get_stat('ATK'), 20)  # 15 + 5
        
        # 移除减益
        debuff = StatsBuff(stats={'ATK': -3}, duration=2, is_beneficial=False)
        self.game.give_buff("攻击降低", self.char1, 2, debuff)
        
        removed = self.game.remove_buff(self.char1, count=1, beneficial=False)
        self.assertEqual(len(removed), 1)
        self.assertEqual(len(self.char1.buffs), 1)
    
    def test_attack(self):
        """测试攻击"""
        initial_hp = self.char2.current_hp
        
        # char1攻击char2
        # 伤害 = ATK - DEF = 15 - 3 = 12
        damage = self.game.make_attack(self.char1, self.char2, 15)
        
        self.assertEqual(damage, 12)
        self.assertEqual(self.char2.current_hp, initial_hp - 12)
    
    def test_heal(self):
        """测试治疗"""
        self.char1.current_hp = 50
        
        healed = self.game.heal(self.char1, self.char1, 30)
        
        self.assertEqual(healed, 30)
        self.assertEqual(self.char1.current_hp, 80)
    
    def test_battle_flow(self):
        """测试战斗流程"""
        self.game.start_battle()
        
        self.assertEqual(self.game.current_turn, 0)
        
        # 第一回合
        result = self.game.next_turn()
        
        self.assertEqual(self.game.current_turn, 1)
        self.assertEqual(result, BattleResult.CONTINUE)
        
        # 击杀敌人
        self.char2.current_hp = 0
        self.char2.is_alive = False
        
        result = self.game.next_turn()
        self.assertEqual(result, BattleResult.WIN)


if __name__ == '__main__':
    unittest.main()
