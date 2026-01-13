"""
战斗UI状态机 - 管理战斗界面的交互状态
"""

from enum import Enum
from typing import Optional, Set, Tuple, List
from ..base.character import Character
from ..base.skill import ActiveSkill


class BattleState(Enum):
    """战斗UI状态"""
    IDLE = "idle"  # 空闲状态
    CHARACTER_SELECTED = "character_selected"  # 角色已选中
    SKILL_TARGETING = "skill_targeting"  # 技能目标选择中


class BattleUIState:
    """战斗UI状态管理器"""
    
    def __init__(self):
        """初始化状态管理器"""
        self.current_state = BattleState.IDLE
        
        # 选中的角色和位置
        self.selected_character: Optional[Character] = None
        self.selected_position: Optional[Tuple[int, int]] = None
        
        # 可移动位置和攻击范围
        self.movable_positions: Set[Tuple[int, int]] = set()
        self.attackable_positions: Set[Tuple[int, int]] = set()
        
        # 技能相关
        self.active_skill: Optional[ActiveSkill] = None
        self.skill_target_positions: Set[Tuple[int, int]] = set()
        
    def select_character(self, character: Character, position: Tuple[int, int]) -> None:
        """
        选中角色
        
        Args:
            character: 角色对象
            position: 角色位置
        """
        self.selected_character = character
        self.selected_position = position
        self.current_state = BattleState.CHARACTER_SELECTED
        
    def deselect_character(self) -> None:
        """取消选中角色"""
        self.selected_character = None
        self.selected_position = None
        self.movable_positions.clear()
        self.attackable_positions.clear()
        self.current_state = BattleState.IDLE
        
    def start_skill_targeting(self, skill: ActiveSkill) -> None:
        """
        开始技能目标选择
        
        Args:
            skill: 技能对象
        """
        self.active_skill = skill
        self.current_state = BattleState.SKILL_TARGETING
        
    def cancel_skill_targeting(self) -> None:
        """取消技能目标选择"""
        self.active_skill = None
        self.skill_target_positions.clear()
        if self.selected_character:
            self.current_state = BattleState.CHARACTER_SELECTED
        else:
            self.current_state = BattleState.IDLE
            
    def is_character_selected(self) -> bool:
        """是否有角色被选中"""
        return self.selected_character is not None
        
    def is_skill_targeting(self) -> bool:
        """是否在技能目标选择状态"""
        return self.current_state == BattleState.SKILL_TARGETING
        
    def reset(self) -> None:
        """重置所有状态"""
        self.current_state = BattleState.IDLE
        self.selected_character = None
        self.selected_position = None
        self.movable_positions.clear()
        self.attackable_positions.clear()
        self.active_skill = None
        self.skill_target_positions.clear()
