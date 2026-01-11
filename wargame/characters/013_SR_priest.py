"""牧师 - SR辅助角色"""
from wargame.base import *


class Priest(Character):
    """牧师 - 远程治疗者，提供无敌和祝福"""
    
    def __init__(self):
        super().__init__(
            name="牧师",
            id=13,
            rarity=Rarity.SR,
            tags=['SR', '术阶', '女性', '中立', '善', '天之力', '人形'],
            base_stats={'HP': 90, 'ATK': 14, 'DEF': 2, 'SPD': 2, 'RNG': 4}
        )
        
        # 灵基强化
        self.ascension_bonuses = [
            {'HP': 4},
            {'HP': 4},
            {'HP': 4, 'ATK': 1},
            {'HP': 4},
            {'HP': 4},
            {'HP': 4, 'DEF': 1},
            {'HP': 4},
            {'HP': 4},
            {'HP': 4, 'ATK': 1},
            {'HP': 4, 'SPD': 1},
        ]
        
        # 普攻（伤害较低）
        self.basic_attack = Skill.BasicAttack(
            name="神圣惩戒",
            owner=self,
            base_rate=[0.8, 0.9, 1.0]
        )
        
        # 技能：治疗
        class Heal(Skill.ActiveSkill):
            """治疗 - 恢复友方生命"""
            
            def __init__(self, owner):
                super().__init__(
                    name="治疗",
                    owner=owner,
                    tags=['Support', 'Heal'],
                    target=TargetType.AllyInRange
                )
            
            def cool_down_turn(self) -> int:
                return 5
            
            def target_range(self) -> int:
                return self.owner.get_stat('RNG')
            
            def execute(self, game, target) -> None:
                """执行治疗"""
                fixed, multiplier = self.level_data(
                    (5, 1.0),
                    (6, 1.2),
                    (7, 1.4)
                )
                
                heal_amount = fixed + multiplier * self.owner.get_stat('ATK')
                game.heal(source=self.owner, target=target, amount=heal_amount)
        
        self.skills.append(Heal(self))
        
        # 宝具：圣光庇护
        class HolyProtection(Skill.ActiveSkill):
            """圣光庇护 - 赋予友方无敌和祝福buff"""
            
            def __init__(self, owner):
                super().__init__(
                    name="圣光庇护",
                    owner=owner,
                    tags=['Ultimate', 'Support', 'Protection'],
                    target=TargetType.AllyInRange
                )
            
            def cool_down_turn(self) -> int:
                return 8
            
            def target_range(self) -> int:
                return self.owner.get_stat('RNG')
            
            def execute(self, game, target) -> None:
                """赋予无敌和祝福"""
                atk_buff, def_buff = self.level_data(
                    (0, 1),
                    (1, 1),
                    (1, 2),
                    (2, 2),
                    (2, 3)
                )
                
                # 赋予无敌buff（1回合）
                game.give_buff(
                    name="无敌",
                    target=target,
                    turn_duration=1,
                    buff=InvincibleBuff(
                        source=self.owner
                    )
                )
                
                # 赋予祝福buff（1回合）
                if atk_buff > 0 or def_buff > 0:
                    buff_stats = {}
                    if atk_buff > 0:
                        buff_stats['ATK'] = atk_buff
                    if def_buff > 0:
                        buff_stats['DEF'] = def_buff
                    
                    game.give_buff(
                        name="祝福",
                        target=target,
                        turn_duration=1,
                        buff=StatsBuff(
                            stats=buff_stats,
                            is_beneficial=True
                        )
                    )
        
        self.ultimate_skills.append(HolyProtection(self))

