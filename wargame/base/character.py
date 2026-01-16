"""
角色系统 - 角色基类和相关功能
"""

from typing import Dict, List, Optional, TYPE_CHECKING
import pygame
from .enums import Rarity, BuffTiming
from .buff import Buff, StatsBuff
from .avatar import get_avatar_manager
from .animation import AnimationController, AnimationType

if TYPE_CHECKING:
    from .skill import Skill, BasicAttack, ActiveSkill, PassiveSkill


class Character:
    """角色基类"""
    
    def __init__(
        self,
        name: str,
        id: str,
        rarity: Rarity,
        asset_path: str = "",
        tags: List[str] = None,
        base_stats: Dict[str, float] = None
    ):
        """
        初始化角色
        
        Args:
            name: 角色名称
            id: 角色ID
            rarity: 稀有度
            asset_path: 资源路径
            tags: 标签列表
            base_stats: 基础属性 {HP, ATK, DEF, SPD, RNG}
        """
        # 基础信息
        self.name = name
        self.id = id
        self.rarity = rarity
        self.asset_path = asset_path
        self.tags = tags or []
        
        # 原始属性
        self.base_stats = base_stats or {
            'HP': 100,
            'ATK': 10,
            'DEF': 3,
            'SPD': 3,
            'RNG': 1
        }
        
        # 养成状态
        self.ascension_level = 0  # 灵基强化等级 (0-10)
        self.bond_level = 0       # 羁绊等级 (0-10)
        self.noble_phantasm_level = 1  # 宝具等级 (1-5)
        
        # 养成属性增益（灵基强化带来的）
        self.training_stats = {
            'HP': 0,
            'ATK': 0,
            'DEF': 0,
            'SPD': 0,
            'RNG': 0
        }
        
        # 技能列表（子类需要设置）
        self.basic_attack: Optional['BasicAttack'] = None
        self.skills: List['ActiveSkill'] = []
        self.ultimate_skills: List['ActiveSkill'] = []
        self.passive_skills: List['PassiveSkill'] = []  # 被动技能列表
        
        # 已装备礼装
        self.equipped_craft_essence = None
        
        # 当前战斗状态
        self.current_hp = self.get_max_hp()
        self.buffs: List[Buff] = []
        
        # 所属阵营（战斗时设置）
        self.faction = None
        
        # 头像和动画系统
        self.avatar_manager = get_avatar_manager()
        self.avatar: Optional[pygame.Surface] = None  # 缓存的头像
        self.avatar_skin = "default"  # 当前皮肤
        self.animation_controller = AnimationController(self.id)
        
        # 加载头像（如果存在）
        self._load_avatar()
        
        # 设置默认动画为站立
        self.animation_controller.play(AnimationType.STAND)
        
        # 召唤物相关
        self.is_summon = False              # 是否为召唤物
        self.summoner: Optional['Character'] = None  # 召唤者
        self.max_distance_from_summoner = None  # 与召唤者的最大距离（None表示无限制）
        self.summon_duration = None         # 召唤物的剩余回合数（None表示永久）
        self.summons: List['Character'] = []  # 已召唤的召唤物列表
        
        # 战斗状态标记
        self.is_alive = True
        self.has_moved = False
        self.has_attacked = False
        self.remaining_move = 0
        
        # 行动控制flag（每回合开始重置）
        self.can_act = True              # 是否可以行动（眩晕等）
        self.can_use_basic_attack = True # 是否可以使用普攻
        self.can_use_skills = True       # 是否可以使用主动技能
        self.can_use_ultimate = True     # 是否可以使用宝具
        self.can_move = True             # 是否可以移动
        self.ignore_terrain = False      # 移动是否无视地形
        
        # 回合内行为追踪（用于隐身等需要检测回合内行为的技能）
        self.turn_actions = {
            'used_basic_attack': False,  # 是否使用过普攻
            'used_skills': False,        # 是否使用过主动技能
            'used_ultimate': False,      # 是否使用过宝具
            'moved': False              # 是否移动过
        }
    
    def get_max_hp(self) -> float:
        """获取最大生命值（基础+养成+Buff）"""
        base_hp = self.base_stats['HP'] + self.training_stats['HP']
        
        # 应用HP Buff修改
        hp_modifier = 0
        if hasattr(self, 'buffs'):  # 初始化时buffs可能还未创建
            for buff in self.buffs:
                if isinstance(buff, StatsBuff):
                    hp_modifier += buff.get_stat_modifier('HP', base_hp)
        
        return base_hp + hp_modifier
    
    def get_base_stat(self, stat_name: str) -> float:
        """
        获取基础属性值（基础+养成）
        
        Args:
            stat_name: 属性名称
        
        Returns:
            属性值
        """
        base = self.base_stats.get(stat_name, 0)
        training = self.training_stats.get(stat_name, 0)
        return base + training
    
    def get_stat(self, stat_name: str) -> float:
        """
        获取当前属性值（基础+养成+Buff）
        
        Args:
            stat_name: 属性名称
        
        Returns:
            属性值
        """
        base_value = self.get_base_stat(stat_name)
        
        # 应用Buff修改
        modifier = 0
        for buff in self.buffs:
            if isinstance(buff, StatsBuff):
                modifier += buff.get_stat_modifier(stat_name, base_value)
        
        return base_value + modifier
    
    def add_buff(self, buff: Buff) -> None:
        """
        添加Buff
        
        Args:
            buff: Buff对象
        """
        self.buffs.append(buff)
    
    def remove_buff(self, buff: Buff) -> None:
        """
        移除Buff
        
        Args:
            buff: Buff对象
        """
        if buff in self.buffs:
            self.buffs.remove(buff)
    
    def get_buffs(self, beneficial: Optional[bool] = None) -> List[Buff]:
        """
        获取Buff列表
        
        Args:
            beneficial: None=全部, True=增益, False=减益
        
        Returns:
            Buff列表
        """
        if beneficial is None:
            return self.buffs.copy()
        return [b for b in self.buffs if b.is_beneficial == beneficial]
    
    def update_buffs(self, timing: BuffTiming) -> None:
        """
        更新Buff持续时间
        
        Args:
            timing: 更新时机
        """
        buffs_to_remove = []
        for buff in self.buffs:
            if buff.timing == timing:
                if not buff.update_duration():
                    buffs_to_remove.append(buff)
        
        for buff in buffs_to_remove:
            self.remove_buff(buff)
    
    def take_damage(self, amount: float) -> float:
        """
        受到伤害
        
        Args:
            amount: 伤害数值
        
        Returns:
            实际受到的伤害
        """
        actual_damage = int(max(0, amount))
        self.current_hp -= actual_damage
        
        if self.current_hp <= 0:
            self.current_hp = 0
            self.is_alive = False
        
        return actual_damage
    
    def heal(self, amount: float) -> float:
        """
        治疗
        
        Args:
            amount: 治疗数值
        
        Returns:
            实际治疗量
        """
        amount = int(amount)
        max_hp = self.get_max_hp()
        old_hp = self.current_hp
        self.current_hp = min(max_hp, self.current_hp + amount)
        return self.current_hp - old_hp
    
    def reset_turn_state(self) -> None:
        """重置回合状态"""
        self.has_moved = False
        self.has_attacked = False
        self.remaining_move = int(self.get_stat('SPD'))
        
        # 重置行动控制flag
        self.reset_action_flags()
        
        # 重置回合内行为追踪
        self.turn_actions = {
            'used_basic_attack': False,
            'used_skills': False,
            'used_ultimate': False,
            'moved': False
        }
        
        # 更新技能冷却（仅ActiveSkill有冷却机制）
        for skill in self.skills:
            skill.update_cooldown()
        for skill in self.ultimate_skills:
            skill.update_cooldown()
    
    def reset_action_flags(self) -> None:
        """重置行动控制flag（每回合开始调用）"""
        self.can_act = True
        self.can_use_basic_attack = True
        self.can_use_skills = True
        self.can_use_ultimate = True
        self.can_move = True
        self.ignore_terrain = False
    
    def apply_ascension(self, level: int) -> None:
        """
        应用灵基强化
        
        Args:
            level: 强化等级 (1-10)
        """
        self.ascension_level = max(0, min(10, level))
        
        # 这里是通用规则，子类可以重写以实现特殊强化
        # 先重置训练加成
        self.training_stats = {
            'HP': 0,
            'ATK': 0,
            'DEF': 0,
            'SPD': 0,
            'RNG': 0,
        }
        # 每级+5 HP
        self.training_stats['HP'] = self.ascension_level * 5
        # 分段阈值加成
        if self.ascension_level >= 3:
            self.training_stats['ATK'] += 1
        if self.ascension_level >= 6:
            self.training_stats['DEF'] += 1
        if self.ascension_level >= 9:
            self.training_stats['ATK'] += 1
        if self.ascension_level >= 10:
            self.training_stats['SPD'] += 1
    
    # ===== 头像和动画系统 =====
    
    def _load_avatar(self) -> None:
        """从资源管理器加载头像"""
        self.avatar = self.avatar_manager.get_avatar(
            self.id,
            skin=self.avatar_skin,
            size=(80, 80)  # 默认大小
        )
    
    def get_avatar(self, size: Optional[tuple] = None) -> Optional[pygame.Surface]:
        """
        获取头像
        
        Args:
            size: 目标尺寸 (width, height)
        
        Returns:
            pygame.Surface 或 None
        """
        if size is None:
            return self.avatar
        
        return self.avatar_manager.get_avatar(
            self.id,
            skin=self.avatar_skin,
            size=size
        )
    
    def set_avatar_skin(self, skin: str) -> None:
        """
        切换头像皮肤
        
        Args:
            skin: 皮肤名称
        """
        self.avatar_skin = skin
        self._load_avatar()
    
    def play_animation(self, animation_type: AnimationType, force: bool = False) -> bool:
        """
        播放动画
        
        Args:
            animation_type: 动画类型
            force: 是否强制中断当前动画
        
        Returns:
            是否成功播放
        """
        return self.animation_controller.play(animation_type, force=force)
    
    def update_animation(self, dt: float) -> None:
        """
        更新角色动画
        
        Args:
            dt: 时间增量（秒）
        """
        self.animation_controller.update(dt)
    
    def get_animation_frame(self) -> Optional[pygame.Surface]:
        """获取当前动画帧图像"""
        return self.animation_controller.get_current_frame()
    
    def __repr__(self) -> str:
        return f"<Character {self.name} ({self.id}) HP:{self.current_hp}/{self.get_max_hp()}>"
