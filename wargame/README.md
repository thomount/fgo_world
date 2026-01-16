# FGO World - 战棋系统

一个基于回合制的战术角色扮演游戏引擎，支持多阵营战斗、复杂技能系统、智能寻路和完整的UI界面。

## 快速开始

### 运行游戏

```bash
# 启动主程序（包含主菜单、快速战斗、自定义战斗）
python main.py

# 启动头像编辑器
python tools/start_avatar_editor.py
```

### 运行测试

```bash
# 运行所有测试（170+个测试用例）
python -m unittest discover -s wargame/tests -p "test_*.py" -v

# 运行特定模块测试
python -m unittest wargame.tests.test_character_loader -v
python -m unittest wargame.tests.test_battle_map -v
python -m unittest wargame.tests.ui.test_battle_logic -v
```

## 项目结构

```
wargame/
├── __init__.py
├── README.md
├── assets/                      # 资源文件
│   ├── avatar_config.json       # 头像配置
│   ├── theme.json               # UI主题配置
│   ├── msyh.ttc                 # 微软雅黑字体
│   ├── avatars/                 # 角色头像图片
│   ├── animations/              # 动画资源
│   │   └── common/              # 通用动画
│   └── locales/                 # 多语言文件
│       └── zh_CN.json
├── base/                        # 基础概念层
│   ├── __init__.py
│   ├── animation.py             # 动画系统（AnimationManager, AnimationController）
│   ├── area.py                  # 区域类型（Rectangle, Circle, Cross）
│   ├── avatar.py                # 头像系统（AvatarManager）
│   ├── buff.py                  # Buff系统（StatsBuff, PassiveBuff, OrbBuff）
│   ├── character.py             # 角色基类
│   ├── control_buffs.py         # 控制类Buff（眩晕、沉默、定身、缴械）
│   ├── damage_display.py        # 伤害显示系统
│   ├── enums.py                 # 枚举定义（Rarity, Direction, TriggerTiming等）
│   ├── skill.py                 # 技能系统（BasicAttack, ActiveSkill, PassiveSkill）
│   ├── skill_effects.py         # 技能效果库
│   ├── special_buffs.py         # 特殊Buff（流血、剧毒、无敌、毅力）
│   └── utils.py                 # 基础工具函数
├── engine/                      # 战斗引擎层
│   ├── __init__.py
│   └── game.py                  # 游戏核心逻辑（Game, Faction）
├── characters/                  # 角色定义层 ✓
│   ├── __init__.py
│   ├── character_loader.py      # 角色加载器（自动扫描和加载）
│   ├── 001_SSR_altria.py        # SSR - 阿尔托莉雅·潘德拉贡
│   ├── 006_SR_swordsman.py      # SR  - 大剑士
│   ├── 007_SR_ranger.py         # SR  - 游侠
│   ├── 008_SR_beastmaster.py    # SR  - 驭兽师
│   ├── 009_SR_lancer.py         # SR  - 银枪客
│   ├── 010_SR_paladin.py        # SR  - 圣骑士
│   ├── 011_SR_ninja.py          # SR  - 忍者
│   ├── 012_SR_demon.py          # SR  - 恶魔
│   └── 013_SR_priest.py         # SR  - 牧师
├── map/                         # 地图系统层 ✓
│   ├── __init__.py
│   ├── terrain.py               # 地形类型定义（17种地形）
│   ├── battle_map.py            # 战斗地图类（BFS移动、A*寻路）
│   └── effects.py               # 特殊地形效果（冰面滑行、触发点）
├── ui/                          # UI系统层 ✓
│   ├── __init__.py
│   ├── base_screen.py           # 屏幕基类
│   ├── battle_input.py          # 战斗输入处理器
│   ├── battle_logic.py          # 战斗逻辑控制器
│   ├── battle_renderer.py       # 战斗渲染器
│   ├── battle_state.py          # 战斗UI状态机
│   ├── font_manager.py          # 字体管理器
│   ├── ui_manager.py            # UI总管理器
│   ├── components/              # UI组件
│   │   ├── __init__.py
│   │   └── character_widgets.py # 角色信息面板
│   └── screens/                 # 游戏屏幕
│       ├── __init__.py
│       ├── main_menu.py         # 主菜单
│       ├── battle.py            # 战斗界面
│       └── custom_battle.py     # 自定义战斗配置
├── ai/                          # AI系统层 ✓
│   ├── __init__.py
│   ├── base_ai.py               # AI基类
│   └── simple_ai.py             # 简单AI实现
├── tools/                       # 开发工具 ✓
│   └── avatar_editor.py         # 头像编辑器（可视化工具）
├── demos/                       # 演示脚本
│   └── __init__.py
├── data/                        # 数据系统（待扩展）
│   └── __init__.py
├── utils/                       # 工具函数层
│   ├── __init__.py
│   ├── i18n.py                  # 多语言支持
│   └── logger.py                # 日志系统
├── docs/                        # 项目文档
│   ├── 阶段2_地图系统_完成总结.md
│   ├── 阶段2_快速开始.md
│   └── 头像系统.md
└── tests/                       # 单元测试（unittest框架）
    ├── __init__.py
    ├── test_animation.py        # 动画系统测试
    ├── test_avatar.py           # 头像系统测试
    ├── test_battle_map.py       # 地图测试
    ├── test_buff_in_battle.py   # Buff战斗集成测试
    ├── test_buff_lifecycle.py   # Buff生命周期测试
    ├── test_buff.py             # Buff系统测试
    ├── test_character_loader.py # 角色加载器测试
    ├── test_character.py        # 角色系统测试
    ├── test_damage_display.py   # 伤害显示测试
    ├── test_game.py             # 游戏引擎测试
    ├── test_invincible_buff.py  # 无敌Buff测试
    ├── test_map_integration.py  # 地图集成测试
    ├── test_skill_system.py     # 技能系统测试
    ├── test_special_buffs.py    # 特殊Buff测试
    ├── test_summon_and_tracking.py # 召唤和追踪测试
    ├── test_terrain.py          # 地形测试
    └── ui/                      # UI测试
        └── test_battle_logic.py # 战斗逻辑测试
```

