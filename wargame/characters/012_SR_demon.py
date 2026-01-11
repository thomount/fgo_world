"""恶魔 - SR狂战士角色"""
from wargame.base import *


class Demon(Character):
    """恶魔 - 拥有吸血和毅力的持久战士"""
    
    def __init__(self):
        super().__init__(
            name="恶魔",
            id=12,
            rarity=Rarity.SR,
            tags=['SR', '狂阶', '无性', '混沌', '恶', '地之力', '魔族'],
            base_stats={'HP': 110, 'ATK': 14, 'DEF': 4, 'SPD': 4, 'RNG': 1}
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
        
        # 普攻
        self.basic_attack = Skill.BasicAttack(
            name="暗影爪击",
            owner=self,
            base_rate=[1.0, 1.1, 1.2]
        )
        
        # 被动：吸血
        class Lifesteal(Skill.PassiveSkill):
            """吸血被动 - 普攻命中后回复生命"""
            
            def __init__(self, owner):
                super().__init__(
                    name="吸血",
                    owner=owner,
                    timing=TriggerTiming.AfterDealDamage,
                    description="普攻造成伤害后，回复造成伤害的一定比例"
                )
            
            def check_trigger(self, game, timing: TriggerTiming, **kwargs) -> bool:
                """检查是否触发吸血"""
                # 仅在普攻造成伤害后触发
                return (kwargs.get('source') == self.owner and 
                       'damage' in kwargs and
                       self.owner.turn_actions.get('used_basic_attack', False))
            
            def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
                """执行吸血回复"""
                damage = kwargs['damage']
                heal_rate = self.level_data(0.10, 0.15, 0.20)
                
                heal_amount = damage * heal_rate
                if heal_amount > 0:
                    self.owner.heal(heal_amount)
        
        # 被动技能：仅定义，会在战斗开始时由引擎激活
        self.passive_skills = [Lifesteal(self)]
        
        # 宝具：深渊重生
        class AbyssRebirth(Skill.ActiveSkill):
            """深渊重生 - 赋予自身毅力状态"""
            
            def __init__(self, owner):
                super().__init__(
                    name="深渊重生",
                    owner=owner,
                    tags=['Ultimate', 'Survival'],
                    target=TargetType.Self
                )
            
            def cool_down_turn(self) -> int:
                return self.level_data(9, 9, 9, 8, 8)
            
            def execute(self, game, target) -> None:
                """赋予毅力buff"""
                grit_hp = self.level_data(10, 12, 14, 16, 20)
                
                # 移除旧的毅力buff（如果有）
                old_grit = [b for b in self.owner.buffs if isinstance(b, GritBuff)]
                for buff in old_grit:
                    self.owner.remove_buff(buff)
                
                # 赋予新的毅力buff
                game.give_buff(
                    name="毅力",
                    target=self.owner,
                    turn_duration=3,
                    buff=GritBuff(
                        heal_amount=grit_hp,
                        source=self.owner
                    )
                )
        
        self.ultimate_skills.append(AbyssRebirth(self))

