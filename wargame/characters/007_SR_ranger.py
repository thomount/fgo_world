"""游侠 - SR角色"""
from wargame.base import *


class Ranger(Character):
    """游侠 - 远程debuff专家，擅长陷阱和范围伤害"""
    
    def __init__(self):
        super().__init__(
            name="游侠",
            id="ranger_007",
            rarity=Rarity.SR,
            tags=['SR', '弓阶', '女性', '混沌', '善', '地之力', '人形'],
            base_stats={'HP': 95, 'ATK': 13, 'DEF': 2, 'SPD': 3, 'RNG': 4}
        )
        
        # 设置灵基强化
        self.ascension_bonuses = [
            {'HP': 4},
            {'HP': 4},
            {'HP': 4, 'ATK': 1},
            {'HP': 4},
            {'HP': 4},
            {'HP': 4, 'SPD': 1},
            {'HP': 4},
            {'HP': 4},
            {'HP': 4, 'ATK': 1},
            {'HP': 4, 'RNG': 1},
        ]
        
        # 普攻
        self.basic_attack = Skill.BasicAttack(
            name="普攻",
            owner=self,
            base_rate=[0.9, 1.0, 1.1]
        )
        
        # 技能1：陷阱
        class TrapSkill(Skill.ActiveSkill):
            """陷阱技能：debuff+流血"""
            
            def __init__(self, owner):
                super().__init__("陷阱", owner, tags=['Debuff'], target=TargetType.EnemyInRange)
            
            def cool_down_turn(self) -> int:
                return 8
            
            def execute(self, game, target: Character) -> None:
                """执行陷阱效果"""
                self.owner.turn_actions['used_skills'] = True
                self.use()
                
                def_debuff, spd_debuff, bleed_dmg = self.level_data(
                    (2, 2, 3),
                    (2, 3, 4),
                    (3, 3, 5)
                )
                
                # 应用属性debuff
                game.GiveBuff(
                    name="陷阱",
                    target=target,
                    turn_duration=3,
                    buff=StatsBuff(
                        stats={
                            'DEF': -def_debuff,
                            'SPD': -spd_debuff
                        },
                        is_beneficial=False
                    )
                )
                
                # 应用流血
                game.GiveBuff(
                    name="流血",
                    target=target,
                    turn_duration=3,
                    buff=BleedBuff(
                        damage_per_turn=bleed_dmg,
                        source=self.owner
                    )
                )
        
        self.skills.append(TrapSkill(self))
        
        # 宝具：箭雨
        class ArrowRain(Skill.ActiveSkill):
            """箭雨：对区域内所有敌人造成伤害"""
            
            def __init__(self, owner):
                super().__init__("箭雨", owner, tags=['Ultimate', 'AOE'], target=TargetType.TileInRange)
            
            def cool_down_turn(self) -> int:
                return 7
            
            def effect_area(self, game, target) -> Area:
                """效果范围：选中格子周围半径2的圆形区域"""
                return Area.Circle(target[0], target[1], radius=2)
            
            def execute(self, game, target) -> None:
                """执行箭雨效果"""
                self.owner.turn_actions['used_ultimate'] = True
                self.use()
                
                fixed_dmg, atk_rate = self.level_data(
                    (3, 1.5),
                    (4, 1.6),
                    (5, 1.7),
                    (6, 1.8),
                    (7, 2.0)
                )
                
                # 获取区域内的敌人
                area = self.effect_area(game, target)
                faction = self.owner.faction
                enemies = game.get_enemies_in_area(area, faction)
                
                # 对每个敌人造成伤害
                for enemy in enemies:
                    damage = fixed_dmg + self.owner.get_stat('ATK') * atk_rate
                    game.MakeAttack(self.owner, enemy, damage)
        
        self.ultimate_skills.append(ArrowRain(self))
