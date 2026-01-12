"""
测试战斗逻辑控制器
"""

import pytest
from wargame.ui.battle_logic import BattleLogicController
from wargame.engine.game import Game, Faction
from wargame.map.battle_map import BattleMap
from wargame.characters import Altria, Swordsman


class TestBattleLogicController:
    """测试战斗逻辑控制器"""
    
    @pytest.fixture
    def game_setup(self):
        """创建测试游戏环境"""
        # 创建地图
        battle_map = BattleMap(10, 10, "test_map", "测试地图")
        game = Game(battle_map)
        
        # 创建两个阵营
        faction1 = Faction("阵营1", 1, is_player_controlled=True)
        faction2 = Faction("阵营2", 2, is_player_controlled=True)
        
        faction1.enemy_factions.append(2)
        faction2.enemy_factions.append(1)
        
        game.add_faction(faction1)
        game.add_faction(faction2)
        
        # 添加角色
        char1 = Altria()
        char2 = Swordsman()
        
        faction1.add_character(char1)
        faction2.add_character(char2)
        
        game.character_positions[char1] = (2, 5)
        game.character_positions[char2] = (7, 5)
        
        return game, char1, char2, faction1, faction2
    
    def test_initialization(self, game_setup):
        """测试初始化"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        assert logic.game == game
        assert logic.current_faction_index == 0
        assert len(logic.movable_positions) == 0
        assert len(logic.attackable_positions) == 0
        assert len(logic.skill_target_positions) == 0
    
    def test_get_current_faction(self, game_setup):
        """测试获取当前阵营"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        current = logic.get_current_faction()
        assert current == faction1
        
        logic.current_faction_index = 1
        current = logic.get_current_faction()
        assert current == faction2
    
    def test_can_control_character(self, game_setup):
        """测试角色控制权限"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 当前是阵营1的回合
        assert logic.can_control_character(char1) == True
        assert logic.can_control_character(char2) == False
        
        # 切换到阵营2
        logic.current_faction_index = 1
        assert logic.can_control_character(char1) == False
        assert logic.can_control_character(char2) == True
    
    def test_select_character(self, game_setup):
        """测试选中角色"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 选中角色1
        logic.select_character(char1, (2, 5))
        
        assert logic.ui_state.selected_character == char1
        assert logic.ui_state.selected_position == (2, 5)
        
        # 应该计算移动范围
        assert len(logic.movable_positions) > 0
    
    def test_calculate_ranges(self, game_setup):
        """测试范围计算"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 选中角色1
        logic.select_character(char1, (2, 5))
        
        # 检查移动范围
        assert len(logic.movable_positions) > 0
        # 角色应该能移动到相邻格子
        assert (3, 5) in logic.movable_positions or (2, 6) in logic.movable_positions
        
        # 检查攻击范围（初始范围是1）
        # Altria的RNG=1，所以敌人在(7,5)距离太远，应该没有可攻击目标
        assert len(logic.attackable_positions) == 0
    
    def test_perform_move(self, game_setup):
        """测试移动"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 选中角色1
        logic.select_character(char1, (2, 5))
        
        # 移动到相邻位置
        target_pos = (3, 5)
        logic._perform_move(char1, target_pos)
        
        # 验证位置已更新
        assert game.get_character_position(char1) == target_pos
        assert char1.has_moved == True
        
        # 选中位置应该更新
        assert logic.ui_state.selected_position == target_pos
    
    def test_perform_attack(self, game_setup):
        """测试攻击"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 移动角色1到攻击范围内
        game.character_positions[char1] = (6, 5)
        logic.select_character(char1, (6, 5))
        
        # 记录初始HP
        initial_hp = char2.current_hp
        
        # 执行攻击
        logic._perform_attack(char1, char2)
        
        # 验证攻击生效
        assert char2.current_hp < initial_hp
        assert char1.has_attacked == True
    
    def test_end_turn(self, game_setup):
        """测试结束回合"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 角色1移动和攻击
        char1.has_moved = True
        char1.has_attacked = True
        
        # 结束阵营1的回合
        logic.end_turn()
        
        # 验证状态重置
        assert char1.has_moved == False
        assert char1.has_attacked == False
        
        # 验证切换到阵营2
        assert logic.current_faction_index == 1
        assert logic.get_current_faction() == faction2
        
        # 再次结束回合，应该回到阵营1并增加回合数
        old_turn = game.current_turn
        logic.end_turn()
        
        assert logic.current_faction_index == 0
        assert game.current_turn == old_turn + 1
    
    def test_skill_targeting(self, game_setup):
        """测试技能目标选择"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 选中角色
        logic.select_character(char1, (2, 5))
        
        # 获取第一个技能
        skill = char1.skills[0] if char1.skills else None
        if skill:
            # 使用技能
            logic.use_skill(skill)
            
            # 验证进入技能目标选择状态
            assert logic.ui_state.is_skill_targeting() == True
            assert logic.ui_state.active_skill == skill
            
            # 验证技能范围已计算
            assert len(logic.skill_target_positions) > 0
    
    def test_grid_click_flow(self, game_setup):
        """测试点击流程"""
        game, char1, char2, faction1, faction2 = game_setup
        logic = BattleLogicController(game)
        
        # 1. 点击空地 - 无效
        logic.handle_grid_click((5, 5))
        assert logic.ui_state.selected_character is None
        
        # 2. 点击己方角色 - 选中
        logic.handle_grid_click((2, 5))
        assert logic.ui_state.selected_character == char1
        
        # 3. 再次点击同一角色 - 取消选择
        logic.handle_grid_click((2, 5))
        assert logic.ui_state.selected_character is None
        
        # 4. 选中后点击移动范围内的空地 - 移动
        logic.handle_grid_click((2, 5))  # 选中
        old_pos = game.get_character_position(char1)
        
        # 找一个可移动的位置
        if logic.movable_positions:
            target = list(logic.movable_positions)[0]
            logic.handle_grid_click(target)
            assert game.get_character_position(char1) != old_pos


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