## 核心功能

### 角色系统

#### 角色基类（Character）
- **基础属性**：HP、ATK、DEF、SPD、RNG
- **养成系统**：灵基强化（1-100级）、技能等级提升
- **Buff管理**：增益/减益效果管理
- **战斗状态**：位置、行动点、生存状态跟踪

#### 角色加载器（CharacterLoader）
- **自动扫描**：根据文件命名规范 `{id}_{rarity}_{name}.py` 自动发现角色
- **动态加载**：使用 importlib 动态加载角色类，无需手动导入
- **三重索引**：支持按 ID、名称、稀有度查询
- **扩展性**：添加新角色只需创建文件，无需修改代码

#### 已实现角色（9个）

**SSR (001)**
- **阿尔托莉雅·潘德拉贡**：
  - 技能1：魔力放出（解除Debuff + 属性提升）
  - 技能2：风王结界（防御和范围提升）
  - 宝具：誓约胜利之剑（方向性范围攻击）

**SR (006-013)**
- **大剑士**：旋风斩宝具、招架被动
- **游侠**：陷阱技能、箭雨宝具
- **驭兽师**：召唤野兽、化身野狼
- **银枪客**：突刺位移、银龙击宝具
- **圣骑士**：盾击眩晕、圣光庇护
- **忍者**：隐身被动、毒刃技能
- **恶魔**：吸血被动、深渊重生
- **牧师**：治疗技能、圣光祝福

### 技能系统

#### 技能类型
- **普通攻击**（BasicAttack）：支持多等级伤害倍率
- **主动技能**（ActiveSkill）：冷却时间、目标选择、效果范围
- **被动技能**（PassiveSkill）：触发时机、条件判断、效果执行
- **宝具技能**（Ultimate）：强力的主动技能

#### 触发时机（10+种）
- 回合开始/结束
- 受到攻击/伤害
- 造成伤害/击杀
- 移动/使用技能/使用宝具
- 攻击时（法球效果）

#### 技能效果库
提供常用的技能效果实现：
- 伤害效果（单体、范围、百分比、固定值）
- 治疗效果
- Buff施加
- 位移效果
- 召唤效果

### Buff系统

#### Buff类型
- **属性Buff**（StatsBuff）：修改角色属性（支持固定值和百分比）
- **被动Buff**（PassiveBuff）：内嵌被动技能，可响应触发时机
- **法球Buff**（OrbBuff）：攻击时触发特殊效果
- **控制Buff**：眩晕、沉默、定身、缴械
- **特殊Buff**：流血、剧毒、无敌、毅力

#### Buff特性
- 增益/减益分类
- 可驱散/不可驱散控制
- 持续时间管理（回合内/回合外）
- 堆叠机制

### 地图系统

