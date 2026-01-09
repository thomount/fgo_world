"""
全局地图生成命令行工具
"""

import argparse
from pathlib import Path
import sys

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from map_gen.common import MapParameters, MapSerializer, TerrainTemplate, LatitudeDistribution
from map_gen.global_map import GlobalMapGenerator
from map_gen.global_map.render import MapRenderer
from common.ui_config import setup_matplotlib_chinese

# 配置matplotlib中文显示
setup_matplotlib_chinese()


def main():
    parser = argparse.ArgumentParser(description='全局地图生成器')
    
    # 基础参数
    parser.add_argument('--size', type=int, default=50, help='地图尺寸 (默认: 50)')
    parser.add_argument('--seed', type=int, default=42, help='随机种子 (默认: 42)')
    parser.add_argument('--output', type=str, default='output', help='输出目录 (默认: output)')
    parser.add_argument('--name', type=str, default='map', help='地图文件名 (默认: map)')
    
    # 地形参数
    parser.add_argument('--template', type=str, default='盘古大陆',
                       choices=['盘古大陆', '群岛', '内陆', '大岛', '类地球'],
                       help='地形模版 (默认: 盘古大陆)')
    parser.add_argument('--latitude', type=str, default='上冷下热',
                       choices=['不变', '上冷下热', '上热下冷', '上下冷中间热'],
                       help='维度分布 (默认: 上冷下热)')
    parser.add_argument('--temp', type=float, default=15.0, help='平均温度/°C (默认: 15.0)')
    parser.add_argument('--precipitation', type=float, default=1000.0, help='降水量/mm (默认: 1000.0)')
    parser.add_argument('--civilization', type=float, default=0.5, help='文明密度 0-1 (默认: 0.5)')
    
    # 输出选项
    parser.add_argument('--format', type=str, default='json', choices=['json', 'pickle'],
                       help='数据保存格式 (默认: json)')
    parser.add_argument('--render-mode', type=str, default='terrain',
                       choices=['terrain', 'elevation', 'temperature', 'precipitation', 'vegetation', 'habitability'],
                       help='渲染模式 (默认: terrain)')
    parser.add_argument('--no-image', action='store_true', help='不生成图片')
    parser.add_argument('--verbose', '-v', action='store_true', help='显示详细信息')
    
    args = parser.parse_args()
    
    # 创建参数对象
    template_map = {
        '盘古大陆': TerrainTemplate.PANGAEA,
        '群岛': TerrainTemplate.ARCHIPELAGO,
        '内陆': TerrainTemplate.INLAND,
        '大岛': TerrainTemplate.LARGE_ISLAND,
        '类地球': TerrainTemplate.EARTH_LIKE,
    }
    
    latitude_map = {
        '不变': LatitudeDistribution.UNIFORM,
        '上冷下热': LatitudeDistribution.COLD_NORTH,
        '上热下冷': LatitudeDistribution.COLD_SOUTH,
        '上下冷中间热': LatitudeDistribution.COLD_POLES,
    }
    
    params = MapParameters(
        map_size=args.size,
        random_seed=args.seed,
        terrain_template=template_map[args.template],
        latitude_distribution=latitude_map[args.latitude],
        average_temperature=args.temp,
        precipitation_level=args.precipitation,
        civilization_density=args.civilization,
    )
    
    if args.verbose:
        print("=" * 60)
        print("全局地图生成器")
        print("=" * 60)
        print(f"地图尺寸: {args.size}x{args.size}")
        print(f"随机种子: {args.seed}")
        print(f"地形模版: {args.template}")
        print(f"维度分布: {args.latitude}")
        print(f"平均温度: {args.temp}°C")
        print(f"降水量: {args.precipitation}mm")
        print(f"文明密度: {args.civilization}")
        print("=" * 60)
    
    # 生成地图
    generator = GlobalMapGenerator(params)
    geo_map = generator.generate(verbose=args.verbose)
    
    # 保存数据
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    data_ext = '.json' if args.format == 'json' else '.pkl'
    data_path = output_dir / f"{args.name}{data_ext}"
    
    if args.verbose:
        print(f"\n保存地图数据到: {data_path}")
    
    MapSerializer.save(geo_map, data_path, format=args.format)
    
    # 渲染图片
    if not args.no_image:
        renderer = MapRenderer()
        image = renderer.render(geo_map, mode=args.render_mode)
        
        image_path = output_dir / f"{args.name}_{args.render_mode}.png"
        
        if args.verbose:
            print(f"保存渲染图片到: {image_path}")
        
        renderer.save_image(image, image_path)
    
    if args.verbose:
        print("\n生成完成！")
        print(f"城镇数量: {len(geo_map.settlements)}")
        if geo_map.settlements:
            total_pop = sum(s['population'] for s in geo_map.settlements.values())
            print(f"总人口: {total_pop:,}")


if __name__ == '__main__':
    main()
