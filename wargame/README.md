# FGO World - 战棋系统

一个基于回合制的战术角色扮演游戏引擎。

## 项目结构

```
wargame/
├── __init__.py
├── assets/              # 资源文件
│   └── locales/         # 多语言文件
│       └── zh_CN.json
├── base/                # 基础概念
│   ├── __init__.py
│   ├── area.py          # 区域类型（Rectangle, Circle, Cross）
│   ├── buff.py          # Buff系统（StatsBuff, PassiveBuff, OrbBuff）
│   ├── character.py     # 角色基类
│   ├── enums.py         # 枚举定义（Rarity, Direction, TriggerTiming等）
│   └── skill.py         # 技能系统（BasicAttack, ActiveSkill, PassiveSkill）
├── engine/              # 战斗引擎
│   ├── __init__.py
│   └── game.py          # 游戏核心逻辑（Game, Faction）
├── characters/          # 角色定义
│   ├── __init__.py
│   └── altria.py        # 阿尔托莉雅示例
├── map/                 # 地图系统 ✓
│   ├── __init__.py
│   ├── terrain.py       # 地形类型定义
│   ├── battle_map.py    # 战斗地图类
│   └── effects.py       # 特殊地形效果
├── demos/               # 演示脚本
│   ├── __init__.py
│   └── demo_map_system.py  # 地图系统演示
├── ui/                  # UI界面（待实现）
├── data/                # 数据系统（待实现）
├── utils/               # 工具函数
│   ├── __init__.py
│   └── i18n.py          # 多语言支持
├── docs/                # 文档
│   ├── 阶段1_完成总结.md
│   └── 阶段2_地图系统_完成总结.md
└── tests/               # 单元测试
    ├── __init__.py
    ├── test_character.py
    ├── test_buff.py
    ├── test_game.py
    ├── test_altria.py
    ├── test_terrain.py         # 地形测试
    ├── test_battle_map.py      # 地图测试
    └── test_map_integration.py # 地图集成测试
```

## 阶段1完成情况 ✓

### 已实现功能

#### 1. 基础概念系统
- ✓ **枚举类型**：稀有度、方向、触发时机、目标类型、Buff时机
- ✓ **区域类型**：矩形、圆形、十字区域，支持坐标判断和格子枚举
- ✓ **角色系统**：
  - 基础属性管理（HP, ATK, DEF, SPD, RNG）
  - 养成系统（灵基强化、技能等级）
  - Buff管理（增益/减益）
  - 战斗状态跟踪
- ✓ **Buff系统**：
  - 属性Buff（支持固定值和百分比）
  - 被动Buff（内嵌被动技能）
  - 法球Buff（攻击时触发）
  - 持续时间管理（回合内/回合外）
- ✓ **技能系统**：
  - 普通攻击（支持多等级倍率）
  - 主动技能（冷却时间、目标选择、效果范围）
  - 被动技能（触发时机、触发判断）
  - 技能等级系统（level_data方法）

#### 2. 战斗引擎
- ✓ **阵营系统**：支持多阵营、敌对关系管理
- ✓ **位置系统**：角色放置、移动、距离计算
- ✓ **范围查询**：区域内角色查询、敌友识别
- ✓ **战斗接口**：
  - 攻击处理（考虑防御、触发被动）
  - 治疗系统
  - Buff操作（添加、移除、批量清除）
- ✓ **触发时机**：支持10+种触发时机的被动技能
- ✓ **回合系统**：回合循环、胜利条件判断
- ✓ **事件系统**：可注册事件回调

#### 3. 工具和基础设施
- ✓ **多语言系统**：tr()函数、语言文件加载（占位符实现）
- ✓ **单元测试**：24个测试用例，100%通过
  - 角色系统测试（7个）
  - Buff系统测试（4个）
  - 游戏引擎测试（8个）
  - 阿尔托莉雅角色测试（5个）

#### 4. 示例角色
- ✓ **阿尔托莉雅**：完整实现，包括：
  - 基础属性和标签
  - 普通攻击（3等级）
  - 技能1：魔力放出（解除Debuff+属性提升）
  - 技能2：风王结界（防御和范围提升）
  - 宝具：誓约胜利之剑（方向性范围攻击）

