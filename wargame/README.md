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
├── map/                 # 地图系统（待实现）
├── ui/                  # UI界面（待实现）
├── data/                # 数据系统（待实现）
├── utils/               # 工具函数
│   ├── __init__.py
│   └── i18n.py          # 多语言支持
└── tests/               # 单元测试
    ├── __init__.py
    ├── test_character.py
    ├── test_buff.py
    ├── test_game.py
    └── test_altria.py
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
                game.MakeAttack(...)
                game.GiveBuff(...)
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

# 运行特定测试
python -m pytest wargame/tests/test_altria.py -v

# 查看测试覆盖率
python -m pytest wargame/tests/ --cov=wargame --cov-report=html
```

## 使用示例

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

## 下一步计划

### 阶段2：地图系统
- [ ] 地形类型定义
- [ ] 战斗地图实现
- [ ] 移动范围计算（考虑地形移动消耗）
- [ ] 视野和攻击范围计算
- [ ] 特殊地形效果（冰面滑动、结界等）

### 阶段3：UI系统
- [ ] pygame初始化
- [ ] 地图渲染（格子、角色、地形）
- [ ] 交互状态机（选择角色、移动、攻击、技能）
- [ ] UI面板（角色信息、技能列表、Buff显示）
- [ ] 动画效果（移动、攻击、技能特效）

### 阶段4：AI和完整战斗
- [ ] 简单AI（随机行动）
- [ ] 战术AI（评估、决策）
- [ ] 战斗剧本系统
- [ ] 存档/读档功能

## 技术特点

- **测试驱动**：24个单元测试保证核心功能正确性
- **高内聚低耦合**：引擎、角色、技能完全解耦
- **易于扩展**：添加新角色无需修改引擎
- **类型明确**：使用枚举和类型提示提高代码可读性
- **文档完整**：所有公开接口都有详细文档字符串

## 许可证

本项目仅供学习和研究使用。
