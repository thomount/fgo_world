"""
基础枚举类型定义
"""

from enum import Enum


class Rarity(Enum):
    """稀有度"""
    N = 1
    R = 2
    SR = 3
    SSR = 4


class Direction(Enum):
    """方向"""
    Up = 0
    Down = 1
    Left = 2
    Right = 3


class TriggerTiming(Enum):
    """触发时机"""
    TurnStart = "turn_start"              # 回合开始时
    TurnEnd = "turn_end"                  # 回合结束时
    BeforeAttack = "before_attack"        # 发动攻击前
    BeforeAttacked = "before_attacked"    # 受到攻击时（造成伤害前）
    AfterDamaged = "after_damaged"        # 受到伤害后
    OnLethalDamage = "on_lethal_damage"   # 受到致命伤时（不一定会死亡）
    BeforeDeath = "before_death"          # 即将死亡时（确定会死亡）
    BeforeDamage = "before_damage"        # 受到伤害前（可修改伤害值）
    AfterDealDamage = "after_deal_damage" # 造成伤害时
    AfterKill = "after_kill"              # 击杀时
    AfterMove = "after_move"              # 移动后
    OnAttack = "on_attack"                # 攻击时（法球效果）
    AfterSkill = "after_skill"            # 使用技能后
    AfterUltimate = "after_ultimate"      # 使用宝具后
    AfterBasicAttack = "after_basic_attack"  # 使用普攻后
    AfterSkillUse = "after_skill_use"        # 使用主动技能后


class TargetType(Enum):
    """目标选择类型"""
    Self = "self"                         # 自身
    Direction = "direction"               # 方向
    AllyInRange = "ally_in_range"         # 范围内友方单体
    EnemyInRange = "enemy_in_range"       # 范围内敌方单体
    TileInRange = "tile_in_range"         # 范围内一格子（可以是任意格子，包括有角色或障碍物的格子）
    EmptyTileInRange = "empty_tile_in_range"  # 范围内空地（只能是没有角色且没有障碍物的空格子）


class BuffTiming(Enum):
    """Buff持续时间更新时机"""
    InTurn = "in_turn"      # 回合内，在回合开始时更新
    OutTurn = "out_turn"    # 回合外，在回合结束时更新
