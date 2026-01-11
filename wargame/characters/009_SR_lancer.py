"""银枪客 - SR枪阶角色"""
from wargame.base import *


class Lancer(Character):
    """银枪客 - 机动性强的枪兵，擅长突刺和直线冲锋"""
    
    def __init__(self):
        super().__init__(
            name="银枪客",
            id="lancer_009",
            rarity=Rarity.SR,
            tags=['SR', '枪阶', '男性', '秩序', '中立', '人之力', '人形'],
            base_stats={'HP': 100, 'ATK': 13, 'DEF': 3, 'SPD': 4, 'RNG': 2}
        )
        
        # 设置灵基强化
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
            name="刺击",
            owner=self,
            base_rate=[1.0, 1.1, 1.2]
        )
        
        # 技能：突刺
        class Thrust(Skill.ActiveSkill):
            """突刺：传送到目标位置并获得攻击buff和无视防御"""
            
            def __init__(self, owner):
                super().__init__("突刺", owner, tags=['Teleport', 'Buff'], target=TargetType.TileInRange)
            
            def cool_down_turn(self) -> int:
                return 5
            
            def execute(self, game, target) -> None:
                """执行突刺效果"""
                x, y = target
                
                # 传送到目标位置
                game.teleport_character(self.owner, x, y)
                
                # 获得攻击加成和无视防御buff（1回合）
                atk_bonus = self.level_data(1, 2, 3)
                
                # 攻击力buff
                game.GiveBuff(
                    name="突刺强化",
                    target=self.owner,
                    turn_duration=1,
                    buff=StatsBuff(stats={'ATK': atk_bonus}, is_beneficial=True)
                )
                
                # 无视防御buff
                game.GiveBuff(
                    name="破甲",
                    target=self.owner,
                    turn_duration=1,
                    buff=ArmorPierceBuff(source=self.owner, duration=1)
                )
        
        self.skills.append(Thrust(self))
        
        # 宝具：银龙刺
        class SilverDragonStrike(Skill.ActiveSkill):
            """银龙刺：沿方向直线冲锋并造成AOE伤害"""
            
            def __init__(self, owner):
                super().__init__("银龙刺", owner, tags=['Ultimate', 'Dash', 'AOE'], target=TargetType.Direction)
            
            def cool_down_turn(self) -> int:
                return self.level_data(7, 7, 7, 6, 6)
            
            def execute(self, game, target: Direction) -> None:
                """执行银龙刺效果"""
                max_distance = self.level_data(3, 3, 4, 4, 5)
                
                # 使用push_character沿方向移动，遇障碍自动停止
                final_pos = game.push_character(
                    character=self.owner,
                    direction=target,
                    distance=max_distance,
                    ignore_terrain=False
                )
                
                # 对冲锋终点前方1x3区域的敌人造成伤害
                # 使用DirectionalRectangle创建方向性AOE
                aoe_area = Area.DirectionalRectangle.create(
                    center_x=final_pos[0],
                    center_y=final_pos[1],
                    direction=target,
                    length=2,  # 从终点延伸2格（包含终点和前方1格）
                    width=1    # 两侧各1格，总宽3格
                )
                
                # 获取区域内的敌人并造成伤害
                aoe_targets = game.get_enemies_in_area(aoe_area, self.owner.faction)
                
                fixed, multiplier = self.level_data(
                    (3, 2.0),
                    (4, 2.2),
                    (5, 2.4),
                    (6, 2.6),
                    (7, 3.0)
                )
                
                for enemy in aoe_targets:
                    damage = fixed + multiplier * self.owner.get_stat('ATK')
                    game.MakeAttack(self.owner, enemy, damage)
        
        self.ultimate_skills.append(SilverDragonStrike(self))
