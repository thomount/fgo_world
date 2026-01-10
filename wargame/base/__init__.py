"""
基础概念模块 - 定义角色、Buff、技能等基础类
"""

from .enums import Rarity, Direction, TriggerTiming, TargetType
from .area import Area
from .buff import Buff, StatsBuff, PassiveBuff
from .skill import Skill, BasicAttack, ActiveSkill, PassiveSkill
from .character import Character

__all__ = [
    'Rarity', 'Direction', 'TriggerTiming', 'TargetType',
    'Area',
    'Buff', 'StatsBuff', 'PassiveBuff',
    'Skill', 'BasicAttack', 'ActiveSkill', 'PassiveSkill',
    'Character'
]