## 阶段2完成情况 ✓

### 地图系统

#### 1. 地形系统（terrain.py）
- ✓ **TerrainType枚举**：17种地形类型
  - 基础地形：草地、道路、室内（消耗1）
  - 困难地形：雪地、林地、山地、水域（消耗2）
  - 极难地形：深水、沼泽、雪山、密林（消耗3）
  - 特殊地形：冰面（滑动效果）
  - 不可通行：墙壁、巨石、树木、坑洞、峭壁、深渊、家具
  - 交互地形：触发点
- ✓ **Terrain类**：地形属性管理（移动消耗、通行性、特殊效果）
- ✓ **Barrier类**：场地效果/结界系统（持续时间、堆叠、效果回调）

#### 2. 战斗地图（battle_map.py）
- ✓ **BattleMap类**：10x10到50x50的网格地图
- ✓ **移动系统**：
  - BFS算法计算移动范围
  - 考虑地形移动消耗
  - 障碍物和占用位置检测
- ✓ **寻路系统**：
  - A*算法最优路径寻找
  - Manhattan距离启发式
  - 动态障碍避让
- ✓ **障碍系统**：场地效果管理、持续时间更新
- ✓ **触发系统**：交互点回调机制

#### 3. 特殊效果（effects.py）
- ✓ **冰面滑行**：递归滑行直到障碍或非冰面
- ✓ **触发事件**：自动执行触发器回调

#### 4. 游戏引擎集成
- ✓ **Game类扩展**：
  - `get_move_range()`: 获取角色移动范围
  - `find_path_to()`: 寻找到目标的路径
  - `can_move_to()`: 判断是否可移动
  - `move_character()`: 增强版移动（地形检查、冰面滑行、触发点）

#### 5. 测试覆盖
- ✓ **36个测试**，全部通过：
  - 地形测试（9个）
  - 地图测试（15个）
  - 集成测试（12个）

#### 6. 演示脚本（demo_map_system.py）
- ✓ 基础地图和移动演示
- ✓ 地形效果演示
- ✓ 智能寻路演示
- ✓ 触发点系统演示

### 核心特性

#### 高度可扩展
引擎提供了丰富的接口和回调机制，新角色只需定义技能逻辑，无需修改引擎代码：

```python
class CustomCharacter(Character):
    def __init__(self):
        super().__init__(...)
        
        class CustomSkill(Skill.ActiveSkill):
            def execute(self, game, target):
                # 使用game提供的接口实现任意逻辑
                game.make_attack(...)
                game.give_buff(...)
```

#### 完整的触发时机
支持10+种触发时机，可实现复杂的被动技能：
- 回合开始/结束
- 受到攻击/伤害
- 造成伤害/击杀
- 移动/使用技能/使用宝具
- 攻击时（法球效果）

#### 灵活的Buff系统
- 属性Buff支持固定值和百分比修改
- 被动Buff可内嵌完整的被动技能
- 支持增益/减益分类
- 可驱散/不可驱散控制
- 回合内/回合外持续时间管理

## 运行测试

```bash
# 运行所有测试
python -m pytest wargame/tests/ -v

# 运行阶段1测试
python -m pytest wargame/tests/test_character.py wargame/tests/test_buff.py wargame/tests/test_game.py wargame/tests/test_altria.py -v

# 运行阶段2地图测试
python -m pytest wargame/tests/test_terrain.py wargame/tests/test_battle_map.py wargame/tests/test_map_integration.py -v

# 查看测试覆盖率
python -m pytest wargame/tests/ --cov=wargame --cov-report=html
```

## 演示脚本

```bash
# 运行地图系统演示
python -m wargame.demos.demo_map_system
```

## 使用示例

### 基础战斗示例

