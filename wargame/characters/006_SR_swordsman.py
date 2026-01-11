"""
大剑士 - SR剑阶角色
ID: 006
"""

from wargame.base import Character, Rarity, Skill, Area, PassiveSkill, TriggerTiming
import random


class Swordsman(Character):
    """大剑士"""
    
    def __init__(self):
        super().__init__(
            name="大剑士",
            id="006",
            rarity=Rarity.SR,
            tags=["SR", "剑阶", "男性", "秩序", "恶", "人之力", "人形"],
            base_stats={
                'HP': 105,
                'ATK': 14,
                'DEF': 3,
                'SPD': 3,
                'RNG': 1
            }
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
        
        # 普通攻击
        self.basic_attack = Skill.BasicAttack(
            name="斩击",
            owner=self,
            base_rate=[1.0, 1.1, 1.2]
        )
        
        # 被动技能 - 招架
        class ParryPassive(PassiveSkill):
            def __init__(self, owner):
                super().__init__(
                    name="招架",
                    owner=owner,
                    timing=TriggerTiming.AfterDamaged,
                    description="受到攻击后有概率反击"
                )
            
            def check_trigger(self, game, **kwargs):
                if 'source' not in kwargs:
                    return False
                source = kwargs['source']
                # 检查攻击来源是否在攻击范围内
                distance = game.get_distance(self.owner, source)
                attack_range = int(self.owner.get_stat('RNG'))
                if distance > attack_range:
                    return False
                # 概率判定
                counter_chance = self.level_data(0.1, 0.15, 0.2)
                return random.random() < counter_chance
            
            def execute(self, game, **kwargs):
                if 'source' not in kwargs:
                    return
                source = kwargs['source']
                # 使用普攻进行反击
                if self.owner.basic_attack and self.owner.basic_attack.can_use():
                    damage = self.owner.basic_attack.get_damage_multiplier() * self.owner.get_stat('ATK')
                    game.MakeAttack(self.owner, source, damage)
        
        self.passive_skills = [ParryPassive(self)]
        
        # 宝具 - 旋风斩
        class WhirlwindSlash(Skill.ActiveSkill):
            def __init__(self, owner):
                super().__init__(
                    name="旋风斩",
                    owner=owner,
                    tags=['Ultimate', 'Damage', 'AOE'],
                    target=Skill.Target.Self,
                    description="对自身范围2以内全部敌人造成伤害"
                )
            
            def cool_down_turn(self):
                return 7
            
            def execute(self, game, target):
                # 获取自身位置
                pos = game.get_character_position(self.owner)
                if not pos:
                    return
                
                # 创建范围2的圆形区域
                area = Area.Circle(pos[0], pos[1], 2)
                
                # 获取范围内的所有敌人
                enemies = game.get_enemies_in_area(area, self.owner.faction)
                
                # 对每个敌人造成伤害
                for enemy in enemies:
                    fixed = self.level_data(5, 6, 7, 8, 10)
                    multiplier = self.level_data(2.0, 2.2, 2.4, 2.6, 3.0)
                    damage = fixed + multiplier * self.owner.get_stat('ATK') - enemy.get_stat('DEF')
                    damage = max(1, damage)
                    game.MakeAttack(self.owner, enemy, damage)
                
                # 标记使用了宝具
                self.owner.turn_actions['used_ultimate'] = True
        
        self.ultimate_skills = [WhirlwindSlash(self)]
