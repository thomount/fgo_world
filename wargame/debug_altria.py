"""
调试阿尔托莉雅宝具
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from wargame.characters.altria import Altria
from wargame.engine.game import Game, Faction
from wargame.base.character import Character
from wargame.base.enums import Rarity, Direction

# 创建游戏
game = Game()

# 创建玩家阵营
faction1 = Faction("玩家", 1, is_player_controlled=True)
altria = Altria()
faction1.add_character(altria)
faction1.enemy_factions.append(2)

# 创建敌人阵营
faction2 = Faction("敌人", 2, is_player_controlled=False)
enemy = Character(
    name="敌人",
    id="enemy_001",
    rarity=Rarity.N,
    base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1}
)
faction2.add_character(enemy)
faction2.enemy_factions.append(1)

game.add_faction(faction1)
game.add_faction(faction2)

# 放置角色
game.place_character(altria, 5, 5)
game.place_character(enemy, 7, 5)

print(f"阿尔托莉雅位置: {game.get_character_position(altria)}")
print(f"敌人位置: {game.get_character_position(enemy)}")

ultimate = altria.ultimate_skills[0]

# 获取宝具范围
area = ultimate.effect_area(game, Direction.Right)
print(f"\n宝具攻击范围: Rectangle({area.x1}, {area.y1}, {area.x2}, {area.y2})")
print(f"范围内格子: {area.get_tiles()[:10]}...")  # 只显示前10个

# 检查敌人是否在范围内
enemy_pos = game.get_character_position(enemy)
print(f"\n敌人是否在范围内: {area.contains(enemy_pos[0], enemy_pos[1])}")

# 查找范围内的敌人
enemies = game.get_enemies_in_area(area, faction1)
print(f"范围内的敌人: {enemies}")

# 执行宝具
print(f"\n敌人初始HP: {enemy.current_hp}")
ultimate.execute(game, Direction.Right)
print(f"敌人当前HP: {enemy.current_hp}")
