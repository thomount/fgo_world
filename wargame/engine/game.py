"""
战斗引擎 - 游戏核心逻辑
"""

from typing import List, Dict, Tuple, Optional, Callable, Set
from enum import Enum
from ..base.character import Character
from ..base.buff import Buff, StatsBuff, PassiveBuff, BuffTiming
from ..base.enums import TriggerTiming, Direction
from ..base.area import Area


class BattleResult(Enum):
    """战斗结果"""
    CONTINUE = "continue"  # 继续战斗
    WIN = "win"            # 胜利
    LOSE = "lose"          # 失败
    DRAW = "draw"          # 平局


class Faction:
    """阵营"""
    
    def __init__(self, name: str, faction_id: int, is_player_controlled: bool = False):
        """
        初始化阵营
        
        Args:
            name: 阵营名称
            faction_id: 阵营ID
            is_player_controlled: 是否由玩家控制
        """
        self.name = name
        self.id = faction_id
        self.is_player_controlled = is_player_controlled
        self.characters: List[Character] = []
        self.enemy_factions: List[int] = []  # 敌对阵营ID列表
        self.ai = None  # AI控制器（如果有）
    
    def add_character(self, character: Character) -> None:
        """添加角色到阵营"""
        character.faction = self
        self.characters.append(character)
    
    def remove_character(self, character: Character) -> None:
        """从阵营移除角色"""
        if character in self.characters:
            self.characters.remove(character)
            character.faction = None
    
    def is_enemy(self, other_faction: 'Faction') -> bool:
        """判断是否为敌对阵营"""
        return other_faction.id in self.enemy_factions
    
    def get_alive_characters(self) -> List[Character]:
        """获取存活的角色"""
        return [c for c in self.characters if c.is_alive]
    
    def set_ai(self, ai) -> None:
        """设置阵营AI"""
        self.ai = ai
    
    def is_ai_controlled(self) -> bool:
        """是否由AI控制"""
        return self.ai is not None and self.ai.is_active and not self.is_player_controlled
    
    def __repr__(self) -> str:
        return f"<Faction {self.name} ({len(self.get_alive_characters())}/{len(self.characters)} alive)>"


