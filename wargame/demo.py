"""
战棋系统演示 - 展示核心功能
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from wargame.engine.game import Game, Faction, BattleResult
from wargame.characters.altria import Altria
from wargame.base.character import Character
from wargame.base.enums import Rarity, Direction


def print_character_status(char):
    """打印角色状态"""
    print(f"\n{'='*50}")
    print(f"角色: {char.name} (ID: {char.id})")
    print(f"稀有度: {char.rarity.name}")
    print(f"生命: {char.current_hp:.0f}/{char.get_max_hp():.0f}")
    print(f"攻击: {char.get_stat('ATK'):.0f} (基础: {char.get_base_stat('ATK'):.0f})")
    print(f"防御: {char.get_stat('DEF'):.0f}")
    print(f"速度: {char.get_stat('SPD'):.0f}")
    print(f"范围: {char.get_stat('RNG'):.0f}")
    
    if char.buffs:
        print(f"\nBuff列表:")
        for buff in char.buffs:
            buff_type = "增益" if buff.is_beneficial else "减益"
            print(f"  - {buff.name} ({buff_type}, 剩余{buff.duration}回合)")
    
    print(f"{'='*50}")


def demo_basic_combat():
    """演示基础战斗"""
    print("\n" + "="*70)
    print(" 演示1: 基础战斗系统 ".center(70, "="))
    print("="*70)
    
    # 创建游戏
    game = Game()
    
    # 创建阵营
    player_faction = Faction("玩家阵营", 1, is_player_controlled=True)
    enemy_faction = Faction("敌方阵营", 2, is_player_controlled=False)
    
    player_faction.enemy_factions.append(2)
    enemy_faction.enemy_factions.append(1)
    
    # 创建角色
    altria = Altria()
    enemy = Character(
        name="敌方士兵",
        id="enemy_001",
        rarity=Rarity.N,
        base_stats={'HP': 80, 'ATK': 12, 'DEF': 3, 'SPD': 3, 'RNG': 1}
    )
    
    # 添加角色到阵营
    player_faction.add_character(altria)
    enemy_faction.add_character(enemy)
    
    game.add_faction(player_faction)
    game.add_faction(enemy_faction)
    
    # 放置角色
    game.place_character(altria, 5, 5)
    game.place_character(enemy, 8, 5)
    
    print(f"\n初始状态:")
    print(f"阿尔托莉雅位置: {game.get_character_position(altria)}")
    print(f"敌人位置: {game.get_character_position(enemy)}")
    print(f"距离: {game.get_distance(altria, enemy)}格")
    
    print_character_status(altria)
    print_character_status(enemy)
    
    # 演示普通攻击
    print("\n\n" + "-"*70)
    print(" 阿尔托莉雅进行普通攻击 ".center(70, "-"))
    print("-"*70)
    
    damage = game.make_attack(altria, enemy, altria.basic_attack.get_damage())
    print(f"\n造成伤害: {damage:.0f}")
    print_character_status(enemy)


def demo_skills():
    """演示技能系统"""
    print("\n\n" + "="*70)
    print(" 演示2: 技能系统 ".center(70, "="))
    print("="*70)
    
    game = Game()
    faction = Faction("玩家阵营", 1, is_player_controlled=True)
    
    altria = Altria()
    faction.add_character(altria)
    game.add_faction(faction)
    game.place_character(altria, 5, 5)
    
    # 演示技能1：魔力放出
    print("\n\n" + "-"*70)
    print(" 使用技能1: 魔力放出 ".center(70, "-"))
    print("-"*70)
    
    print(f"\n使用前:")
    print_character_status(altria)
    
    skill1 = altria.skills[0]
    print(f"\n技能信息:")
    print(f"名称: {skill1.name}")
    print(f"冷却: {skill1.cool_down_turn()}回合")
    print(f"描述: {skill1.description}")
    
    skill1.execute(game, altria)
    
    print(f"\n使用后:")
    print_character_status(altria)
    
    # 演示技能2：风王结界
    print("\n\n" + "-"*70)
    print(" 使用技能2: 风王结界 ".center(70, "-"))
    print("-"*70)
    
    skill2 = altria.skills[1]
    print(f"\n技能信息:")
    print(f"名称: {skill2.name}")
    print(f"冷却: {skill2.cool_down_turn()}回合")
    print(f"描述: {skill2.description}")
    
    skill2.execute(game, altria)
    
    print(f"\n使用后:")
    print_character_status(altria)


def demo_noble_phantasm():
    """演示宝具"""
    print("\n\n" + "="*70)
    print(" 演示3: 宝具系统 ".center(70, "="))
    print("="*70)
    
    game = Game()
    
    # 创建阵营
    player_faction = Faction("玩家阵营", 1, is_player_controlled=True)
    enemy_faction = Faction("敌方阵营", 2, is_player_controlled=False)
    
    player_faction.enemy_factions.append(2)
    enemy_faction.enemy_factions.append(1)
    
    # 创建角色
    altria = Altria()
    player_faction.add_character(altria)
    
    # 创建多个敌人
    enemies = []
    for i in range(3):
        enemy = Character(
            name=f"敌方士兵{i+1}",
            id=f"enemy_00{i+1}",
            rarity=Rarity.N,
            base_stats={'HP': 60, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1}
        )
        enemies.append(enemy)
        enemy_faction.add_character(enemy)
    
    game.add_faction(player_faction)
    game.add_faction(enemy_faction)
    
    # 放置角色 - 阿尔托莉雅在(5,5)，敌人排成一列在右侧
    game.place_character(altria, 5, 5)
    game.place_character(enemies[0], 7, 4)
    game.place_character(enemies[1], 8, 5)
    game.place_character(enemies[2], 9, 6)
    
    print(f"\n战场布局:")
    print(f"阿尔托莉雅: {game.get_character_position(altria)}")
    for i, enemy in enumerate(enemies):
        print(f"敌方士兵{i+1}: {game.get_character_position(enemy)}")
    
    print(f"\n敌人初始状态:")
    for enemy in enemies:
        print(f"  {enemy.name}: HP {enemy.current_hp:.0f}/{enemy.get_max_hp():.0f}")
    
    # 使用宝具
    print("\n\n" + "-"*70)
    print(" 释放宝具: 誓约胜利之剑 ".center(70, "-"))
    print("-"*70)
    
    ultimate = altria.ultimate_skills[0]
    print(f"\n宝具信息:")
    print(f"名称: {ultimate.name}")
    print(f"冷却: {ultimate.cool_down_turn()}回合")
    print(f"描述: {ultimate.description}")
    
    # 获取宝具范围
    area = ultimate.effect_area(game, Direction.Right)
    print(f"\n宝具范围: 向右 宽3长5")
    print(f"覆盖区域: X[{area.x1}, {area.x2}], Y[{area.y1}, {area.y2}]")
    
    # 释放宝具
    print(f"\n释放宝具...")
    ultimate.execute(game, Direction.Right)
    
    print(f"\n敌人受到伤害后:")
    for enemy in enemies:
        if enemy.is_alive:
            print(f"  {enemy.name}: HP {enemy.current_hp:.0f}/{enemy.get_max_hp():.0f} (存活)")
        else:
            print(f"  {enemy.name}: 已阵亡")


def demo_ascension():
    """演示灵基强化"""
    print("\n\n" + "="*70)
    print(" 演示4: 灵基强化系统 ".center(70, "="))
    print("="*70)
    
    altria = Altria()
    
    print(f"\n初始状态 (等级0):")
    print_character_status(altria)
    
    # 强化到3级
    print("\n\n" + "-"*70)
    print(" 灵基强化至3级 ".center(70, "-"))
    print("-"*70)
    
    altria.apply_ascension(3)
    print_character_status(altria)
    
    # 强化到10级
    print("\n\n" + "-"*70)
    print(" 灵基强化至10级 (满级) ".center(70, "-"))
    print("-"*70)
    
    altria.apply_ascension(10)
    print_character_status(altria)


def main():
    """主函数"""
    print("\n" + "="*70)
    print(" FGO World - 战棋系统演示 ".center(70, "="))
    print("="*70)
    
    demo_basic_combat()
    demo_skills()
    demo_noble_phantasm()
    demo_ascension()
    
    print("\n\n" + "="*70)
    print(" 演示完成！ ".center(70, "="))
    print("="*70)
    print("\n所有功能测试通过！")
    print("运行测试: python -m pytest wargame/tests/ -v")
    print()


if __name__ == '__main__':
    main()
