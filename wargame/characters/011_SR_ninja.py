"""忍者 - SR刺客角色"""
from wargame.base import *


class Ninja(Character):
    """忍者 - 高爆发刺客，擅长隐身和毒杀"""
    
    def __init__(self):
        super().__init__(
            name="忍者",
            id=11,
            rarity=Rarity.SR,
            tags=['SR', '杀阶', '女性', '混沌', '恶', '地之力', '人形'],
            base_stats={'HP': 90, 'ATK': 14, 'DEF': 2, 'SPD': 4, 'RNG': 2}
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
            name="影袭",
            owner=self,
            base_rate=[1.0, 1.1, 1.2]
        )
        
        # 被动：隐身
        class StealthPassive(Skill.PassiveSkill):
            """隐身被动 - 回合结束时若未行动则进入隐身"""
            
            def __init__(self, owner):
                super().__init__(
                    name="隐身",
                    owner=owner,
                    timing=TriggerTiming.TurnEnd,
                    description="回合结束时若未使用普攻或技能，进入隐身状态"
                )
            
            def check_trigger(self, game, timing: TriggerTiming, **kwargs) -> bool:
                """检查是否触发隐身"""
                # 回合结束且未使用过攻击或技能
                return (not self.owner.turn_actions.get('used_basic_attack', False) and
                        not self.owner.turn_actions.get('used_skill', False))
            
            def execute(self, game, timing: TriggerTiming, **kwargs) -> None:
                """进入隐身状态"""
                atk_bonus, dodge_chance = self.level_data(
                    (3, 0.3),
                    (4, 0.4),
                    (5, 0.5)
                )
                
                # 移除旧的隐身buff（如果有）
                old_stealth = [b for b in self.owner.buffs if isinstance(b, StealthBuff)]
                for buff in old_stealth:
                    self.owner.remove_buff(buff)
                
                # 赋予隐身buff（会在TurnStart提供攻击力，BeforeAttacked闪避，使用技能后自动移除）
                game.give_buff(
                    name="隐身",
                    target=self.owner,
                    turn_duration=2,
                    buff=StealthBuff(
                        source=self.owner,
                        atk_bonus=atk_bonus,
                        dodge_chance=dodge_chance
                    )
                )  
        
        # 被动技能：仅定义，会在战斗开始时由引擎激活
        self.passive_skills = [StealthPassive(self)]
        
        # 宝具：毒杀剑
        class PoisonBlade(Skill.ActiveSkill):
            """毒杀剑 - 造成高额伤害并施加剧毒"""
            
            def __init__(self, owner):
                super().__init__(
                    name="毒杀剑",
                    owner=owner,
                    tags=['Ultimate', 'Damage', 'Poison'],
                    target=TargetType.EnemyInRange
                )
            
            def cool_down_turn(self) -> int:
                return 8
            
            def target_range(self) -> int:
                return 1
            
            def execute(self, game, target) -> None:
                """执行毒杀剑效果"""
                # 获取毒素和伤害数据
                poison_dmg, atk_multiplier = self.level_data(
                    (3, 4.0),
                    (3, 4.2),
                    (4, 4.4),
                    (4, 4.6),
                    (5, 5.0)
                )
                
                # 施加剧毒
                game.give_buff(
                    name="剧毒",
                    target=target,
                    turn_duration=3,
                    buff=PoisonBuff(
                        damage_per_turn=poison_dmg,
                        source=self.owner
                    )
                )
                
                # 造成伤害（固定减值30）
                damage = atk_multiplier * self.owner.get_stat('ATK') - 30
                game.make_attack(self.owner, target, damage)
                
                # 技能使用后会自动触发AfterSkillUse事件，StealthBuff会自动移除
        
        self.ultimate_skills.append(PoisonBlade(self))

