"""
测试技能系统扩展功能
"""
import unittest
from wargame.engine.game import Game, Faction
from wargame.base.character import Character
from wargame.base.enums import Rarity, Direction, TriggerTiming
from wargame.base.skill import ActiveSkill
from wargame.base.skill_effects import SkillValidator, DamageCalculator, HealCalculator
from wargame.base.control_buffs import (
    StunBuff, SilenceBuff, DisarmBuff, RootBuff, PhaseWalkBuff
)
from wargame.map.battle_map import BattleMap


def create_test_character(name, id=None, hp=100, atk=50, def_=30, spd=5):
    """创建测试角色"""
    if id is None:
        id = name
    
    char = Character(
        name=name,
        id=id,
        rarity=Rarity.SSR,
        base_stats={
            'HP': hp,
            'ATK': atk,
            'DEF': def_,
            'MAG': 40,
            'RES': 25,
            'SPD': spd,
            'LUK': 20,
            'SKL': 35,
            'RNG': 1
        }
    )
    return char


class SimpleSkill(ActiveSkill):
    """简单测试技能"""
    def __init__(self, name, owner, cooldown=2):
        super().__init__(name, owner)
        self._cooldown = cooldown
    
    def cool_down_turn(self):
        return self._cooldown
    
    def execute(self, game, target):
        pass


class TestActionFlags(unittest.TestCase):
    """测试行动控制标志"""
    
    def test_reset_action_flags(self):
        """测试重置行动标志"""
        char = create_test_character("测试角色")
        
        # 修改所有flag
        char.can_act = False
        char.can_move = False
        char.can_use_skills = False
        
        # 重置
        char.reset_action_flags()
        
        self.assertEqual(char.can_act, True)
        self.assertEqual(char.can_move, True)
        self.assertEqual(char.can_use_skills, True)
    
    def test_reset_turn_state_resets_flags(self):
        """测试回合状态重置也会重置行动标志"""
        char = create_test_character("测试角色")
        
        char.can_act = False
        char.can_use_skills = False
        
        char.reset_turn_state()
        
        self.assertEqual(char.can_act, True)
        self.assertEqual(char.can_use_skills, True)


class TestSkillValidator(unittest.TestCase):
    """测试技能验证器"""
    
    def test_can_use_skill_basic(self):
        """测试基础技能使用检查"""
        char = create_test_character("测试角色")
        game = Game()
        
        skill = SimpleSkill("测试技能", char, cooldown=2)
        
        validator = SkillValidator()
        
        # 初始状态可以使用
        can_use, reason = validator.can_use_skill(char, skill, game)
        self.assertEqual(can_use, True)
        
        # 使用技能后进入冷却
        skill.use()
        self.assertEqual(skill.current_cooldown, 2)
        can_use, reason = validator.can_use_skill(char, skill, game)
        self.assertEqual(can_use, False)
    
    def test_can_use_skill_on_cooldown(self):
        """测试技能冷却中"""
        char = create_test_character("测试角色")
        game = Game()
        
        skill = SimpleSkill("测试技能", char, cooldown=2)
        
        validator = SkillValidator()
        
        # 使用技能
        skill.use()
        can_use, _ = validator.can_use_skill(char, skill, game)
        self.assertEqual(can_use, False)
        
        # 冷却1回合
        skill.update_cooldown()
        self.assertEqual(skill.current_cooldown, 1)
        can_use, _ = validator.can_use_skill(char, skill, game)
        self.assertEqual(can_use, False)
        
        # 冷却完成
        skill.update_cooldown()
        self.assertEqual(skill.current_cooldown, 0)
        can_use, _ = validator.can_use_skill(char, skill, game)
        self.assertEqual(can_use, True)
    
    def test_can_use_skill_silenced(self):
        """测试被沉默时无法使用技能"""
        char = create_test_character("测试角色")
        game = Game()

        char.can_use_skills = False

        skill = SimpleSkill("测试技能", char, cooldown=2)
        
        validator = SkillValidator()
        
        # 被沉默时无法使用技能
        can_use, _ = validator.can_use_skill(char, skill, game)
        self.assertEqual(can_use, False)
        
        # 恢复后可以使用
        char.can_use_skills = True
        can_use, _ = validator.can_use_skill(char, skill, game)
        self.assertEqual(can_use, True)
    
    def test_can_use_basic_attack(self):
        """测试普攻使用检查"""
        char = create_test_character("测试角色")
        
        validator = SkillValidator()
        can_use, _ = validator.can_use_basic_attack(char)
        self.assertEqual(can_use, True)
    
    def test_can_use_basic_attack_disarmed(self):
        """测试被缴械时无法普攻"""
        char = create_test_character("测试角色")
        
        char.can_use_basic_attack = False
        
        validator = SkillValidator()
        can_use, _ = validator.can_use_basic_attack(char)
        self.assertEqual(can_use, False)


