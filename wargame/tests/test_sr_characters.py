"""
SR角色测试
"""

import unittest
from wargame.base import Character, Rarity, TriggerTiming
from wargame.engine.game import Game, Faction
from wargame.characters import Swordsman, Ranger, Beastmaster


class TestSwordsman(unittest.TestCase):
    """大剑士测试"""
    
    def test_swordsman_basic_stats(self):
        """测试大剑士基础属性"""
        swordsman = Swordsman()
        
        self.assertEqual(swordsman.name, "大剑士")
        self.assertEqual(swordsman.id, "006")
        self.assertEqual(swordsman.rarity, Rarity.SR)
        self.assertEqual(swordsman.get_base_stat('HP'), 105)
        self.assertEqual(swordsman.get_base_stat('ATK'), 14)
        self.assertEqual(swordsman.get_base_stat('DEF'), 3)
        self.assertEqual(swordsman.get_base_stat('SPD'), 3)
        self.assertEqual(swordsman.get_base_stat('RNG'), 1)
    
    def test_swordsman_basic_attack(self):
        """测试大剑士普攻"""
        swordsman = Swordsman()
        game = Game()
        
        # 创建敌人
        enemy = Character("敌人", "test_enemy", Rarity.N,
                         base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        
        # 设置阵营
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(swordsman)
        enemy_faction.add_character(enemy)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        # 放置角色
        game.place_character(swordsman, 5, 5)
        game.place_character(enemy, 6, 5)
        
        # 测试等级1普攻
        self.assertEqual(swordsman.basic_attack.level_data(1.0, 1.1, 1.2), 1.0)
        swordsman.basic_attack.level = 2
        self.assertEqual(swordsman.basic_attack.level_data(1.0, 1.1, 1.2), 1.1)
    
    def test_swordsman_parry(self):
        """测试大剑士招架被动存在"""
        swordsman = Swordsman()
        
        # 验证被动技能已正确注册
        self.assertEqual(len(swordsman.passive_skills), 1)
        self.assertEqual(swordsman.passive_skills[0].name, "招架")
        self.assertEqual(swordsman.passive_skills[0].timing, TriggerTiming.AfterDamaged)
    
    def test_swordsman_whirlwind_slash(self):
        """测试大剑士旋风斩宝具"""
        swordsman = Swordsman()
        game = Game()
        
        # 创建多个敌人
        enemies = []
        for i in range(3):
            enemy = Character(f"敌人{i}", f"enemy_{i}", Rarity.N,
                            base_stats={'HP': 50, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
            enemies.append(enemy)
        
        # 设置阵营
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(swordsman)
        for enemy in enemies:
            enemy_faction.add_character(enemy)
        
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        # 放置角色（敌人在范围2以内）
        game.place_character(swordsman, 5, 5)
        game.place_character(enemies[0], 6, 5)  # 距离1
        game.place_character(enemies[1], 7, 5)  # 距离2
        game.place_character(enemies[2], 8, 5)  # 距离3，超出范围
        
        # 获取宝具
        whirlwind = swordsman.ultimate_skills[0]
        whirlwind.level = 1
        whirlwind.current_cooldown = 0
        
        # 执行宝具
        whirlwind.execute(game, None)
        
        # 等级1: 固定5 + 2.0倍攻击 = 5 + 2.0*14 = 33
        # MakeAttack会扣除防御: 33 - 3 = 30
        self.assertEqual(enemies[0].current_hp, 20)  # 50 - 30
        self.assertEqual(enemies[1].current_hp, 20)  # 50 - 30
        self.assertEqual(enemies[2].current_hp, 50)  # 未受到伤害（超出范围）
    
    def test_swordsman_whirlwind_slash_levels(self):
        """测试旋风斩不同等级的伤害"""
        swordsman = Swordsman()
        
        whirlwind = swordsman.ultimate_skills[0]
        
        # 测试各等级数据
        whirlwind.level = 1
        self.assertEqual(whirlwind.level_data(5, 6, 7, 8, 10), 5)
        self.assertEqual(whirlwind.level_data(2.0, 2.2, 2.4, 2.6, 3.0), 2.0)
        
        whirlwind.level = 3
        self.assertEqual(whirlwind.level_data(5, 6, 7, 8, 10), 7)
        self.assertEqual(whirlwind.level_data(2.0, 2.2, 2.4, 2.6, 3.0), 2.4)
        
        whirlwind.level = 5
        self.assertEqual(whirlwind.level_data(5, 6, 7, 8, 10), 10)
        self.assertEqual(whirlwind.level_data(2.0, 2.2, 2.4, 2.6, 3.0), 3.0)


class TestRanger(unittest.TestCase):
    """游侠测试"""
    
    def test_ranger_basic_stats(self):
        """测试游侠基础属性"""
        ranger = Ranger()
        
        self.assertEqual(ranger.name, "游侠")
        self.assertEqual(ranger.id, "ranger_007")
        self.assertEqual(ranger.rarity, Rarity.SR)
        self.assertEqual(ranger.get_base_stat('HP'), 95)
        self.assertEqual(ranger.get_base_stat('ATK'), 13)
        self.assertEqual(ranger.get_base_stat('DEF'), 2)
        self.assertEqual(ranger.get_base_stat('SPD'), 3)
        self.assertEqual(ranger.get_base_stat('RNG'), 4)
    
    def test_ranger_basic_attack(self):
        """测试游侠普攻倍率"""
        ranger = Ranger()
        
        ranger.basic_attack.level = 1
        self.assertEqual(ranger.basic_attack.get_damage(), 13 * 0.9)  # 攻徱13 * 90%
        
        ranger.basic_attack.level = 2
        self.assertEqual(ranger.basic_attack.get_damage(), 13 * 1.0)
        
        ranger.basic_attack.level = 3
        self.assertEqual(ranger.basic_attack.get_damage(), 13 * 1.1)
    
    def test_ranger_trap_skill(self):
        """测试陷阱技能"""
        from wargame.base import BleedBuff
        
        game = Game()
        ranger = Ranger()
        
        # 创建敌人
        enemy = Character("敌人", "test_enemy", Rarity.N,
                         base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 5, 'RNG': 1})
        
        # 设置阵营
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(ranger)
        enemy_faction.add_character(enemy)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        # 放置角色
        game.place_character(ranger, 5, 5)
        game.place_character(enemy, 6, 5)
        
        # 等级1陷阱：防御-2，速度-2，流血3
        trap = ranger.skills[0]
        trap.level = 1
        trap.execute(game, enemy)
        
        # 检查debuff应用
        self.assertEqual(enemy.get_stat('DEF'), 3)  # 5 - 2
        self.assertEqual(enemy.get_stat('SPD'), 3)  # 5 - 2
        
        # 检查流血buff
        bleed_buffs = [b for b in enemy.buffs if isinstance(b, BleedBuff)]
        self.assertEqual(len(bleed_buffs), 1)
        self.assertEqual(bleed_buffs[0].passive_skill.damage_per_turn, 3)
        
        # 回合开始触发流血
        enemy.current_hp = 100
        game._trigger_timing(enemy, TriggerTiming.TurnStart)
        self.assertEqual(enemy.current_hp, 97)  # 100 - 3
    
    def test_ranger_trap_levels(self):
        """测试陷阱不同等级"""
        ranger = Ranger()
        trap = ranger.skills[0]
        
        # 等级1：防-2，速-2，流血3
        trap.level = 1
        self.assertEqual(trap.level_data((2,2,3), (2,3,4), (3,3,5)), (2, 2, 3))
        
        # 等级2：防-2，速-3，流血4
        trap.level = 2
        self.assertEqual(trap.level_data((2,2,3), (2,3,4), (3,3,5)), (2, 3, 4))
        
        # 等级3：防-3，速-3，流血5
        trap.level = 3
        self.assertEqual(trap.level_data((2,2,3), (2,3,4), (3,3,5)), (3, 3, 5))
    
    def test_ranger_arrow_rain(self):
        """测试箭雨宝具"""
        game = Game()
        ranger = Ranger()
        
        # 创建多个敌人
        enemies = []
        for i in range(5):
            enemy = Character(f"敌人{i}", f"enemy_{i}", Rarity.N,
                            base_stats={'HP': 100, 'ATK': 10, 'DEF': 2, 'SPD': 3, 'RNG': 1})
            enemies.append(enemy)
        
        # 设置阵营
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(ranger)
        for enemy in enemies:
            enemy_faction.add_character(enemy)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        # 放置角色
        game.place_character(ranger, 0, 0)
        # 在(5,5)周围放置敌人
        game.place_character(enemies[0], 5, 5)   # 中心
        game.place_character(enemies[1], 6, 5)   # 距离1
        game.place_character(enemies[2], 7, 5)   # 距离2
        game.place_character(enemies[3], 5, 7)   # 距离2
        game.place_character(enemies[4], 9, 5)   # 距离4，超出范围
        
        # 执行宝具（等级1）
        arrow_rain = ranger.ultimate_skills[0]
        arrow_rain.level = 1
        arrow_rain.execute(game, (5, 5))
        
        # 等级1：固定3 + 1.5倍攻击 = 3 + 1.5*13 = 22.5
        # MakeAttack减防御：max(1, 22.5-2) = 20.5
        self.assertEqual(enemies[0].current_hp, 79.5)  # 100 - 20.5
        self.assertEqual(enemies[1].current_hp, 79.5)
        self.assertEqual(enemies[2].current_hp, 79.5)
        self.assertEqual(enemies[3].current_hp, 79.5)
        self.assertEqual(enemies[4].current_hp, 100)  # 未受到伤害（超出范围2）
    
    def test_ranger_arrow_rain_levels(self):
        """测试箭雨不同等级"""
        ranger = Ranger()
        arrow_rain = ranger.ultimate_skills[0]
        
        # 测试各等级数据
        arrow_rain.level = 1
        self.assertEqual(arrow_rain.level_data((3,1.5), (4,1.6), (5,1.7), (6,1.8), (7,2.0)), (3, 1.5))
        
        arrow_rain.level = 3
        self.assertEqual(arrow_rain.level_data((3,1.5), (4,1.6), (5,1.7), (6,1.8), (7,2.0)), (5, 1.7))
        
        arrow_rain.level = 5
        self.assertEqual(arrow_rain.level_data((3,1.5), (4,1.6), (5,1.7), (6,1.8), (7,2.0)), (7, 2.0))


class TestBeastmaster(unittest.TestCase):
    """驭兽师测试"""
    
    def test_beastmaster_basic_stats(self):
        """测试驭兽师基础属性"""
        beastmaster = Beastmaster()
        
        self.assertEqual(beastmaster.name, "驭兽师")
        self.assertEqual(beastmaster.id, "beastmaster_008")
        self.assertEqual(beastmaster.rarity, Rarity.SR)
        self.assertEqual(beastmaster.get_base_stat('HP'), 110)
        self.assertEqual(beastmaster.get_base_stat('ATK'), 12)
        self.assertEqual(beastmaster.get_base_stat('DEF'), 4)
        self.assertEqual(beastmaster.get_base_stat('SPD'), 2)
        self.assertEqual(beastmaster.get_base_stat('RNG'), 1)
    
    def test_beastmaster_basic_attack(self):
        """测试驭兽师普攻倍率"""
        beastmaster = Beastmaster()
        
        beastmaster.basic_attack.level = 1
        self.assertEqual(beastmaster.basic_attack.get_damage(), 12 * 1.0)
        
        beastmaster.basic_attack.level = 2
        self.assertEqual(beastmaster.basic_attack.get_damage(), 12 * 1.1)
        
        beastmaster.basic_attack.level = 3
        self.assertEqual(beastmaster.basic_attack.get_damage(), 12 * 1.2)
    
    def test_beastmaster_summon_beast(self):
        """测试唤兽技能"""
        game = Game()
        beastmaster = Beastmaster()
        
        # 设置阵营
        player_faction = Faction("玩家", 1)
        player_faction.add_character(beastmaster)
        game.add_faction(player_faction)
        
        # 放置角色
        game.place_character(beastmaster, 5, 5)
        
        # 执行唤兽（多次测试确保能召唤）
        summon_skill = beastmaster.skills[0]
        summon_skill.level = 1
        
        # 召唤到空地
        summon_skill.execute(game, (7, 7))
        
        # 检查召唤物被创建
        self.assertEqual(len(beastmaster.summons), 1)
        summon = beastmaster.summons[0]
        
        # 检查召唤物属性
        self.assertIs(summon.is_summon, True)
        self.assertIs(summon.summoner, beastmaster)
        self.assertEqual(summon.max_distance_from_summoner, 10)
        self.assertIs(summon.summon_duration, None)  # 永久
        
        # 检查召唤物名称是三种之一
        self.assertIn(summon.name, ["毒蛇", "灰狼", "棕熊"])
        
        # 检查召唤物在正确位置
        self.assertIs(game.get_character_at(7, 7), summon)
    
    def test_beastmaster_summon_different_beasts(self):
        """测试唤兽能召唤不同类型（统计分布）"""
        import random
        random.seed(42)  # 固定随机种子以便测试
        
        game = Game()
        beastmaster = Beastmaster()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(beastmaster)
        game.add_faction(player_faction)
        game.place_character(beastmaster, 5, 5)
        
        summon_skill = beastmaster.skills[0]
        summon_skill.level = 2
        
        # 召唤多次，验证能召唤不同类型
        beast_types = set()
        for i in range(20):
            # 清理之前的召唤物
            for s in beastmaster.summons[:]:
                game.remove_summon(s)
            
            # 召唤新的
            summon_skill.current_cooldown = 0  # 重置CD
            summon_skill.execute(game, (7 + i % 3, 7 + i // 3))
            
            if beastmaster.summons:
                beast_types.add(beastmaster.summons[0].name)
        
        # 应该能召唤至少2种不同类型（概率测试）
        self.assertGreaterEqual(len(beast_types), 2)
    
    def test_beastmaster_wolf_transform(self):
        """测试幻狼变宝具"""
        game = Game()
        beastmaster = Beastmaster()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(beastmaster)
        game.add_faction(player_faction)
        game.place_character(beastmaster, 5, 5)
        
        # 记录原始属性
        base_atk = beastmaster.get_stat('ATK')
        base_def = beastmaster.get_stat('DEF')
        base_spd = beastmaster.get_stat('SPD')
        base_hp = beastmaster.get_max_hp()
        
        # 执行宝具（等级1）
        transform = beastmaster.ultimate_skills[0]
        transform.level = 1
        transform.execute(game, None)
        
        # 检查buff应用
        self.assertEqual(beastmaster.get_stat('ATK'), base_atk + 2)
        self.assertEqual(beastmaster.get_stat('DEF'), base_def + 2)
        self.assertEqual(beastmaster.get_stat('SPD'), base_spd + 2)
        self.assertEqual(beastmaster.get_max_hp(), base_hp + 20)
    
    def test_beastmaster_wolf_transform_levels(self):
        """测试幻狼变不同等级"""
        beastmaster = Beastmaster()
        transform = beastmaster.ultimate_skills[0]
        
        # 测试各等级数据
        transform.level = 1
        self.assertEqual(transform.level_data((2,2,20), (2,3,25), (3,3,30), (3,4,35), (4,4,40)), (2, 2, 20))
        
        transform.level = 3
        self.assertEqual(transform.level_data((2,2,20), (2,3,25), (3,3,30), (3,4,35), (4,4,40)), (3, 3, 30))
        
        transform.level = 5
        self.assertEqual(transform.level_data((2,2,20), (2,3,25), (3,3,30), (3,4,35), (4,4,40)), (4, 4, 40))