class Game:
    """游戏引擎主类"""
    
    def __init__(self, battle_map=None, max_turns: int = 50):
        """
        初始化游戏
        
        Args:
            battle_map: 战斗地图
            max_turns: 最大回合数
        """
        self.battle_map = battle_map
        self.max_turns = max_turns
        self.current_turn = 0
        
        # 阵营列表
        self.factions: List[Faction] = []
        # 当前正在处理的阵营（用于在赋予Buff时判定更新时机）
        self.current_processing_faction: Optional[Faction] = None
        # 当前阵营索引（用于UI控制的回合制游戏）
        self.current_faction_index: int = 0
        
        # 角色位置记录 {character: (x, y)}
        self.character_positions: Dict[Character, Tuple[int, int]] = {}
        
        # 胜利条件检查函数
        self.victory_condition: Optional[Callable[['Game'], BattleResult]] = None
        
        # 事件回调
        self.event_callbacks: Dict[str, List[Callable]] = {
            'turn_start': [],
            'turn_end': [],
            'character_death': [],
            'damage_dealt': [],
            'buff_applied': []
        }
    
    def add_faction(self, faction: Faction) -> None:
        """添加阵营"""
        self.factions.append(faction)
    
    def get_faction(self, character: Character) -> Optional[Faction]:
        """
        获取角色所属的阵营
        
        Args:
            character: 角色
        
        Returns:
            角色所属的阵营，如果未找到则返回None
        """
        return character.faction
    
    def set_victory_condition(self, condition: Callable[['Game'], BattleResult]) -> None:
        """设置胜利条件检查函数"""
        self.victory_condition = condition
    
    def register_event(self, event_name: str, callback: Callable) -> None:
        """
        注册事件回调
        
        Args:
            event_name: 事件名称
            callback: 回调函数
        """
        if event_name in self.event_callbacks:
            self.event_callbacks[event_name].append(callback)
    
    def trigger_event(self, event_name: str, **kwargs) -> None:
        """触发事件"""
        if event_name in self.event_callbacks:
            for callback in self.event_callbacks[event_name]:
                callback(self, **kwargs)
    
    # ========== 位置相关接口 ==========
    
    def place_character(self, character: Character, x: int, y: int) -> bool:
        """
        放置角色到指定位置
        
        Args:
            character: 角色
            x, y: 坐标
        
        Returns:
            是否成功
        """
        # 检查位置是否可用
        if self.get_character_at(x, y) is not None:
            return False
        
        self.character_positions[character] = (x, y)
        return True
    
    def move_character(self, character: Character, x: int, y: int) -> bool:
        """
        移动角色
        
        Args:
            character: 角色
            x, y: 目标坐标
        
        Returns:
            是否成功
        """
        if character not in self.character_positions:
            return False
        
        # 检查目标位置是否可用
        if self.get_character_at(x, y) is not None:
            return False
        
        # 如果有地图，检查地形
        if self.battle_map:
            if not self.battle_map.is_passable(x, y, character):
                return False
        
        old_pos = self.character_positions[character]
        self.character_positions[character] = (x, y)
        
        # 处理地形进入/离开效果
        if self.battle_map:
            old_terrain = self.battle_map.get_terrain(old_pos[0], old_pos[1])
            new_terrain = self.battle_map.get_terrain(x, y)
            
            if old_terrain:
                old_terrain.on_leave(self, character, old_pos[0], old_pos[1])
            
            if new_terrain:
                new_terrain.on_enter(self, character, x, y)
            
            # 处理特殊地形效果（如冰面滑动）
            if new_terrain and new_terrain.special_effect == 'ice_slide':
                from ..map.effects import TerrainEffects
                final_pos = TerrainEffects.apply_ice_slide(
                    self, self.battle_map, character, old_pos, (x, y)
                )
                if final_pos != (x, y):
                    self.character_positions[character] = final_pos
                    x, y = final_pos
            
            # 触发交互点
            if new_terrain and new_terrain.special_effect == 'trigger_event':
                from ..map.effects import TerrainEffects
                TerrainEffects.apply_trigger_event(self, self.battle_map, character, x, y)
        
        # 更新行为追踪
        character.turn_actions['moved'] = True
        character.has_moved = True  # 自动更新移动状态标志
        
        # 触发移动后事件
        self._trigger_timing(character, TriggerTiming.AfterMove, old_pos=old_pos, new_pos=(x, y))
        
        return True
    
    def get_character_position(self, character: Character) -> Optional[Tuple[int, int]]:
        """获取角色位置"""
        return self.character_positions.get(character)
    
    def get_character_at(self, x: int, y: int) -> Optional[Character]:
        """获取指定位置的角色"""
        for char, pos in self.character_positions.items():
            if pos == (x, y) and char.is_alive:
                return char
        return None
    
    def get_distance(self, char1: Character, char2: Character) -> int:
        """
        获取两个角色之间的曼哈顿距离
        
        Args:
            char1: 角色1
            char2: 角色2
        
        Returns:
            距离
        """
        pos1 = self.get_character_position(char1)
        pos2 = self.get_character_position(char2)
        
        if pos1 is None or pos2 is None:
            return float('inf')
        
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    # ========== 范围查询接口 ==========
    
    def get_characters_in_area(self, area: Area, alive_only: bool = True) -> List[Character]:
        """
        获取区域内的所有角色
        
        Args:
            area: 区域
            alive_only: 是否只包含存活角色
        
        Returns:
            角色列表
        """
        characters = []
        for char, pos in self.character_positions.items():
            if alive_only and not char.is_alive:
                continue
            if area.contains(pos[0], pos[1]):
                characters.append(char)
        return characters
    
    def get_enemies_in_area(self, area: Area, faction: Faction) -> List[Character]:
        """
        获取区域内的敌方角色
        
        Args:
            area: 区域
            faction: 己方阵营
        
        Returns:
            敌方角色列表
        """
        characters = self.get_characters_in_area(area, alive_only=True)
        return [c for c in characters if c.faction and faction.is_enemy(c.faction)]
    
    def get_allies_in_area(self, area: Area, faction: Faction) -> List[Character]:
        """
        获取区域内的友方角色
        
        Args:
            area: 区域
            faction: 己方阵营
        
        Returns:
            友方角色列表
        """
        characters = self.get_characters_in_area(area, alive_only=True)
        return [c for c in characters if c.faction and c.faction.id == faction.id]
    
    def get_attackable_positions(
        self,
        character: Character,
        center: Optional[Tuple[int, int]] = None,
        attack_range: Optional[int] = None
    ) -> Set[Tuple[int, int]]:
        """
        获取角色可攻击的位置
        
        Args:
            character: 角色
            center: 中心位置（默认使用角色当前位置）
            attack_range: 攻击范围（默认使用角色RNG属性）
        
        Returns:
            可攻击的位置集合
        """
        if center is None:
            center = self.get_character_position(character)
            if center is None:
                return set()
        
        if attack_range is None:
            attack_range = int(character.get_stat('RNG'))
        
        positions = set()
        if not character.faction:
            return positions
        
        # 遍历所有敌方角色
        for faction in self.factions:
            if faction.id in character.faction.enemy_factions:
                for enemy in faction.get_alive_characters():
                    enemy_pos = self.get_character_position(enemy)
                    if enemy_pos:
                        from ..base.utils import manhattan_distance
                        distance = manhattan_distance(center, enemy_pos)
                        if distance <= attack_range:
                            positions.add(enemy_pos)
        
        return positions
    
    # ========== 地图相关接口 ==========
    
    def get_move_range(
        self,
        character: Character,
        move_points: Optional[int] = None
    ) -> Dict[Tuple[int, int], int]:
        """
        获取角色的移动范围
        
        Args:
            character: 角色
            move_points: 移动力（可选，默认使用角色的速度）
        
        Returns:
            {(x, y): remaining_points} 可达位置及剩余移动力
        """
        if not self.battle_map:
            return {}
        
        pos = self.get_character_position(character)
        if pos is None:
            return {}
        
        if move_points is None:
            move_points = int(character.get_stat('SPD'))
        
        # 获取被占用的位置（只包含敌对阵营的角色）
        char_faction = self.get_faction(character)
        occupied = set()
        for other_char, other_pos in self.character_positions.items():
            if other_char != character:
                other_faction = self.get_faction(other_char)
                # 只有敌对阵营的角色才阻挡移动
                if char_faction and other_faction and char_faction.is_enemy(other_faction):
                    occupied.add(other_pos)
        
        return self.battle_map.calculate_move_range(
            pos[0], pos[1], move_points, character, occupied
        )
    
    def find_path_to(
        self,
        character: Character,
        target_x: int,
        target_y: int
    ) -> Optional[List[Tuple[int, int]]]:
        """
        查找到目标位置的路径
        
        Args:
            character: 角色
            target_x, target_y: 目标位置
        
        Returns:
            路径列表，若无法到达则返回None
        """
        if not self.battle_map:
            return None
        
        pos = self.get_character_position(character)
        if pos is None:
            return None
        
        # 获取被占用的位置（只包含敌对阵营的角色）
        char_faction = self.get_faction(character)
        occupied = set()
        for other_char, other_pos in self.character_positions.items():
            if other_char != character:
                other_faction = self.get_faction(other_char)
                # 只有敌对阵营的角色才阻挡移动
                if char_faction and other_faction and char_faction.is_enemy(other_faction):
                    occupied.add(other_pos)
        
        from ..utils.logger import get_logger
        logger = get_logger('Game.PathFinding')
        logger.debug(f"寻路: {character.name} {pos} -> ({target_x}, {target_y}), 阻挡位置数: {len(occupied)}")
        if occupied:
            logger.debug(f"  敌方位置: {sorted(list(occupied)[:5])}{'...' if len(occupied) > 5 else ''}")
        
        path = self.battle_map.find_path(
            pos[0], pos[1], target_x, target_y, character, occupied
        )
        
        if path:
            logger.debug(f"  找到路径，长度: {len(path)-1}")
        else:
            logger.debug(f"  未找到路径")
        
        return path
    
    def can_move_to(self, character: Character, x: int, y: int) -> bool:
        """
        判断角色是否可以移动到指定位置
        
        Args:
            character: 角色
            x, y: 目标位置
        
        Returns:
            是否可以移动
        """
        # 检查位置是否被敌对阵营占用
        target_char = self.get_character_at(x, y)
        if target_char is not None:
            # 如果目标位置有角色，检查是否为敌对阵营
            char_faction = self.get_faction(character)
            target_faction = self.get_faction(target_char)
            # 只有敌对阵营才阻挡移动（同阵营可以穿过，但不能停在同一格）
            if char_faction and target_faction and char_faction.is_enemy(target_faction):
                return False
            # 同阵营的角色也不能停在同一格
            if target_char != character:
                return False
        
        # 检查地形
        if self.battle_map:
            if not self.battle_map.is_passable(x, y, character):
                return False
        
        # 检查是否在移动范围内
        move_range = self.get_move_range(character)
        return (x, y) in move_range
    
    # ========== 位移相关接口 ==========
    
    def teleport_character(
        self,
        character: Character,
        target_x: int,
        target_y: int,
        ignore_terrain: bool = True
    ) -> bool:
        """
        瞬移角色（无视地形和占用，常用于技能效果）
        
        Args:
            character: 角色
            target_x, target_y: 目标位置
            ignore_terrain: 是否无视地形限制
        
        Returns:
            是否成功
        """
        if character not in self.character_positions:
            return False
        
        # 检查地图边界
        if self.battle_map:
            if not self.battle_map.is_valid_position(target_x, target_y):
                return False
            
            # 如果不无视地形，检查通行性
            if not ignore_terrain:
                if not self.battle_map.is_passable(target_x, target_y, character):
                    return False
        
        # 检查目标位置是否被占用
        if self.get_character_at(target_x, target_y) is not None:
            return False
        
        old_pos = self.character_positions[character]
        self.character_positions[character] = (target_x, target_y)
        
        # 触发移动后事件
        self._trigger_timing(character, TriggerTiming.AfterMove, 
                           old_pos=old_pos, new_pos=(target_x, target_y))
        
        return True
    
    def push_character(
        self,
        character: Character,
        direction: 'Direction',
        distance: int,
        ignore_terrain: bool = False
    ) -> tuple[int, int]:
        """
        推动角色（沿方向移动指定距离）
        
        Args:
            character: 角色
            direction: 推动方向
            distance: 推动距离
            ignore_terrain: 是否无视地形（瞬移模式）
        
        Returns:
            最终位置 (x, y)
        """
        current_pos = self.get_character_position(character)
        if not current_pos:
            return current_pos
        
        x, y = current_pos
        
        # Direction枚举值转换为方向偏移
        direction_offsets = {
            Direction.Up: (0, -1),
            Direction.Down: (0, 1),
            Direction.Left: (-1, 0),
            Direction.Right: (1, 0)
        }
        dx, dy = direction_offsets[direction]
        
        # 逐步移动
        for i in range(distance):
            next_x = x + dx
            next_y = y + dy
            
            # 检查边界
            if not (0 <= next_x < self.battle_map.width and 0 <= next_y < self.battle_map.height):
                break
            
            # 检查是否有其他角色
            if self.get_character_at(next_x, next_y):
                break
            
            # 检查地形（如果不无视地形）
            if not ignore_terrain and not character.ignore_terrain:
                terrain = self.battle_map.get_terrain(next_x, next_y)
                if terrain and not terrain.is_passable():
                    break
            
            # 移动到下一个位置
            x, y = next_x, next_y
        
        # 执行移动
        if (x, y) != current_pos:
            self.character_positions[character] = (x, y)
            self._trigger_timing(character, TriggerTiming.AfterMove,
                               old_pos=current_pos, new_pos=(x, y))
        
        return (x, y)
    
    def swap_positions(self, char1: Character, char2: Character) -> bool:
        """
        交换两个角色的位置
        
        Args:
            char1: 角色1
            char2: 角色2
        
        Returns:
            是否成功
        """
        pos1 = self.get_character_position(char1)
        pos2 = self.get_character_position(char2)
        
        if not pos1 or not pos2:
            return False
        
        # 交换位置
        self.character_positions[char1] = pos2
        self.character_positions[char2] = pos1
        
        # 触发移动事件
        self._trigger_timing(char1, TriggerTiming.AfterMove, old_pos=pos1, new_pos=pos2)
        self._trigger_timing(char2, TriggerTiming.AfterMove, old_pos=pos2, new_pos=pos1)
        
        return True
    
    # ========== Buff相关接口 ==========
    
    def give_buff(self, name: str, target: Character, turn_duration: int, buff: Buff) -> None:
        """
        给予角色Buff（蛇形命名）
        
        Args:
            name: Buff名称
            target: 目标角色
            turn_duration: 持续回合数
            buff: Buff对象
        """
        buff.name = name
        buff.duration = turn_duration

        # 根据当前处理的阵营与目标阵营，动态设置Buff的更新时机
        # 规则：如果当前处于该角色阵营的回合，则为 InTurn；否则为 OutTurn
        # 所有非永久Buff都遵循此原则（仅在有阵营上下文时）
        if (not buff.is_permanent and 
            self.current_processing_faction is not None and 
            target.faction is not None):
            is_target_turn = self.current_processing_faction == target.faction
            buff.timing = BuffTiming.InTurn if is_target_turn else BuffTiming.OutTurn
        
        target.add_buff(buff)
        
        self.trigger_event('buff_applied', target=target, buff=buff)

    # 兼容旧命名
    def GiveBuff(self, name: str, target: Character, turn_duration: int, buff: Buff) -> None:
        self.give_buff(name, target, turn_duration, buff)
    
    def remove_buff(self, target: Character, count: int = 1, beneficial: bool = False) -> List[Buff]:
        """
        移除角色的Buff（蛇形命名）
        """
        buffs_to_remove = []
        
        for buff in target.buffs:
            if len(buffs_to_remove) >= count:
                break
            if buff.is_beneficial == beneficial and buff.is_dispellable:
                buffs_to_remove.append(buff)
        
        for buff in buffs_to_remove:
            target.remove_buff(buff)
        
        return buffs_to_remove

    # 兼容旧命名
    def RemoveBuff(self, target: Character, count: int = 1, beneficial: bool = False) -> List[Buff]:
        return self.remove_buff(target, count=count, beneficial=beneficial)
    
    def get_allies_in_range(self, character: Character, center: Tuple[int, int], range_val: int) -> List[Character]:
        """
        获取范围内的所有友军（包括自己）（蛇形命名）
        """
        allies = []
        faction = self.get_faction(character)
        if not faction:
            return allies
        
        for ally in faction.characters:
            if not ally.is_alive:
                continue
            pos = self.get_character_position(ally)
            if pos is None:
                continue
            # 计算曼哈顿距离
            distance = abs(pos[0] - center[0]) + abs(pos[1] - center[1])
            if distance <= range_val:
                allies.append(ally)
        
        return allies

    # 兼容旧命名
    def GetAlliesInRange(self, character: Character, center: Tuple[int, int], range_val: int) -> List[Character]:
        return self.get_allies_in_range(character, center, range_val)
    
    def remove_all_debuffs(self, target: Character) -> List[Buff]:
        """
        移除角色的所有减益效果（蛇形命名）
        """
        debuffs = [b for b in target.buffs if not b.is_beneficial and b.is_dispellable]
        for buff in debuffs:
            target.remove_buff(buff)
        return debuffs

    # 兼容旧命名
    def RemoveAllDebuffs(self, target: Character) -> List[Buff]:
        return self.remove_all_debuffs(target)
    
    # ========== 召唤物相关接口 ==========
    
    def summon_character(
        self,
        summoner: Character,
        summon: Character,
        x: int,
        y: int,
        duration: Optional[int] = None,
        max_distance: Optional[int] = None
    ) -> bool:
        """
        召唤角色到战场
        
        Args:
            summoner: 召唤者
            summon: 召唤物
            x, y: 召唤位置
            duration: 持续回合数（None表示永久）
            max_distance: 与召唤者的最大距离（None表示无限制）
        
        Returns:
            是否成功召唤
        """
        # 检查位置是否可用
        if self.get_character_at(x, y) is not None:
            return False
        
        # 设置召唤物属性
        summon.is_summon = True
        summon.summoner = summoner
        summon.summon_duration = duration
        summon.max_distance_from_summoner = max_distance
        
        # 将召唤物加入召唤者的阵营
        if summoner.faction:
            summoner.faction.add_character(summon)
        
        # 将召唤物添加到召唤者的召唤列表
        summoner.summons.append(summon)
        
        # 放置召唤物
        self.place_character(summon, x, y)
        
        return True
    
    def remove_summon(self, summon: Character) -> None:
        """
        移除召唤物
        
        Args:
            summon: 召唤物
        """
        if not summon.is_summon:
            return
        
        # 从召唤者的召唤列表中移除
        if summon.summoner and summon in summon.summoner.summons:
            summon.summoner.summons.remove(summon)
        
        # 从阵营中移除
        if summon.faction:
            summon.faction.remove_character(summon)
        
        # 从位置记录中移除
        if summon in self.character_positions:
            del self.character_positions[summon]
        
        # 标记为死亡
        summon.is_alive = False
    
    def update_summons(self, character: Character) -> None:
        """
        更新角色的所有召唤物
        
        Args:
            character: 召唤者
        """
        summons_to_remove = []
        
        for summon in character.summons[:]:
            # 更新持续时间
            if summon.summon_duration is not None:
                summon.summon_duration -= 1
                if summon.summon_duration <= 0:
                    summons_to_remove.append(summon)
                    continue
            
            # 检查距离限制
            if summon.max_distance_from_summoner is not None:
                distance = self.get_distance(character, summon)
                if distance > summon.max_distance_from_summoner:
                    summons_to_remove.append(summon)
                    continue
        
        # 移除过期或超距离的召唤物
        for summon in summons_to_remove:
            self.remove_summon(summon)
    
    # ========== 伤害和治疗接口 ==========
    
    def make_attack(self, source: Character, target: Character, amount: float) -> float:
        """
        进行攻击
        
        Args:
            source: 攻击来源
            target: 攻击目标
            amount: 基础伤害
        
        Returns:
            实际造成的伤害
        """
        # 更新行为追踪和状态标志
        source.turn_actions['used_basic_attack'] = True
        source.has_attacked = True  # 自动更新攻击状态标志
        
        # 触发受到攻击前事件
        self._trigger_timing(target, TriggerTiming.BeforeAttacked, source=source, amount=amount)
        
        # 触发攻击时事件（法球效果）
        self._trigger_timing(source, TriggerTiming.OnAttack, target=target, amount=amount)
        
        # 检查是否有无视防御buff
        has_armor_pierce = False
        from wargame.base.special_buffs import ArmorPierceBuff
        for buff in source.buffs:
            if isinstance(buff, ArmorPierceBuff):
                has_armor_pierce = True
                break
        
        # 计算实际伤害（考虑防御，除非有无视防御）
        if has_armor_pierce:
            actual_damage = int(max(1, amount))
        else:
            defense = target.get_stat('DEF')
            actual_damage = int(max(1, amount - defense))
        
        # 创建伤害对象用于伤害前修改（如无敌效果）
        class DamageInfo:
            def __init__(self, amount):
                self.amount = amount
        
        damage_info = DamageInfo(actual_damage)
        
        # 触发受到伤害前事件（允许无敌等效果修改伤害）
        self._trigger_timing(target, TriggerTiming.BeforeDamage, damage=damage_info)
        
        # 更新实际伤害（可能被无敌或其他效果修改）
        actual_damage = damage_info.amount
        
        # 造成伤害
        dealt_damage = target.take_damage(actual_damage)
        
        # 触发受到伤害后事件
        self._trigger_timing(target, TriggerTiming.AfterDamaged, source=source, damage=dealt_damage)
        
        # 检查是否致命伤
        if target.current_hp == 0:
            self._trigger_timing(target, TriggerTiming.OnLethalDamage, source=source, damage=dealt_damage)
        
        # 触发造成伤害事件
        self._trigger_timing(source, TriggerTiming.AfterDealDamage, target=target, damage=dealt_damage)
        
        # 处理死亡
        if not target.is_alive:
            self._handle_character_death(target, source)
        
        self.trigger_event('damage_dealt', source=source, target=target, damage=dealt_damage)
        
        return dealt_damage

    # 兼容旧命名
    def MakeAttack(self, source: Character, target: Character, amount: float) -> float:
        return self.make_attack(source, target, amount)
    
    def heal(self, source: Character, target: Character, amount: float) -> float:
        """
        治疗
        
        Args:
            source: 治疗来源
            target: 治疗目标
            amount: 治疗量
        
        Returns:
            实际治疗量
        """
        return target.heal(amount)

    # 兼容旧命名
    def Heal(self, source: Character, target: Character, amount: float) -> float:
        return self.heal(source, target, amount)
    
    def _handle_character_death(self, character: Character, killer: Optional[Character]) -> None:
        """处理角色死亡"""
        # 触发即将死亡事件
        self._trigger_timing(character, TriggerTiming.BeforeDeath, killer=killer)
        
        # 触发击杀事件
        if killer:
            self._trigger_timing(killer, TriggerTiming.AfterKill, target=character)
        
        # 从地图上移除死亡角色
        if character in self.character_positions:
            del self.character_positions[character]
        
        self.trigger_event('character_death', character=character, killer=killer)
    
    # ========== 触发时机相关 ==========
    
    def _trigger_timing(self, character: Character, timing: TriggerTiming, **kwargs) -> None:
        """
        触发角色的被动技能
        
        Args:
            character: 角色
            timing: 触发时机
            **kwargs: 触发参数
        """
        # 触发被动Buff (传递owner参数)
        kwargs.setdefault('owner', character)
        for buff in character.buffs:
            if isinstance(buff, PassiveBuff):
                buff.trigger(self, timing, **kwargs)
    
    # ========== 回合控制 ==========
    
    def start_battle(self) -> None:
        """开始战斗"""
        self.current_turn = 0
        
        # 初始化所有角色
        for faction in self.factions:
            for character in faction.characters:
                character.reset_turn_state()
                
                # 重置buff列表（战斗开始时清空所有非战斗buff）
                character.buffs.clear()
                
                # 激活所有被动技能：将passive_skills包装成永久不可驱散的PassiveBuff
                from ..base import PassiveBuff, BuffTiming
                for passive_skill in character.passive_skills:
                    passive_buff = PassiveBuff(
                        passive_skill=passive_skill,
                        name=f"{passive_skill.name}(被动)",
                        source=character,
                        duration=1,  # 永久buff不使用duration
                        is_dispellable=False,
                        timing=BuffTiming.OutTurn,
                        is_beneficial=True,
                        is_permanent=True  # 标记为永久buff
                    )
                    character.buffs.append(passive_buff)
    
    def next_turn(self) -> BattleResult:
        """
        进入下一回合
        
        Returns:
            战斗结果
        """
        self.current_turn += 1
        
        self.trigger_event('turn_start', turn=self.current_turn)
        
        # 处理每个阵营
        for faction in self.factions:
            self._process_faction_turn(faction)
        
        self.trigger_event('turn_end', turn=self.current_turn)
        
        # 检查胜利条件
        result = self._check_victory()
        
        return result
    
    def start_faction_turn(self, faction: Faction) -> None:
        """
        开始阵营回合（UI控制模式）
        
        Args:
            faction: 阵营对象
        """
        # 标记当前正在处理的阵营
        self.current_processing_faction = faction
        
        # 更新该阵营所有角色的InTurn类型Buff并触发回合开始事件
        for character in faction.get_alive_characters():
            character.reset_turn_state()
            character.update_buffs(BuffTiming.InTurn)
            self._trigger_timing(character, TriggerTiming.TurnStart)
            
            # 更新召唤物
            if hasattr(character, 'summons') and character.summons:
                self.update_summons(character)
    
    def end_faction_turn(self, faction: Faction) -> BattleResult:
        """
        结束阵营回合（UI控制模式）
        
        Args:
            faction: 阵营对象
        
        Returns:
            战斗结果（CONTINUE表示继续，其他表示战斗结束）
        """
        # 更新该阵营所有角色的OutTurn类型Buff并触发回合结束事件
        for character in faction.get_alive_characters():
            character.update_buffs(BuffTiming.OutTurn)
            self._trigger_timing(character, TriggerTiming.TurnEnd)
            
            # 重置角色行动状态（准备下一回合）
            character.has_moved = False
            character.has_attacked = False
            character.has_used_skill = False
        
        # 清理当前处理的阵营标记
        self.current_processing_faction = None
        
        # 检查胜利条件
        return self._check_victory()
    
    def next_faction(self) -> Optional[Faction]:
        """
        切换到下一个阵营（UI控制模式）
        
        Returns:
            下一个阵营，如果循环则返回第一个阵营
        """
        if not self.factions:
            return None
        
        self.current_faction_index = (self.current_faction_index + 1) % len(self.factions)
        
        # 如果回到第一个阵营，增加回合数
        if self.current_faction_index == 0:
            self.current_turn += 1
        
        return self.factions[self.current_faction_index]
    
    def get_current_faction(self) -> Optional[Faction]:
        """
        获取当前阵营（UI控制模式）
        
        Returns:
            当前阵营
        """
        if 0 <= self.current_faction_index < len(self.factions):
            return self.factions[self.current_faction_index]
        return None
    
    def execute_ai_turn(self, faction: Faction) -> List:
        """
        执行AI控制的阵营回合
        
        注意：此方法只执行AI决策，不处理回合结束和胜利检查。
        调用者需要自行调用 end_faction_turn() 来完成回合结束处理。
        
        Args:
            faction: 阵营
        
        Returns:
            执行的行动列表
        """
        if not faction.ai or not faction.ai.is_active:
            return []
        
        # 执行AI回合
        actions = faction.ai.execute_turn(self)
        
        return actions
    
    def is_current_faction_ai_controlled(self) -> bool:
        """当前阵营是否由AI控制"""
        current_faction = self.get_current_faction()
        if current_faction:
            return current_faction.is_ai_controlled()
        return False
    
    def _process_faction_turn(self, faction: Faction) -> None:
        """处理阵营回合（自动模式）"""
        # 标记当前正在处理的阵营（供赋予Buff时判断InTurn/OutTurn）
        self.current_processing_faction = faction
        for character in faction.get_alive_characters():
            # 回合开始
            character.reset_turn_state()
            character.update_buffs(BuffTiming.InTurn)
            self._trigger_timing(character, TriggerTiming.TurnStart)
            
            # 更新召唤物
            if hasattr(character, 'summons') and character.summons:
                self.update_summons(character)
            
            # 这里是回合内操作的位置
            # 在实际游戏中，这里会等待玩家输入或AI决策
            
            # 回合结束
            character.update_buffs(BuffTiming.OutTurn)
            self._trigger_timing(character, TriggerTiming.TurnEnd)
        # 清理当前处理的阵营标记
        self.current_processing_faction = None
    
    def _check_victory(self) -> BattleResult:
        """检查胜利条件"""
        # 检查最大回合数
        if self.current_turn >= self.max_turns:
            return BattleResult.DRAW
        
        # 检查是否所有阵营非敌对
        alive_factions = [f for f in self.factions if len(f.get_alive_characters()) > 0]
        
        if len(alive_factions) == 0:
            return BattleResult.DRAW
        
        if len(alive_factions) == 1:
            # 只剩一个阵营
            if alive_factions[0].is_player_controlled:
                return BattleResult.WIN
            else:
                return BattleResult.LOSE
        
        # 检查是否还有敌对关系
        has_enemies = False
        for i, faction1 in enumerate(alive_factions):
            for faction2 in alive_factions[i+1:]:
                if faction1.is_enemy(faction2):
                    has_enemies = True
                    break
            if has_enemies:
                break
        
        if not has_enemies:
            return BattleResult.DRAW
        
        # 使用自定义胜利条件
        if self.victory_condition:
            return self.victory_condition(self)
        
        return BattleResult.CONTINUE
