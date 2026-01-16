"""
AI系统测试
"""

import unittest
from wargame.engine.game import Game, Faction
from wargame.map.battle_map import BattleMap
from wargame.ai import SimpleAI
from wargame.characters import get_character_loader


class TestAI系统(unittest.TestCase):
    """AI系统测试"""
    
    def setUp(self):
        """测试前置设置"""
        # 创建地图
        self.battle_map = BattleMap(10, 10)
        self.game = Game(self.battle_map)
        
        # 创建角色加载器
        self.loader = get_character_loader()
    
    def test_AI基类初始化(self):
        """测试AI基类初始化"""
        faction = Faction("测试阵营", 1, is_player_controlled=False)
        ai = SimpleAI(faction)
        
        self.assertEqual(ai.faction, faction)
        self.assertTrue(ai.is_active)
        self.assertEqual(ai.name, "SimpleAI")
    
    def test_阵营设置AI(self):
        """测试阵营设置AI"""
        faction = Faction("测试阵营", 1, is_player_controlled=False)
        ai = SimpleAI(faction)
        faction.set_ai(ai)
        
        self.assertEqual(faction.ai, ai)
        self.assertTrue(faction.is_ai_controlled())
    
    def test_玩家控制阵营不受AI控制(self):
        """测试玩家控制的阵营不受AI控制"""
        faction = Faction("玩家阵营", 1, is_player_controlled=True)
        ai = SimpleAI(faction)
        faction.set_ai(ai)
        
        # 即使设置了AI，玩家控制阵营仍不受AI控制
        self.assertFalse(faction.is_ai_controlled())
    
    def test_AI停用后不受控制(self):
        """测试AI停用后阵营不受控制"""
        faction = Faction("测试阵营", 1, is_player_controlled=False)
        ai = SimpleAI(faction)
        faction.set_ai(ai)
        
        self.assertTrue(faction.is_ai_controlled())
        
        ai.deactivate()
        self.assertFalse(faction.is_ai_controlled())
        
        ai.activate()
        self.assertTrue(faction.is_ai_controlled())
    
    def test_AI决策基本流程(self):
        """测试AI决策基本流程"""
        # 创建两个阵营
        faction1 = Faction("AI阵营", 1, is_player_controlled=False)
        faction2 = Faction("敌方阵营", 2, is_player_controlled=False)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        # 添加角色
        char1 = self.loader.create_character("006")  # 大剑士
        char2 = self.loader.create_character("006")  # 大剑士
        
        faction1.add_character(char1)
        faction2.add_character(char2)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        
        # 放置角色（相距较远）
        self.game.place_character(char1, 1, 1)
        self.game.place_character(char2, 8, 8)
        
        # 设置AI
        ai = SimpleAI(faction1)
        faction1.set_ai(ai)
        
        # 测试AI决策
        action = ai.decide_action(self.game, char1)
        
        self.assertIsNotNone(action, "AI应该能够决策出行动")
        self.assertEqual(action.character, char1)
        # AI应该选择移动（因为距离太远无法攻击）
        self.assertEqual(action.action_type, 'move')
    
    def test_AI攻击决策(self):
        """测试AI攻击决策"""
        # 创建两个阵营
        faction1 = Faction("AI阵营", 1, is_player_controlled=False)
        faction2 = Faction("敌方阵营", 2, is_player_controlled=False)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        # 添加角色
        char1 = self.loader.create_character("006")  # 大剑士
        char2 = self.loader.create_character("006")  # 大剑士
        
        faction1.add_character(char1)
        faction2.add_character(char2)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        
        # 放置角色（在攻击范围内）
        self.game.place_character(char1, 5, 5)
        self.game.place_character(char2, 6, 5)  # 相邻
        
        # 设置AI
        ai = SimpleAI(faction1)
        faction1.set_ai(ai)
        
        # 重置回合状态
        char1.reset_turn_state()
        
        # 测试AI决策
        action = ai.decide_action(self.game, char1)
        
        self.assertIsNotNone(action)
        # AI应该选择攻击（敌人在攻击范围内）
        self.assertIn(action.action_type, ['attack', 'skill', 'ultimate'])
    
    def test_AI执行完整回合(self):
        """测试AI执行完整回合"""
        # 创建两个阵营
        faction1 = Faction("AI阵营", 1, is_player_controlled=False)
        faction2 = Faction("敌方阵营", 2, is_player_controlled=False)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        # 添加多个角色
        for _ in range(2):
            char1 = self.loader.create_character("006")
            faction1.add_character(char1)
        
        char2 = self.loader.create_character("006")
        faction2.add_character(char2)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        
        # 放置角色
        self.game.place_character(faction1.characters[0], 1, 1)
        self.game.place_character(faction1.characters[1], 1, 2)
        self.game.place_character(char2, 8, 8)
        
        # 设置AI
        ai = SimpleAI(faction1)
        faction1.set_ai(ai)
        
        # 执行AI回合
        actions = self.game.execute_ai_turn(faction1)
        
        # AI应该为每个角色执行了行动
        self.assertGreater(len(actions), 0, "AI应该执行了至少一个行动")
        self.assertLessEqual(len(actions), 2, "AI不应该执行超过角色数量的行动")
    
    def test_Game检测AI控制(self):
        """测试Game能够检测当前阵营是否由AI控制"""
        faction1 = Faction("玩家阵营", 1, is_player_controlled=True)
        faction2 = Faction("AI阵营", 2, is_player_controlled=False)
        
        ai = SimpleAI(faction2)
        faction2.set_ai(ai)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        
        # 当前阵营索引为0（玩家阵营）
        self.assertFalse(self.game.is_current_faction_ai_controlled())
        
        # 切换到AI阵营
        self.game.next_faction()
        self.assertTrue(self.game.is_current_faction_ai_controlled())
        
        # 再切换回玩家阵营
        self.game.next_faction()
        self.assertFalse(self.game.is_current_faction_ai_controlled())
    
    def test_AI无敌人时结束回合(self):
        """测试AI在没有敌人时结束回合"""
        faction = Faction("AI阵营", 1, is_player_controlled=False)
        
        char = self.loader.create_character("006")
        faction.add_character(char)
        
        self.game.add_faction(faction)
        self.game.place_character(char, 5, 5)
        
        ai = SimpleAI(faction)
        faction.set_ai(ai)
        
        char.reset_turn_state()
        
        # 没有敌方阵营时
        action = ai.decide_action(self.game, char)
        
        self.assertIsNotNone(action)
        self.assertEqual(action.action_type, 'end_turn')


