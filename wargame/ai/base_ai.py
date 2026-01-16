"""
AI基类 - 定义AI接口
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional, Dict, Any, List

if TYPE_CHECKING:
    from ..engine.game import Game, Faction
    from ..base.character import Character


class AIAction:
    """AI行动"""
    
    def __init__(self, action_type: str, character: 'Character', **kwargs):
        """
        初始化AI行动
        
        Args:
            action_type: 行动类型 ('move', 'attack', 'skill', 'ultimate', 'end_turn')
            character: 执行行动的角色
            **kwargs: 额外参数（target, position, skill_index等）
        """
        self.action_type = action_type
        self.character = character
        self.params = kwargs
    
    def __repr__(self) -> str:
        return f"<AIAction {self.action_type} by {self.character.name}>"


class BaseAI(ABC):
    """AI基类"""
    
    def __init__(self, faction: 'Faction', name: str = "BaseAI"):
        """
        初始化AI
        
        Args:
            faction: 控制的阵营
            name: AI名称
        """
        self.faction = faction
        self.name = name
        self.is_active = True  # AI是否激活
    
    @abstractmethod
    def decide_action(self, game: 'Game', character: 'Character') -> Optional[AIAction]:
        """
        决定角色的行动
        
        Args:
            game: 游戏实例
            character: 需要决策的角色
        
        Returns:
            AIAction对象，如果角色无法行动则返回None
        """
        pass
    
    def execute_turn(self, game: 'Game') -> List[AIAction]:
        """
        执行整个阵营的回合
        
        Args:
            game: 游戏实例
        
        Returns:
            执行的行动列表
        """
        from ..utils.logger import get_logger
        logger = get_logger('AI.Execute')
        
        actions = []
        alive_chars = self.faction.get_alive_characters()
        logger.debug(f"AI回合开始: {self.name}, 存活角色数: {len(alive_chars)}")
        
        # 遍历所有存活角色
        for character in alive_chars:
            logger.debug(f"  处理角色: {character.name}, can_act={character.can_act}")
            
            # 检查can_act属性（不是方法）
            if not character.can_act:
                logger.debug(f"    跳过（无法行动）")
                continue
            
            # 一个角色在一个回合内可以执行多个动作（移动、攻击、技能、宝具）
            # 循环决策直到无法再执行任何动作
            max_actions_per_character = 10  # 防止死循环
            action_count = 0
            
            while action_count < max_actions_per_character:
                # 决定行动
                action = self.decide_action(game, character)
                logger.debug(f"    决策结果 #{action_count+1}: {action}")
                
                if action is None or action.action_type == 'end_turn':
                    logger.debug(f"    角色 {character.name} 本回合行动结束")
                    break
                
                # 执行行动
                success = self._execute_action(game, action)
                logger.debug(f"    执行结果: {'成功' if success else '失败'}")
                
                if success:
                    actions.append(action)
                    action_count += 1
                else:
                    # 执行失败，可能是状态改变导致无法执行
                    # 尝试决策其他动作
                    logger.debug(f"    执行失败，尝试其他动作")
                    action_count += 1  # 仍然计数，防止死循环
                
                # 检查角色是否还能行动
                if not character.can_act:
                    logger.debug(f"    角色 {character.name} 已无法继续行动")
                    break
        
        logger.debug(f"AI回合结束: 成功执行 {len(actions)} 个行动")
        return actions
    
    def _execute_action(self, game: 'Game', action: AIAction) -> bool:
        """
        执行单个行动
        
        Args:
            game: 游戏实例
            action: AI行动
        
        Returns:
            是否成功执行
        """
        from ..utils.logger import get_logger
        logger = get_logger('AI.Execute')
        
        try:
            if action.action_type == 'move':
                target_pos = action.params.get('position')
                logger.debug(f"      执行移动: {action.character.name} -> {target_pos}")
                if target_pos:
                    # 直接移动到目标位置（SimpleAI已经计算好位置）
                    result = game.move_character(action.character, target_pos[0], target_pos[1])
                    logger.debug(f"      move_character返回: {result}")
                    return result
                logger.warning(f"      移动失败: 无目标位置")
                return False
            
            elif action.action_type == 'attack':
                target = action.params.get('target')
                logger.debug(f"      执行攻击: {action.character.name} -> {target.name if target else None}")
                if target:
                    # 简化：直接执行攻击（决策时已经检查过距离）
                    action.character.basic_attack.execute(game, target)
                    return True
                logger.warning(f"      攻击失败: 无目标")
                return False
            
            elif action.action_type == 'skill':
                skill_index = action.params.get('skill_index', 0)
                target = action.params.get('target')
                logger.debug(f"      执行技能: {action.character.name}, 技能索引={skill_index}, 目标={target}")
                if 0 <= skill_index < len(action.character.skills):
                    skill = action.character.skills[skill_index]
                    # 检查can_use（可能是属性或方法）
                    if hasattr(skill, 'can_use'):
                        can_use = skill.can_use if not callable(skill.can_use) else skill.can_use()
                        if not can_use:
                            logger.warning(f"      技能无法使用: {skill.name}")
                            return False
                    # 使用perform而不是execute，以正确触发冷却
                    skill.perform(game, target)
                    return True
                logger.warning(f"      技能索引无效: {skill_index}")
                return False
            
            elif action.action_type == 'ultimate':
                ultimate_index = action.params.get('ultimate_index', 0)
                target = action.params.get('target')
                logger.debug(f"      执行宝具: {action.character.name}, 宝具索引={ultimate_index}, 目标={target}")
                if 0 <= ultimate_index < len(action.character.ultimate_skills):
                    ultimate = action.character.ultimate_skills[ultimate_index]
                    # 检查can_use（可能是属性或方法）
                    if hasattr(ultimate, 'can_use'):
                        can_use = ultimate.can_use if not callable(ultimate.can_use) else ultimate.can_use()
                        if not can_use:
                            logger.warning(f"      宝具无法使用: {ultimate.name}")
                            return False
                    # 使用perform而不是execute，以正确触发冷却
                    ultimate.perform(game, target)
                    return True
                logger.warning(f"      宝具索引无效: {ultimate_index}")
                return False
            
            elif action.action_type == 'end_turn':
                logger.debug(f"      结束回合")
                return True
            
        except Exception as e:
            import traceback
            logger.error(f"      AI执行行动异常: {e}")
            logger.error(f"      行动类型: {action.action_type}, 角色: {action.character.name}")
            logger.error(f"      参数: {action.params}")
            traceback.print_exc()
            return False
        
        logger.warning(f"      未知行动类型: {action.action_type}")
        return False
    
    def deactivate(self) -> None:
        """停用AI"""
        self.is_active = False
    
    def activate(self) -> None:
        """激活AI"""
        self.is_active = True
    
    def __repr__(self) -> str:
        return f"<{self.name} for {self.faction.name}>"
