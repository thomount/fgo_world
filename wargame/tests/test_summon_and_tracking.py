"""测试召唤物系统和行为追踪系统"""
import unittest
from wargame.engine.game import Game, Faction
from wargame.base.character import Character
from wargame.base.enums import Rarity, TriggerTiming
from wargame.base.skill import PassiveSkill


class TestSummonSystem(unittest.TestCase):
    """测试召唤物系统"""
    
    def test_summon_basic(self):
        """测试基本召唤功能"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        # 创建召唤者
        summoner = Character("召唤者", "summoner_001", Rarity.SR,
                           base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        faction.add_character(summoner)
        game.place_character(summoner, 5, 5)
        
        # 创建召唤物
        summon = Character("召唤物", "summon_001", Rarity.N,
                          base_stats={'HP': 50, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        
        # 召唤
        result = game.summon_character(summoner, summon, 6, 5, duration=3, max_distance=5)
        
        self.assertTrue(result)
        self.assertTrue(summon.is_summon)
        self.assertIs(summon.summoner, summoner)
        self.assertEqual(summon.summon_duration, 3)
        self.assertEqual(summon.max_distance_from_summoner, 5)
        self.assertIn(summon, summoner.summons)
        self.assertIn(summon, faction.characters)
        self.assertIs(game.get_character_at(6, 5), summon)
    
    def test_summon_duration_countdown(self):
        """测试召唤物持续时间倒计时"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        summoner = Character("召唤者", "summoner_001", Rarity.SR,
                           base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        faction.add_character(summoner)
        game.place_character(summoner, 5, 5)
        
        summon = Character("召唤物", "summon_001", Rarity.N,
                          base_stats={'HP': 50, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        
        game.summon_character(summoner, summon, 6, 5, duration=2)
        
        # 第一次更新
        game.update_summons(summoner)
        self.assertEqual(summon.summon_duration, 1)
        self.assertTrue(summon.is_alive)
        
        # 第二次更新，应该被移除
        game.update_summons(summoner)
        self.assertFalse(summon.is_alive)
        self.assertNotIn(summon, summoner.summons)
        self.assertIsNone(game.get_character_at(6, 5))
    
    def test_summon_distance_limit(self):
        """测试召唤物距离限制"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        summoner = Character("召唤者", "summoner_001", Rarity.SR,
                           base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        faction.add_character(summoner)
        game.place_character(summoner, 5, 5)
        
        summon = Character("召唤物", "summon_001", Rarity.N,
                          base_stats={'HP': 50, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        
        # 召唤在距离限制内
        game.summon_character(summoner, summon, 6, 5, max_distance=3)
        
        # 移动召唤物超出距离
        game.move_character(summon, 10, 5)
        
        # 更新应该移除召唤物
        game.update_summons(summoner)
        self.assertFalse(summon.is_alive)
        self.assertNotIn(summon, summoner.summons)
    
    def test_summon_permanent(self):
        """测试永久召唤物（无持续时间和距离限制）"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        summoner = Character("召唤者", "summoner_001", Rarity.SR,
                           base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        faction.add_character(summoner)
        game.place_character(summoner, 5, 5)
        
        summon = Character("召唤物", "summon_001", Rarity.N,
                          base_stats={'HP': 50, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        
        # 永久召唤（duration和max_distance都为None）
        game.summon_character(summoner, summon, 6, 5)
        
        # 多次更新
        for _ in range(5):
            game.update_summons(summoner)
        
        # 应该仍然存活
        self.assertTrue(summon.is_alive)
        self.assertIn(summon, summoner.summons)
    
    def test_summon_occupied_position(self):
        """测试召唤到被占用的位置"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        summoner = Character("召唤者", "summoner_001", Rarity.SR,
                           base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        blocker = Character("阻挡者", "blocker_001", Rarity.N,
                          base_stats={'HP': 50, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        faction.add_character(summoner)
        faction.add_character(blocker)
        game.place_character(summoner, 5, 5)
        game.place_character(blocker, 6, 5)
        
        summon = Character("召唤物", "summon_001", Rarity.N,
                          base_stats={'HP': 50, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        
        # 尝试召唤到被占用的位置
        result = game.summon_character(summoner, summon, 6, 5)
        
        self.assertFalse(result)
        self.assertNotIn(summon, faction.characters)


class TestActionTracking(unittest.TestCase):
    """测试行为追踪系统"""
    
    def test_basic_attack_tracking(self):
        """测试普攻行为追踪"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        attacker = Character("攻击者", "attacker_001", Rarity.SR,
                           base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        target = Character("目标", "target_001", Rarity.N,
                         base_stats={'HP': 100, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        faction.add_character(attacker)
        faction.add_character(target)
        game.place_character(attacker, 5, 5)
        game.place_character(target, 6, 5)
        
        # 初始状态
        self.assertFalse(attacker.turn_actions['used_basic_attack'])
        
        # 进行攻击
        game.make_attack(attacker, target, 10)
        
        # 检查追踪
        self.assertTrue(attacker.turn_actions['used_basic_attack'])
    
    def test_move_tracking(self):
        """测试移动行为追踪"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        character = Character("角色", "char_001", Rarity.SR,
                            base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        faction.add_character(character)
        game.place_character(character, 5, 5)
        
        # 初始状态
        self.assertFalse(character.turn_actions['moved'])
        
        # 移动
        game.move_character(character, 6, 6)
        
        # 检查追踪
        self.assertTrue(character.turn_actions['moved'])
    
    def test_turn_reset(self):
        """测试回合重置清空行为追踪"""
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        character = Character("角色", "char_001", Rarity.SR,
                            base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        faction.add_character(character)
        game.place_character(character, 5, 5)
        
        # 执行一些行为
        game.move_character(character, 6, 6)
        target = Character("目标", "target_001", Rarity.N,
                         base_stats={'HP': 100, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        faction.add_character(target)
        game.place_character(target, 7, 6)
        game.make_attack(character, target, 10)
        
        self.assertTrue(character.turn_actions['moved'])
        self.assertTrue(character.turn_actions['used_basic_attack'])
        
        # 重置回合
        character.reset_turn_state()
        
        # 检查已清空
        self.assertFalse(character.turn_actions['moved'])
        self.assertFalse(character.turn_actions['used_basic_attack'])
        self.assertFalse(character.turn_actions['used_skills'])
        self.assertFalse(character.turn_actions['used_ultimate'])
    
    def test_skill_tracking_by_passive(self):
        """测试通过被动技能检测技能使用（模拟忍者隐身）"""
        from wargame.base.buff import PassiveBuff
        
        game = Game()
        faction = Faction("测试", 1)
        game.add_faction(faction)
        
        # 创建带检测被动的角色
        character = Character("角色", "char_001", Rarity.SR,
                            base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
        
        # 模拟隐身被动：回合结束时检查是否有行动
        class StealthPassive(PassiveSkill):
            def __init__(self, owner):
                super().__init__("隐身", owner, TriggerTiming.TurnEnd)
            
            def check_trigger(self, game, timing, **kwargs) -> bool:
                # 只有未行动才触发
                return (not self.owner.turn_actions['used_basic_attack'] and
                       not self.owner.turn_actions['used_skills'] and
                       not self.owner.turn_actions['used_ultimate'] and
                       not self.owner.turn_actions['moved'])
            
            def execute(self, game, timing, **kwargs) -> None:
                # 这里可以添加隐身buff
                self.triggered = True
        
        passive = StealthPassive(character)
        # 通过PassiveBuff添加被动技能
        buff = PassiveBuff(passive, "隐身Buff", character, duration=1, is_beneficial=True, is_permanent=True)
        character.add_buff(buff)
        
        faction.add_character(character)
        game.place_character(character, 5, 5)
        
        # 测试1：未行动，应该触发隐身
        passive.triggered = False
        game._trigger_timing(character, TriggerTiming.TurnEnd)
        self.assertTrue(passive.triggered)
        
        # 测试2：移动后，不应该触发
        character.reset_turn_state()
        passive.triggered = False
        game.move_character(character, 6, 6)
        game._trigger_timing(character, TriggerTiming.TurnEnd)
        self.assertFalse(passive.triggered)
        
        # 测试3：攻击后，不应该触发
        character.reset_turn_state()
        passive.triggered = False
        target = Character("目标", "target_001", Rarity.N,
                         base_stats={'HP': 100, 'ATK': 5, 'DEF': 1, 'SPD': 2, 'RNG': 1})
        faction.add_character(target)
        game.place_character(target, 7, 6)
        game.make_attack(character, target, 10)
        game._trigger_timing(character, TriggerTiming.TurnEnd)
        self.assertFalse(passive.triggered)
