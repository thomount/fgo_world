"""
技能效果库 - 提供标准化的技能效果计算和施法条件检查
"""

from typing import Optional, List, TYPE_CHECKING
from .area import Area

if TYPE_CHECKING:
    from .character import Character
    from .skill import ActiveSkill
    from ..engine.game import Game


class SkillValidator:
    """技能施法条件验证器"""
    
    @staticmethod
    def can_use_skill(
        character: 'Character',
        skill: 'ActiveSkill',
        game: 'Game'
    ) -> tuple[bool, str]:
        """
        检查角色是否可以使用技能
        
        Args:
            character: 施法者
            skill: 技能
            game: 游戏实例
        
        Returns:
            (是否可用, 原因说明)
        """
        # 检查角色是否存活
        if not character.is_alive:
            return False, "角色已死亡"
        
        # 检查是否可以行动
        if not character.can_act:
            return False, "角色无法行动"
        
        # 检查技能类型权限
        # 先检查是否为宝具技能
        is_ultimate = hasattr(character, 'ultimate_skills') and skill in character.ultimate_skills
        if is_ultimate:
            if not character.can_use_ultimate:
                return False, "角色无法使用宝具"
        # 否则检查是否为普通技能
        else:
            if not character.can_use_skills:
                return False, "角色无法使用主动技能"
        
        # 检查冷却时间
        if skill.current_cooldown > 0:
            return False, f"技能冷却中（剩余{skill.current_cooldown}回合）"
        
        return True, "可以使用"
    
    @staticmethod
    def can_use_basic_attack(character: 'Character') -> tuple[bool, str]:
        """
        检查角色是否可以使用普攻
        
        Args:
            character: 施法者
        
        Returns:
            (是否可用, 原因说明)
        """
        if not character.is_alive:
            return False, "角色已死亡"
        
        if not character.can_act:
            return False, "角色无法行动"
        
        if not character.can_use_basic_attack:
            return False, "角色无法使用普攻"
        
        return True, "可以使用"
    
    @staticmethod
    def validate_target_in_range(
        game: 'Game',
        caster: 'Character',
        target: 'Character',
        range_area: Area
    ) -> tuple[bool, str]:
        """
        验证目标是否在技能范围内
        
        Args:
            game: 游戏实例
            caster: 施法者
            target: 目标
            range_area: 范围区域
        
        Returns:
            (是否有效, 原因说明)
        """
        caster_pos = game.get_character_position(caster)
        target_pos = game.get_character_position(target)
        
        if not caster_pos or not target_pos:
            return False, "角色不在地图上"
        
        if not range_area.contains(caster_pos, target_pos):
            return False, "目标不在范围内"
        
        return True, "目标有效"
    
    @staticmethod
    def get_valid_targets(
        game: 'Game',
        caster: 'Character',
        range_area: Area,
        target_allies: bool = False,
        target_enemies: bool = True,
        target_self: bool = False,
        alive_only: bool = True
    ) -> List['Character']:
        """
        获取技能范围内的有效目标列表
        
        Args:
            game: 游戏实例
            caster: 施法者
            range_area: 范围区域
            target_allies: 是否可以选择友方
            target_enemies: 是否可以选择敌方
            target_self: 是否可以选择自己
            alive_only: 是否只选择存活角色
        
        Returns:
            有效目标列表
        """
        caster_pos = game.get_character_position(caster)
        if not caster_pos:
            return []
        
        # 获取范围内所有角色
        characters_in_range = game.get_characters_in_area(range_area, alive_only=alive_only)
        
        valid_targets = []
        for char in characters_in_range:
            # 检查是否是自己
            if char == caster:
                if target_self:
                    valid_targets.append(char)
                continue
            
            # 检查阵营关系
            if not caster.faction or not char.faction:
                continue
            
            is_ally = not caster.faction.is_enemy(char.faction)
            is_enemy = caster.faction.is_enemy(char.faction)
            
            if is_ally and target_allies:
                valid_targets.append(char)
            elif is_enemy and target_enemies:
                valid_targets.append(char)
        
        return valid_targets


class DamageCalculator:
    """伤害计算器"""
    
    @staticmethod
    def calculate_damage(
        attacker_atk: float,
        defender_def: float,
        damage_reduction: float = 0.0
    ) -> float:
        """
        计算伤害
        公式：伤害 = (攻击方攻击 - 防御方防御) * (1 - 伤害减免率)
        
        Args:
            attacker_atk: 攻击方攻击力
            defender_def: 防御方防御力
            damage_reduction: 伤害减免率 (0.0-1.0)
        
        Returns:
            最终伤害值（至少为1）
        """
        raw_damage = attacker_atk - defender_def
        raw_damage = max(1, raw_damage)  # 至少造成1点伤害
        
        final_damage = raw_damage * (1 - damage_reduction)
        final_damage = max(1, final_damage)  # 至少造成1点伤害
        
        return int(final_damage)
    
    @staticmethod
    def calculate_skill_damage(
        caster: 'Character',
        target: 'Character',
        base_multiplier: float,
        fixed_damage: float = 0.0,
        use_stat: str = 'ATK'
    ) -> float:
        """
        计算技能伤害
        
        Args:
            caster: 施法者
            target: 目标
            base_multiplier: 基础倍率
            fixed_damage: 固定伤害值
            use_stat: 使用的属性（ATK/MAG等）
        
        Returns:
            最终伤害值
        """
        # 计算攻击方攻击力 = 角色属性 * 倍率 + 固定值
        attacker_atk = caster.get_stat(use_stat) * base_multiplier + fixed_damage
        
        # 获取防御力（如果使用MAG则对应RES）
        if use_stat == 'MAG':
            defender_def = target.get_stat('RES')
        else:
            defender_def = target.get_stat('DEF')
        
        # TODO: 这里可以从target的buff中获取伤害减免率
        damage_reduction = 0.0
        
        return DamageCalculator.calculate_damage(attacker_atk, defender_def, damage_reduction)


class HealCalculator:
    """治疗计算器"""
    
    @staticmethod
    def calculate_heal(
        healer: 'Character',
        target: 'Character',
        base_multiplier: float,
        fixed_heal: float = 0.0,
        use_stat: str = 'MAG'
    ) -> float:
        """
        计算治疗量
        
        Args:
            healer: 治疗者
            target: 目标
            base_multiplier: 基础倍率
            fixed_heal: 固定治疗值
            use_stat: 使用的属性（MAG/ATK等）
        
        Returns:
            最终治疗量
        """
        # 治疗量 = 治疗者属性 * 倍率 + 固定值
        heal_amount = healer.get_stat(use_stat) * base_multiplier + fixed_heal
        
        # TODO: 这里可以从target的buff中获取治疗效果加成
        
        return int(max(1, heal_amount))
