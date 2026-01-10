"""
地图系统演示

展示地图、地形、寻路和移动范围计算功能
"""

import os
import sys

# 当直接以脚本方式运行本文件时，Python 的 sys.path[0] 是本文件所在目录
# 这会导致顶层包 `wargame` 不在搜索路径中。为保证可以直接运行，
# 将项目根目录加入 sys.path（位于 two levels up: project_root/wargame/demos）
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from wargame.engine.game import Game
from wargame.base.character import Character
from wargame.base.enums import Rarity
from wargame.map.terrain import TerrainType, Terrain
from wargame.map.battle_map import BattleMap


def create_demo_character(name: str, id: str, spd: int = 5) -> Character:
    """创建演示用角色"""
    return Character(
        name=name,
        id=id,
        rarity=Rarity.SSR,
        base_stats={
            'HP': 100,
            'ATK': 50,
            'DEF': 30,
            'MAG': 40,
            'RES': 25,
            'SPD': spd,
            'LUK': 20,
            'SKL': 35,
            'RNG': 1
        }
    )


def print_map(battle_map: BattleMap, game: Game):
    """可视化打印地图"""
    terrain_symbols = {
        TerrainType.GRASS: '.',
        TerrainType.FOREST: 'T',
        TerrainType.MOUNTAIN: '^',
        TerrainType.WATER: '~',
        TerrainType.WALL: '#',
        TerrainType.ROAD: '=',
        TerrainType.ICE: 'i',
        TerrainType.SWAMP: 'm',
        TerrainType.SNOW: '*',
        TerrainType.TRIGGER: '!',
    }
    
    # 创建地图显示
    for y in range(battle_map.height):
        row = []
        for x in range(battle_map.width):
            # 检查是否有角色
            char = game.get_character_at(x, y)
            if char:
                row.append(f'\033[92m{char.name[0]}\033[0m')  # 绿色角色首字母
            else:
                terrain = battle_map.get_terrain(x, y)
                symbol = terrain_symbols.get(terrain.terrain_type, '?')
                if terrain.terrain_type == TerrainType.WALL:
                    row.append(f'\033[91m{symbol}\033[0m')  # 红色墙壁
                elif terrain.terrain_type == TerrainType.MOUNTAIN:
                    row.append(f'\033[93m{symbol}\033[0m')  # 黄色山地
                elif terrain.terrain_type == TerrainType.WATER:
                    row.append(f'\033[94m{symbol}\033[0m')  # 蓝色水面
                elif terrain.terrain_type == TerrainType.ICE:
                    row.append(f'\033[96m{symbol}\033[0m')  # 青色冰面
                else:
                    row.append(symbol)
        print(' '.join(row))
    print()


def print_move_range(battle_map: BattleMap, game: Game, character: Character):
    """可视化打印移动范围"""
    move_range = game.get_move_range(character)
    char_pos = game.get_character_position(character)
    
    print(f"\n{character.name} 的移动范围 (速度={int(character.get_stat('SPD'))}):")
    
    for y in range(battle_map.height):
        row = []
        for x in range(battle_map.width):
            pos = (x, y)
            if pos == char_pos:
                row.append(f'\033[92m@\033[0m')  # 绿色当前位置
            elif pos in move_range:
                remaining = move_range[pos]
                row.append(f'\033[93m{remaining}\033[0m')  # 黄色数字（剩余移动力）
            else:
                terrain = battle_map.get_terrain(x, y)
                if terrain.terrain_type == TerrainType.WALL:
                    row.append('\033[91m#\033[0m')
                else:
                    row.append('.')
        print(' '.join(row))
    print()


def demo_basic_map():
    """演示1：基础地图"""
    print("=" * 60)
    print("演示1：基础地图和移动")
    print("=" * 60)
    
    # 创建游戏和地图
    battle_map = BattleMap(12, 8)
    game = Game(battle_map=battle_map)
    
    # 创建角色
    saber = create_demo_character("阿尔托莉雅", "001_saber", spd=4)
    lancer = create_demo_character("库丘林", "002_lancer", spd=5)
    
    # 放置角色
    game.place_character(saber, 2, 3)
    game.place_character(lancer, 9, 4)
    
    print("初始地图：")
    print_map(battle_map, game)
    
    # 显示移动范围
    print_move_range(battle_map, game, saber)
    
    # 移动角色
    print(f"移动 {saber.name} 从 (2, 3) 到 (5, 3)")
    game.move_character(saber, 5, 3)
    
    print("移动后的地图：")
    print_map(battle_map, game)


