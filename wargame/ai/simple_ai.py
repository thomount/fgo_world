"""
简单AI - 基础决策逻辑
"""

from typing import TYPE_CHECKING, Optional, List, Tuple
from .base_ai import BaseAI, AIAction
from ..base.enums import TargetType, Direction
from ..utils.logger import get_logger

logger = get_logger('AI.SimpleAI')

if TYPE_CHECKING:
    from ..engine.game import Game
    from ..base.character import Character


class SimpleAI(BaseAI):
    """简单AI实现"""
    
    def __init__(self, faction: 'Faction', name: str = "SimpleAI"):
        """
        初始化简单AI
        
        Args:
            faction: 控制的阵营
            name: AI名称
        """
        super().__init__(faction, name)
    
    def decide_action(self, game: 'Game', character: 'Character') -> Optional[AIAction]:
        """
        决定角色的行动
        
        策略（优先级顺序）：
        1. 如果宝具可用且合适，使用宝具
        2. 如果技能可用且合适，使用技能
        3. 如果在攻击范围内且可以攻击，攻击
        4. 如果可以移动且还没移动，移动到更好的位置
        
        Args:
            game: 游戏实例
            character: 需要决策的角色
        
        Returns:
            AIAction对象，如果角色无法行动则返回None
        """
        # 检查can_act属性（不是方法）
        if not character.can_act:
            return None
        
        # 获取所有敌人
        enemies = self._get_enemies(game, character)
        if not enemies:
            return AIAction('end_turn', character)
        
        # 找到最近的敌人
        nearest_enemy = self._find_nearest_enemy(game, character, enemies)
        if not nearest_enemy:
            return AIAction('end_turn', character)
        
        # 尝试使用宝具（检查can_use_ultimate标志）
        if character.can_use_ultimate:
            ultimate_action = self._try_use_ultimate(game, character, enemies, nearest_enemy)
            if ultimate_action:
                return ultimate_action
        
        # 尝试使用技能（检查can_use_skills标志）
        if character.can_use_skills:
            skill_action = self._try_use_skill(game, character, enemies, nearest_enemy)
            if skill_action:
                return skill_action
        
        # 尝试攻击（检查can_use_basic_attack标志）
        if character.can_use_basic_attack:
            attack_action = self._try_attack(game, character, nearest_enemy)
            if attack_action:
                return attack_action
        
        # 最后考虑移动（如果还没移动）
        if character.can_move and not character.has_moved:
            move_action = self._try_move_to_enemy(game, character, nearest_enemy)
            if move_action:
                return move_action
        
        # 无法执行任何动作
        return AIAction('end_turn', character)
    
    def _get_enemies(self, game: 'Game', character: 'Character') -> List['Character']:
        """获取所有存活的敌人"""
        enemies = []
        char_faction = game.get_faction(character)
        
        if not char_faction:
            return enemies
        
        for faction in game.factions:
            if char_faction.is_enemy(faction):
                enemies.extend(faction.get_alive_characters())
        
        return enemies
    
    def _find_nearest_enemy(self, game: 'Game', character: 'Character', 
                           enemies: List['Character']) -> Optional['Character']:
        """找到最近的敌人"""
        char_pos = game.get_character_position(character)
        if not char_pos:
            return None
        
        nearest = None
        min_distance = float('inf')
        
        for enemy in enemies:
            enemy_pos = game.get_character_position(enemy)
            if enemy_pos:
                distance = abs(char_pos[0] - enemy_pos[0]) + abs(char_pos[1] - enemy_pos[1])
                if distance < min_distance:
                    min_distance = distance
                    nearest = enemy
        
        return nearest
    
    def _find_skill_target(self, game: 'Game', character: 'Character', 
                          skill, enemies: List['Character'], 
                          nearest_enemy: 'Character'):
        """
        为技能/宝具寻找合适的目标
        
        Args:
            game: 游戏实例
            character: 使用技能的角色
            skill: 技能或宝具对象
            enemies: 所有敌人列表
            nearest_enemy: 最近的敌人
        
        Returns:
            目标对象（可能是位置元组、角色对象或方向枚举），如果找不到则返回None
        """
        
        char_pos = game.get_character_position(character)
        if not char_pos:
            return None

        # 根据TargetType分别处理
        target_type = skill.target_type
        
        if target_type == TargetType.Self:
            # 对自身使用 - 对于AOE技能，检查范围内是否有敌人
            if hasattr(skill, 'tags') and 'AOE' in skill.tags:
                # 检查范围内是否有敌人
                skill_range = 2  # 默认范围
                if hasattr(skill, 'get_range'):
                    skill_range = skill.get_range()
                
                enemies_in_range = 0
                for enemy in enemies:
                    enemy_pos = game.get_character_position(enemy)
                    if enemy_pos:
                        distance = abs(char_pos[0] - enemy_pos[0]) + abs(char_pos[1] - enemy_pos[1])
                        if distance <= skill_range:
                            enemies_in_range += 1
                
                # 只有范围内有敌人才使用
                if enemies_in_range > 0:
                    logger.debug(f"{character.name} 可以使用AOE技能 {skill.name}，范围内有 {enemies_in_range} 个敌人")
                    return character
                else:
                    logger.debug(f"{character.name} 跳过AOE技能 {skill.name}，范围内没有敌人")
                    return None
            # 非AOE技能，直接返回
            return character
        
        elif target_type == TargetType.Direction:
            # 方向类型（冲锋技能等）
            return self._find_best_direction(game, character, enemies)
        
        elif target_type == TargetType.AllyInRange:
            # 友方单体（治疗、增益技能）
            return self._find_ally_target(game, character)
        
        elif target_type == TargetType.EnemyInRange:
            # 敌方单体（攻击技能）
            return self._find_enemy_target(game, character, nearest_enemy)
        
        elif target_type == TargetType.TileInRange:
            # 地图格子（AOE技能）
            return self._find_tile_target(game, character, nearest_enemy)
        
        elif target_type == TargetType.EmptyTileInRange:
            # 空地（召唤技能）
            return self._find_empty_tile_target(game, character)
        
        else:
            # 未知类型，默认作为敌方单体处理
            return self._find_enemy_target(game, character, nearest_enemy)
    
    def _find_enemy_target(self, game: 'Game', character: 'Character', 
                          nearest_enemy: 'Character') -> Optional['Character']:
        """寻找敌方单体目标"""
        char_pos = game.get_character_position(character)
        enemy_pos = game.get_character_position(nearest_enemy)
        
        if char_pos and enemy_pos:
            distance = abs(char_pos[0] - enemy_pos[0]) + abs(char_pos[1] - enemy_pos[1])
            if distance <= character.get_stat('RNG') + 2:
                return nearest_enemy
        return None
    
    def _find_ally_target(self, game: 'Game', character: 'Character') -> Optional['Character']:
        """寻找友方单体目标（简单策略：优先选择血量最低的友军）"""
        char_faction = game.get_faction(character)
        if not char_faction:
            return None
        
        char_pos = game.get_character_position(character)
        if not char_pos:
            return None
        
        allies = char_faction.get_alive_characters()
        best_target = None
        lowest_hp_ratio = 1.0
        
        for ally in allies:
            if ally == character:
                continue
            
            ally_pos = game.get_character_position(ally)
            if not ally_pos:
                continue
            
            distance = abs(char_pos[0] - ally_pos[0]) + abs(char_pos[1] - ally_pos[1])
            if distance <= character.get_stat('RNG') + 2:
                hp_ratio = ally.current_hp / ally.get_max_hp()
                if hp_ratio < lowest_hp_ratio:
                    lowest_hp_ratio = hp_ratio
                    best_target = ally
        
        return best_target
    
    def _find_tile_target(self, game: 'Game', character: 'Character', 
                         nearest_enemy: 'Character') -> Optional[Tuple[int, int]]:
        """寻找地图格子目标（用于AOE技能）"""
        char_pos = game.get_character_position(character)
        enemy_pos = game.get_character_position(nearest_enemy)
        
        if char_pos and enemy_pos:
            distance = abs(char_pos[0] - enemy_pos[0]) + abs(char_pos[1] - enemy_pos[1])
            if distance <= character.get_stat('RNG') + 2:
                return enemy_pos
        return None
    
    def _find_empty_tile_target(self, game: 'Game', character: 'Character') -> Optional[Tuple[int, int]]:
        """寻找空地目标（用于召唤技能）"""
        char_pos = game.get_character_position(character)
        if not char_pos:
            return None
        
        # 在角色周围寻找空地
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) <= 2:
                    target_pos = (char_pos[0] + dx, char_pos[1] + dy)
                    if (0 <= target_pos[0] < game.battle_map.width and 
                        0 <= target_pos[1] < game.battle_map.height and
                        game.get_character_at(*target_pos) is None):
                        return target_pos
        return None
    
    def _try_attack(self, game: 'Game', character: 'Character', 
                    target: 'Character') -> Optional[AIAction]:
        """尝试攻击目标"""
        # 检查是否已经攻击过（一回合只能攻击一次）
        if character.has_attacked:
            return None
        
        # 检查是否在攻击范围内
        char_pos = game.get_character_position(character)
        target_pos = game.get_character_position(target)
        
        if char_pos and target_pos:
            distance = abs(char_pos[0] - target_pos[0]) + abs(char_pos[1] - target_pos[1])
            if distance <= character.get_stat('RNG'):
                return AIAction('attack', character, target=target)
        
        return None
    
    def _try_use_skill(self, game: 'Game', character: 'Character',
                      enemies: List['Character'], nearest_enemy: 'Character') -> Optional[AIAction]:
        """尝试使用技能"""
        for i, skill in enumerate(character.skills):
            # 检查技能冷却是否完成
            if hasattr(skill, 'is_available') and not skill.is_available():
                continue
            
            # 寻找技能目标
            target = self._find_skill_target(game, character, skill, enemies, nearest_enemy)
            if target is not None:
                return AIAction('skill', character, skill_index=i, target=target)
        
        return None
    
    def _try_use_ultimate(self, game: 'Game', character: 'Character',
                         enemies: List['Character'], nearest_enemy: 'Character') -> Optional[AIAction]:
        """尝试使用宝具"""
        for i, ultimate in enumerate(character.ultimate_skills):
            # 检查宝具冷却是否完成
            if hasattr(ultimate, 'is_available') and not ultimate.is_available():
                continue
            
            # 寻找宝具目标
            target = self._find_skill_target(game, character, ultimate, enemies, nearest_enemy)
            if target is not None:
                return AIAction('ultimate', character, ultimate_index=i, target=target)
        
        return None
    
    def _find_best_direction(self, game: 'Game', character: 'Character',
                            enemies: List['Character']) -> Optional[Direction]:
        """找到能击中最多敌人的方向"""
        char_pos = game.get_character_position(character)
        if not char_pos:
            return None
        
        # 方向型技能的最大有效距离（可以根据实际技能调整）
        max_effective_range = 6  # 大部分方向型技能的有效范围
        
        best_direction = None
        max_hits = 0
        
        # 检查四个方向
        for direction in [Direction.Up, Direction.Down, Direction.Left, Direction.Right]:
            hits = 0
            # 检查该方向上在有效范围内的敌人
            for enemy in enemies:
                enemy_pos = game.get_character_position(enemy)
                if enemy_pos:
                    dx = enemy_pos[0] - char_pos[0]
                    dy = enemy_pos[1] - char_pos[1]
                    distance = abs(dx) + abs(dy)
                    
                    # 只统计在有效范围内的敌人
                    if distance > max_effective_range:
                        continue
                    
                    if direction == Direction.Up and dy < 0:
                        hits += 1
                    elif direction == Direction.Down and dy > 0:
                        hits += 1
                    elif direction == Direction.Left and dx < 0:
                        hits += 1
                    elif direction == Direction.Right and dx > 0:
                        hits += 1
            
            if hits > max_hits:
                max_hits = hits
                best_direction = direction
        
        logger.debug(f"  方向选择: 最佳方向={best_direction}, 可击中={max_hits}个敌人")
        return best_direction if max_hits > 0 else None
    
    def _try_move_to_enemy(self, game: 'Game', character: 'Character',
                          target: 'Character') -> Optional[AIAction]:
        """尝试向敌人移动"""
        char_pos = game.get_character_position(character)
        target_pos = game.get_character_position(target)
        
        if not char_pos or not target_pos:
            logger.debug(f"无法获取位置: {character.name}={char_pos}, 目标={target_pos}")
            return None
        
        move_distance = int(character.get_stat('SPD'))
        if move_distance <= 0:
            logger.debug(f"{character.name} 移动力为0，无法移动")
            return None
        
        logger.debug(f"AI移动: {character.name} 从 {char_pos} 向 {target.name}({target_pos}) 移动，速度={move_distance}")
        
        # 获取移动范围
        move_range = game.get_move_range(character)
        logger.debug(f"  可移动格子数: {len(move_range)}")
        
        if not move_range:
            logger.warning(f"  {character.name} 移动范围为空！")
            return None
        
        # 找到移动范围内最接近敌人的位置
        best_pos = None
        min_distance = float('inf')
        
        for pos in move_range:
            # 跳过当前位置
            if pos == char_pos:
                continue
            
            # 计算到目标的距离
            distance = abs(pos[0] - target_pos[0]) + abs(pos[1] - target_pos[1])
            if distance < min_distance:
                min_distance = distance
                best_pos = pos
        
        if best_pos and best_pos != char_pos:
            # 使用寻路系统找到路径
            path = game.find_path_to(character, best_pos[0], best_pos[1])
            if path:
                logger.debug(f"  找到路径: {char_pos} -> {best_pos}, 路径长度={len(path)-1}")
                return AIAction('move', character, position=best_pos)
            else:
                logger.warning(f"  无法找到到 {best_pos} 的路径！")
                return None
        
        logger.debug(f"  没有找到合适的移动位置")
        return None