class TestDamageCalculator(unittest.TestCase):
    """测试伤害计算"""
    
    def test_calculate_damage_basic(self):
        """测试基础伤害计算"""
        calculator = DamageCalculator()
        
        # (50 - 30) * 1.0 = 20
        damage = calculator.calculate_damage(
            attacker_atk=50,
            defender_def=30,
            damage_reduction=0.0
        )
        self.assertEqual(damage, 20)
    
    def test_calculate_damage_with_reduction(self):
        """测试带减免的伤害计算"""
        calculator = DamageCalculator()
        
        # (50 - 30) * (1 - 0.5) = 10
        damage = calculator.calculate_damage(
            attacker_atk=50,
            defender_def=30,
            damage_reduction=0.5
        )
        self.assertEqual(damage, 10)
    
    def test_calculate_damage_minimum(self):
        """测试最小伤害"""
        calculator = DamageCalculator()
        
        # (30 - 50) < 0，应该为1
        damage = calculator.calculate_damage(
            attacker_atk=30,
            defender_def=50,
            damage_reduction=0.0
        )
        self.assertEqual(damage, 1)
    
    def test_calculate_skill_damage(self):
        """测试技能伤害计算"""
        calculator = DamageCalculator()
        
        # 创建角色用于技能伤害计算
        attacker = create_test_character("攻击者", atk=50)
        defender = create_test_character("防御者", def_=30)
        
        # (50 * 2.0 + 10) - 30 = 110 - 30 = 80
        damage = calculator.calculate_skill_damage(
            caster=attacker,
            target=defender,
            base_multiplier=2.0,
            fixed_damage=10
        )
        self.assertEqual(damage, 80)


class TestHealCalculator(unittest.TestCase):
    """测试治疗计算"""
    
    def test_calculate_heal(self):
        """测试基础治疗计算"""
        calculator = HealCalculator()
        
        # 创建角色用于治疗计算
        healer = create_test_character("治疗者", atk=50)
        target = create_test_character("目标")
        
        # 40 (MAG) * 1.5 + 20 = 80
        heal = calculator.calculate_heal(
            healer=healer,
            target=target,
            base_multiplier=1.5,
            fixed_heal=20,
            use_stat='MAG'
        )
        self.assertEqual(heal, 80)


