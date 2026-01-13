"""
特殊Buff库 - 持续伤害、防护等特殊效果

本模块包含：
1. 持续伤害Buff（流血、剧毒等）
2. 防护类Buff（毅力、无敌等）
3. 其他特殊效果Buff
"""

from typing import Optional, TYPE_CHECKING
from .buff import PassiveBuff
from .skill import PassiveSkill
from .enums import TriggerTiming, BuffTiming

if TYPE_CHECKING:
    from .character import Character


# ============================================================================
# 持续伤害系统
# ============================================================================

class DamageOverTimePassiveSkill(PassiveSkill):
    """持续伤害被动技能 - 在回合开始时造成固定伤害"""
    
    def __init__(self, damage_per_turn: int, name: str = "持续伤害", owner: Optional['Character'] = None):
        """
        初始化持续伤害被动技能
        
        Args:
            damage_per_turn: 每回合伤害值
            name: 技能名称
            owner: 技能拥有者
        """
        super().__init__(
            name=name,
            owner=owner,
            timing=TriggerTiming.TurnStart,
            description=f"回合开始时造成{damage_per_turn}点伤害"
        )
        self.damage_per_turn = damage_per_turn
    
    def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
        """
        执行持续伤害效果
        
        Args:
            game: 游戏实例
            timing: 触发时机
            **kwargs: 必须包含'owner'（Buff的拥有者，即受到持续伤害的角色）
        """
        if 'owner' not in kwargs:
            return
        
        target = kwargs['owner']
        if target.is_alive:
            # 直接扣除生命值，不触发防御和其他减伤
            old_hp = target.current_hp
            target.current_hp = max(0, target.current_hp - int(self.damage_per_turn))
            actual_damage = old_hp - target.current_hp
            
            # 检查是否死亡
            if target.current_hp <= 0:
                target.is_alive = False
            
            # 可以在这里添加日志
            # print(f"{target.name} 受到{self.name} {actual_damage}点伤害")


class DamageOverTimeBuff(PassiveBuff):
    """持续伤害Buff基类"""
    
    def __init__(
        self,
        damage_per_turn: int,
        name: str = "持续伤害",
        duration: int = 3,
        source: Optional['Character'] = None,
        is_dispellable: bool = True
    ):
        """
        初始化持续伤害Buff
        
        Args:
            damage_per_turn: 每回合伤害值
            name: Buff名称
            duration: 持续回合数
            source: Buff来源
            is_dispellable: 是否可驱散
        """
        # 创建占位符owner
        placeholder = type('PlaceholderOwner', (), {'name': name})()
        
        # 创建被动技能
        passive_skill = DamageOverTimePassiveSkill(
            damage_per_turn=damage_per_turn,
            name=name,
            owner=placeholder
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name=name,
            source=source,
            duration=duration,
            is_dispellable=is_dispellable,
            timing=BuffTiming.InTurn,  # 回合内生效，在回合开始时更新
            is_beneficial=False  # 是减益
        )


class BleedBuff(DamageOverTimeBuff):
    """流血Buff - 持续造成伤害"""
    
    def __init__(self, damage_per_turn: int = 3, duration: int = 3, source: Optional['Character'] = None):
        """
        初始化流血Buff
        
        Args:
            damage_per_turn: 每回合伤害值
            duration: 持续回合数
            source: Buff来源
        """
        super().__init__(
            damage_per_turn=damage_per_turn,
            name="流血",
            duration=duration,
            source=source,
            is_dispellable=True
        )


class PoisonBuff(DamageOverTimeBuff):
    """剧毒Buff - 持续造成伤害"""
    
    def __init__(self, damage_per_turn: int = 3, duration: int = 3, source: Optional['Character'] = None):
        """
        初始化剧毒Buff
        
        Args:
            damage_per_turn: 每回合伤害值
            duration: 持续回合数
            source: Buff来源
        """
        super().__init__(
            damage_per_turn=damage_per_turn,
            name="剧毒",
            duration=duration,
            source=source,
            is_dispellable=True
        )


# ============================================================================
# 防护系统
# ============================================================================

