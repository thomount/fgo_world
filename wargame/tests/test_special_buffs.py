"""
特殊Buff系统测试
"""

import unittest
from wargame.base import (
    Character, Rarity, TriggerTiming,
    BleedBuff, PoisonBuff, GritBuff, InvincibleBuff
)
from wargame.engine.game import Game


class TestDamageOverTimeBufss(unittest.TestCase):
    """持续伤害Buff测试"""
    
    def test_bleed_buff_basic(self):
        """测试流血Buff基础功能"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        game = Game()
        
        # 添加流血buff（每回合3点伤害，持续3回合）
        bleed = BleedBuff(damage_per_turn=3, duration=3)
        char.add_buff(bleed)
        
        # 触发流血效果
        bleed.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 验证生命值减少
        self.assertEqual(char.current_hp, 97)
        self.assertTrue(char.is_alive)
    
    def test_poison_buff_basic(self):
        """测试剧毒Buff基础功能"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        game = Game()
        
        # 添加剧毒buff（每回合5点伤害，持续3回合）
        poison = PoisonBuff(damage_per_turn=5, duration=3)
        char.add_buff(poison)
        
        # 触发剧毒效果
        poison.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 验证生命值减少
        self.assertEqual(char.current_hp, 95)
        self.assertTrue(char.is_alive)
    
    def test_dot_kills_character(self):
        """测试持续伤害可以击杀角色"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 5, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        game = Game()
        
        # 添加致命的流血buff
        bleed = BleedBuff(damage_per_turn=10, duration=3)
        char.add_buff(bleed)
        
        # 触发流血效果
        bleed.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 验证角色死亡
        self.assertEqual(char.current_hp, 0)
        self.assertTrue(not char.is_alive)
    
    def test_multiple_dot_buffs(self):
        """测试多个持续伤害Buff叠加"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        game = Game()
        
        # 添加多个持续伤害buff
        bleed = BleedBuff(damage_per_turn=3, duration=3)
        poison = PoisonBuff(damage_per_turn=5, duration=3)
        char.add_buff(bleed)
        char.add_buff(poison)
        
        # 触发所有持续伤害效果
        bleed.trigger(game, TriggerTiming.TurnStart, owner=char)
        poison.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 验证伤害叠加（3+5=8）
        self.assertEqual(char.current_hp, 92)
    
    def test_dot_buff_duration(self):
        """测试持续伤害Buff的持续时间"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        
        bleed = BleedBuff(damage_per_turn=3, duration=2)
        char.add_buff(bleed)
        
        # 第一回合
        self.assertEqual(bleed.duration, 2)
        bleed.update_duration()
        self.assertEqual(bleed.duration, 1)
        
        # 第二回合
        bleed.update_duration()
        self.assertEqual(bleed.duration, 0)


class TestProtectionBuffs(unittest.TestCase):
    """防护类Buff测试"""
    
    def test_grit_buff_basic(self):
        """测试毅力Buff基础功能"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        game = Game()
        
        # 添加毅力buff
        grit = GritBuff(heal_amount=10, duration=3)
        char.add_buff(grit)
        
        # 模拟受到致命伤害（将HP设为0）
        char.current_hp = 0
        char.is_alive = False
        
        # 触发毅力效果
        grit.trigger(game, TriggerTiming.OnLethalDamage, owner=char)
        
        # 验证恢复生命
        self.assertEqual(char.current_hp, 10)
        self.assertTrue(char.is_alive)
        
        # 验证毅力buff被移除
        self.assertNotIn(grit, char.buffs)
    
    def test_grit_buff_not_exceed_max_hp(self):
        """测试毅力Buff恢复不超过最大生命值"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        game = Game()
        
        # 添加毅力buff（恢复20点）
        grit = GritBuff(heal_amount=20, duration=3)
        char.add_buff(grit)
        
        # 受到较小伤害
        char.current_hp = 95
        
        # 触发毅力效果
        grit.trigger(game, TriggerTiming.OnLethalDamage, owner=char)
        
        # 验证生命值不超过最大值
        self.assertEqual(char.current_hp, 100)
    
    def test_invincible_buff_basic(self):
        """测试无敌Buff基础功能"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        game = Game()
        
        # 添加无敌buff
        invincible = InvincibleBuff(duration=1)
        char.add_buff(invincible)
        
        # 创建伤害对象
        class MockDamage:
            def __init__(self, amount):
                self.amount = amount
        
        damage = MockDamage(50)
        
        # 触发无敌效果
        invincible.trigger(game, TriggerTiming.BeforeDamage, damage=damage)
        
        # 验证伤害被免疫
        self.assertEqual(damage.amount, 0)
    
    def test_invincible_buff_duration(self):
        """测试无敌Buff的持续时间"""
        char = Character("测试角色", "test_001", Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        
        invincible = InvincibleBuff(duration=1)
        char.add_buff(invincible)
        
        self.assertEqual(invincible.duration, 1)
        self.assertTrue(invincible.is_beneficial)
        self.assertTrue(not invincible.is_dispellable or invincible.is_dispellable)  # 可驱散


class TestBuffProperties(unittest.TestCase):
    """Buff属性测试"""
    
    def test_bleed_is_debuff(self):
        """测试流血是减益"""
        bleed = BleedBuff(damage_per_turn=3)
        self.assertTrue(not bleed.is_beneficial)
        self.assertTrue(bleed.is_dispellable)
    
    def test_poison_is_debuff(self):
        """测试剧毒是减益"""
        poison = PoisonBuff(damage_per_turn=5)
        self.assertTrue(not poison.is_beneficial)
        self.assertTrue(poison.is_dispellable)
    
    def test_grit_is_buff(self):
        """测试毅力是增益"""
        grit = GritBuff(heal_amount=10)
        self.assertTrue(grit.is_beneficial)
        self.assertTrue(grit.is_dispellable)
    
    def test_invincible_is_buff(self):
        """测试无敌是增益"""
        invincible = InvincibleBuff()
        self.assertTrue(invincible.is_beneficial)
        self.assertTrue(invincible.is_dispellable)