#### 地形类型（17种）
- **基础地形**（消耗1）：草地、道路、室内
- **困难地形**（消耗2）：雪地、林地、山地、水域
- **极难地形**（消耗3）：深水、沼泽、雪山、密林
- **特殊地形**：冰面（滑动效果）
- **不可通行**：墙壁、巨石、树木、坑洞、峭壁、深渊、家具
- **交互地形**：触发点

#### 移动与寻路
- **移动范围计算**：BFS算法，考虑地形消耗和障碍物
- **最优路径寻找**：A*算法，Manhattan距离启发式
- **特殊效果**：冰面滑行、触发点回调

#### 场地效果
- **结界系统**（Barrier）：持续时间、堆叠、效果回调
- **触发器系统**：支持自定义交互点

### 战斗引擎

#### 核心功能
- **阵营系统**：支持多阵营（2-4个）、敌对关系管理
- **位置系统**：角色放置、移动、距离计算
- **范围查询**：区域内角色查询、敌友识别
- **战斗接口**：
  - 攻击处理（考虑防御、触发被动）
  - 治疗系统
  - Buff操作（添加、移除、批量清除）
- **回合系统**：回合循环、速度排序、胜利条件判断
- **事件系统**：可注册事件回调

#### 区域类型
- **矩形区域**（Rectangle）：支持方向和大小定义
- **圆形区域**（Circle）：支持半径定义
- **十字区域**（Cross）：支持范围定义

### UI系统

#### 游戏界面
- **主菜单**：快速战斗、自定义战斗、退出游戏
- **战斗界面**：
  - 左侧：角色详情面板 + 我方/敌方卡片
  - 中间：战斗地图（可拖拽、缩放）
  - 右侧：回合信息 + 控制按钮
- **自定义战斗配置**：阵营配置、角色选择、关系设置

#### UI组件
- **角色卡片**（CharacterCardPanel）：头像 + 血条 + 名称
- **角色详情**（CharacterDetailPanel）：全部属性 + 技能 + Buff
- **字体管理器**：多语言字体支持、缓存优化
- **UI管理器**：屏幕切换、全局主题管理

#### 状态管理
- **UI状态机**：选择、移动、技能目标选择
- **输入处理器**：鼠标、键盘事件处理
- **渲染器**：地图、角色、UI元素渲染

### AI系统

#### AI架构
- **BaseAI**：AI基类，定义通用接口
- **SimpleAI**：简单AI实现，基于威胁评估和距离判断

#### AI决策
- **多动作执行**：一个回合内可执行移动、攻击、技能、宝具多个动作
- **决策优先级**：宝具 → 技能 → 攻击 → 移动
- **智能判断**：
  - 敌人在攻击范围内时优先使用技能/攻击
  - 无法有效攻击时才移动靠近
  - 检查技能冷却和可用性

#### AI功能
- **寻路系统**：使用A*算法寻找最优路径
- **同阵营穿透**：AI角色可以穿过友方单位移动
- **范围技能判断**：检查AOE技能是否能击中敌人
- **方向型技能**：自动选择最佳攻击方向
- **技能冷却管理**：正确处理技能使用后的冷却

#### 胜利检测
- **自动检测**：每个回合结束后自动检查胜利条件
- **弹窗提示**：战斗结束时显示胜利/失败/平局弹窗
- **停止执行**：战斗结束后AI不再执行，回合不再推进

### 辅助系统

#### 动画系统
- **AnimationManager**：动画资源管理
- **AnimationController**：角色动画控制
- 支持多帧序列动画、循环/单次播放

#### 头像系统
- **AvatarManager**：头像资源管理
- 支持多皮肤、缓存优化、动态缩放

#### 伤害显示
- 浮动伤害数字
- 暴击/治疗/未命中特效
- 范围高亮显示
- 平滑动画效果

### 开发工具

#### 头像编辑器
- 可视化配置头像
- ID自动填充角色名
- 皮肤映射编辑
- 实时预览

#### 多语言系统
- tr() 函数支持
- JSON语言文件
- 占位符替换

#### 日志系统
- 完整的日志记录
- 多级别支持

## 使用示例

## 使用示例

### 基础战斗

