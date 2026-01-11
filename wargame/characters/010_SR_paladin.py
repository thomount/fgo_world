"""
圣骑士（Paladin）- SR级角色
id: 010 稀有度：SR
血：120 攻：12 防：5 速：2 范：1

技能：
1. 盾撞：传送到目标位置，对周围敌人造成伤害并有概率眩晕
2. 神圣祝福（宝具）：驱散范围内友军所有debuff并赋予buff
"""

from wargame.base import Character, Skill, Rarity, TargetType, Area, StatsBuff
from wargame.base.control_buffs import StunBuff
import random


class Paladin(Character):
    def __init__(self):
        super().__init__(
            id=10,
            name="圣骑士",
            rarity=Rarity.SR,
            base_stats={'HP': 120, 'ATK': 12, 'DEF': 5, 'SPD': 2, 'RNG': 1}
        )
        
        # 普攻
        self.basic_attack = Skill.BasicAttack("普攻", self, base_rate=[1.0, 1.1, 1.2])
        
        # 盾撞
        class ShieldBash(Skill.ActiveSkill):
            """盾撞：传送到目标位置，对周围敌人造成伤害并有概率眩晕"""
            
            def __init__(self, owner):
                super().__init__("盾撞", owner, tags=['Movement', 'Control'], target=TargetType.TileInRange)
            
            def cool_down_turn(self) -> int:
                return 8
            
            def target_range(self) -> int:
                return 3
            
            def effect_area(self, game, target) -> Area:
                """技能范围：目标格子周围半径1的圆形"""
                return Area.Circle(target[0], target[1], radius=1)
            
            def execute(self, game, target) -> None:
                """执行盾撞效果"""
                # 传送到目标位置
                game.teleport_character(self.owner, target[0], target[1])
                
                # 根据等级获取伤害和眩晕概率
                fixed_dmg, atk_rate, stun_chance = self.level_data(
                    (3, 0.5, 0.6),
                    (4, 0.6, 0.8),
                    (5, 0.7, 1.0)
                )
                
                # 获取周围的敌人
                area = self.effect_area(game, target)
                enemies = game.get_enemies_in_area(area, self.owner.faction)
                
                # 对每个敌人造成伤害并尝试眩晕
                for enemy in enemies:
                    damage = fixed_dmg + self.owner.get_stat('ATK') * atk_rate
                    game.MakeAttack(self.owner, enemy, damage)
                    
                    # 眩晕判定
                    if random.random() < stun_chance:
                        game.GiveBuff(
                            name="眩晕",
                            target=enemy,
                            turn_duration=1,
                            buff=StunBuff(duration=1)
                        )
        
        self.skills.append(ShieldBash(self))
        
        # 宝具：神圣祝福
        class HolyBlessing(Skill.ActiveSkill):
            """神圣祝福：驱散范围内友军所有debuff并赋予buff"""
            
            def __init__(self, owner):
                super().__init__("神圣祝福", owner, tags=['Ultimate', 'Support', 'Enhance'], target=TargetType.Self)
            
            def cool_down_turn(self) -> int:
                cd = self.level_data(10, 10, 9, 9, 8)
                return cd
            
            def execute(self, game, target) -> None:
                """执行神圣祝福效果"""
                # 获取属性buff值
                atk_buff, def_buff, spd_buff = self.level_data(
                    (1, 1, 1),
                    (2, 1, 1),
                    (2, 1, 1),
                    (2, 2, 1),
                    (2, 2, 1)
                )
                
                # 获取自身位置
                pos = game.get_character_position(self.owner)
                if not pos:
                    return
                
                # 获取范围3内的所有友军（包括自己）
                area = Area.Circle(pos[0], pos[1], radius=3)
                all_chars = game.get_characters_in_area(area)
                allies = [char for char in all_chars 
                         if char.faction and char.faction == self.owner.faction]
                
                # 对每个友军：驱散debuff + 赋予buff
                for ally in allies:
                    # 驱散所有debuff
                    game.RemoveAllDebuffs(ally)
                    
                    # 赋予属性buff
                    game.GiveBuff(
                        name="神圣祝福",
                        target=ally,
                        turn_duration=3,
                        buff=StatsBuff(
                            stats={
                                'ATK': atk_buff,
                                'DEF': def_buff,
                                'SPD': spd_buff
                            },
                            is_beneficial=True
                        )
                    )
        
        self.ultimate_skills.append(HolyBlessing(self))
    
    @staticmethod
    def ascension_bonuses():
        """灵基强化列表"""
        return [
            {'HP': 4},                    # 强化1
            {'HP': 4},                    # 强化2
            {'HP': 4, 'DEF': 1},          # 强化3
            {'HP': 4},                    # 强化4
            {'HP': 4},                    # 强化5
            {'HP': 4, 'ATK': 1},          # 强化6
            {'HP': 4},                    # 强化7
            {'HP': 4},                    # 强化8
            {'HP': 4, 'DEF': 1},          # 强化9
            {'HP': 4, 'SPD': 1}           # 强化10
        ]
