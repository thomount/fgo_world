"""
测试阿尔托莉雅角色实现
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from wargame.characters.altria import Altria
from wargame.engine.game import Game, Faction
from wargame.base.character import Character
from wargame.base.enums import Rarity, Direction


class TestAltria(unittest.TestCase):
    """测试阿尔托莉雅"""
    
    def setUp(self):
        """设置测试"""
        self.altria = Altria()
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.altria.id, '001')
        self.assertEqual(self.altria.rarity, Rarity.SSR)
        self.assertEqual(self.altria.get_base_stat('HP'), 120)
        self.assertEqual(self.altria.get_base_stat('ATK'), 15)
        self.assertEqual(self.altria.get_base_stat('DEF'), 4)
        
        # 检查技能
        self.assertIsNotNone(self.altria.basic_attack)
        self.assertEqual(len(self.altria.skills), 2)
        self.assertEqual(len(self.altria.ultimate_skills), 1)
    
    def test_basic_attack(self):
        """测试普通攻击"""
        damage = self.altria.basic_attack.get_damage()
        self.assertEqual(damage, 15.0)  # level 1, 100% ATK
        
        # 升级技能
        self.altria.basic_attack.set_level(3)
        damage = self.altria.basic_attack.get_damage()
        self.assertEqual(damage, 18.0)  # level 3, 120% ATK
    
    def test_skill1(self):
        """测试魔力放出"""
        game = Game()
        faction = Faction("玩家", 1, is_player_controlled=True)
        faction.add_character(self.altria)
        game.add_faction(faction)
        game.place_character(self.altria, 0, 0)
        
        skill1 = self.altria.skills[0]
        
        # 检查冷却
        self.assertEqual(skill1.cool_down_turn(), 4)
        
        # 使用技能
        skill1.execute(game, self.altria)
        
        # 检查Buff
        self.assertEqual(len(self.altria.buffs), 1)
        self.assertEqual(self.altria.get_stat('ATK'), 17)  # 15 + 2
    
    def test_skill2(self):
        """测试风王结界"""
        game = Game()
        faction = Faction("玩家", 1, is_player_controlled=True)
        faction.add_character(self.altria)
        game.add_faction(faction)
        game.place_character(self.altria, 0, 0)
        
        skill2 = self.altria.skills[1]
        
        # 使用技能
        skill2.execute(game, self.altria)
        
        # 检查Buff
        self.assertEqual(len(self.altria.buffs), 1)
        self.assertEqual(self.altria.get_stat('DEF'), 5)  # 4 + 1
        self.assertEqual(self.altria.get_stat('RNG'), 2)  # 1 + 1
    
    def test_ultimate(self):
        """测试宝具"""
        game = Game()
        
        # 创建玩家阵营
        faction1 = Faction("玩家", 1, is_player_controlled=True)
        faction1.add_character(self.altria)
        faction1.enemy_factions.append(2)
        
        # 创建敌人阵营
        faction2 = Faction("敌人", 2, is_player_controlled=False)
        enemy = Character(
            name="敌人",
            id="enemy_001",
            rarity=Rarity.N,
            base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1}
        )
        faction2.add_character(enemy)
        faction2.enemy_factions.append(1)
        
        game.add_faction(faction1)
        game.add_faction(faction2)
        
        # 放置角色
        game.place_character(self.altria, 5, 5)
        game.place_character(enemy, 7, 5)  # 在阿尔托莉雅右侧，距离2格
        
        ultimate = self.altria.ultimate_skills[0]
        
        # 检查冷却
        self.assertEqual(ultimate.cool_down_turn(), 10)
        
        # 使用宝具攻击右侧
        # 宝具范围：向右长5宽1（等级1时宽度是1，所以是y±1即y范围[4,6]）
        # 从(5,4)到(9,6)，敌人在(7,5)应该在范围内
        ultimate.execute(game, Direction.Right)
        
        # 检查伤害
        # 伤害 = 10 + 2.0 * 15 = 40
        # 实际伤害 = 40 - 3 = 37
        self.assertEqual(enemy.current_hp, 63)  # 100 - 37


if __name__ == '__main__':
    unittest.main()