```python
from wargame.engine.game import Game, Faction
from wargame.characters import get_character_loader
from wargame.base.enums import Direction

# 创建游戏
game = Game()

# 创建阵营
player_faction = Faction("玩家", 1, is_player_controlled=True)
enemy_faction = Faction("敌人", 2, is_player_controlled=False)

player_faction.enemy_factions.append(2)
enemy_faction.enemy_factions.append(1)

# 使用角色加载器创建角色
loader = get_character_loader()
altria = loader.create_character("001")  # 阿尔托莉雅
swordsman = loader.create_character("006")  # 大剑士

player_faction.add_character(altria)
enemy_faction.add_character(swordsman)

# 添加阵营到游戏
game.add_faction(player_faction)
game.add_faction(enemy_faction)

# 放置角色
game.place_character(altria, 5, 5)
game.place_character(swordsman, 8, 5)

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

### 地图系统

```python
from wargame.engine.game import Game
from wargame.map.battle_map import BattleMap
from wargame.map.terrain import Terrain, TerrainType

# 创建带地图的游戏
battle_map = BattleMap(15, 15)
game = Game(battle_map=battle_map)

# 设置地形
battle_map.set_terrain(5, 5, Terrain(TerrainType.MOUNTAIN))  # 山地
battle_map.set_terrain(3, 3, Terrain(TerrainType.WALL))      # 墙壁
battle_map.set_terrain(7, 7, Terrain(TerrainType.ICE))       # 冰面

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

### 自定义角色

```python
from wargame.base.character import Character
from wargame.base.skill import Skill
from wargame.base.enums import Rarity, TriggerTiming

class MyCharacter(Character):
    def __init__(self):
        super().__init__(
            name="自定义角色",
            character_id="999",
            rarity=Rarity.SR,
            base_stats={
                'HP': 150,
                'ATK': 25,
                'DEF': 8,
                'SPD': 5,
                'RNG': 2
            }
        )
        
        # 自定义主动技能
        class MySkill(Skill.ActiveSkill):
            def __init__(self):
                super().__init__(
                    name="我的技能",
                    description="造成200%攻击力的伤害",
                    cooldown=3,
                    max_level=3
                )
            
            def execute(self, game, target):
                damage = self.owner.ATK * 2.0
                game.make_attack(self.owner, target, damage)
        
        # 自定义被动技能
        class MyPassive(Skill.PassiveSkill):
            def __init__(self):
                super().__init__(
                    name="反击",
                    description="受到攻击时反击",
                    trigger_timing=TriggerTiming.ON_ATTACKED
                )
            
            def on_trigger(self, game, event_data):
                attacker = event_data.get('attacker')
                if attacker:
                    game.make_attack(self.owner, attacker, self.owner.ATK)
        
        self.skills = [MySkill()]
        self.passive_skills = [MyPassive()]
```

## 技术特点
80+个单元测试**：覆盖核心功能
  - 角色系统（7个）
  - Buff系统（4个）
  - 引擎系统（8个）
  - 地图系统（15个）
  - 角色加载器（12个）
  - AI系统（11个）
  - UI系统（98个）
  - 其他（26个）
- **unittest框架**：统一的测试框架
- **持续集成**：保证代码质量

## 后续计划

### AI系统增强
- ~~AI决策系统（简单AI、战术AI）~~ ✓ 已完成
- ~~威胁评估和目标选择~~ ✓ 已完成
- ~~技能使用决策~~ ✓ 已完成
- ~~位置选择算法~~ ✓ 已完成
### 代码规范
- **类型提示**（Type Hints）：完整的类型标注
- **文档字符串**：详细的docstring
- **统一命名**：遵循PEP 8规范
- **函数长度**：单一函数不超过100行
- **文件长度**：单文件不超过1000行

### 测试驱动
- **170+个单元测试**：覆盖核心功能
  - 角色系统（7个）
  - Buff系统（4个）
  - 引擎系统（8个）
  - 地图系统（15个）
  - 角色加载器（12个）
  - UI系统（98个）
  - 其他（26个）
- **unittest框架**：统一的测试框架
- **持续集成**：保证代码质量

## 后续计划

### AI系统
- AI决策系统（简单AI、战术AI）
- 威胁评估和目标选择
- 技能使用决策
- 位置选择算法
- AI性格系统（进攻型/防守型/均衡型）
- 难度分级

### 游戏循环
- 战斗剧本系统（关卡配置、敌人配置、胜利条件）
- 存档系统（战斗状态保存/读取）
- 角色养成数据持久化
- 战斗回放系统

### 内容扩展
- 更多角色（目标30+）
- 更多技能效果
- 更多地形类型
- 装备系统
- 成就系统

## 许可证

本项目仅供学习和研究使用。
