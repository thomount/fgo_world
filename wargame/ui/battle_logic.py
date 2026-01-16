"""
战斗逻辑控制器 - 负责战斗逻辑处理
"""

import pygame
from typing import Optional, Tuple, Set
from ..engine.game import Game, Faction, BattleResult
from ..base.character import Character
from ..base.skill import ActiveSkill
from ..base.area import Area, Circle
from .battle_state import BattleUIState, BattleState
from ..utils.logger import get_logger

logger = get_logger('UI.BattleLogic')


class BattleLogicController:
    """战斗逻辑控制器"""
    
    def __init__(self, game: Game):
        """
        初始化逻辑控制器
        
        Args:
            game: 游戏对象
        """
        self.game = game
        self.ui_state = BattleUIState()
        
        # 范围数据
        self.movable_positions: Set[Tuple[int, int]] = set()
        self.attackable_positions: Set[Tuple[int, int]] = set()
        self.skill_target_positions: Set[Tuple[int, int]] = set()
        
        # UI更新回调
        self.on_character_selected: Optional[callable] = None
        self.on_state_changed: Optional[callable] = None
        self.on_battle_end: Optional[callable] = None  # 战斗结束回调
    
    def can_control_character(self, character: Character) -> bool:
        """
        判断当前是否可以控制该角色
        
        Args:
            character: 角色对象
        
        Returns:
            是否可以控制
        """
        current_faction = self.game.get_current_faction()
        if not current_faction or not character.faction:
            return False
        
        # 如果当前阵营由AI控制，玩家无法操作
        if current_faction.is_ai_controlled():
            return False
        
        # 只有当前回合的阵营且是玩家控制的阵营才能操作
        return (character.faction.id == current_faction.id and 
                current_faction.is_player_controlled)
    
    def handle_grid_click(self, grid_pos: Tuple[int, int]) -> None:
        """
        处理格子点击
        
        Args:
            grid_pos: 格子坐标
        """
        # 检查该位置是否有角色
        clicked_character = self.game.get_character_at(grid_pos[0], grid_pos[1])
        
        # 技能目标选择状态
        if self.ui_state.is_skill_targeting():
            self._handle_skill_target_click(grid_pos, clicked_character)
            return
        
        # 角色已选中状态
        if self.ui_state.is_character_selected():
            self._handle_selected_character_click(grid_pos, clicked_character)
            return
        
        # 空闲状态 - 选中角色
        if clicked_character:
            self.select_character(clicked_character, grid_pos)
    
    def select_character(self, character: Character, position: Tuple[int, int]) -> None:
        """
        选中角色
        
        Args:
            character: 角色对象
            position: 角色位置
        """
        self.ui_state.select_character(character, position)
        logger.info(f"选中角色: {character.name} at {position}, HP:{character.current_hp}/{character.get_max_hp()}")
        
        # 只有可控制的角色才计算范围
        if self.can_control_character(character):
            self._calculate_ranges()
        else:
            logger.info(f"角色 {character.name} 不属于当前回合阵营，无法操作")
            self.movable_positions.clear()
            self.attackable_positions.clear()
        
        # 触发UI更新回调
        if self.on_character_selected:
            self.on_character_selected()
    
    def _calculate_ranges(self) -> None:
        """计算当前选中角色的移动和攻击范围"""
        if not self.ui_state.selected_character:
            return
        
        character = self.ui_state.selected_character
        
        # 计算移动范围
        if character.can_move and not character.has_moved:
            move_range_dict = self.game.get_move_range(character)
            # get_move_range返回字典{(x,y): remaining_points}，转换为集合
            self.movable_positions = set(move_range_dict.keys())
        else:
            self.movable_positions.clear()
        
        # 计算政击范围
        if character.can_use_basic_attack and not character.has_attacked:
            current_pos = self.ui_state.selected_position
            if current_pos:
                # 使用引擎提供的API获取政击范围
                self.attackable_positions = self.game.get_attackable_positions(
                    character, current_pos)
        else:
            self.attackable_positions.clear()
    
    def _handle_selected_character_click(self, grid_pos: Tuple[int, int], 
                                        clicked_character: Optional[Character]) -> None:
        """处理已选中角色状态下的点击"""
        selected = self.ui_state.selected_character
        
        # 点击自己 - 取消选择
        if clicked_character == selected:
            logger.info(f"取消选择角色: {selected.name}")
            self.ui_state.deselect_character()
            self.movable_positions.clear()
            self.attackable_positions.clear()
            return
        
        # 点击其他角色
        if clicked_character:
            # 如果是敌人且在攻击范围内 - 攻击
            if grid_pos in self.attackable_positions:
                self._perform_attack(selected, clicked_character)
            else:
                # 否则选中新角色
                self.select_character(clicked_character, grid_pos)
            return
        
        # 点击空地 - 移动
        if grid_pos in self.movable_positions:
            self._perform_move(selected, grid_pos)
        else:
            logger.info(f"位置 {grid_pos} 不在移动范围内")
    
    def _perform_move(self, character: Character, target_pos: Tuple[int, int]) -> None:
        """执行移动"""
        old_pos = self.game.get_character_position(character)
        if self.game.move_character(character, target_pos[0], target_pos[1]):
            # move_character 已经自动更新 has_moved 状态
            logger.info(f"{character.name} 从 {old_pos} 移动到 {target_pos}")
            
            # 更新选中位置并重新计算范围
            self.ui_state.selected_position = target_pos
            self._calculate_ranges()
            
            # 触发UI更新
            if self.on_state_changed:
                self.on_state_changed()
        else:
            logger.warning(f"移动失败: {character.name} -> {target_pos}")
    
    def _perform_attack(self, attacker: Character, target: Character) -> None:
        """执行普通攻击"""
        if not attacker.basic_attack:
            logger.warning(f"{attacker.name} 没有普通攻击技能")
            return
        
        # 执行攻击（make_attack 已经自动更新 has_attacked 状态）
        attacker.basic_attack.execute(self.game, target)
        
        logger.info(f"{attacker.name} 攻击 {target.name}, 目标剩余HP: {target.current_hp}/{target.get_max_hp()}")
        
        # 重新计算范围
        self._calculate_ranges()
        
        # 触发UI更新
        if self.on_state_changed:
            self.on_state_changed()
    
    def _handle_skill_target_click(self, grid_pos: Tuple[int, int], 
                                   clicked_character: Optional[Character]) -> None:
        """处理技能目标选择"""
        if not self.ui_state.active_skill:
            return
        
        skill = self.ui_state.active_skill
        character = self.ui_state.selected_character
        
        # 检查是否在技能范围内
        if grid_pos not in self.skill_target_positions:
            logger.info(f"位置 {grid_pos} 不在技能范围内")
            return
        
        # 执行技能
        logger.info(f"{character.name} 使用技能 {skill.name} 目标: {grid_pos}")
        
        try:
            from ..base.enums import TargetType
            
            # 获取角色当前位置（用于Direction类型）
            character_pos = self.game.get_character_position(character)
            
            # 根据技能目标类型决定传递什么参数
            if skill.target_type in (TargetType.EnemyInRange, TargetType.AllyInRange):
                # 需要角色目标
                if clicked_character:
                    skill.perform(self.game, clicked_character)
                else:
                    logger.warning(f"技能 {skill.name} 需要角色目标，但点击位置没有角色")
                    return
            elif skill.target_type in (TargetType.TileInRange, TargetType.EmptyTileInRange):
                # 需要位置目标
                skill.perform(self.game, grid_pos)
            elif skill.target_type == TargetType.Direction:
                # 需要方向目标：根据选中的相邻格子计算方向
                from ..base.utils import pos_to_direction
                direction = pos_to_direction(character_pos, grid_pos)
                if direction is not None:
                    skill.perform(self.game, direction)
                else:
                    logger.warning(f"无法从位置 {character_pos} 到 {grid_pos} 计算方向")
                    return
            elif skill.target_type == TargetType.Self:
                # 对自己释放
                skill.perform(self.game, character)
            else:
                # 其他类型暂不支持
                logger.warning(f"技能 {skill.name} 的目标类型 {skill.target_type} 暂不支持")
                return
            
            # skill.perform 会自动更新 current_cooldown 和 has_used_skill 状态
            
            logger.info(f"技能 {skill.name} 释放成功")
            
        except Exception as e:
            logger.error(f"技能释放失败: {e}", exc_info=True)
        
        # 清除技能目标选择状态
        self.ui_state.cancel_skill_targeting()
        self.skill_target_positions.clear()
        
        # 更新角色位置（位移技能可能改变角色位置）
        new_pos = self.game.get_character_position(character)
        if new_pos:
            self.ui_state.selected_position = new_pos
        
        # 重新计算范围（特别重要：位移技能后需要更新攻击范围）
        self._calculate_ranges()
        
        # 触发UI更新（更新技能冷却等信息）
        if self.on_state_changed:
            self.on_state_changed()

    def use_skill(self, skill: ActiveSkill) -> None:
        """
        使用技能
        
        Args:
            skill: 技能对象
        """
        if not skill.is_available():
            logger.warning(f"技能 {skill.name} 不可用: CD={skill.current_cooldown}/{skill.cool_down_turn()}")
            return
        
        character = self.ui_state.selected_character
        if not character:
            return
        
        logger.info(f"准备使用技能: {skill.name}")
        
        # 计算技能范围
        self._calculate_skill_range(skill)
        
        # 进入技能目标选择状态
        self.ui_state.start_skill_targeting(skill)
    
    def _calculate_skill_range(self, skill: ActiveSkill) -> None:
        """计算技能范围"""
        if not self.ui_state.selected_character or not self.ui_state.selected_position:
            return
        
        character = self.ui_state.selected_character
        center_pos = self.ui_state.selected_position
        
        # 获取技能的目标区域
        if hasattr(skill, 'target_area') and skill.target_area:
            area = skill.target_area
            
            # 根据区域类型计算范围
            if isinstance(area, Circle):
                from ..base.utils import get_circle_positions
                radius = area.radius
                all_positions = get_circle_positions(center_pos, radius, self.game.battle_map)
            else:
                # 其他区域类型的处理
                all_positions = {center_pos}
        else:
            # 默认使用技能的目标范围
            if hasattr(skill, 'target_range') and callable(skill.target_range):
                skill_range = skill.target_range()
            else:
                # 如果没有定义target_range，使用角色攻击范围
                skill_range = int(character.get_stat('RNG'))
            from ..base.utils import get_circle_positions
            all_positions = get_circle_positions(center_pos, skill_range, self.game.battle_map)
        
        # 根据技能目标类型过滤位置
        from ..base.enums import TargetType
        
        if skill.target_type == TargetType.Self:
            # 对自己释放：只显示自己的位置
            self.skill_target_positions = {center_pos}
        elif skill.target_type == TargetType.AllyInRange:
            # 只保留有友方单位的位置
            self.skill_target_positions = {
                pos for pos in all_positions
                if self._is_ally_at(pos, character)
            }
        elif skill.target_type == TargetType.EnemyInRange:
            # 只保留有敌方单位的位置
            self.skill_target_positions = {
                pos for pos in all_positions
                if self._is_enemy_at(pos, character)
            }
        elif skill.target_type == TargetType.EmptyTileInRange:
            # 只保留空地（没有角色且没有障碍物）
            self.skill_target_positions = {
                pos for pos in all_positions
                if self._is_empty_tile(pos)
            }
        elif skill.target_type == TargetType.Direction:
            # 方向选择：仅显示上下左右四个相邻格子
            cx, cy = center_pos
            adjacent_positions = [
                (cx, cy - 1),  # 上
                (cx, cy + 1),  # 下
                (cx - 1, cy),  # 左
                (cx + 1, cy),  # 右
            ]
            self.skill_target_positions = {
                pos for pos in adjacent_positions
                if self.game.battle_map.is_valid_position(pos[0], pos[1])
            }
        else:
            # 其他类型（TileInRange等）保留所有位置
            self.skill_target_positions = all_positions
        
        logger.info(f"技能 {skill.name} 范围: {len(self.skill_target_positions)} 个格子")
    
    def _is_ally_at(self, pos: Tuple[int, int], character: Character) -> bool:
        """检查位置是否有友方单位"""
        target = self.game.get_character_at(pos[0], pos[1])
        if not target or not character.faction:
            return False
        return target.faction and target.faction.id == character.faction.id
    
    def _is_enemy_at(self, pos: Tuple[int, int], character: Character) -> bool:
        """检查位置是否有敌方单位"""
        target = self.game.get_character_at(pos[0], pos[1])
        if not target or not character.faction:
            return False
        return (target.faction and 
                target.faction.id in character.faction.enemy_factions)
    
    def _is_empty_tile(self, pos: Tuple[int, int]) -> bool:
        """检查位置是否为空地（没有角色且没有障碍物）"""
        # 检查是否有角色
        if self.game.get_character_at(pos[0], pos[1]):
            return False
        # 检查地形是否可通行
        terrain = self.game.battle_map.get_terrain(pos[0], pos[1])
        if terrain and not terrain.is_passable():
            return False
        return True
    
    def handle_keyboard(self, event: pygame.event.Event) -> None:
        """处理键盘输入"""
        if not self.ui_state.is_character_selected():
            return
        
        character = self.ui_state.selected_character
        if not character or not self.can_control_character(character):
            return
        
        # ESC - 取消选择
        if event.key == pygame.K_ESCAPE:
            if self.ui_state.is_skill_targeting():
                logger.info("取消技能选择")
                self.ui_state.cancel_skill_targeting()
                self.skill_target_positions.clear()
            else:
                logger.info(f"取消选择角色: {character.name}")
                self.ui_state.deselect_character()
                self.movable_positions.clear()
                self.attackable_positions.clear()
            return
        
        # 1-4 - 使用普通技能
        skill_index = None
        if event.key == pygame.K_1:
            skill_index = 0
        elif event.key == pygame.K_2:
            skill_index = 1
        elif event.key == pygame.K_3:
            skill_index = 2
        elif event.key == pygame.K_4:
            skill_index = 3
        
        if skill_index is not None and skill_index < len(character.skills):
            skill = character.skills[skill_index]
            self.use_skill(skill)
            return
        
        # 5-9 - 使用宝具技能
        ultimate_index = None
        if event.key == pygame.K_5:
            ultimate_index = 0
        elif event.key == pygame.K_6:
            ultimate_index = 1
        elif event.key == pygame.K_7:
            ultimate_index = 2
        elif event.key == pygame.K_8:
            ultimate_index = 3
        elif event.key == pygame.K_9:
            ultimate_index = 4
        
        if ultimate_index is not None and ultimate_index < len(character.ultimate_skills):
            skill = character.ultimate_skills[ultimate_index]
            self.use_skill(skill)
    
    def end_turn(self) -> None:
        """结束回合"""
        logger.info("=" * 60)
        logger.info(f"回合 {self.game.current_turn} 结束")
        
        # 结束当前阵营回合（会自动检查胜利条件）
        current_faction = self.game.get_current_faction()
        if current_faction:
            logger.info(f"阵营 {current_faction.name} 回合结束")
            battle_result = self.game.end_faction_turn(current_faction)
            
            # 检查战斗是否结束
            if battle_result != BattleResult.CONTINUE:
                logger.info(f"战斗结束: {battle_result.value}")
                # 触发战斗结束回调
                if self.on_battle_end:
                    self.on_battle_end(battle_result)
                return
        
        # 切换到下一个阵营
        next_faction = self.game.next_faction()
        
        # 开始新阵营回合
        if next_faction:
            logger.info(f"阵营 {next_faction.name} 回合开始")
            self.game.start_faction_turn(next_faction)
        
        logger.info("=" * 60)
        
        # 清除选择
        self.ui_state.deselect_character()
        self.movable_positions.clear()
        self.attackable_positions.clear()
        self.skill_target_positions.clear()
        
        # 触发UI更新（更新回合信息和cd等）
        if self.on_state_changed:
            self.on_state_changed()
