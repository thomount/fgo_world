"""
阿尔托莉雅·潘德拉贡 - 参考示例实现
"""

from wargame.base import Character, Rarity, Direction, Skill, Buff, Area
from wargame.utils import tr


class Altria(Character):
    """阿尔托莉雅·潘德拉贡"""

    def __init__(self):
        super().__init__(
            name=tr("altria_name"),
            id='001',
            rarity=Rarity.SSR,
            asset_path='',
            tags=[
                'SSR',
                'Saber',
                'Female',
                'Lawful', 'Good',
                'PowerOfGround',
                'Servant',
                'King',
                'Dragon'
            ],
            base_stats={
                "HP": 120,
                "ATK": 15,
                "DEF": 4,
                'SPD': 3,
                'RNG': 1,
            }
        )

        # 设置灵基强化
        self.ascension_bonuses = [
            {'HP': 5},
            {'HP': 5},
            {'HP': 5, 'ATK': 1},
            {'HP': 5},
            {'HP': 5},
            {'HP': 5, 'DEF': 1},
            {'HP': 5},
            {'HP': 5},
            {'HP': 5, 'ATK': 1},
            {'HP': 5, 'SPD': 1},
        ]
        
        self.basic_attack = Skill.BasicAttack(
            name = tr('altria_basic_attack'),
            owner = self,
            base_rate = [1.0, 1.1, 1.2],
        )
        
        class AltriaSkill1(Skill.ActiveSkill):
            def __init__(self, owner):
                super().__init__(
                    name = tr('altria_skill1_name'), # 魔力放出
                    owner = owner,
                    tags = ['Enhance'],
                    target = Skill.Target.Self,
                    description = tr('altria_skill1_desc'),
                )
            def cool_down_turn(self):
                return self.level_data(4, 4, 3)

            def execute(self, game, target):
                game.remove_buff(
                    target = self.owner,
                    count = self.level_data(1, 1, 2)
                )
                game.give_buff(
                    name = tr('altria_skill1_buff_name'),
                    target = self.owner,
                    turn_duration=1,
                    buff = Buff.StatsBuff(
                        {
                            'ATK': self.level_data(2, 2, 3),
                            'SPD': self.level_data(0, 1, 1),
                        }
                    )
                )
        
        class AltriaSkill2(Skill.ActiveSkill):
            def __init__(self, owner):
                super().__init__(
                    name = tr('altria_skill2_name'), # 风王结界
                    owner = owner,
                    tags = ['Enhance'],
                    description = tr('altria_skill2_desc'),
                    target = Skill.Target.Self,
                )
            def cool_down_turn(self):
                return self.level_data(6, 6, 5)
            
            def execute(self, game, target):
                game.give_buff(
                    name = tr('altria_skill2_buff_name'),
                    target = self.owner,
                    turn_duration=3,
                    buff = Buff.StatsBuff(
                        {
                            'DEF': self.level_data(1, 2, 2),
                            'RNG': self.level_data(1, 1, 2),
                        }
                    )
                )
        
        self.skills = [
            AltriaSkill1(self),
            AltriaSkill2(self),
        ]
        
        class AltriaUltimateSkill(Skill.ActiveSkill):
            def __init__(self, owner):
                super().__init__(
                    name = tr('altria_ultimate_name'), # 圣剑·誓约胜利之剑
                    owner = owner,
                    tags = ['Damage', 'Enhance'],
                    description = tr('altria_ultimate_desc'),
                    target = Skill.Target.Direction,
                )
            def cool_down_turn(self):
                return self.level_data(10, 10, 9, 9, 8)

            def effect_area(self, game, target):
                width = self.level_data(1, 1, 1, 1, 2)
                length = self.level_data(5, 5, 6, 6, 7)
                self_pos = game.get_character_position(self.owner)
                direction = target  # 假设target就是方向

                # 使用通用的DirectionalRectangle方法
                return Area.DirectionalRectangle.create(
                    center_x=self_pos[0],
                    center_y=self_pos[1],
                    direction=direction,
                    length=length,
                    width=width
                )

            def execute(self, game, target):
                # 解除自身所有负面状态，每解除一个，本回合攻击+1
                removed_debuff_cnt = len(game.remove_all_debuffs(self.owner))
                game.give_buff(
                    name = tr('altria_ultimate_buff_name'),
                    target = self.owner,
                    turn_duration=1,
                    buff = Buff.StatsBuff(
                        {
                            'ATK': removed_debuff_cnt,
                        }
                    )
                )
                
                #选中方向宽3长5范围内所有敌人
                rect_area = self.effect_area(game, target)
                targets = game.get_enemies_in_area(rect_area, self.owner.faction)
                
                # 造成伤害
                for tgt in targets:
                    damage = 10 + self.level_data(2.0, 2.5, 3.0, 3.5, 4.0) * self.owner.get_stat('ATK')
                    game.make_attack(
                        source = self.owner,
                        target = tgt,
                        amount = damage
                    )
                
        self.ultimate_skills = [
            AltriaUltimateSkill(self),
        ]