class GritPassiveSkill(PassiveSkill):
    """毅力被动技能 - 受到致命伤害时恢复生命"""
    
    def __init__(self, heal_amount: int, name: str = "毅力", owner: Optional['Character'] = None):
        """
        初始化毅力被动技能
        
        Args:
            heal_amount: 恢复的生命值
            name: 技能名称
            owner: 技能拥有者
        """
        super().__init__(
            name=name,
            owner=owner,
            timing=TriggerTiming.OnLethalDamage,
            description=f"受到致命伤害时恢复{heal_amount}点生命"
        )
        self.heal_amount = heal_amount
    
    def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
        """
        执行毅力效果
        
        Args:
            game: 游戏实例
            timing: 触发时机
            **kwargs: 必须包含'owner'（Buff拥有者）和'damage'（伤害对象）
        """
        if 'owner' not in kwargs:
            return
        
        target = kwargs['owner']
        
        # 恢复生命
        max_hp = target.get_max_hp()
        target.current_hp = min(max_hp, target.current_hp + self.heal_amount)
        
        # 如果恢复后还活着，设置存活状态
        if target.current_hp > 0:
            target.is_alive = True
        
        # 移除毅力buff（一次性效果）
        if hasattr(target, 'buffs'):
            # 找到并移除这个毅力buff
            for buff in target.buffs[:]:
                if isinstance(buff, GritBuff):
                    target.buffs.remove(buff)
                    break


class GritBuff(PassiveBuff):
    """毅力Buff - 受到致命伤害时恢复生命并解除"""
    
    def __init__(self, heal_amount: int = 10, duration: int = 3, source: Optional['Character'] = None):
        """
        初始化毅力Buff
        
        Args:
            heal_amount: 恢复的生命值
            duration: 持续回合数
            source: Buff来源
        """
        # 创建占位符owner
        placeholder = type('PlaceholderOwner', (), {'name': '毅力'})()
        
        # 创建被动技能
        passive_skill = GritPassiveSkill(
            heal_amount=heal_amount,
            name="毅力效果",
            owner=placeholder
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="毅力",
            source=source,
            duration=duration,
            is_dispellable=True,
            timing=BuffTiming.OutTurn,
            is_beneficial=True
        )


class InvinciblePassiveSkill(PassiveSkill):
    """无敌被动技能 - 受到伤害前免疫"""
    
    def __init__(self, name: str = "无敌", owner: Optional['Character'] = None):
        """
        初始化无敌被动技能
        
        Args:
            name: 技能名称
            owner: 技能拥有者
        """
        super().__init__(
            name=name,
            owner=owner,
            timing=TriggerTiming.BeforeDamage,
            description="免疫所有伤害"
        )
    
    def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
        """
        执行无敌效果
        
        Args:
            game: 游戏实例
            timing: 触发时机
            **kwargs: 必须包含'damage'（伤害对象）
        """
        if 'damage' not in kwargs:
            return
        
        # 将伤害设置为0
        damage = kwargs['damage']
        damage.amount = 0


class InvincibleBuff(PassiveBuff):
    """无敌Buff - 免疫所有伤害"""
    
    def __init__(self, duration: int = 1, source: Optional['Character'] = None):
        """
        初始化无敌Buff
        
        Args:
            duration: 持续回合数
            source: Buff来源
        """
        # 创建占位符owner
        placeholder = type('PlaceholderOwner', (), {'name': '无敌'})()
        
        # 创建被动技能
        passive_skill = InvinciblePassiveSkill(
            name="无敌效果",
            owner=placeholder
        )
        
        super().__init__(
            passive_skill=passive_skill,
            name="无敌",
            source=source,
            duration=duration,
            is_dispellable=True,
            timing=BuffTiming.OutTurn,
            is_beneficial=True
        )


# ============================================================================
# 攻击特性系统
# ============================================================================

class ArmorPiercePassiveSkill(PassiveSkill):
    """无视防御被动技能 - 攻击时无视目标防御力"""
    
    def __init__(self, owner: Optional['Character'] = None):
        """
        初始化无视防御被动技能
        
        Args:
            owner: 技能拥有者
        """
        super().__init__(
            name="无视防御",
            owner=owner,
            timing=TriggerTiming.BeforeAttack,
            description="攻击时无视目标防御力"
        )
    
    def check_trigger(self, game, timing: TriggerTiming, **kwargs) -> bool:
        """检查是否触发无视防御效果"""
        return timing in self.timings and 'target' in kwargs and 'attacker' in kwargs and kwargs['attacker'] == self.owner
    
    def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
        """
        无视防御效果在伤害计算中由引擎处理
        此方法仅用于标记，实际效果在game.make_attack中检测此buff并跳过防御计算
        """
        pass


class ArmorPierceBuff(PassiveBuff):
    """
    无视防御Buff - 攻击时无视目标防御力
    
    用法示例:
        buff = ArmorPierceBuff(source=character, duration=2)
        game.give_buff("无视防御", character, 2, buff)
    """
    
    def __init__(self, source: 'Character', duration: int = 1):
        """
        初始化无视防御Buff
        
        Args:
            source: Buff来源
            duration: 持续回合数（默认为1，也可通过GiveBuff的turn_duration设置）
        """
        # 创建占位角色用于被动技能
        from .character import Character
        from .enums import Rarity
        placeholder = Character("占位", "placeholder", Rarity.N)
        
        passive_skill = ArmorPiercePassiveSkill(owner=placeholder)
        
        super().__init__(
            passive_skill=passive_skill,
            name="无视防御",
            source=source,
            duration=duration,
            is_dispellable=True,
            timing=BuffTiming.OutTurn,
            is_beneficial=True
        )


