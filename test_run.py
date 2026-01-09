"""
测试运行脚本
快速测试地图生成系统的各个功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from map_gen.common import MapParameters, MapSerializer, TerrainTemplate
from map_gen.global_map import GlobalMapGenerator
from map_gen.global_map.render import MapRenderer
from common.ui_config import setup_matplotlib_chinese

# 配置matplotlib中文显示
setup_matplotlib_chinese()


def test_basic_generation():
    """测试基础地图生成"""
    print("=" * 60)
    print("测试1: 基础地图生成 (小地图)")
    print("=" * 60)
    
    params = MapParameters(
        map_size=30,
        random_seed=42
    )
    
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=True)
    
    print(f"\n生成完成！")
    print(f"城镇数量: {len(geo_map.settlements)}")
    
    # 保存
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    MapSerializer.save(geo_map, output_dir / "test_basic.json")
    print(f"地图数据已保存到: output/test_basic.json")
    
    # 渲染
    renderer = MapRenderer()
    image = renderer.render(geo_map, mode='terrain')
    renderer.save_image(image, output_dir / "test_basic.png")
    print(f"地图图片已保存到: output/test_basic.png")
    
    return geo_map


def test_different_templates():
    """测试不同地形模版"""
    print("\n" + "=" * 60)
    print("测试2: 不同地形模版")
    print("=" * 60)
    
    templates = [
        ('盘古大陆', TerrainTemplate.PANGAEA),
        ('群岛', TerrainTemplate.ARCHIPELAGO),
        ('内陆', TerrainTemplate.INLAND),
    ]
    
    output_dir = Path("output")
    renderer = MapRenderer()
    
    for name, template in templates:
        print(f"\n生成 {name} 地图...")
        
        params = MapParameters(
            map_size=30,
            random_seed=100,
            terrain_template=template
        )
        
        generator = GlobalMapGenerator(params)
        geo_map = generator.generate(verbose=False)
        
        # 渲染
        image = renderer.render(geo_map, mode='terrain')
        filename = output_dir / f"test_{name}.png"
        renderer.save_image(image, filename)
        
        print(f"  完成！城镇数量: {len(geo_map.settlements)}")
        print(f"  已保存到: {filename}")


def test_render_modes():
    """测试不同渲染模式"""
    print("\n" + "=" * 60)
    print("测试3: 不同渲染模式")
    print("=" * 60)
    
    # 生成一个地图
    params = MapParameters(map_size=30, random_seed=200)
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=False)
    
    # 测试各种渲染模式
    modes = ['terrain', 'elevation', 'temperature', 'precipitation', 'vegetation', 'habitability']
    
    output_dir = Path("output")
    renderer = MapRenderer()
    
    for mode in modes:
        print(f"渲染 {mode} 模式...")
        image = renderer.render(geo_map, mode=mode)
        filename = output_dir / f"test_render_{mode}.png"
        renderer.save_image(image, filename)
        print(f"  已保存到: {filename}")


def test_serialization():
    """测试序列化"""
    print("\n" + "=" * 60)
    print("测试4: 数据序列化")
    print("=" * 60)
    
    # 生成地图
    params = MapParameters(map_size=20, random_seed=300)
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=False)
    
    output_dir = Path("output")
    
    # 保存JSON
    json_path = output_dir / "test_save.json"
    MapSerializer.save_json(geo_map, json_path)
    print(f"JSON保存成功: {json_path}")
    
    # 加载JSON
    loaded_json = MapSerializer.load_json(json_path)
    print(f"JSON加载成功，地图尺寸: {loaded_json.size}")
    
    # 保存Pickle
    pkl_path = output_dir / "test_save.pkl"
    MapSerializer.save_pickle(geo_map, pkl_path)
    print(f"Pickle保存成功: {pkl_path}")
    
    # 加载Pickle
    loaded_pkl = MapSerializer.load_pickle(pkl_path)
    print(f"Pickle加载成功，地图尺寸: {loaded_pkl.size}")


def main():
    """运行所有测试"""
    print("全局地图生成系统 - 功能测试")
    print()
    
    try:
        # 测试1: 基础生成
        geo_map = test_basic_generation()
        
        # 测试2: 不同模版
        test_different_templates()
        
        # 测试3: 渲染模式
        test_render_modes()
        
        # 测试4: 序列化
        test_serialization()
        
        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("请查看 output/ 目录下的生成文件")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
