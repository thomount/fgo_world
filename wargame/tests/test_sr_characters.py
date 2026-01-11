"""
SR角色测试
"""

import unittest
from wargame.base import Character, Rarity, TriggerTiming, Direction, ArmorPierceBuff, StealthBuff, InvincibleBuff
from wargame.base.control_buffs import StunBuff
from wargame.engine.game import Game, Faction
from wargame.characters import Swordsman, Ranger, Beastmaster, Lancer, Paladin, Ninja, Demon, Priest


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


class TestLancer(unittest.TestCase):
    """银枪客测试"""
    
    def test_lancer_basic_stats(self):
        """测试银枪客基础属性"""
        lancer = Lancer()
        
        self.assertEqual(lancer.name, "银枪客")
        self.assertEqual(lancer.id, "lancer_009")
        self.assertEqual(lancer.rarity, Rarity.SR)
        self.assertEqual(lancer.get_base_stat('HP'), 100)
        self.assertEqual(lancer.get_base_stat('ATK'), 13)
        self.assertEqual(lancer.get_base_stat('DEF'), 3)
        self.assertEqual(lancer.get_base_stat('SPD'), 4)
        self.assertEqual(lancer.get_base_stat('RNG'), 2)
    
    def test_lancer_basic_attack(self):
        """测试银枪客普攻倍率"""
        lancer = Lancer()
        
        lancer.basic_attack.level = 1
        self.assertEqual(lancer.basic_attack.get_damage(), 13 * 1.0)
        
        lancer.basic_attack.level = 2
        self.assertEqual(lancer.basic_attack.get_damage(), 13 * 1.1)
        
        lancer.basic_attack.level = 3
        self.assertEqual(lancer.basic_attack.get_damage(), 13 * 1.2)
    
    def test_lancer_thrust_teleport(self):
        """测试突刺技能的传送效果"""
        game = Game()
        lancer = Lancer()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(lancer)
        game.add_faction(player_faction)
        
        # 放置角色
        game.place_character(lancer, 5, 5)
        
        # 执行突刺到(8, 8)
        thrust = lancer.skills[0]
        thrust.level = 1
        thrust.execute(game, (8, 8))
        
        # 检查传送成功
        new_pos = game.get_character_position(lancer)
        self.assertEqual(new_pos, (8, 8))
    
    def test_lancer_thrust_buffs(self):
        """测试突刺技能的buff效果"""
        game = Game()
        lancer = Lancer()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(lancer)
        game.add_faction(player_faction)
        game.place_character(lancer, 5, 5)
        
        # 记录原始攻击力
        base_atk = lancer.get_stat('ATK')
        
        # 执行突刺（等级1：攻击+1）
        thrust = lancer.skills[0]
        thrust.level = 1
        thrust.execute(game, (7, 7))
        
        # 检查攻击力buff
        self.assertEqual(lancer.get_stat('ATK'), base_atk + 1)
        
        # 检查无视防御buff
        armor_pierce_buffs = [b for b in lancer.buffs if isinstance(b, ArmorPierceBuff)]
        self.assertEqual(len(armor_pierce_buffs), 1)
    
    def test_lancer_silver_dragon_strike_movement(self):
        """测试银龙刺的直线移动"""
        from wargame.map.battle_map import BattleMap
        game = Game()
        game.battle_map = BattleMap(20, 20)
        lancer = Lancer()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(lancer)
        game.add_faction(player_faction)
        game.place_character(lancer, 5, 5)
        
        # 执行银龙刺向右移动（等级1：最多3格）
        strike = lancer.ultimate_skills[0]
        strike.level = 1
        strike.execute(game, Direction.Right)
        
        # 检查移动到(8, 5)
        new_pos = game.get_character_position(lancer)
        self.assertEqual(new_pos, (8, 5))
    
    def test_lancer_silver_dragon_strike_damage(self):
        """测试银龙刺的AOE伤害"""
        from wargame.map.battle_map import BattleMap
        game = Game()
        game.battle_map = BattleMap(20, 20)
        lancer = Lancer()
        
        # 创建敌人
        enemies = []
        for i in range(4):
            enemy = Character(f"敌人{i}", f"enemy_{i}", Rarity.N,
                            base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
            enemies.append(enemy)
        
        # 设置阵营
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(lancer)
        for enemy in enemies:
            enemy_faction.add_character(enemy)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        # 放置角色：lancer在(5, 5)，敌人在右侧
        game.place_character(lancer, 5, 5)
        game.place_character(enemies[0], 9, 4)  # 宽3范围内（上）
        game.place_character(enemies[1], 9, 5)  # 宽3范围内（中）
        game.place_character(enemies[2], 9, 6)  # 宽3范围内（下）
        game.place_character(enemies[3], 9, 7)  # 超出范围
        
        # 执行银龙刺向右（等级1：固定3 + 2.0倍攻击）
        strike = lancer.ultimate_skills[0]
        strike.level = 1
        strike.execute(game, Direction.Right)
        
        # 等级1伤害：3 + 2.0 * 13 = 29，减防御3 = 26
        expected_hp = 100 - 26
        self.assertEqual(enemies[0].current_hp, expected_hp)
        self.assertEqual(enemies[1].current_hp, expected_hp)
        self.assertEqual(enemies[2].current_hp, expected_hp)
        self.assertEqual(enemies[3].current_hp, 100)  # 未受伤
    
    def test_lancer_silver_dragon_strike_levels(self):
        """测试银龙刺不同等级"""
        lancer = Lancer()
        strike = lancer.ultimate_skills[0]
        
        # 测试移动距离
        strike.level = 1
        self.assertEqual(strike.level_data(3, 3, 4, 4, 5), 3)
        
        strike.level = 3
        self.assertEqual(strike.level_data(3, 3, 4, 4, 5), 4)
        
        strike.level = 5
        self.assertEqual(strike.level_data(3, 3, 4, 4, 5), 5)
        
        # 测试伤害数值
        strike.level = 1
        self.assertEqual(strike.level_data((3,2.0), (4,2.2), (5,2.4), (6,2.6), (7,3.0)), (3, 2.0))
        
        strike.level = 5
        self.assertEqual(strike.level_data((3,2.0), (4,2.2), (5,2.4), (6,2.6), (7,3.0)), (7, 3.0))


class TestPaladin(unittest.TestCase):
    """圣骑士测试"""
    
    def test_paladin_basic_stats(self):
        """测试圣骑士基础属性"""
        paladin = Paladin()
        
        self.assertEqual(paladin.name, "圣骑士")
        self.assertEqual(paladin.id, 10)
        self.assertEqual(paladin.rarity, Rarity.SR)
        self.assertEqual(paladin.get_base_stat('HP'), 120)
        self.assertEqual(paladin.get_base_stat('ATK'), 12)
        self.assertEqual(paladin.get_base_stat('DEF'), 5)
        self.assertEqual(paladin.get_base_stat('SPD'), 2)
        self.assertEqual(paladin.get_base_stat('RNG'), 1)
    
    def test_paladin_basic_attack(self):
        """测试圣骑士普攻倍率"""
        paladin = Paladin()
        
        # 等级1普攻
        paladin.basic_attack.level = 1
        self.assertEqual(paladin.basic_attack.base_rate[0], 1.0)
        
        # 等级2普攻
        paladin.basic_attack.level = 2
        self.assertEqual(paladin.basic_attack.base_rate[1], 1.1)
        
        # 等级3普攻
        paladin.basic_attack.level = 3
        self.assertEqual(paladin.basic_attack.base_rate[2], 1.2)
    
    def test_paladin_shield_bash_teleport(self):
        """测试盾撞的传送效果"""
        from wargame.map.battle_map import BattleMap
        game = Game()
        game.battle_map = BattleMap(20, 20)
        paladin = Paladin()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(paladin)
        game.add_faction(player_faction)
        game.place_character(paladin, 5, 5)
        
        # 使用盾撞技能传送到(8, 8)
        shield_bash = paladin.skills[0]
        shield_bash.execute(game, (8, 8))
        
        # 验证传送成功
        pos = game.get_character_position(paladin)
        self.assertEqual(pos, (8, 8))
    
    def test_paladin_shield_bash_damage_and_stun(self):
        """测试盾撞的伤害和眩晕效果"""
        from wargame.map.battle_map import BattleMap
        game = Game()
        game.battle_map = BattleMap(20, 20)
        paladin = Paladin()
        
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(paladin)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        game.place_character(paladin, 5, 5)
        
        # 创建并放置敌人
        enemy = Character(id=999, name="敌人", rarity=Rarity.N, 
                          base_stats={'HP': 100, 'ATK': 1, 'DEF': 0, 'SPD': 1, 'RNG': 1})
        enemy_faction.add_character(enemy)
        game.place_character(enemy, 9, 7)  # 传送目标(8,7)右边，曼哈顿距离1
        
        # 使用盾撞技能
        shield_bash = paladin.skills[0]
        shield_bash.level = 3  # 等级3，100%眩晕概率
        initial_hp = enemy.current_hp
        
        shield_bash.execute(game, (8, 7))
        
        # 验证敌人受到了伤害
        self.assertLess(enemy.current_hp, initial_hp)
        
        # 验证敌人被眩晕
        stun_buffs = [b for b in enemy.buffs if isinstance(b, StunBuff)]
        self.assertGreater(len(stun_buffs), 0)
    
    def test_paladin_holy_blessing_dispel(self):
        """测试神圣祝福的驱散效果"""
        from wargame.base import StatsBuff
        game = Game()
        paladin = Paladin()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(paladin)
        game.add_faction(player_faction)
        game.place_character(paladin, 5, 5)
        
        # 给圣骑士添加一个debuff
        debuff = StatsBuff(stats={'ATK': -2}, is_beneficial=False)
        game.give_buff("测试debuff", paladin, 3, debuff)
        
        # 验证debuff存在
        self.assertEqual(len([b for b in paladin.buffs if not b.is_beneficial]), 1)
        
        # 使用神圣祝福
        blessing = paladin.ultimate_skills[0]
        blessing.execute(game, None)
        
        # 验证debuff被驱散
        self.assertEqual(len([b for b in paladin.buffs if not b.is_beneficial]), 0)
    
    def test_paladin_holy_blessing_buff(self):
        """测试神圣祝福的buff效果"""
        from wargame.map.battle_map import BattleMap
        game = Game()
        game.battle_map = BattleMap(20, 20)
        paladin = Paladin()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(paladin)
        game.add_faction(player_faction)
        game.place_character(paladin, 5, 5)
        
        # 在范围内创建友军
        ally = Character(id=998, name="友军", rarity=Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        player_faction.add_character(ally)
        game.place_character(ally, 6, 5)
        
        initial_atk = ally.get_stat('ATK')
        initial_def = ally.get_stat('DEF')
        initial_spd = ally.get_stat('SPD')
        
        # 使用神圣祝福
        blessing = paladin.ultimate_skills[0]
        blessing.level = 2  # 等级2: ATK+2, DEF+1, SPD+1
        blessing.execute(game, None)
        
        # 验证友军获得了buff
        self.assertEqual(ally.get_stat('ATK'), initial_atk + 2)
        self.assertEqual(ally.get_stat('DEF'), initial_def + 1)
        self.assertEqual(ally.get_stat('SPD'), initial_spd + 1)
    
    def test_paladin_holy_blessing_levels(self):
        """测试神圣祝福不同等级"""
        paladin = Paladin()
        blessing = paladin.ultimate_skills[0]
        
        # 测试冷却时间
        blessing.level = 1
        self.assertEqual(blessing.cool_down_turn(), 10)
        
        blessing.level = 3
        self.assertEqual(blessing.cool_down_turn(), 9)
        
        blessing.level = 5
        self.assertEqual(blessing.cool_down_turn(), 8)
        
        # 测试buff数值
        blessing.level = 1
        self.assertEqual(blessing.level_data((1,1,1), (2,1,1), (2,1,1), (2,2,1), (2,2,1)), (1, 1, 1))
        
        blessing.level = 4
        self.assertEqual(blessing.level_data((1,1,1), (2,1,1), (2,1,1), (2,2,1), (2,2,1)), (2, 2, 1))


class TestNinja(unittest.TestCase):
    """忍者测试"""
    
    def test_ninja_basic_stats(self):
        """测试忍者基础属性"""
        ninja = Ninja()
        
        self.assertEqual(ninja.name, "忍者")
        self.assertEqual(ninja.id, 11)
        self.assertEqual(ninja.rarity, Rarity.SR)
        self.assertEqual(ninja.get_base_stat('HP'), 90)
        self.assertEqual(ninja.get_base_stat('ATK'), 14)
        self.assertEqual(ninja.get_base_stat('DEF'), 2)
        self.assertEqual(ninja.get_base_stat('SPD'), 4)
        self.assertEqual(ninja.get_base_stat('RNG'), 2)
    
    def test_ninja_stealth_passive(self):
        """测试隐身被动触发"""
        game = Game()
        ninja = Ninja()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(ninja)
        game.add_faction(player_faction)
        
        # 激活被动技能
        game.start_battle()
        
        # 确保回合内没有使用技能
        ninja.turn_actions['used_basic_attack'] = False
        ninja.turn_actions['used_skill'] = False
        
        # 设置被动等级
        ninja.passive_skills[0].level = 1
        
        # 触发回合结束
        game._trigger_timing(ninja, TriggerTiming.TurnEnd)
        
        # 验证获得了隐身buff
        stealth_buffs = [b for b in ninja.buffs if isinstance(b, StealthBuff)]
        self.assertGreater(len(stealth_buffs), 0)
    
    def test_ninja_poison_blade(self):
        """测试毒杀剑宝具"""
        game = Game()
        ninja = Ninja()
        
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(ninja)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        # 创建敌人
        enemy = Character(id=999, name="敌人", rarity=Rarity.N,
                         base_stats={'HP': 100, 'ATK': 1, 'DEF': 0, 'SPD': 1, 'RNG': 1})
        enemy_faction.add_character(enemy)
        
        # 使用毒杀剑
        poison_blade = ninja.ultimate_skills[0]
        poison_blade.level = 1
        initial_hp = enemy.current_hp
        
        poison_blade.execute(game, enemy)
        
        # 验证敌人受到伤害
        self.assertLess(enemy.current_hp, initial_hp)
        
        # 验证敌人有剧毒buff
        from wargame.base import PoisonBuff
        poison_buffs = [b for b in enemy.buffs if isinstance(b, PoisonBuff)]
        self.assertGreater(len(poison_buffs), 0)
    
    def test_ninja_stealth_removed_after_skill(self):
        """测试使用技能后隐身自动移除"""
        game = Game()
        ninja = Ninja()
        
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(ninja)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        enemy = Character(id=999, name="敌人", rarity=Rarity.N,
                         base_stats={'HP': 100, 'ATK': 1, 'DEF': 0, 'SPD': 1, 'RNG': 1})
        enemy_faction.add_character(enemy)
        
        # 激活被动技能
        game.start_battle()
        
        # 手动给忍者添加隐身buff（模拟被动触发）
        from wargame.base.special_buffs import StealthBuff
        stealth = StealthBuff(ninja, duration=3, dodge_chance=0.3, atk_bonus=3)
        ninja.add_buff(stealth)
        
        # 验证有隐身buff
        stealth_buffs = [b for b in ninja.buffs if isinstance(b, StealthBuff)]
        self.assertEqual(len(stealth_buffs), 1)
        
        # 使用技能（用perform方法触发AfterSkillUse事件）
        poison_blade = ninja.ultimate_skills[0]
        poison_blade.level = 1
        poison_blade.perform(game, enemy)
        
        # 验证隐身buff被移除
        stealth_buffs = [b for b in ninja.buffs if isinstance(b, StealthBuff)]
        self.assertEqual(len(stealth_buffs), 0)
    
    def test_ninja_stealth_removed_after_attack(self):
        """测试使用普通攻击后隐身自动移除"""
        game = Game()
        ninja = Ninja()
        
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(ninja)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        enemy = Character(id=999, name="敌人", rarity=Rarity.N,
                         base_stats={'HP': 100, 'ATK': 1, 'DEF': 0, 'SPD': 1, 'RNG': 1})
        enemy_faction.add_character(enemy)
        
        # 激活被动技能
        game.start_battle()
        
        # 手动给忍者添加隐身buff
        from wargame.base.special_buffs import StealthBuff
        stealth = StealthBuff(ninja, duration=3, dodge_chance=0.3, atk_bonus=3)
        ninja.add_buff(stealth)
        
        # 验证有隐身buff
        stealth_buffs = [b for b in ninja.buffs if isinstance(b, StealthBuff)]
        self.assertEqual(len(stealth_buffs), 1)
        
        # 使用普通攻击（通过BasicAttack.execute触发AfterBasicAttack）
        basic_attack = ninja.basic_attack
        basic_attack.execute(game, enemy)
        
        # 验证隐身buff被移除
        stealth_buffs = [b for b in ninja.buffs if isinstance(b, StealthBuff)]
        self.assertEqual(len(stealth_buffs), 0)


class TestDemon(unittest.TestCase):
    """恶魔测试"""
    
    def test_demon_basic_stats(self):
        """测试恶魔基础属性"""
        demon = Demon()
        
        self.assertEqual(demon.name, "恶魔")
        self.assertEqual(demon.id, 12)
        self.assertEqual(demon.rarity, Rarity.SR)
        self.assertEqual(demon.get_base_stat('HP'), 110)
        self.assertEqual(demon.get_base_stat('ATK'), 14)
        self.assertEqual(demon.get_base_stat('DEF'), 4)
        self.assertEqual(demon.get_base_stat('SPD'), 4)
        self.assertEqual(demon.get_base_stat('RNG'), 1)
    
    def test_demon_lifesteal(self):
        """测试吸血被动"""
        game = Game()
        demon = Demon()
        
        player_faction = Faction("玩家", 1)
        enemy_faction = Faction("敌人", 2)
        player_faction.enemy_factions.append(2)
        enemy_faction.enemy_factions.append(1)
        
        player_faction.add_character(demon)
        game.add_faction(player_faction)
        game.add_faction(enemy_faction)
        
        # 创建敌人
        enemy = Character(id=999, name="敌人", rarity=Rarity.N,
                         base_stats={'HP': 100, 'ATK': 1, 'DEF': 0, 'SPD': 1, 'RNG': 1})
        enemy_faction.add_character(enemy)
        
        # 激活被动技能
        game.start_battle()
        
        # 降低恶魔血量
        demon.current_hp = 50
        demon.passive_skills[0].level = 3  # 20%吸血
        
        initial_hp = demon.current_hp
        
        # 使用普攻
        demon.turn_actions['used_basic_attack'] = True
        damage_dealt = game.make_attack(demon, enemy, 20)
        
        # 触发吸血
        game._trigger_timing(demon, TriggerTiming.AfterDealDamage, source=demon, damage=damage_dealt)
        
        # 验证恶魔回血了（20伤害*20%=4）
        self.assertGreater(demon.current_hp, initial_hp)
    
    def test_demon_abyss_rebirth(self):
        """测试深渊重生宝具"""
        game = Game()
        demon = Demon()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(demon)
        game.add_faction(player_faction)
        
        # 使用深渊重生
        rebirth = demon.ultimate_skills[0]
        rebirth.level = 1
        rebirth.execute(game, None)
        
        # 验证有毅力buff
        from wargame.base import GritBuff
        grit_buffs = [b for b in demon.buffs if isinstance(b, GritBuff)]
        self.assertGreater(len(grit_buffs), 0)


class TestPriest(unittest.TestCase):
    """牧师测试"""
    
    def test_priest_basic_stats(self):
        """测试牧师基础属性"""
        priest = Priest()
        
        self.assertEqual(priest.name, "牧师")
        self.assertEqual(priest.id, 13)
        self.assertEqual(priest.rarity, Rarity.SR)
        self.assertEqual(priest.get_base_stat('HP'), 90)
        self.assertEqual(priest.get_base_stat('ATK'), 14)
        self.assertEqual(priest.get_base_stat('DEF'), 2)
        self.assertEqual(priest.get_base_stat('SPD'), 2)
        self.assertEqual(priest.get_base_stat('RNG'), 4)
    
    def test_priest_heal(self):
        """测试治疗技能"""
        game = Game()
        priest = Priest()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(priest)
        game.add_faction(player_faction)
        
        # 创建受伤的友军
        ally = Character(id=998, name="友军", rarity=Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        player_faction.add_character(ally)
        ally.current_hp = 50
        
        initial_hp = ally.current_hp
        
        # 使用治疗
        heal_skill = priest.skills[0]
        heal_skill.level = 1
        heal_skill.execute(game, ally)
        
        # 验证友军回血了
        self.assertGreater(ally.current_hp, initial_hp)
    
    def test_priest_holy_protection(self):
        """测试圣光庇护宝具"""
        game = Game()
        priest = Priest()
        
        player_faction = Faction("玩家", 1)
        player_faction.add_character(priest)
        game.add_faction(player_faction)
        
        # 创建友军
        ally = Character(id=998, name="友军", rarity=Rarity.N,
                        base_stats={'HP': 100, 'ATK': 10, 'DEF': 5, 'SPD': 3, 'RNG': 1})
        player_faction.add_character(ally)
        
        # 使用圣光庇护
        protection = priest.ultimate_skills[0]
        protection.level = 2  # ATK+1, DEF+1
        protection.execute(game, ally)
        
        # 验证友军有无敌buff
        invincible_buffs = [b for b in ally.buffs if isinstance(b, InvincibleBuff)]
        self.assertGreater(len(invincible_buffs), 0)
        
        # 验证友军有祝福buff
        from wargame.base import StatsBuff
        blessing_buffs = [b for b in ally.buffs if isinstance(b, StatsBuff) and b.name == "祝福"]
        self.assertGreater(len(blessing_buffs), 0)


