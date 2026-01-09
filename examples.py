"""
地图生成系统使用示例
展示如何使用地图生成库创建自定义地图
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from map_gen.common import MapParameters, MapSerializer, TerrainTemplate, LatitudeDistribution
from map_gen.global_map import GlobalMapGenerator
from map_gen.global_map.render import MapRenderer
from common.ui_config import setup_matplotlib_chinese

# 配置matplotlib中文显示
setup_matplotlib_chinese()


def example_1_basic():
    """示例1: 基础地图生成"""
    print("=" * 60)
    print("示例1: 生成一个基础的盘古大陆地图")
    print("=" * 60)
    
    # 创建默认参数
    params = MapParameters()
    
    # 生成地图
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=True)
    
    # 保存
    output_dir = Path("output/examples")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    MapSerializer.save(geo_map, output_dir / "example1_basic.json")
    
    # 渲染
    renderer = MapRenderer()
    image = renderer.render(geo_map, mode='terrain')
    renderer.save_image(image, output_dir / "example1_basic.png")
    
    print(f"\n✓ 完成！文件保存在: {output_dir}/")


def example_2_custom_parameters():
    """示例2: 自定义参数生成地图"""
    print("\n" + "=" * 60)
    print("示例2: 自定义参数生成热带群岛")
    print("=" * 60)
    
    # 自定义参数：热带群岛，高降水，高文明密度
    params = MapParameters(
        map_size=80,                                      # 80x80地图
        random_seed=2026,                                 # 自定义种子
        terrain_template=TerrainTemplate.ARCHIPELAGO,     # 群岛地形
        latitude_distribution=LatitudeDistribution.UNIFORM,  # 纬度不变（全部热带）
        average_temperature=25.0,                         # 平均25度（热带）
        precipitation_level=2000.0,                       # 高降水
        civilization_density=0.8,                         # 高文明密度
    )
    
    print(f"地图尺寸: {params.map_size}x{params.map_size}")
    print(f"地形模版: {params.terrain_template.value}")
    print(f"平均温度: {params.average_temperature}°C")
    print(f"降水量: {params.precipitation_level}mm")
    print(f"文明密度: {params.civilization_density}")
    
    # 生成
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=True)
    
    # 保存
    output_dir = Path("output/examples")
    MapSerializer.save(geo_map, output_dir / "example2_tropical.json")
    
    # 多模式渲染
    renderer = MapRenderer()
    modes = ['terrain', 'temperature', 'precipitation', 'habitability']
    
    for mode in modes:
        image = renderer.render(geo_map, mode=mode)
        renderer.save_image(image, output_dir / f"example2_tropical_{mode}.png")
        print(f"  保存 {mode} 视图")
    
    print(f"\n✓ 完成！生成了{len(geo_map.settlements)}个城镇")


def example_3_compare_templates():
    """示例3: 对比不同地形模版"""
    print("\n" + "=" * 60)
    print("示例3: 对比5种地形模版")
    print("=" * 60)
    
    templates = [
        ('盘古大陆', TerrainTemplate.PANGAEA),
        ('群岛', TerrainTemplate.ARCHIPELAGO),
        ('内陆', TerrainTemplate.INLAND),
        ('大岛', TerrainTemplate.LARGE_ISLAND),
        ('类地球', TerrainTemplate.EARTH_LIKE),
    ]
    
    output_dir = Path("output/examples/templates")
    output_dir.mkdir(parents=True, exist_ok=True)
    renderer = MapRenderer()
    
    for name, template in templates:
        print(f"\n生成 {name} 模版...")
        
        params = MapParameters(
            map_size=60,
            random_seed=12345,  # 相同种子便于对比
            terrain_template=template
        )
        
        generator = GlobalMapGenerator(params)
        geo_map = generator.generate(verbose=False)
        
        # 保存地形视图
        image = renderer.render(geo_map, mode='terrain')
        renderer.save_image(image, output_dir / f"{name}.png")
        
        # 保存海拔视图
        image = renderer.render(geo_map, mode='elevation')
        renderer.save_image(image, output_dir / f"{name}_elevation.png")
        
        print(f"  城镇: {len(geo_map.settlements)}个")
    
    print(f"\n✓ 完成！所有模版对比图保存在: {output_dir}/")


def example_4_load_and_render():
    """示例4: 加载已有地图并重新渲染"""
    print("\n" + "=" * 60)
    print("示例4: 加载地图并使用不同渲染模式")
    print("=" * 60)
    
    # 先生成一个地图
    params = MapParameters(map_size=50, random_seed=999)
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=False)
    
    # 保存
    output_dir = Path("output/examples")
    save_path = output_dir / "example4_map.json"
    MapSerializer.save(geo_map, save_path)
    print(f"地图已保存: {save_path}")
    
    # 加载
    print(f"重新加载地图...")
    loaded_map = MapSerializer.load(save_path)
    print(f"✓ 加载成功，地图尺寸: {loaded_map.size}x{loaded_map.size}")
    
    # 使用所有渲染模式
    renderer = MapRenderer()
    modes = ['terrain', 'elevation', 'temperature', 'precipitation', 'vegetation', 'habitability']
    
    print(f"\n生成所有渲染视图...")
    for mode in modes:
        image = renderer.render(loaded_map, mode=mode, show_settlements=True, show_roads=True)
        renderer.save_image(image, output_dir / f"example4_{mode}.png")
        print(f"  ✓ {mode}")
    
    print(f"\n✓ 完成！6种视图已保存")


def example_5_analyze_map():
    """示例5: 分析地图数据"""
    print("\n" + "=" * 60)
    print("示例5: 生成地图并分析统计数据")
    print("=" * 60)
    
    # 生成地图
    params = MapParameters(
        map_size=60,
        random_seed=888,
        civilization_density=0.7
    )
    
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=False)
    
    # 统计分析
    print("\n=== 地图统计信息 ===")
    print(f"地图尺寸: {geo_map.size}x{geo_map.size} ({geo_map.size**2}格)")
    
    # 地形统计
    import numpy as np
    from map_gen.common import TerrainType
    
    total_cells = geo_map.size ** 2
    water_cells = np.sum(geo_map.elevation < 0)
    land_cells = total_cells - water_cells
    
    print(f"\n陆地: {land_cells} ({land_cells/total_cells*100:.1f}%)")
    print(f"水体: {water_cells} ({water_cells/total_cells*100:.1f}%)")
    
    # 海拔统计
    print(f"\n海拔范围: {geo_map.elevation.min():.0f}m ~ {geo_map.elevation.max():.0f}m")
    print(f"平均海拔: {geo_map.elevation.mean():.0f}m")
    
    # 温度统计
    avg_temp = (geo_map.min_temp + geo_map.max_temp) / 2
    print(f"\n温度范围: {avg_temp.min():.1f}°C ~ {avg_temp.max():.1f}°C")
    print(f"平均温度: {avg_temp.mean():.1f}°C")
    
    # 降水统计
    print(f"\n降水范围: {geo_map.precipitation.min():.0f}mm ~ {geo_map.precipitation.max():.0f}mm")
    print(f"平均降水: {geo_map.precipitation.mean():.0f}mm")
    
    # 城镇统计
    settlements = geo_map.settlements
    print(f"\n=== 城镇信息 ===")
    print(f"城镇总数: {len(settlements)}")
    
    if settlements:
        total_pop = sum(s['population'] for s in settlements.values())
        print(f"总人口: {total_pop:,}")
        
        # 按类型分类
        types = {}
        for s in settlements.values():
            t = s['type']
            types[t] = types.get(t, 0) + 1
        
        for stype, count in types.items():
            print(f"  {stype}: {count}个")
        
        # 最大城镇
        largest = max(settlements.values(), key=lambda x: x['population'])
        print(f"\n最大城镇: {largest['name']}")
        print(f"  类型: {largest['type']}")
        print(f"  人口: {largest['population']:,}")
        print(f"  位置: {largest['center']}")
    
    # 保存
    output_dir = Path("output/examples")
    MapSerializer.save(geo_map, output_dir / "example5_analyzed.json")
    
    renderer = MapRenderer()
    image = renderer.render(geo_map, mode='terrain')
    renderer.save_image(image, output_dir / "example5_analyzed.png")
    
    print(f"\n✓ 分析完成，地图已保存")


def main():
    """运行所有示例"""
    print("地图生成系统 - 使用示例集")
    print("=" * 60)
    
    # 示例1: 基础生成
    example_1_basic()
    
    # 示例2: 自定义参数
    example_2_custom_parameters()
    
    # 示例3: 对比模版
    example_3_compare_templates()
    
    # 示例4: 加载和渲染
    example_4_load_and_render()
    
    # 示例5: 数据分析
    example_5_analyze_map()
    
    print("\n" + "=" * 60)
    print("所有示例完成！")
    print("请查看 output/examples/ 目录")
    print("=" * 60)


if __name__ == '__main__':
    main()
