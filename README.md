# FGO World - 全局地图生成系统

基于程序化生成算法的完整地图生成系统，模拟真实的地理、气候、植被、文明演化过程。

## 📋 项目概览

本系统实现了从底层地质结构到上层文明分布的完整地图生成流程：

1. **地形生成** - 基于版块漂移理论模拟板块运动
2. **气候模拟** - 考虑维度、海拔、水体的温度和降水系统
3. **植被演化** - 根据气候条件自动生成植被分布
4. **宜居度评估** - 综合地形、气候、植被计算居住适宜性
5. **城镇生成** - 基于宜居度聚类生成不同等级的城镇
6. **道路网络** - 使用蚁群算法生成城镇间交通网络

## ✨ 核心特性

- **🌍 5种地形模版**: 盘古大陆、群岛、内陆、大岛、类地球
- **🌡️ 气候系统**: 迭代模拟大气循环和水循环，自动收敛
- **🌳 生态系统**: 荒漠、稀疏、茂密三种植被类型
- **🏘️ 文明系统**: 村庄、城镇、首都三级聚落
- **🛤️ 道路网络**: 智能生成考虑地形成本的最优路径
- **🎨 多种渲染**: 地形、海拔、温度、降水、植被、宜居度视图
- **💾 数据持久化**: JSON和Pickle双格式支持

## 🚀 快速开始

### 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 安装依赖
pip install numpy scipy matplotlib
```

### 命令行快速生成

```bash
# 生成默认地图（50x50）
python tools/generate_map.py

# 生成大型群岛地图
python tools/generate_map.py --size 100 --template 群岛 --civilization 0.8 -v

# 查看所有选项
python tools/generate_map.py --help
```

### 可视化工具

```bash
# 启动GUI界面
python tools/map_viewer.py
```

功能包括：
- ✅ 交互式参数调整
- ✅ 实时地图生成和预览
- ✅ 多种渲染模式切换
- ✅ 鼠标悬停查看详细信息
- ✅ 地图缩放和拖拽
- ✅ 保存/加载地图数据
- ✅ 导出PNG图片

### 作为Python库使用

```python
from map_gen.common import MapParameters, TerrainTemplate
from map_gen.global_map import GlobalMapGenerator
from map_gen.global_map.render import MapRenderer

# 配置参数
params = MapParameters(
    map_size=100,
    random_seed=42,
    terrain_template=TerrainTemplate.EARTH_LIKE,
    average_temperature=18.0,
    precipitation_level=1200.0,
    civilization_density=0.6
)

# 生成地图
generator = GlobalMapGenerator(params)
geo_map = generator.generate(verbose=True)

# 渲染和保存
renderer = MapRenderer()
image = renderer.render(geo_map, mode='terrain')
renderer.save_image(image, 'output/my_world.png')

# 保存数据
from map_gen.common import MapSerializer
MapSerializer.save(geo_map, 'output/my_world.json')
```

## 📁 项目结构

```
fgo_world/
├── map_gen/                 # 核心地图生成模块
│   ├── common/              # 通用组件
│   │   ├── data_structures.py   # 数据结构定义
│   │   └── serialization.py     # 序列化工具
│   ├── global_map/          # 全局地图生成
│   │   ├── generator.py         # 主生成器
│   │   ├── steps/              # 7步生成算法
│   │   │   ├── terrain.py      # 地形生成
│   │   │   ├── temperature.py  # 温度计算
│   │   │   ├── climate.py      # 气候模拟
│   │   │   ├── vegetation.py   # 植被生成
│   │   │   ├── habitability.py # 宜居度计算
│   │   │   ├── settlement.py   # 城镇生成
│   │   │   └── road.py         # 道路生成
│   │   └── render/             # 渲染模块
│   │       └── renderer.py     # 地图渲染器
│   └── local/               # 本地地图（预留）
├── tools/                   # 工具脚本
│   ├── generate_map.py      # 命令行生成工具
│   └── map_viewer.py        # 可视化GUI工具
├── tests/                   # 单元测试
│   └── map_gen/
│       ├── test_data_structures.py
│       ├── test_serialization.py
│       └── test_generator.py
├── docs/                    # 文档
│   └── 地图生成系统.md
├── design/                  # 设计文档
│   └── 地图/
│       └── 全局地图生成算法.txt
├── output/                  # 输出目录
└── test_run.py             # 快速测试脚本
```

## 🧪 运行测试

```bash
# 快速功能测试
python test_run.py

# 单元测试
python tests/map_gen/test_data_structures.py
python tests/map_gen/test_serialization.py
python tests/map_gen/test_generator.py
```

## 🎯 命令行参数详解

```bash
python tools/generate_map.py [选项]

