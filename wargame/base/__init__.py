"""
基础概念模块 - 定义角色、Buff、技能等基础类
"""

from .enums import Rarity, Direction, TriggerTiming, TargetType, BuffTiming
from .area import Area
from .buff import Buff, StatsBuff, PassiveBuff, OrbBuff
from .skill import Skill, BasicAttack, ActiveSkill, PassiveSkill
from .character import Character
from .skill_effects import SkillValidator, DamageCalculator, HealCalculator
from .control_buffs import (
    StunBuff, SilenceBuff, DisarmBuff, RootBuff, FearBuff, PhaseWalkBuff
)
from .special_buffs import (
    BleedBuff, PoisonBuff, GritBuff, InvincibleBuff, ArmorPierceBuff, StealthBuff,
    DamageOverTimeBuff, DamageOverTimePassiveSkill,
    GritPassiveSkill, InvinciblePassiveSkill, ArmorPiercePassiveSkill, StealthPassiveSkill
)
from .utils import pos_to_direction, get_circle_positions, manhattan_distance

__all__ = [
    'Rarity', 'Direction', 'TriggerTiming', 'TargetType', 'BuffTiming',
    'Area',
    'Buff', 'StatsBuff', 'PassiveBuff', 'OrbBuff',
    'Skill', 'BasicAttack', 'ActiveSkill', 'PassiveSkill',
    'Character',
    'SkillValidator', 'DamageCalculator', 'HealCalculator',
    'StunBuff', 'SilenceBuff', 'DisarmBuff', 'RootBuff', 'FearBuff', 'PhaseWalkBuff',
    'BleedBuff', 'PoisonBuff', 'GritBuff', 'InvincibleBuff', 'ArmorPierceBuff', 'StealthBuff',
    'DamageOverTimeBuff', 'DamageOverTimePassiveSkill',
    'GritPassiveSkill', 'InvinciblePassiveSkill', 'ArmorPiercePassiveSkill', 'StealthPassiveSkill'
]