def demo_terrain_effects():
    """演示2：地形效果"""
    print("=" * 60)
    print("演示2：地形效果")
    print("=" * 60)
    
    battle_map = BattleMap(12, 8)
    game = Game(battle_map=battle_map)
    
    # 设置地形
    # 山地（消耗2移动力）
    for x in range(4, 8):
        battle_map.set_terrain(x, 3, Terrain(TerrainType.MOUNTAIN))
    
    # 墙壁（不可通行）
    for y in range(1, 7):
        battle_map.set_terrain(9, y, Terrain(TerrainType.WALL))
    
    # 冰面（滑行）
    for x in range(1, 5):
        battle_map.set_terrain(x, 6, Terrain(TerrainType.ICE))
    
    # 创建角色
    char = create_demo_character("测试角色", "test", spd=6)
    game.place_character(char, 2, 2)
    
    print("包含各种地形的地图：")
    print("  . = 草地（消耗1）")
    print("  ^ = 山地（消耗2）")
    print("  # = 墙壁（不可通行）")
    print("  i = 冰面（滑行效果）\n")
    print_map(battle_map, game)
    
    print_move_range(battle_map, game, char)
    
    # 演示冰面滑行
    print("移动到冰面 (1, 6)，角色会自动滑行...")
    game.move_character(char, 1, 6)
    
    pos = game.get_character_position(char)
    print(f"滑行后的位置：{pos}\n")
    print_map(battle_map, game)


def demo_pathfinding():
    """演示3：寻路"""
    print("=" * 60)
    print("演示3：智能寻路")
    print("=" * 60)
    
    battle_map = BattleMap(15, 10)
    game = Game(battle_map=battle_map)
    
    # 创建迷宫
    walls = [
        (7, y) for y in range(1, 8)
    ] + [
        (3, y) for y in range(3, 10)
    ] + [
        (11, y) for y in range(0, 7)
    ]
    
    for x, y in walls:
        battle_map.set_terrain(x, y, Terrain(TerrainType.WALL))
    
    # 创建角色
    char = create_demo_character("寻路者", "pathfinder", spd=20)
    game.place_character(char, 1, 5)
    
    print("迷宫地图：")
    print_map(battle_map, game)
    
    # 寻路
    target = (13, 3)
    print(f"从 (1, 5) 寻找到 {target} 的路径...")
    path = game.find_path_to(char, target[0], target[1])
    
    if path:
        print(f"找到路径，长度：{len(path)}")
        print(f"路径：{' -> '.join(str(p) for p in path[:5])} ... {path[-1]}")
        
        # 可视化路径
        print("\n路径可视化（数字表示步骤）：")
        for y in range(battle_map.height):
            row = []
            for x in range(battle_map.width):
                if (x, y) in path:
                    idx = path.index((x, y))
                    if idx == 0:
                        row.append(f'\033[92mS\033[0m')  # 起点
                    elif idx == len(path) - 1:
                        row.append(f'\033[92mE\033[0m')  # 终点
                    else:
                        row.append(f'\033[93m*\033[0m')  # 路径
                elif battle_map.get_terrain(x, y).terrain_type == TerrainType.WALL:
                    row.append('\033[91m#\033[0m')
                else:
                    row.append('.')
            print(' '.join(row))
        print()
    else:
        print("无法找到路径！")


def demo_triggers():
    """演示4：触发点"""
    print("=" * 60)
    print("演示4：触发点系统")
    print("=" * 60)
    
    battle_map = BattleMap(10, 8)
    game = Game(battle_map=battle_map)
    
    # 设置触发点
    def treasure_trigger(g, char, x, y):
        print(f"  >>> {char.name} 发现了宝箱！获得金币 100")
    
    def trap_trigger(g, char, x, y):
        print(f"  >>> {char.name} 触发了陷阱！受到 20 点伤害")
        char.take_damage(20)
    
    def heal_trigger(g, char, x, y):
        print(f"  >>> {char.name} 踏入治疗之泉，恢复 30 HP")
        char.heal(30)
    
    # 添加触发器
    battle_map.set_terrain(5, 3, Terrain(TerrainType.TRIGGER))
    battle_map.add_trigger(5, 3, treasure_trigger)
    
    battle_map.set_terrain(7, 5, Terrain(TerrainType.TRIGGER))
    battle_map.add_trigger(7, 5, trap_trigger)
    
    battle_map.set_terrain(3, 6, Terrain(TerrainType.TRIGGER))
    battle_map.add_trigger(3, 6, heal_trigger)
    
    # 创建角色
    char = create_demo_character("冒险者", "adventurer", spd=4)
    game.place_character(char, 1, 1)
    
    print("地图（! 表示触发点）：")
    print_map(battle_map, game)
    
    print(f"{char.name} 当前 HP: {char.current_hp}/{char.get_stat('HP')}\n")
    
    # 移动触发
    print("移动到 (5, 3)...")
    game.move_character(char, 5, 3)
    
    print("\n移动到 (7, 5)...")
    game.move_character(char, 7, 5)
    print(f"{char.name} 当前 HP: {char.current_hp}/{char.get_stat('HP')}")
    
    print("\n移动到 (3, 6)...")
    game.move_character(char, 3, 6)
    print(f"{char.name} 当前 HP: {char.current_hp}/{char.get_stat('HP')}\n")


def main():
    """运行所有演示"""
    print("\n")
    print("█" * 60)
    print("█" + " " * 58 + "█")
    print("█" + " " * 18 + "地图系统演示" + " " * 28 + "█")
    print("█" + " " * 58 + "█")
    print("█" * 60)
    print()
    
    demo_basic_map()
    input("\n按 Enter 继续下一个演示...")
    
    demo_terrain_effects()
    input("\n按 Enter 继续下一个演示...")
    
    demo_pathfinding()
    input("\n按 Enter 继续下一个演示...")
    
    demo_triggers()
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
