"""
测试Buff系统
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from wargame.base.buff import Buff, StatsBuff, PassiveBuff, BuffTiming
from wargame.base.enums import TriggerTiming


class TestBuff(unittest.TestCase):
    """测试Buff基类"""
    
    def test_buff_duration(self):
        """测试Buff持续时间"""
        buff = Buff(name="测试Buff", duration=3)
        
        self.assertEqual(buff.duration, 3)
        self.assertTrue(buff.update_duration())
        self.assertEqual(buff.duration, 2)
        
        buff.update_duration()
        buff.update_duration()
        self.assertEqual(buff.duration, 0)
        self.assertFalse(buff.update_duration())
    
    def test_buff_timing(self):
        """测试Buff时机"""
        buff1 = Buff(name="回合内", timing=BuffTiming.InTurn)
        buff2 = Buff(name="回合外", timing=BuffTiming.OutTurn)
        
        self.assertEqual(buff1.timing, BuffTiming.InTurn)
        self.assertEqual(buff2.timing, BuffTiming.OutTurn)


class TestStatsBuff(unittest.TestCase):
    """测试属性Buff"""
    
    def test_stats_modifier(self):
        """测试属性修改"""
        buff = StatsBuff(
            stats={'ATK': 5, 'DEF': 2},
            name="属性提升"
        )
        
        self.assertEqual(buff.get_stat_modifier('ATK', 10), 5)
        self.assertEqual(buff.get_stat_modifier('DEF', 10), 2)
        self.assertEqual(buff.get_stat_modifier('HP', 10), 0)
    
    def test_percentage_modifier(self):
        """测试百分比修改"""
        buff = StatsBuff(
            stats={'ATK': 0.5},  # 50%提升
            name="攻击提升",
            is_percentage=True
        )
        
        self.assertEqual(buff.get_stat_modifier('ATK', 10), 5)
        self.assertEqual(buff.get_stat_modifier('ATK', 20), 10)


if __name__ == '__main__':
    unittest.main()