基础参数:
  --size INT              地图尺寸，默认50 (建议: 调试50, 正式100-500)
  --seed INT              随机种子，默认42 (相同种子产生相同地图)
  --output PATH           输出目录，默认output
  --name STR              文件名前缀，默认map

地形参数:
  --template STR          地形模版 [盘古大陆|群岛|内陆|大岛|类地球]
  --latitude STR          维度分布 [不变|上冷下热|上热下冷|上下冷中间热]
  --temp FLOAT            平均温度，默认15.0°C
  --precipitation FLOAT   降水量，默认1000.0mm
  --civilization FLOAT    文明密度0-1，默认0.5

输出选项:
  --format STR            保存格式 [json|pickle]
  --render-mode STR       渲染模式 [terrain|elevation|temperature|...]
  --no-image              不生成图片
  -v, --verbose           显示详细信息
```

## 🔬 算法说明

### 1. 地形生成（版块漂移模拟）
- 使用Voronoi图划分地质板块
- 模拟板块碰撞形成山脉（海拔3000m+）
- 模拟板块分离形成海沟（深度-2000m）
- 高斯平滑产生自然地形

### 2. 气候模拟（迭代收敛）
- **温度场**: 维度梯度 + 海拔效应 + 水体调节
- **大气循环**: 蒸发 → 水汽输送 → 凝结降水
- **水文模拟**: 地表径流 → 汇流 → 湖泊形成
- **反馈调节**: 降水影响温度，水体稳定气候
- 默认20次迭代或提前收敛

### 3. 宜居度计算（多因素综合）
```
宜居度 = 地形分(25%) + 温度分(25%) + 降水分(25%) + 植被分(25%)
```
- 考虑5x5邻域环境
- 平坦地形、适中温度(10-25°C)、充足降水(500-1500mm)得分高

### 4. 道路生成（蚁群算法）
- 蚂蚁在城镇间寻路，考虑地形成本
- 平原成本1.0，丘陵2.0，山地5.0，水体100.0
- 信息素累积和挥发机制
- 100次迭代优化路径

## 📊 输出文件说明

### 数据文件 (.json / .pkl)
包含完整地图信息：
- 500x500网格的所有地理数据
- 城镇列表（位置、人口、类型）
- 道路网络（流量统计）
- 生成参数（可重现）

### 图片文件 (.png)
可视化渲染结果：
- **terrain**: 综合地形视图（默认）
- **elevation**: 海拔高度图
- **temperature**: 温度分布图
- **precipitation**: 降水量分布图
- **vegetation**: 植被覆盖图
- **habitability**: 宜居度热力图

## ⚙️ 性能优化建议

1. **地图尺寸**: 
   - 调试: 20-50
   - 预览: 50-100
   - 正式: 100-500
   - 500x500约需5-10分钟

2. **迭代次数**:
   - 气候迭代: 10-30次（默认20）
   - 道路迭代: 50-200次（默认100）

3. **加速技巧**:
   - 使用NumPy数组批量计算
   - 降低迭代次数测试参数
   - Pickle格式比JSON快10倍

## 🔧 扩展开发

系统设计高度模块化，易于扩展：

### 添加新地形模版
在 `map_gen/global_map/steps/terrain.py` 添加方法：
```python
def _generate_custom_plates(self, geo_map: GeoMap) -> list:
    # 自定义板块分布逻辑
    pass
```

### 自定义渲染风格
在 `map_gen/global_map/render/renderer.py` 修改颜色映射：
```python
def _render_terrain(self, geo_map: GeoMap) -> np.ndarray:
    # 修改颜色方案
    pass
```

### 增加生成步骤
在 `map_gen/global_map/steps/` 创建新模块：
```python
class MyGenerator:
    def generate(self, geo_map: GeoMap):
        # 新的生成逻辑
        pass
```

## 📝 开发规范

- ✅ PEP8代码风格
- ✅ 完整的类型注解
- ✅ 详细的文档字符串
- ✅ 单一函数≤100行
- ✅ 单文件≤1000行
- ✅ 关键逻辑需单元测试

## 🐛 已知限制

- 地图尺寸超过500时性能下降明显
- 蚁群算法在大量城镇时较慢
- 气候模拟的物理真实性有限（简化模型）
- 暂不支持多线程并行

## 📚 参考文档

- [设计文档](design/地图/全局地图生成算法.txt)
- [详细文档](docs/地图生成系统.md)

## 📄 许可证

本项目仅用于学习和研究目的。

---

**开发时间**: 2026年1月
**作者**: AI Assistant
**版本**: 1.0.0
