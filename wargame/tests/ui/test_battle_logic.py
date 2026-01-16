"""
测试战斗逻辑控制器
"""

import unittest
from wargame.ui.battle_logic import BattleLogicController
from wargame.engine.game import Game, Faction
from wargame.map.battle_map import BattleMap
from wargame.characters import get_character_loader

# 获取角色加载器
loader = get_character_loader()
Altria = loader.get_character_by_id("001").class_type
Swordsman = loader.get_character_by_id("006").class_type


class TestBattleLogicController(unittest.TestCase):
    """测试战斗逻辑控制器"""
    
    def setUp(self):
        """创建测试游戏环境"""
        # 创建地图
        self.battle_map = BattleMap(10, 10, "test_map", "测试地图")
        self.game = Game(self.battle_map)
        
        # 创建两个阵营
        self.faction1 = Faction("阵营1", 1, is_player_controlled=True)
        self.faction2 = Faction("阵营2", 2, is_player_controlled=True)
        
        self.faction1.enemy_factions.append(2)
        self.faction2.enemy_factions.append(1)
        
        self.game.add_faction(self.faction1)
        self.game.add_faction(self.faction2)
        
        # 添加角色
        self.char1 = Altria()
        self.char2 = Swordsman()
        
        self.faction1.add_character(self.char1)
        self.faction2.add_character(self.char2)
        
        self.game.character_positions[self.char1] = (2, 5)
        self.game.character_positions[self.char2] = (7, 5)
    
    def test_initialization(self):
        """测试初始化"""
        logic = BattleLogicController(self.game)
        
        self.assertEqual(logic.game, self.game)
        self.assertEqual(self.game.current_faction_index, 0)
        self.assertEqual(len(logic.movable_positions), 0)
        self.assertEqual(len(logic.attackable_positions), 0)
        self.assertEqual(len(logic.skill_target_positions), 0)
    
    def test_get_current_faction(self):
        """测试获取当前阵营"""
        logic = BattleLogicController(self.game)
        
        current = self.game.get_current_faction()
        self.assertEqual(current, self.faction1)
        
        self.game.current_faction_index = 1
        current = self.game.get_current_faction()
        self.assertEqual(current, self.faction2)
    
    def test_can_control_character(self):
        """测试角色控制权限"""
        logic = BattleLogicController(self.game)
        
        # 开始阵荥1的回合
        self.game.start_faction_turn(self.faction1)
        
        # 当前是阵荥1的回合
        self.assertTrue(logic.can_control_character(self.char1))
        self.assertFalse(logic.can_control_character(self.char2))
        
        # 结束阵荥1回合，切换到阵荥2
        self.game.end_faction_turn(self.faction1)
        self.game.current_faction_index = 1
        self.game.start_faction_turn(self.faction2)
        
        self.assertFalse(logic.can_control_character(self.char1))
        self.assertTrue(logic.can_control_character(self.char2))
    
    def test_select_character(self):
        """测试选中角色"""
        logic = BattleLogicController(self.game)
        
        # 选中角色1
        logic.select_character(self.char1, (2, 5))
        
        self.assertEqual(logic.ui_state.selected_character, self.char1)
        self.assertEqual(logic.ui_state.selected_position, (2, 5))
        
        # 应该计算移动范围
        self.assertGreater(len(logic.movable_positions), 0)
    
    def test_calculate_ranges(self):
        """测试范围计算"""
        logic = BattleLogicController(self.game)
        
        # 选中角色1
        logic.select_character(self.char1, (2, 5))
        
        # 检查移动范围
        self.assertGreater(len(logic.movable_positions), 0)
        # 角色应该能移动到相邻格子
        self.assertTrue(
            (3, 5) in logic.movable_positions or (2, 6) in logic.movable_positions
        )
        
        # 检查攻击范围（初始范围是1）
        # Altria的RNG=1，所以敌人在(7,5)距离太远，应该没有可攻击目标
        self.assertEqual(len(logic.attackable_positions), 0)
    
    def test_perform_move(self):
        """测试移动"""
        logic = BattleLogicController(self.game)
        
        # 选中角色1
        logic.select_character(self.char1, (2, 5))
        
        # 移动到相邻位置
        target_pos = (3, 5)
        logic._perform_move(self.char1, target_pos)
        
        # 验证位置已更新
        self.assertEqual(self.game.get_character_position(self.char1), target_pos)
        self.assertTrue(self.char1.has_moved)
        
        # 选中位置应该更新
        self.assertEqual(logic.ui_state.selected_position, target_pos)
    
    def test_perform_attack(self):
        """测试攻击"""
        logic = BattleLogicController(self.game)
        
        # 移动角色1到攻击范围内
        self.game.character_positions[self.char1] = (6, 5)
        logic.select_character(self.char1, (6, 5))
        
        # 记录初始HP
        initial_hp = self.char2.current_hp
        
        # 执行攻击
        logic._perform_attack(self.char1, self.char2)
        
        # 验证攻击生效
        self.assertLess(self.char2.current_hp, initial_hp)
        self.assertTrue(self.char1.has_attacked)
    
    def test_end_turn(self):
        """测试结束回合"""
        logic = BattleLogicController(self.game)
        
        # 开始阵荥1的回合
        self.game.start_faction_turn(self.faction1)
        
        # 角色1移动和攻击
        self.char1.has_moved = True
        self.char1.has_attacked = True
        
        # 结束阵荥1的回合
        logic.end_turn()
        
        # 验证状态重置（start_faction_turn会调用reset_turn_state）
        self.assertFalse(self.char1.has_moved)
        self.assertFalse(self.char1.has_attacked)
        
        # 验证切换到阵荥2
        self.assertEqual(self.game.current_faction_index, 1)
        self.assertEqual(self.game.get_current_faction(), self.faction2)
        
        # 再次结束回合，应该回到阵营1并增加回合数
        old_turn = self.game.current_turn
        logic.end_turn()
        
        self.assertEqual(self.game.current_faction_index, 0)
        self.assertEqual(self.game.current_turn, old_turn + 1)
    
    def test_skill_targeting(self):
        """测试技能目标选择"""
        logic = BattleLogicController(self.game)
        
        # 选中角色
        logic.select_character(self.char1, (2, 5))
        
        # 获取第一个技能
        skill = self.char1.skills[0] if self.char1.skills else None
        if skill:
            # 使用技能
            logic.use_skill(skill)
            
            # 验证进入技能目标选择状态
            self.assertTrue(logic.ui_state.is_skill_targeting())
            self.assertEqual(logic.ui_state.active_skill, skill)
            
            # 验证技能范围已计算
            self.assertGreater(len(logic.skill_target_positions), 0)
    
    def test_grid_click_flow(self):
        """测试点击流程"""
        logic = BattleLogicController(self.game)
        
        # 1. 点击空地 - 无效
        logic.handle_grid_click((5, 5))
        self.assertIsNone(logic.ui_state.selected_character)
        
        # 2. 点击己方角色 - 选中
        logic.handle_grid_click((2, 5))
        self.assertEqual(logic.ui_state.selected_character, self.char1)
        
        # 3. 再次点击同一角色 - 取消选择
        logic.handle_grid_click((2, 5))
        self.assertIsNone(logic.ui_state.selected_character)
        
        # 4. 选中后点击移动范围内的空地 - 移动
        logic.handle_grid_click((2, 5))  # 选中
        old_pos = self.game.get_character_position(self.char1)
        
        # 找一个可移动的位置
        if logic.movable_positions:
            target = list(logic.movable_positions)[0]
            logic.handle_grid_click(target)
            self.assertNotEqual(self.game.get_character_position(self.char1), old_pos)


if __name__ == '__main__':
    unittest.main()

