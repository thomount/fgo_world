"""
Buff系统 - 处理角色增益和减益效果
"""

from typing import Dict, Optional, TYPE_CHECKING
from .enums import BuffTiming, TriggerTiming

if TYPE_CHECKING:
    from .skill import PassiveSkill
    from .character import Character


class Buff:
    """Buff基类"""
    
    def __init__(
        self,
        name: str,
        source: Optional['Character'] = None,
        duration: int = 1,
        is_dispellable: bool = True,
        timing: BuffTiming = BuffTiming.OutTurn,
        is_beneficial: bool = True
    ):
        """
        初始化Buff
        
        Args:
            name: Buff名称
            source: Buff来源（施加Buff的角色）
            duration: 持续回合数
            is_dispellable: 是否可驱散
            timing: 持续时间更新时机
            is_beneficial: 是否为增益
        """
        self.name = name
        self.source = source
        self.duration = duration
        self.is_dispellable = is_dispellable
        self.timing = timing
        self.is_beneficial = is_beneficial
    
    def update_duration(self) -> bool:
        """
        更新持续时间
        
        Returns:
            Buff是否仍然有效
        """
        self.duration -= 1
        return self.duration > 0
    
    def __repr__(self) -> str:
        return f"<Buff {self.name} duration={self.duration}>"


class StatsBuff(Buff):
    """属性Buff - 修改角色属性"""
    
    def __init__(
        self,
        stats: Dict[str, float],
        name: str = "属性变化",
        source: Optional['Character'] = None,
        duration: int = 1,
        is_dispellable: bool = True,
        timing: BuffTiming = BuffTiming.OutTurn,
        is_beneficial: bool = True,
        is_percentage: bool = False
    ):
        """
        初始化属性Buff
        
        Args:
            stats: 属性修改字典，键为属性名（HP, ATK, DEF, SPD, RNG），值为修改数值
            name: Buff名称
            source: Buff来源
            duration: 持续回合数
            is_dispellable: 是否可驱散
            timing: 持续时间更新时机
            is_beneficial: 是否为增益
            is_percentage: 是否为百分比修改
        """
        super().__init__(name, source, duration, is_dispellable, timing, is_beneficial)
        self.stats = stats
        self.is_percentage = is_percentage
    
    def get_stat_modifier(self, stat_name: str, base_value: float) -> float:
        """
        获取属性修改值
        
        Args:
            stat_name: 属性名称
            base_value: 基础值
        
        Returns:
            修改后的增量
        """
        if stat_name not in self.stats:
            return 0
        
        modifier = self.stats[stat_name]
        if self.is_percentage:
            return base_value * modifier
        else:
            return modifier


class PassiveBuff(Buff):
    """被动Buff - 包含被动技能效果"""
    
    def __init__(
        self,
        passive_skill: 'PassiveSkill',
        name: str = "被动效果",
        source: Optional['Character'] = None,
        duration: int = 1,
        is_dispellable: bool = True,
        timing: BuffTiming = BuffTiming.OutTurn,
        is_beneficial: bool = True
    ):
        """
        初始化被动Buff
        
        Args:
            passive_skill: 内嵌的被动技能
            name: Buff名称
            source: Buff来源
            duration: 持续回合数
            is_dispellable: 是否可驱散
            timing: 持续时间更新时机
            is_beneficial: 是否为增益
        """
        super().__init__(name, source, duration, is_dispellable, timing, is_beneficial)
        self.passive_skill = passive_skill
    
    def trigger(self, game, timing: TriggerTiming, **kwargs) -> None:
        """
        触发被动效果
        
        Args:
            game: 游戏实例
            timing: 触发时机
            **kwargs: 触发参数
        """
        if self.passive_skill.timing == timing:
            if self.passive_skill.check_trigger(game, **kwargs):
                self.passive_skill.execute(game, **kwargs)


class OrbBuff(PassiveBuff):
    """法球Buff - 攻击时触发的被动效果"""
    
    def __init__(
        self,
        passive_skill: 'PassiveSkill',
        name: str = "法球效果",
        source: Optional['Character'] = None,
        duration: int = 1,
        is_dispellable: bool = True,
        timing: BuffTiming = BuffTiming.OutTurn
    ):
        """
        初始化法球Buff
        
        Args:
            passive_skill: 内嵌的被动技能（必须是攻击时触发）
            name: Buff名称
            source: Buff来源
            duration: 持续回合数
            is_dispellable: 是否可驱散
            timing: 持续时间更新时机
        """
        super().__init__(
            passive_skill=passive_skill,
            name=name,
            source=source,
            duration=duration,
            is_dispellable=is_dispellable,
            timing=timing,
            is_beneficial=True
        )
        # 法球Buff必须在攻击时触发
        assert passive_skill.timing == TriggerTiming.OnAttack, "法球Buff的被动技能必须在攻击时触发"


# 为了兼容示例代码，添加到Buff命名空间
Buff.StatsBuff = StatsBuff
Buff.PassiveBuff = PassiveBuff
Buff.OrbBuff = OrbBuff
