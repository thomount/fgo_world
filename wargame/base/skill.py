"""
技能系统 - 处理角色技能
"""

from typing import Optional, List, Any, TYPE_CHECKING
from .enums import TargetType, TriggerTiming
from .area import Area

if TYPE_CHECKING:
    from .character import Character
    from ..engine.game import Game


class Skill:
    """技能基类"""
    
    def __init__(
        self,
        name: str,
        owner: 'Character',
        description: str = "",
        tags: List[str] = None
    ):
        """
        初始化技能
        
        Args:
            name: 技能名称
            owner: 技能拥有者
            description: 技能描述
            tags: 技能标签
        """
        self.name = name
        self.owner = owner
        self.description = description
        self.tags = tags or []
        self.level = 1  # 技能等级
    
    def level_data(self, *values):
        """
        根据当前技能等级返回对应的值
        
        Args:
            *values: 各等级对应的值
        
        Returns:
            当前等级的值
        """
        if not values:
            return None
        
        index = min(self.level - 1, len(values) - 1)
        return values[index]
    
    def set_level(self, level: int) -> None:
        """设置技能等级"""
        self.level = max(1, level)
    
    def __repr__(self) -> str:
        return f"<Skill {self.name} Lv.{self.level}>"


class BasicAttack(Skill):
    """普通攻击"""
    
    def __init__(
        self,
        name: str,
        owner: 'Character',
        base_rate: List[float] = None
    ):
        """
        初始化普通攻击
        
        Args:
            name: 技能名称
            owner: 技能拥有者
            base_rate: 各等级的攻击倍率
        """
        super().__init__(name, owner, tags=['Attack'])
        self.base_rate = base_rate or [1.0, 1.1, 1.2]
    
    def get_damage(self) -> float:
        """
        计算普通攻击伤害
        
        Returns:
            伤害值
        """
        rate = self.level_data(*self.base_rate)
        return self.owner.get_stat('ATK') * rate
    
    def execute(self, game: 'Game', target: 'Character') -> None:
        """
        执行普通攻击
        
        Args:
            game: 游戏实例
            target: 目标角色
        """
        from wargame.base.enums import TriggerTiming
        
        damage = self.get_damage()
        game.make_attack(self.owner, target, damage)
        
        # 触发普通攻击后事件
        game._trigger_timing(self.owner, TriggerTiming.AfterBasicAttack, target=target)


class ActiveSkill(Skill):
    """主动技能"""
    
    def __init__(
        self,
        name: str,
        owner: 'Character',
        tags: List[str] = None,
        description: str = "",
        target: TargetType = TargetType.Self
    ):
        """
        初始化主动技能
        
        Args:
            name: 技能名称
            owner: 技能拥有者
            tags: 技能标签
            description: 技能描述
            target: 目标类型
        """
        super().__init__(name, owner, description, tags)
        self.target_type = target
        self.current_cooldown = 0
    
    def cool_down_turn(self) -> int:
        """
        获取技能冷却时间（子类需要实现）
        
        Returns:
            冷却回合数
        """
        raise NotImplementedError
    
    def is_available(self) -> bool:
        """
        判断技能是否可用
        
        Returns:
            是否可用
        """
        return self.current_cooldown == 0
    
    def update_cooldown(self) -> None:
        """更新冷却时间"""
        if self.current_cooldown > 0:
            self.current_cooldown -= 1
    
    def use(self) -> None:
        """使用技能，重置冷却"""
        self.current_cooldown = self.cool_down_turn()
    
    def effect_area(self, game: 'Game', target: Any) -> Optional[Area]:
        """
        获取技能效果范围（可选，用于渲染）
        
        Args:
            game: 游戏实例
            target: 目标
        
        Returns:
            效果区域，如果没有则返回None
        """
        return None
    
    def execute(self, game: 'Game', target: Any) -> None:
        """
        执行技能效果（子类需要实现）
        
        Args:
            game: 游戏实例
            target: 目标
        """
        raise NotImplementedError
    
    def perform(self, game: 'Game', target: Any) -> None:
        """
        执行技能（包含冷却和事件触发）
        
        Args:
            game: 游戏实例
            target: 目标
        """
        from wargame.base.enums import TriggerTiming
        
        # 使用技能
        self.use()
        
        # 自动更新技能使用状态标志
        if self.owner:
            self.owner.has_used_skill = True
        
        # 执行技能效果
        self.execute(game, target)
        
        # 触发技能使用后事件
        game._trigger_timing(self.owner, TriggerTiming.AfterSkillUse, skill=self, target=target)


class PassiveSkill(Skill):
    """被动技能"""
    
    def __init__(
        self,
        name: str,
        owner: 'Character',
        timing: 'TriggerTiming | List[TriggerTiming]',
        description: str = "",
        tags: List[str] = None
    ):
        """
        初始化被动技能
        
        Args:
            name: 技能名称
            owner: 技能拥有者
            timing: 触发时机（可以是单个或列表）
            description: 技能描述
            tags: 技能标签
        """
        super().__init__(name, owner, description, tags)
        # 支持单个或多个触发时机
        if isinstance(timing, list):
            self.timings = timing
        else:
            self.timings = [timing]
        # 保留timing属性以便向后兼容
        self.timing = self.timings[0] if self.timings else None
    
    def check_trigger(self, game: 'Game', timing: TriggerTiming, **kwargs) -> bool:
        """
        判断是否触发（子类可以重写）
        
        Args:
            game: 游戏实例
            timing: 当前触发时机
            **kwargs: 触发参数
        
        Returns:
            是否触发
        """
        return timing in self.timings
    
    def execute(self, game: 'Game', timing: TriggerTiming, **kwargs) -> None:
        """
        执行被动技能效果（子类需要实现）
        
        Args:
            game: 游戏实例
            **kwargs: 触发参数
        """
        raise NotImplementedError


# 为了兼容示例代码中的用法，创建命名空间
class Target:
    """目标类型命名空间"""
    Self = TargetType.Self
    Direction = TargetType.Direction
    AllyInRange = TargetType.AllyInRange
    EnemyInRange = TargetType.EnemyInRange
    TileInRange = TargetType.TileInRange
    EmptyTileInRange = TargetType.EmptyTileInRange


# 将类添加到Skill命名空间，以支持 Skill.BasicAttack, Skill.ActiveSkill 的用法
Skill.Target = Target
Skill.BasicAttack = BasicAttack
Skill.ActiveSkill = ActiveSkill
Skill.PassiveSkill = PassiveSkill