# ============================================================================
# 隐身系统
# ============================================================================

class StealthPassiveSkill(PassiveSkill):
    """隐身被动技能 - 多时机触发的隐身效果"""
    
    def __init__(self, owner: Optional['Character'], atk_bonus: int, dodge_chance: float):
        """
        初始化隐身被动技能
        
        Args:
            owner: 技能拥有者
            atk_bonus: 攻击力加成
            dodge_chance: 闪避概率（0.0-1.0）
        """
        super().__init__(
            name="隐身效果",
            owner=owner,
            timing=[TriggerTiming.TurnStart, TriggerTiming.BeforeAttacked, 
                   TriggerTiming.AfterBasicAttack, TriggerTiming.AfterSkillUse],
            description=f"攻击+{atk_bonus}，受击时{int(dodge_chance*100)}%闪避，使用技能后解除"
        )
        self.atk_bonus = atk_bonus
        self.dodge_chance = dodge_chance
    
    def check_trigger(self, game, timing: TriggerTiming, **kwargs) -> bool:
        """检查是否在当前时机触发"""
        return timing in self.timings
    
    def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
        """
        执行隐身效果
        
        Args:
            game: 游戏实例
            timing: 当前触发时机
            **kwargs: 事件参数
        """
        if timing == TriggerTiming.TurnStart:
            # 回合开始：提供一回合的攻击力加成
            from .buff import StatsBuff
            # 移除旧的攻击强化
            old_atk_buffs = [b for b in self.owner.buffs 
                           if isinstance(b, StatsBuff) and b.name == "隐身·攻击强化"]
            for buff in old_atk_buffs:
                buff.remove_self(self.owner)
            
            # 赋予新的攻击强化
            game.give_buff(
                name="隐身·攻击强化",
                target=self.owner,
                turn_duration=1,
                buff=StatsBuff(
                    stats={'ATK': self.atk_bonus},
                    is_beneficial=True
                )
            )
        
        elif timing == TriggerTiming.BeforeAttacked:
            # 受到攻击时：闪避判定
            import random
            if random.random() < self.dodge_chance:
                # 闪避攻击，将伤害设为0
                if 'amount' in kwargs:
                    kwargs['amount'] = 0
        
        elif timing in (TriggerTiming.AfterBasicAttack, TriggerTiming.AfterSkillUse):
            # 使用普攻或技能后：移除隐身状态
            # 从事件参数中获取实际角色（BuffOwner）
            actual_owner = kwargs.get('owner', self.owner)
            
            # 移除隐身buff（StealthBuff）
            stealth_buffs = [b for b in actual_owner.buffs if isinstance(b, StealthBuff)]
            for buff in stealth_buffs:
                buff.remove_self(actual_owner)
            
            # 移除攻击强化buff
            from .buff import StatsBuff
            old_atk_buffs = [b for b in actual_owner.buffs 
                           if isinstance(b, StatsBuff) and b.name == "隐身·攻击强化"]
            for buff in old_atk_buffs:
                buff.remove_self(actual_owner)


class StealthBuff(PassiveBuff):
    """
    隐身Buff - 提供攻击加成和闪避，使用技能后解除
    
    用法示例:
        buff = StealthBuff(source=character, duration=2, atk_bonus=3, dodge_chance=0.3)
        game.give_buff("隐身", character, 2, buff)
    """
    
    def __init__(self, source: 'Character', atk_bonus: int, dodge_chance: float, duration: int = 1):
        """
        初始化隐身Buff
        
        Args:
            source: Buff来源
            atk_bonus: 攻击力加成
            dodge_chance: 闪避概率（0.0-1.0）
            duration: 持续回合数（默认为1，也可通过GiveBuff的turn_duration设置）
        """
        # 创建占位角色用于被动技能
        from .character import Character
        from .enums import Rarity
        placeholder = Character("隐身", "stealth", Rarity.N)
        
        passive_skill = StealthPassiveSkill(owner=placeholder, atk_bonus=atk_bonus, dodge_chance=dodge_chance)
        
        # 注意：隐身提供的攻击加成通过StatsBuff实现，这里只处理闪避
        super().__init__(
            passive_skill=passive_skill,
            name="隐身",
            source=source,
            duration=duration,
            is_dispellable=True,
            timing=BuffTiming.OutTurn,
            is_beneficial=True
        )
        self.atk_bonus = atk_bonus
        self.dodge_chance = dodge_chance

