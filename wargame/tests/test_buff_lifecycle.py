"""
Buff生命周期测试 - 检查Buff的添加、更新、消失和触发
"""

import unittest
from wargame.base import Character, Rarity, Buff, StatsBuff, PassiveBuff, Skill, TriggerTiming, BuffTiming
from wargame.engine.game import Game, Faction


def create_test_character(name: str = "测试角色", **stat_overrides) -> Character:
    """创建测试角色"""
    char = Character(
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
    
    # 应用属性覆盖
    for stat, value in stat_overrides.items():
        char.base_stats[stat] = value
    
    return char


class TestBuffLifecycle(unittest.TestCase):
    """Buff生命周期测试"""
    
    def setUp(self):
        """设置测试"""
        self.game = Game()
        
        # 创建阵营
        self.faction1 = Faction('faction1', [])
        self.faction2 = Faction('faction2', [])
        self.faction1.enemy_factions = [self.faction2.id]
        self.faction2.enemy_factions = [self.faction1.id]
        
        # 创建角色
        self.char = create_test_character("角色1")
        self.char.faction = self.faction1
        
        self.enemy = create_test_character("角色2")
        self.enemy.faction = self.faction2
    
    def test_buff_add(self):
        """测试Buff添加"""
        # 初始状态：没有Buff
        self.assertEqual(len(self.char.buffs), 0)
        
        # 添加Buff
        buff = StatsBuff(stats={'ATK': 5})
        self.game.give_buff("攻击提升", self.char, 2, buff)
        
        # 验证Buff已添加
        self.assertEqual(len(self.char.buffs), 1)
        self.assertEqual(self.char.buffs[0].name, "攻击提升")
        self.assertEqual(self.char.buffs[0].duration, 2)
    
    def test_buff_update_duration_in_turn(self):
        """测试Buff在回合内更新持续时间"""
        # 开始阵营回合，这样give_buff会设置为InTurn
        faction = self.game.get_faction(self.char)
        if faction:
            self.game.start_faction_turn(faction)
        
        # 添加InTurn类型的Buff（回合内更新）
        buff = StatsBuff(stats={'ATK': 5}, timing=BuffTiming.InTurn)
        self.game.give_buff("回合内Buff", self.char, 2, buff)
        
        # 初始持续时间为2
        self.assertEqual(self.char.buffs[0].duration, 2)
        
        # 回合内更新
        self.char.update_buffs(BuffTiming.InTurn)
        
        # 持续时间应该减1变为1
        self.assertEqual(len(self.char.buffs), 1)
        self.assertEqual(self.char.buffs[0].duration, 1)
    
    def test_buff_update_duration_out_turn(self):
        """测试Buff在回合外更新持续时间"""
        # 添加OutTurn类型的Buff（回合外更新）
        buff = StatsBuff(stats={'ATK': 5}, timing=BuffTiming.OutTurn)
        self.game.give_buff("回合外Buff", self.char, 2, buff)
        
        # 初始持续时间为2
        self.assertEqual(self.char.buffs[0].duration, 2)
        
        # 回合内更新（不会更新）
        self.char.update_buffs(BuffTiming.InTurn)
        self.assertEqual(self.char.buffs[0].duration, 2)
        
        # 回合外更新（会更新）
        self.char.update_buffs(BuffTiming.OutTurn)
        self.assertEqual(len(self.char.buffs), 1)
        self.assertEqual(self.char.buffs[0].duration, 1)
    
    def test_buff_disappear_when_duration_ends(self):
        """测试Buff持续时间结束时消失"""
        # 添加持续时间为1的Buff
        buff = StatsBuff(stats={'ATK': 5}, timing=BuffTiming.OutTurn)
        self.game.give_buff("临时Buff", self.char, 1, buff)
        
        # 初始：1个Buff
        self.assertEqual(len(self.char.buffs), 1)
        
        # 更新一次：持续时间为1->0，Buff应该消失
        self.char.update_buffs(BuffTiming.OutTurn)
        
        # 验证Buff已消失
        self.assertEqual(len(self.char.buffs), 0)
    
    def test_permanent_buff_does_not_disappear(self):
        """测试永久Buff不会消失"""
        # 创建被动技能
        class TestPassiveSkill(Skill.PassiveSkill):
            def __init__(self, owner):
                super().__init__(
                    name="测试被动",
                    owner=owner,
                    timing=TriggerTiming.TurnStart,
                    description="永久效果"
                )
            
            def check_trigger(self, game, timing: TriggerTiming, **kwargs) -> bool:
                return False  # 不自动触发
            
            def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
                pass
        
        # 添加永久Buff
        passive_skill = TestPassiveSkill(self.char)
        buff = PassiveBuff(
            passive_skill=passive_skill,
            name="永久Buff",
            is_permanent=True,
            timing=BuffTiming.OutTurn
        )
        self.game.give_buff("永久Buff", self.char, 1, buff)
        
        # 更新多次
        for _ in range(5):
            self.char.update_buffs(BuffTiming.OutTurn)
        
        # 永久Buff应该还在
        self.assertEqual(len(self.char.buffs), 1)
        self.assertEqual(self.char.buffs[0].duration, 1)
    
    def test_passive_buff_trigger(self):
        """测试被动Buff触发"""
        # 创建被动技能
        class TestPassiveSkill(Skill.PassiveSkill):
            def __init__(self, owner):
                super().__init__(
                    name="测试被动",
                    owner=owner,
                    timing=TriggerTiming.AfterDamaged,
                    description="受到伤害后触发"
                )
                self.trigger_count = 0
            
            def check_trigger(self, game, timing: TriggerTiming, **kwargs) -> bool:
                return timing == TriggerTiming.AfterDamaged
            
            def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
                self.trigger_count += 1
        
        # 创建被动Buff
        passive_skill = TestPassiveSkill(self.char)
        passive_buff = PassiveBuff(
            passive_skill=passive_skill,
            name="被动效果",
            timing=BuffTiming.OutTurn
        )
        self.game.give_buff("被动Buff", self.char, 10, passive_buff)
        
        # 初始：触发计数为0
        self.assertEqual(passive_skill.trigger_count, 0)
        
        # 触发AfterDamaged时机
        self.game._trigger_timing(self.char, TriggerTiming.AfterDamaged)
        
        # 验证被动技能已触发
        self.assertEqual(passive_skill.trigger_count, 1)
    
    def test_multiple_buffs(self):
        """测试多个Buff的管理"""
        # 添加多个Buff
        buff1 = StatsBuff(stats={'ATK': 5}, timing=BuffTiming.OutTurn)
        buff2 = StatsBuff(stats={'DEF': 3}, timing=BuffTiming.OutTurn)
        buff3 = StatsBuff(stats={'SPD': 2}, timing=BuffTiming.InTurn)
        
        self.game.give_buff("攻击提升", self.char, 2, buff1)
        self.game.give_buff("防御提升", self.char, 2, buff2)  # 改为2，原来是3
        self.game.give_buff("速度提升", self.char, 1, buff3)
        
        # 初始：3个Buff
        self.assertEqual(len(self.char.buffs), 3)
        
        # 回合内更新：只更新buff3
        self.char.update_buffs(BuffTiming.InTurn)
        self.assertEqual(len(self.char.buffs), 2)  # buff3消失了
        
        # 回合外更新：更新buff1和buff2，持续时间都减1（都变成1）
        self.char.update_buffs(BuffTiming.OutTurn)
        self.assertEqual(len(self.char.buffs), 2)  # 两个都还在，都变成1
        
        # 再更新一次：都变成0，都消失
        self.char.update_buffs(BuffTiming.OutTurn)
        self.assertEqual(len(self.char.buffs), 0)  # 所有Buff都消失了
    
    def test_buff_stat_modification(self):
        """测试Buff的属性修改"""
        # 初始攻击力
        initial_atk = self.char.get_stat('ATK')
        
        # 添加攻击提升Buff
        buff = StatsBuff(stats={'ATK': 10})
        self.char.add_buff(buff)
        
        # 验证攻击力已增加
        new_atk = self.char.get_stat('ATK')
        self.assertEqual(new_atk, initial_atk + 10)
    
    def test_buff_removal(self):
        """测试驱散Buff"""
        # 添加多个Buff
        buff1 = StatsBuff(stats={'ATK': 5}, is_beneficial=True, is_dispellable=True)
        buff2 = StatsBuff(stats={'DEF': 3}, is_beneficial=False, is_dispellable=True)
        buff3 = StatsBuff(stats={'SPD': 2}, is_beneficial=True, is_dispellable=False)
        
        self.char.add_buff(buff1)
        self.char.add_buff(buff2)
        self.char.add_buff(buff3)
        
        # 初始：3个Buff
        self.assertEqual(len(self.char.buffs), 3)
        
        # 驱散1个增益Buff
        self.game.remove_buff(self.char, count=1, beneficial=True)
        self.assertEqual(len(self.char.buffs), 2)
        
        # 驱散1个减益Buff
        self.game.remove_buff(self.char, count=1, beneficial=False)
        self.assertEqual(len(self.char.buffs), 1)
        
        # 验证不可驱散的Buff仍然存在
        self.assertEqual(self.char.buffs[0], buff3)


class TestBuffIntegration(unittest.TestCase):
    """Buff集成测试 - 模拟战斗场景"""
    
    def setUp(self):
        """设置测试"""
        self.game = Game()
        
        # 创建阵营和角色
        self.faction1 = Faction('faction1', [])
        self.faction2 = Faction('faction2', [])
        self.faction1.enemy_factions = [self.faction2.id]
        self.faction2.enemy_factions = [self.faction1.id]
        
        self.player = create_test_character("玩家")
        self.player.faction = self.faction1
        
        self.enemy = create_test_character("敌人")
        self.enemy.faction = self.faction2
    
    def test_turn_start_buff_update(self):
        """测试回合开始时Buff更新"""
        # 添加2回合的Buff
        buff = StatsBuff(stats={'ATK': 5}, timing=BuffTiming.InTurn)
        self.game.give_buff("临时攻击", self.player, 2, buff)
        
        # 回合1：Buff持续1回合
        self.player.update_buffs(BuffTiming.InTurn)
        self.assertEqual(len(self.player.buffs), 1)
        self.assertEqual(self.player.buffs[0].duration, 1)
        
        # 回合2：Buff持续0回合，应该消失
        self.player.update_buffs(BuffTiming.InTurn)
        self.assertEqual(len(self.player.buffs), 0)
    
    def test_turn_end_buff_update(self):
        """测试回合结束时Buff更新"""
        # 添加2回合的Buff
        buff = StatsBuff(stats={'ATK': 5}, timing=BuffTiming.OutTurn)
        self.game.give_buff("临时攻击", self.player, 2, buff)
        
        # 回合结束：Buff持续1回合
        self.player.update_buffs(BuffTiming.OutTurn)
        self.assertEqual(len(self.player.buffs), 1)
        self.assertEqual(self.player.buffs[0].duration, 1)
        
        # 再次结束：Buff持续0回合，应该消失
        self.player.update_buffs(BuffTiming.OutTurn)
        self.assertEqual(len(self.player.buffs), 0)


if __name__ == '__main__':
    unittest.main()
