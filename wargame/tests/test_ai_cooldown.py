"""
AI冷却和攻击次数限制测试
"""

import unittest
from wargame.engine.game import Game, Faction
from wargame.map.battle_map import BattleMap
from wargame.base.character import Character
from wargame.base.enums import Rarity, TargetType
from wargame.base.skill import ActiveSkill
from wargame.ai.simple_ai import SimpleAI


class TestAICooldown(unittest.TestCase):
    """测试AI的冷却和攻击次数检查"""
    
    def setUp(self):
        """设置测试环境"""
        # 创建地图和游戏
        self.battle_map = BattleMap(10, 10)
        self.game = Game(self.battle_map)
        
        # 创建阵营
        self.faction1 = Faction("阵营1", 1, is_player_controlled=False)
        self.faction2 = Faction("阵营2", 2, is_player_controlled=False)
        self.game.add_faction(self.faction1)
        self.game.add_faction(self.faction2)
        
        # 设置敌对关系
        self.faction1.enemy_factions.append(2)
        self.faction2.enemy_factions.append(1)
    
    def test_AI不会在一回合内多次攻击(self):
        """测试AI不会在一个回合内多次普通攻击"""
        # 创建角色
        char1 = Character(
            name="攻击者",
            id="attacker",
            rarity=Rarity.SR,
            base_stats={'HP': 100, 'ATK': 50, 'DEF': 10, 'SPD': 3, 'RNG': 1}
        )
        char2 = Character(
            name="目标",
            id="target",
            rarity=Rarity.SR,
            base_stats={'HP': 100, 'ATK': 10, 'DEF': 10, 'SPD': 3, 'RNG': 1}
        )
        
        # 添加到阵营
        self.faction1.add_character(char1)
        self.faction2.add_character(char2)
        
        # 放置角色（相邻位置）
        self.game.place_character(char1, 5, 5)
        self.game.place_character(char2, 6, 5)
        
        # 设置AI
        ai = SimpleAI(self.faction1)
        
        # 第一次决策应该攻击（has_attacked=False）
        action1 = ai.decide_action(self.game, char1)
        self.assertEqual(action1.action_type, 'attack')
        self.assertEqual(action1.params['target'], char2)
        
        # 手动设置has_attacked标志（模拟攻击后的状态）
        char1.has_attacked = True
        
        # 第二次决策不应该再攻击（因为has_attacked=True）
        action2 = ai.decide_action(self.game, char1)
        # 应该是移动或结束回合，不是攻击
        if action2 is not None:
            self.assertNotEqual(action2.action_type, 'attack', "AI在has_attacked=True时不应该尝试攻击")
    
    def test_AI检查技能冷却(self):
        """测试AI会检查技能冷却状态"""
        # 创建一个带冷却的测试技能
        class TestSkillWithCooldown(ActiveSkill):
            def __init__(self, owner):
                super().__init__("测试技能", owner, TargetType.EnemyInRange)
                self.tags = []  # 明确设置tags
            
            def cool_down_turn(self):
                return 2  # 2回合冷却
            
            def execute(self, game, target):
                pass  # 空实现
        
        # 创建角色
        char1 = Character(
            name="技能使用者",
            id="skill_user",
            rarity=Rarity.SR,
            base_stats={'HP': 100, 'ATK': 50, 'DEF': 10, 'SPD': 3, 'RNG': 2}
        )
        char2 = Character(
            name="目标",
            id="target2",
            rarity=Rarity.SR,
            base_stats={'HP': 100, 'ATK': 10, 'DEF': 10, 'SPD': 3, 'RNG': 1}
        )
        
        # 添加技能
        skill = TestSkillWithCooldown(char1)
        char1.skills = [skill]
        
        # 添加到阵营
        self.faction1.add_character(char1)
        self.faction2.add_character(char2)
        
        # 放置角色
        self.game.place_character(char1, 5, 5)
        self.game.place_character(char2, 6, 5)
        
        # 设置AI
        ai = SimpleAI(self.faction1)
        
        # 技能可用时，应该返回技能行动
        self.assertTrue(skill.is_available())
        action1 = ai.decide_action(self.game, char1)
        self.assertEqual(action1.action_type, 'skill')
        
        # 手动设置冷却
        skill.current_cooldown = 2
        
        # 技能冷却时，不应该返回技能行动
        self.assertFalse(skill.is_available())
        action2 = ai.decide_action(self.game, char1)
        # 应该尝试攻击或移动，而不是使用技能
        self.assertNotEqual(action2.action_type, 'skill', "AI不应该尝试使用冷却中的技能")
    
    def test_AI检查宝具冷却(self):
        """测试AI会检查宝具冷却状态"""
        # 创建一个带冷却的测试宝具
        class TestUltimateWithCooldown(ActiveSkill):
            def __init__(self, owner):
                super().__init__("测试宝具", owner, TargetType.EnemyInRange)
                self.tags = ['宝具']  # 明确设置tags
            
            def cool_down_turn(self):
                return 3  # 3回合冷却
            
            def execute(self, game, target):
                pass  # 空实现
        
        # 创建角色
        char1 = Character(
            name="宝具使用者",
            id="ultimate_user",
            rarity=Rarity.SSR,
            base_stats={'HP': 100, 'ATK': 50, 'DEF': 10, 'SPD': 3, 'RNG': 2}
        )
        char2 = Character(
            name="目标",
            id="target3",
            rarity=Rarity.SR,
            base_stats={'HP': 100, 'ATK': 10, 'DEF': 10, 'SPD': 3, 'RNG': 1}
        )
        
        # 添加宝具
        ultimate = TestUltimateWithCooldown(char1)
        char1.ultimate_skills = [ultimate]
        
        # 添加到阵营
        self.faction1.add_character(char1)
        self.faction2.add_character(char2)
        
        # 放置角色
        self.game.place_character(char1, 5, 5)
        self.game.place_character(char2, 6, 5)
        
        # 设置AI
        ai = SimpleAI(self.faction1)
        
        # 宝具可用时，应该返回宝具行动
        self.assertTrue(ultimate.is_available())
        action1 = ai.decide_action(self.game, char1)
        self.assertEqual(action1.action_type, 'ultimate')
        
        # 手动设置冷却
        ultimate.current_cooldown = 3
        
        # 宝具冷却时，不应该返回宝具行动
        self.assertFalse(ultimate.is_available())
        action2 = ai.decide_action(self.game, char1)
        # 应该尝试攻击或移动，而不是使用宝具
        self.assertNotEqual(action2.action_type, 'ultimate', "AI不应该尝试使用冷却中的宝具")


if __name__ == '__main__':
    unittest.main()
