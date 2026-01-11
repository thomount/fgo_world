"""
控制效果Buff - 定义眩晕、沉默等控制效果
"""

from typing import TYPE_CHECKING
from .buff import PassiveBuff
from .skill import PassiveSkill
from .enums import TriggerTiming

if TYPE_CHECKING:
    from .character import Character
    from ..engine.game import Game


class StunPassiveSkill(PassiveSkill):
    """眩晕被动技能"""
    
    def execute(self, game: 'Game', timing, **kwargs) -> None:
        """在回合开始时禁用所有行动"""
        if 'owner' in kwargs:
            owner = kwargs['owner']
            owner.can_act = False
            owner.can_move = False
            owner.can_use_basic_attack = False
            owner.can_use_skills = False
            owner.can_use_ultimate = False


class StunBuff(PassiveBuff):
    """
    眩晕Buff - 无法行动、移动、使用技能
    """
    
    def __init__(self, duration: int = 1):
        """
        初始化眩晕Buff
        
        Args:
            duration: 持续回合数
        """
        # 创建一个占位owner用于PassiveSkill
        placeholder = type('PlaceholderOwner', (), {'name': 'Stun'})()
        
        passive_skill = StunPassiveSkill(
            name="眩晕效果",
            owner=placeholder,
            timing=TriggerTiming.TurnStart
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="眩晕",
            duration=duration,
            is_beneficial=False,
            is_dispellable=True
        )


class SilencePassiveSkill(PassiveSkill):
    """沉默被动技能"""
    
    def execute(self, game: 'Game', timing, **kwargs) -> None:
        """在回合开始时禁用技能和宝具"""
        if 'owner' in kwargs:
            owner = kwargs['owner']
            owner.can_use_skills = False
            owner.can_use_ultimate = False


class SilenceBuff(PassiveBuff):
    """
    沉默Buff - 无法使用技能和终极技能
    """
    
    def __init__(self, duration: int = 1):
        """
        初始化沉默Buff
        
        Args:
            duration: 持续回合数
        """
        placeholder = type('PlaceholderOwner', (), {'name': 'Silence'})()
        
        passive_skill = SilencePassiveSkill(
            name="沉默效果",
            owner=placeholder,
            timing=TriggerTiming.TurnStart
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="沉默",
            duration=duration,
            is_beneficial=False,
            is_dispellable=True
        )


class DisarmPassiveSkill(PassiveSkill):
    """缴械被动技能"""
    
    def execute(self, game: 'Game', timing, **kwargs) -> None:
        """在回合开始时禁用普攻和宝具"""
        if 'owner' in kwargs:
            owner = kwargs['owner']
            owner.can_use_basic_attack = False
            owner.can_use_ultimate = False


class DisarmBuff(PassiveBuff):
    """
    缴械Buff - 无法使用普通攻击和终极技能
    """
    
    def __init__(self, duration: int = 1):
        """
        初始化缴械Buff
        
        Args:
            duration: 持续回合数
        """
        placeholder = type('PlaceholderOwner', (), {'name': 'Disarm'})()  
        
        passive_skill = DisarmPassiveSkill(
            name="缴械效果",
            owner=placeholder,
            timing=TriggerTiming.TurnStart
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="缴械",
            duration=duration,
            is_beneficial=False,
            is_dispellable=True
        )


class RootPassiveSkill(PassiveSkill):
    """定身被动技能"""
    
    def execute(self, game: 'Game', timing, **kwargs) -> None:
        """在回合开始时禁用移动"""
        if 'owner' in kwargs:
            owner = kwargs['owner']
            owner.can_move = False


class RootBuff(PassiveBuff):
    """
    定身Buff - 无法移动
    """
    
    def __init__(self, duration: int = 1):
        """
        初始化定身Buff
        
        Args:
            duration: 持续回合数
        """
        placeholder = type('PlaceholderOwner', (), {'name': 'Root'})()  
        
        passive_skill = RootPassiveSkill(
            name="定身效果",
            owner=placeholder,
            timing=TriggerTiming.TurnStart
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="定身",
            duration=duration,
            is_beneficial=False,
            is_dispellable=True
        )


class FearPassiveSkill(PassiveSkill):
    """恐惧被动技能"""
    
    def execute(self, game: 'Game', timing, **kwargs) -> None:
        """在回合开始时禁用行动"""
        if 'owner' in kwargs:
            owner = kwargs['owner']
            owner.can_act = False
            # TODO: 未来可以实现随机移动机制


class FearBuff(PassiveBuff):
    """
    恐惧Buff - 无法行动（未来可扩展为随机移动）
    """
    
    def __init__(self, duration: int = 1):
        """
        初始化恐惧Buff
        
        Args:
            duration: 持续回合数
        """
        placeholder = type('PlaceholderOwner', (), {'name': 'Fear'})()  
        
        passive_skill = FearPassiveSkill(
            name="恐惧效果",
            owner=placeholder,
            timing=TriggerTiming.TurnStart
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="恐惧",
            duration=duration,
            is_beneficial=False,
            is_dispellable=True
        )


class PhaseWalkPassiveSkill(PassiveSkill):
    """穿行被动技能"""
    
    def execute(self, game: 'Game', timing, **kwargs) -> None:
        """在回合开始时启用无视地形"""
        if 'owner' in kwargs:
            owner = kwargs['owner']
            owner.ignore_terrain = True


class PhaseWalkBuff(PassiveBuff):
    """
    穿行Buff - 可以无视地形障碍移动
    """
    
    def __init__(self, duration: int = 1):
        """
        初始化穿行Buff
        
        Args:
            duration: 持续回合数
        """
        placeholder = type('PlaceholderOwner', (), {'name': 'PhaseWalk'})()  
        
        passive_skill = PhaseWalkPassiveSkill(
            name="穿行效果",
            owner=placeholder,
            timing=TriggerTiming.TurnStart
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="穿行",
            duration=duration,
            is_beneficial=True,
            is_dispellable=False
        )
