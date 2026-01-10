"""
测试地图系统与游戏引擎的集成
"""
import pytest
from wargame.engine.game import Game
from wargame.base.character import Character
from wargame.base.enums import Rarity
from wargame.map.terrain import TerrainType, Terrain
from wargame.map.battle_map import BattleMap


def create_test_character(name, id=None, spd=5):
    """创建测试角色"""
    if id is None:
        id = name
    
    char = Character(
        name=name,
        id=id,
        rarity=Rarity.SSR,
        base_stats={
            'HP': 100, 'ATK': 50, 'DEF': 30, 'MAG': 40,
            'RES': 25, 'SPD': spd, 'LUK': 20, 'SKL': 35, 'RNG': 1
        }
    )
    return char


class TestMapIntegration:
    """测试地图集成"""
    
    def test_get_move_range(self):
        """测试获取移动范围"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char = create_test_character("测试角色", spd=3)
        game.place_character(char, 5, 5)
        
        move_range = game.get_move_range(char)
        
        # 验证起点在范围内
        assert (5, 5) in move_range
        
        # 验证范围内的点
        assert (5, 6) in move_range  # 上
        assert (5, 4) in move_range  # 下
        assert (4, 5) in move_range  # 左
        assert (6, 5) in move_range  # 右
        
        # 验证超出范围的点
        assert (5, 9) not in move_range  # 距离4
    
    def test_get_move_range_with_obstacles(self):
        """测试带障碍物的移动范围"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        # 添加墙壁
        battle_map.set_terrain(5, 6, Terrain(TerrainType.WALL))
        
        char = create_test_character("测试角色", spd=3)
        game.place_character(char, 5, 5)
        
        move_range = game.get_move_range(char)
        
        # 墙壁位置不可达
        assert (5, 6) not in move_range
        
        # 墙壁后面的位置也不可达（被阻挡）
        assert (5, 7) not in move_range
    
    def test_get_move_range_with_terrain_cost(self):
        """测试考虑地形消耗的移动范围"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        # 添加山地（消耗2移动力）
        battle_map.set_terrain(5, 6, Terrain(TerrainType.MOUNTAIN))
        
        char = create_test_character("测试角色", spd=3)
        game.place_character(char, 5, 5)
        
        move_range = game.get_move_range(char)
        
        # 山地可达，但消耗2移动力
        assert (5, 6) in move_range
        assert move_range[(5, 6)] == 1  # 剩余1移动力
        
        # 山地之后只能再走1格
        assert (5, 7) in move_range
        assert (5, 8) not in move_range  # 超出范围
    
    def test_find_path_to(self):
        """测试寻路"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char = create_test_character("测试角色")
        game.place_character(char, 0, 0)
        
        path = game.find_path_to(char, 3, 0)
        
        assert path is not None
        assert path[0] == (0, 0)
        assert path[-1] == (3, 0)
        assert len(path) == 4
    
    def test_find_path_with_obstacle(self):
        """测试带障碍的寻路"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        # 创建一道墙
        for y in range(0, 5):
            battle_map.set_terrain(2, y, Terrain(TerrainType.WALL))
        
        char = create_test_character("测试角色")
        game.place_character(char, 0, 2)
        
        # 寻找绕过墙的路径
        path = game.find_path_to(char, 4, 2)
        
        assert path is not None
        # 路径应该绕过墙壁
        for pos in path:
            terrain = battle_map.get_terrain(*pos)
            assert terrain.terrain_type != TerrainType.WALL
    
    def test_find_path_no_path(self):
        """测试无路径情况"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        # 创建封闭的墙
        for x in range(10):
            battle_map.set_terrain(x, 5, Terrain(TerrainType.WALL))
        
        char = create_test_character("测试角色")
        game.place_character(char, 0, 0)
        
        # 尝试到达墙后面
        path = game.find_path_to(char, 0, 7)
        
        assert path is None
    
    def test_can_move_to(self):
        """测试判断是否可移动"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char = create_test_character("测试角色", spd=3)
        game.place_character(char, 5, 5)
        
        # 可以移动到范围内的空地
        assert game.can_move_to(char, 5, 6)
        assert game.can_move_to(char, 6, 5)
        
        # 不能移动到超出范围的位置
        assert not game.can_move_to(char, 5, 9)
    
    def test_can_move_to_occupied(self):
        """测试不能移动到被占用的位置"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        char1 = create_test_character("角色1", spd=3)
        char2 = create_test_character("角色2", spd=3)
        
        game.place_character(char1, 5, 5)
        game.place_character(char2, 5, 6)
        
        # 不能移动到被占用的位置
        assert not game.can_move_to(char1, 5, 6)
    
    def test_can_move_to_impassable(self):
        """测试不能移动到不可通行的位置"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        # 添加墙壁
        battle_map.set_terrain(5, 6, Terrain(TerrainType.WALL))
        
        char = create_test_character("测试角色", spd=3)
        game.place_character(char, 5, 5)
        
        # 不能移动到墙壁
        assert not game.can_move_to(char, 5, 6)
    
    def test_move_with_ice_terrain(self):
        """测试冰面滑行"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        # 创建冰面路径
        for x in range(5, 9):
            battle_map.set_terrain(x, 5, Terrain(TerrainType.ICE))
        
        char = create_test_character("测试角色")
        game.place_character(char, 5, 5)
        
        # 向右移动，应该滑行到冰面尽头
        game.move_character(char, 6, 5)
        
        pos = game.get_character_position(char)
        assert pos == (9, 5)  # 滑到地图边界前一格
    
    def test_move_with_trigger(self):
        """测试触发点"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        triggered = []
        
        def on_trigger(game, char, x, y):  # 修正参数顺序
            triggered.append((char.name, x, y))
        
        # 设置触发点
        trigger_terrain = Terrain(TerrainType.TRIGGER)
        battle_map.set_terrain(5, 6, trigger_terrain)
        battle_map.add_trigger(5, 6, on_trigger)
        
        char = create_test_character("测试角色")
        game.place_character(char, 5, 5)
        
        # 移动到触发点
        game.move_character(char, 5, 6)
        
        # 验证触发
        assert len(triggered) == 1
        assert triggered[0] == ("测试角色", 5, 6)
    
    def test_move_with_mountain_terrain(self):
        """测试山地地形移动消耗"""
        game = Game()
        battle_map = BattleMap(10, 10)
        game.battle_map = battle_map
        
        # 设置山地
        mountain_terrain = Terrain(TerrainType.MOUNTAIN)
        battle_map.set_terrain(5, 6, mountain_terrain)
        
        char = create_test_character("测试角色", spd=5)
        game.place_character(char, 5, 5)
        
        # 获取移动范围
        move_range = game.get_move_range(char)
        
        # 山地可达（消耗2移动力）
        assert (5, 6) in move_range
        
        # 移动到山地
        game.move_character(char, 5, 6)
        
        # 验证位置
        pos = game.get_character_position(char)
        assert pos == (5, 6)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
