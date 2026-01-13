"""驭兽师 - SR角色"""
from wargame.base import *
import random


class Beastmaster(Character):
    """驭兽师 - 召唤系角色，擅长召唤野兽作战"""
    
    def __init__(self):
        super().__init__(
            name="驭兽师",
            id="beastmaster_008",
            rarity=Rarity.SR,
            tags=['SR', '术阶', '男性', '混沌', '中立', '地之力', '人形'],
            base_stats={'HP': 110, 'ATK': 12, 'DEF': 4, 'SPD': 2, 'RNG': 1}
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
            {'HP': 4, 'ATK': 1},
        ]
        
        # 普攻
        self.basic_attack = Skill.BasicAttack(
            name="普攻",
            owner=self,
            base_rate=[1.0, 1.1, 1.2]
        )
        
        # 技能：唤兽
        class SummonBeast(Skill.ActiveSkill):
            """唤兽：随机召唤野兽"""
            
            def __init__(self, owner):
                super().__init__("唤兽", owner, tags=['Summon'], target=TargetType.EmptyTileInRange)
            
            def cool_down_turn(self) -> int:
                return 7
            
            def _create_viper(self, level: int) -> Character:
                """创建毒蛇"""
                hp = self.level_data(20, 25, 30)
                viper = Character(
                    name="毒蛇",
                    id=f"viper_{id(self)}",
                    rarity=Rarity.N,
                    base_stats={'HP': hp, 'ATK': 14, 'DEF': 2, 'SPD': 2, 'RNG': 4}
                )
                viper.basic_attack = Skill.BasicAttack("普攻", viper, base_rate=[1.0, 1.0, 1.0])
                return viper
            
            def _create_wolf(self, level: int) -> Character:
                """创建灰狼"""
                hp = self.level_data(30, 35, 40)
                wolf = Character(
                    name="灰狼",
                    id=f"wolf_{id(self)}",
                    rarity=Rarity.N,
                    base_stats={'HP': hp, 'ATK': 13, 'DEF': 3, 'SPD': 4, 'RNG': 1}
                )
                wolf.basic_attack = Skill.BasicAttack("普攻", wolf, base_rate=[1.0, 1.0, 1.0])
                return wolf
            
            def _create_bear(self, level: int) -> Character:
                """创建棕熊"""
                hp = self.level_data(50, 55, 60)
                bear = Character(
                    name="棕熊",
                    id=f"bear_{id(self)}",
                    rarity=Rarity.N,
                    base_stats={'HP': hp, 'ATK': 10, 'DEF': 5, 'SPD': 1, 'RNG': 1}
                )
                bear.basic_attack = Skill.BasicAttack("普攻", bear, base_rate=[1.0, 1.0, 1.0])
                return bear
            
            def execute(self, game, target) -> None:
                """执行唤兽效果"""
                # 随机选择召唤物（毒蛇30%，灰狼60%，棕熊10%）
                roll = random.random()
                if roll < 0.3:
                    summon = self._create_viper(self.level)
                elif roll < 0.9:
                    summon = self._create_wolf(self.level)
                else:
                    summon = self._create_bear(self.level)
                
                # 召唤到指定位置，持续时间无限，距离限制10
                game.summon_character(
                    summoner=self.owner,
                    summon=summon,
                    x=target[0],
                    y=target[1],
                    duration=None,  # 永久
                    max_distance=10
                )
        
        self.skills.append(SummonBeast(self))
        
        # 宝具：幻狼变
        class WolfTransform(Skill.ActiveSkill):
            """幻狼变：自我强化"""
            
            def __init__(self, owner):
                super().__init__("幻狼变", owner, tags=['Ultimate', 'Enhance'], target=TargetType.Self)
            
            def cool_down_turn(self) -> int:
                return 10
            
            def execute(self, game, target) -> None:
                """执行幻狼变效果"""
                atk_buff, def_buff, hp_buff = self.level_data(
                    (2, 2, 20),
                    (2, 3, 25),
                    (3, 3, 30),
                    (3, 4, 35),
                    (4, 4, 40)
                )
                
                # 应用强化buff
                game.give_buff(
                    name="幻狼变",
                    target=self.owner,
                    turn_duration=3,
                    buff=StatsBuff(
                        stats={
                            'ATK': atk_buff,
                            'DEF': def_buff,
                            'HP': hp_buff,
                            'SPD': 2
                        },
                        is_beneficial=True
                    )
                )
        
        self.ultimate_skills.append(WolfTransform(self))
