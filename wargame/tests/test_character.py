"""
测试角色系统
"""

import unittest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from wargame.base.character import Character
from wargame.base.enums import Rarity
from wargame.base.buff import StatsBuff, BuffTiming


class TestCharacter(unittest.TestCase):
    """测试角色类"""
    
    def setUp(self):
        """设置测试"""
        self.char = Character(
            name="测试角色",
            id="test_001",
            rarity=Rarity.SSR,
            base_stats={
                'HP': 100,
                'ATK': 10,
                'DEF': 5,
                'SPD': 3,
                'RNG': 1
            }
        )
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.char.name, "测试角色")
        self.assertEqual(self.char.id, "test_001")
        self.assertEqual(self.char.rarity, Rarity.SSR)
        self.assertEqual(self.char.get_base_stat('HP'), 100)
        self.assertEqual(self.char.get_base_stat('ATK'), 10)
    
    def test_max_hp(self):
        """测试最大生命值"""
        self.assertEqual(self.char.get_max_hp(), 100)
        self.assertEqual(self.char.current_hp, 100)
        
        # 应用养成属性
        self.char.training_stats['HP'] = 20
        self.assertEqual(self.char.get_max_hp(), 120)
    
    def test_get_stat(self):
        """测试获取属性"""
        self.assertEqual(self.char.get_stat('ATK'), 10)
        
        # 添加Buff
        buff = StatsBuff(
            stats={'ATK': 5},
            name="攻击提升",
            duration=1
        )
        self.char.add_buff(buff)
        
        self.assertEqual(self.char.get_stat('ATK'), 15)
    
    def test_take_damage(self):
        """测试受到伤害"""
        damage = self.char.take_damage(30)
        self.assertEqual(damage, 30)
        self.assertEqual(self.char.current_hp, 70)
        self.assertTrue(self.char.is_alive)
        
        # 致命伤害
        damage = self.char.take_damage(100)
        self.assertEqual(damage, 100)
        self.assertEqual(self.char.current_hp, 0)
        self.assertFalse(self.char.is_alive)
    
    def test_heal(self):
        """测试治疗"""
        self.char.current_hp = 50
        
        healed = self.char.heal(30)
        self.assertEqual(healed, 30)
        self.assertEqual(self.char.current_hp, 80)
        
        # 超过最大值
        healed = self.char.heal(50)
        self.assertEqual(healed, 20)
        self.assertEqual(self.char.current_hp, 100)
    
    def test_buff_system(self):
        """测试Buff系统"""
        # 添加Buff
        buff1 = StatsBuff(stats={'ATK': 3}, duration=2, is_beneficial=True)
        buff2 = StatsBuff(stats={'DEF': -1}, duration=1, is_beneficial=False)
        
        self.char.add_buff(buff1)
        self.char.add_buff(buff2)
        
        self.assertEqual(len(self.char.buffs), 2)
        self.assertEqual(len(self.char.get_buffs(beneficial=True)), 1)
        self.assertEqual(len(self.char.get_buffs(beneficial=False)), 1)
        
        # 更新Buff
        self.char.update_buffs(BuffTiming.OutTurn)
        
        self.assertEqual(buff1.duration, 1)
        self.assertEqual(len(self.char.buffs), 1)  # buff2应该被移除
    
    def test_ascension(self):
        """测试灵基强化"""
        self.char.apply_ascension(3)
        
        self.assertEqual(self.char.ascension_level, 3)
        self.assertEqual(self.char.training_stats['HP'], 15)  # 3 * 5
        self.assertEqual(self.char.training_stats['ATK'], 1)  # 3级解锁


if __name__ == '__main__':
    unittest.main()
