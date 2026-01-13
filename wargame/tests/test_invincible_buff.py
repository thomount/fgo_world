"""
无敌效果测试 - 验证无敌 Buff 在战斗中的正确行为
"""

import unittest
from wargame.base import Character, Rarity, InvincibleBuff, BuffTiming
from wargame.engine.game import Game, Faction


def create_test_character(name: str = "测试角色") -> Character:
    """创建测试角色"""
    return Character(
        name=name,
        id=f"test_{name}",
        rarity=Rarity.N,
        base_stats={
            'HP': 100,
            'ATK': 10,
            'DEF': 3,
            'SPD': 4,
            'RNG': 1
        }
    )


class TestInvincibleBuff(unittest.TestCase):
    """无敌效果测试"""
    
    def setUp(self):
        """设置测试"""
        self.game = Game()
        self.faction1 = Faction('faction1', [])
        self.faction2 = Faction('faction2', [])
        self.faction1.enemy_factions = [self.faction2.id]
        self.faction2.enemy_factions = [self.faction1.id]
        self.game.factions = [self.faction1, self.faction2]
        
        self.player = create_test_character("玩家")
        self.player.faction = self.faction1
        self.faction1.characters = [self.player]
        
        self.enemy = create_test_character("敌人")
        self.enemy.faction = self.faction2
        self.faction2.characters = [self.enemy]
    
    def test_invincible_buff_timing(self):
        """测试无敌 Buff 使用 OutTurn 时机"""
        self.game.start_battle()
        buff = InvincibleBuff()
        self.game.give_buff("无敌", self.player, 1, buff)
        
        invincible_buffs = [b for b in self.player.buffs if b.name == "无敌"]
        self.assertEqual(len(invincible_buffs), 1)
        self.assertEqual(invincible_buffs[0].timing, BuffTiming.OutTurn)
    
    def test_invincible_blocks_damage(self):
        """测试无敌效果阻止伤害"""
        self.game.start_battle()
        initial_hp = self.player.current_hp
        
        buff = InvincibleBuff()
        self.game.give_buff("无敌", self.player, 1, buff)
        self.game.make_attack(self.enemy, self.player, 10)
        
        self.assertEqual(self.player.current_hp, initial_hp)
    
    def test_invincible_lasts_through_opponent_turn(self):
        """测试无敌效果在对方回合中持续"""
        self.game.start_battle()
        buff = InvincibleBuff(duration=1)
        self.game.give_buff("无敌", self.player, 1, buff)
        
        self.enemy.update_buffs(BuffTiming.InTurn)
        initial_hp = self.player.current_hp
        self.game.make_attack(self.enemy, self.player, 10)
        
        self.assertEqual(self.player.current_hp, initial_hp)
    
    def test_invincible_expires_after_opponent_turn_ends(self):
        """测试无敌在对方回合结束后消失"""
        self.game.start_battle()
        buff = InvincibleBuff(duration=1)
        self.game.give_buff("无敌", self.player, 1, buff)
        
        self.player.update_buffs(BuffTiming.OutTurn)
        invincible_buffs = [b for b in self.player.buffs if b.name == "无敌"]
        self.assertEqual(len(invincible_buffs), 0)
        
        initial_hp = self.player.current_hp
        self.game.make_attack(self.enemy, self.player, 10)
        self.assertLess(self.player.current_hp, initial_hp)


if __name__ == '__main__':
    unittest.main()