```python
from wargame.engine.game import Game, Faction
from wargame.characters.altria import Altria
from wargame.base.character import Character
from wargame.base.enums import Rarity, Direction

# 创建游戏
game = Game()

# 创建阵营
player_faction = Faction("玩家", 1, is_player_controlled=True)
enemy_faction = Faction("敌人", 2, is_player_controlled=False)

player_faction.enemy_factions.append(2)
enemy_faction.enemy_factions.append(1)

# 添加角色
altria = Altria()
player_faction.add_character(altria)

enemy = Character("敌人", "enemy_001", Rarity.N, 
                  base_stats={'HP': 100, 'ATK': 10, 'DEF': 3, 'SPD': 3, 'RNG': 1})
enemy_faction.add_character(enemy)

# 添加阵营到游戏
game.add_faction(player_faction)
game.add_faction(enemy_faction)

# 放置角色
game.place_character(altria, 5, 5)
game.place_character(enemy, 8, 5)

# 使用技能
skill1 = altria.skills[0]  # 魔力放出
skill1.execute(game, altria)

# 使用宝具
ultimate = altria.ultimate_skills[0]
ultimate.execute(game, Direction.Right)

# 开始战斗
game.start_battle()
result = game.next_turn()
```

### 地图系统示例

```python
from wargame.engine.game import Game
from wargame.map.battle_map import BattleMap
from wargame.map.terrain import Terrain, TerrainType

# 创建带地图的游戏
battle_map = BattleMap(15, 15)
game = Game(battle_map=battle_map)

# 设置地形
battle_map.set_terrain(5, 5, Terrain(TerrainType.MOUNTAIN))  # 山地（消耗2）
battle_map.set_terrain(3, 3, Terrain(TerrainType.WALL))      # 墙壁（不可通行）
battle_map.set_terrain(7, 7, Terrain(TerrainType.ICE))       # 冰面（滑动）

# 放置角色
game.place_character(altria, 1, 1)

# 获取移动范围
move_range = game.get_move_range(altria)
# 返回：{(1,1): 5, (2,1): 4, (1,2): 4, ...}

# 寻找路径
path = game.find_path_to(altria, 10, 10)
# 返回：[(1,1), (2,1), (3,1), ...]

# 添加触发器
def treasure_callback(game, character, x, y):
    print(f"{character.name} 发现了宝箱！")

battle_map.set_terrain(5, 5, Terrain(TerrainType.TRIGGER))
battle_map.add_trigger(5, 5, treasure_callback)

# 移动（会触发冰面滑行、触发点等效果）
game.move_character(altria, 5, 5)
```

## 下一步计划

### 阶段3：技能系统扩展（预计3-5天）
- [ ] 主动技能系统完善
  - [ ] 技能CD管理
  - [ ] 施法目标选择
  - [ ] 技能范围判定
  - [ ] 消耗和条件检查
- [ ] 被动技能系统扩展
  - [ ] 更多触发时机
  - [ ] 复杂条件判定
  - [ ] 被动技能堆叠
- [ ] 技能效果库
  - [ ] 伤害计算公式
  - [ ] 治疗计算
  - [ ] Buff应用
  - [ ] 位移效果

### 阶段4：UI系统（预计5-7天）
- [ ] pygame初始化
- [ ] 地图渲染（格子、角色、地形）
- [ ] 交互状态机（选择角色、移动、攻击、技能）
- [ ] UI面板（角色信息、技能列表、Buff显示）
- [ ] 动画效果（移动、攻击、技能特效）

### 阶段5：AI和完整战斗（预计5-7天）
- [ ] 简单AI（随机行动）
- [ ] 战术AI（评估、决策）
- [ ] 战斗剧本系统
- [ ] 存档/读档功能

## 技术特点

- **测试驱动**：60个单元测试保证核心功能正确性（阶段1: 24个 + 阶段2: 36个）
- **高内聚低耦合**：引擎、角色、技能、地图完全解耦
- **易于扩展**：添加新角色、地形、技能无需修改引擎
- **算法优化**：BFS移动范围、A*寻路、高效障碍管理
- **类型明确**：使用枚举和类型提示提高代码可读性
- **文档完整**：所有公开接口都有详细文档字符串

## 许可证

本项目仅供学习和研究使用。