class TestSimpleAI策略(unittest.TestCase):
    """SimpleAI策略测试"""
    
    def setUp(self):
        """测试前置设置"""
        self.battle_map = BattleMap(15, 15)
        self.game = Game(self.battle_map)
        self.loader = get_character_loader()
    
    def test_AI寻找最近敌人(self):
        """测试AI能够寻找最近的敌人"""
        faction1 = Faction("AI阵营", 1, is_player_controlled=False)
        faction2 = Faction("敌方阵营", 2, is_player_controlled=False)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        char1 = self.loader.create_character("006")
        enemy1 = self.loader.create_character("006")
        enemy2 = self.loader.create_character("006")
        
        faction1.add_character(char1)
        faction2.add_character(enemy1)
        faction2.add_character(enemy2)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        
        # 放置角色：char1在(5,5)，enemy1在(6,5)，enemy2在(10,10)
        self.game.place_character(char1, 5, 5)
        self.game.place_character(enemy1, 6, 5)
        self.game.place_character(enemy2, 10, 10)
        
        ai = SimpleAI(faction1)
        faction1.set_ai(ai)
        
        # 获取最近的敌人
        enemies = ai._get_enemies(self.game, char1)
        nearest = ai._find_nearest_enemy(self.game, char1, enemies)
        
        self.assertEqual(nearest, enemy1, "AI应该选择最近的敌人")
    
    def test_AI向敌人移动(self):
        """测试AI向敌人方向移动"""
        faction1 = Faction("AI阵营", 1, is_player_controlled=False)
        faction2 = Faction("敌方阵营", 2, is_player_controlled=False)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        char1 = self.loader.create_character("006")
        enemy = self.loader.create_character("006")
        
        faction1.add_character(char1)
        faction2.add_character(enemy)
        
        self.game.add_faction(faction1)
        self.game.add_faction(faction2)
        
        # 放置角色（相距较远）
        self.game.place_character(char1, 1, 1)
        self.game.place_character(enemy, 8, 8)
        
        ai = SimpleAI(faction1)
        
        # 尝试移动向敌人
        move_action = ai._try_move_to_enemy(self.game, char1, enemy)
        
        self.assertIsNotNone(move_action)
        self.assertEqual(move_action.action_type, 'move')
        
        # 移动位置应该比原位置更接近敌人
        new_pos = move_action.params.get('position')
        self.assertIsNotNone(new_pos)
        
        old_distance = abs(1 - 8) + abs(1 - 8)  # Manhattan距离
        new_distance = abs(new_pos[0] - 8) + abs(new_pos[1] - 8)
        self.assertLess(new_distance, old_distance, "移动后应该更接近敌人")


if __name__ == '__main__':
    unittest.main()