class TestControlBuffs(unittest.TestCase):
    """测试控制效果Buff"""
    
    def test_stun_buff(self):
        """测试眩晕Buff"""
        game = Game()
        char = create_test_character("测试角色")
        
        # 重置flag
        char.reset_action_flags()
        
        # 添加眩晕
        stun = StunBuff(duration=1)
        char.add_buff(stun)
        
        # 触发回合开始（使用PassiveBuff的trigger方法）
        stun.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 验证所有行动都被禁用
        self.assertEqual(char.can_act, False)
        self.assertEqual(char.can_move, False)
        self.assertEqual(char.can_use_basic_attack, False)
        self.assertEqual(char.can_use_skills, False)
        self.assertEqual(char.can_use_ultimate, False)
    
    def test_silence_buff(self):
        """测试沉默Buff"""
        game = Game()
        char = create_test_character("测试角色")
        
        char.reset_action_flags()
        
        silence = SilenceBuff(duration=1)
        char.add_buff(silence)
        silence.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 只禁用技能
        self.assertEqual(char.can_act, True)
        self.assertEqual(char.can_move, True)
        self.assertEqual(char.can_use_basic_attack, True)
        self.assertEqual(char.can_use_skills, False)
        self.assertEqual(char.can_use_ultimate, False)
    
    def test_disarm_buff(self):
        """测试缴械Buff"""
        game = Game()
        char = create_test_character("测试角色")
        
        char.reset_action_flags()
        
        disarm = DisarmBuff(duration=1)
        char.add_buff(disarm)
        disarm.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 禁用普攻和终极技能
        self.assertEqual(char.can_act, True)
        self.assertEqual(char.can_move, True)
        self.assertEqual(char.can_use_basic_attack, False)
        self.assertEqual(char.can_use_skills, True)
        self.assertEqual(char.can_use_ultimate, False)
    
    def test_root_buff(self):
        """测试定身Buff"""
        game = Game()
        char = create_test_character("测试角色")
        
        char.reset_action_flags()
        
        root = RootBuff(duration=1)
        char.add_buff(root)
        root.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 只禁用移动
        self.assertEqual(char.can_act, True)
        self.assertEqual(char.can_move, False)
        self.assertEqual(char.can_use_basic_attack, True)
        self.assertEqual(char.can_use_skills, True)
        self.assertEqual(char.can_use_ultimate, True)
    
    def test_phase_walk_buff(self):
        """测试穿行Buff"""
        game = Game()
        char = create_test_character("测试角色")
        
        char.reset_action_flags()
        
        phase_walk = PhaseWalkBuff(duration=1)
        char.add_buff(phase_walk)
        phase_walk.trigger(game, TriggerTiming.TurnStart, owner=char)
        
        # 启用无视地形
        self.assertEqual(char.ignore_terrain, True)


class TestDisplacementEffects(unittest.TestCase):
    """测试位移效果"""
    
    def test_teleport_character(self):
        """测试瞬移角色"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char = create_test_character("测试角色")
        game.place_character(char, 5, 5)
        
        # 瞬移到新位置
        result = game.teleport_character(char, 8, 8)
        
        self.assertEqual(result, True)
        self.assertEqual(game.get_character_position(char), (8, 8))
    
    def test_teleport_occupied(self):
        """测试瞬移到被占据的位置"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char1 = create_test_character("角色1")
        char2 = create_test_character("角色2")
        
        game.place_character(char1, 5, 5)
        game.place_character(char2, 8, 8)
        
        # 无法瞬移到已占据位置
        result = game.teleport_character(char1, 8, 8)
        
        self.assertEqual(result, False)
        self.assertEqual(game.get_character_position(char1), (5, 5))
    
    def test_push_character(self):
        """测试推动角色"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char = create_test_character("测试角色")
        game.place_character(char, 5, 5)
        
        # 向右推动2格
        final_pos = game.push_character(char, Direction.Right, 2)
        
        self.assertEqual(final_pos, (7, 5))
        self.assertEqual(game.get_character_position(char), (7, 5))
    
    def test_push_character_blocked(self):
        """测试推动遇到障碍"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char1 = create_test_character("角色1")
        char2 = create_test_character("角色2")
        
        game.place_character(char1, 5, 5)
        game.place_character(char2, 7, 5)  # 阻挡位置
        
        # 向右推动3格，但会被char2阻挡
        final_pos = game.push_character(char1, Direction.Right, 3)
        
        # 应该停在(6,5)，char2前面
        self.assertEqual(final_pos, (6, 5))
        self.assertEqual(game.get_character_position(char1), (6, 5))
    
    def test_swap_positions(self):
        """测试交换位置"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char1 = create_test_character("角色1")
        char2 = create_test_character("角色2")
        
        game.place_character(char1, 5, 5)
        game.place_character(char2, 8, 8)
        
        # 交换位置
        result = game.swap_positions(char1, char2)
        
        self.assertEqual(result, True)
        self.assertEqual(game.get_character_position(char1), (8, 8))
        self.assertEqual(game.get_character_position(char2), (5, 5))
