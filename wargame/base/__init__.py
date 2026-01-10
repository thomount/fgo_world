"""
基础概念模块 - 定义角色、Buff、技能等基础类
"""

from .enums import Rarity, Direction, TriggerTiming, TargetType
from .area import Area
from .buff import Buff, StatsBuff, PassiveBuff
from .skill import Skill, BasicAttack, ActiveSkill, PassiveSkill
from .character import Character
from .skill_effects import SkillValidator, DamageCalculator, HealCalculator
from .control_buffs import (
    StunBuff, SilenceBuff, DisarmBuff, RootBuff, FearBuff, PhaseWalkBuff
)

__all__ = [
    'Rarity', 'Direction', 'TriggerTiming', 'TargetType',
    'Area',
    'Buff', 'StatsBuff', 'PassiveBuff',
    'Skill', 'BasicAttack', 'ActiveSkill', 'PassiveSkill',
    'Character',
    'SkillValidator', 'DamageCalculator', 'HealCalculator',
    'StunBuff', 'SilenceBuff', 'DisarmBuff', 'RootBuff', 'FearBuff', 'PhaseWalkBuff'
]
