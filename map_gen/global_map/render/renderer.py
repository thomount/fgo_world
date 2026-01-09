"""
地图渲染器
将地理信息地图渲染为彩色图像
"""

import numpy as np
from pathlib import Path
from typing import Union, Optional
import sys

# 添加项目根目录到路径以导入common模块
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# 配置matplotlib中文显示
try:
    from common.ui_config import setup_matplotlib_chinese
    setup_matplotlib_chinese()
except ImportError:
    import matplotlib.pyplot as plt
    # 如果导入失败，使用基本配置
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from ...common import GeoMap, TerrainType, VegetationType, TemperatureZone


class MapRenderer:
    """
    地图渲染器
    支持多种渲染模式和图层叠加
    """
    
    def __init__(self):
        self._setup_colormaps()
    
    def _setup_colormaps(self):
        """设置颜色映射"""
        # 这些在render方法中动态生成，这里仅作占位
        pass
    
    def render(self, geo_map: GeoMap, mode: str = 'terrain', 
              show_settlements: bool = True, show_roads: bool = True) -> np.ndarray:
        """
        渲染地图
        
        Args:
            geo_map: 地理信息地图
            mode: 渲染模式 ('terrain', 'elevation', 'temperature', 'precipitation', 'vegetation', 'habitability')
            show_settlements: 是否显示城镇
            show_roads: 是否显示道路
        
        Returns:
            RGB图像数组 (size, size, 3)
        """
        if mode == 'terrain':
            image = self._render_terrain(geo_map)
        elif mode == 'elevation':
            image = self._render_elevation(geo_map)
        elif mode == 'temperature':
            image = self._render_temperature(geo_map)
        elif mode == 'precipitation':
            image = self._render_precipitation(geo_map)
        elif mode == 'vegetation':
            image = self._render_vegetation(geo_map)
        elif mode == 'habitability':
            image = self._render_habitability(geo_map)
        else:
            raise ValueError(f"Unknown render mode: {mode}")
        
        # 叠加温度色调（仅在terrain模式）
        if mode == 'terrain':
            image = self._apply_temperature_tint(geo_map, image)
        
        # 叠加道路
        if show_roads:
            image = self._overlay_roads(geo_map, image)
        
        # 叠加城镇
        if show_settlements:
            image = self._overlay_settlements(geo_map, image)
        
        return image
    
    def _render_terrain(self, geo_map: GeoMap) -> np.ndarray:
        """渲染地形图"""
        size = geo_map.size
        image = np.zeros((size, size, 3), dtype=np.uint8)
        
        for y in range(size):
            for x in range(size):
                terrain_idx = geo_map.terrain[y, x]
                terrain = list(TerrainType)[terrain_idx]
                veg_idx = geo_map.vegetation[y, x]
                vegetation = list(VegetationType)[veg_idx]
                
                # 根据地形和植被确定颜色
                if terrain == TerrainType.DEEP_WATER:
                    color = (0, 0, 139)  # 深蓝
                elif terrain == TerrainType.SHALLOW_WATER:
                    color = (135, 206, 250)  # 浅蓝
                elif terrain == TerrainType.PLAIN:
                    if vegetation == VegetationType.DESERT:
                        color = (238, 232, 170)  # 黄
                    elif vegetation == VegetationType.SPARSE:
                        color = (144, 238, 144)  # 浅绿
                    else:  # DENSE
                        color = (34, 139, 34)  # 深绿
                elif terrain == TerrainType.HILL:
                    if vegetation == VegetationType.DESERT:
                        color = (160, 82, 45)  # 棕
                    elif vegetation == VegetationType.SPARSE:
                        color = (139, 119, 101)  # 棕+浅绿
                    else:  # DENSE
                        color = (85, 107, 47)  # 棕+深绿
                elif terrain == TerrainType.MOUNTAIN:
                    color = (255, 250, 250)  # 白
                else:
                    color = (128, 128, 128)  # 灰色（未知）
                
                image[y, x] = color
        
        return image
    
    def _render_elevation(self, geo_map: GeoMap) -> np.ndarray:
        """渲染海拔图"""
        elev = geo_map.elevation.copy()
        
        # 归一化到0-255
        elev_min = elev.min()
        elev_max = elev.max()
        elev_norm = ((elev - elev_min) / (elev_max - elev_min) * 255).astype(np.uint8)
        
        # 使用灰度图
        image = np.stack([elev_norm, elev_norm, elev_norm], axis=-1)
        
        return image
    
    def _render_temperature(self, geo_map: GeoMap) -> np.ndarray:
        """渲染温度图"""
        avg_temp = (geo_map.min_temp + geo_map.max_temp) / 2
        
        # 使用颜色映射：蓝色（冷）-> 绿色 -> 黄色 -> 红色（热）
        temp_min = -20
        temp_max = 40
        temp_norm = np.clip((avg_temp - temp_min) / (temp_max - temp_min), 0, 1)
        
        # 创建彩色图
        image = np.zeros((*avg_temp.shape, 3), dtype=np.uint8)
        
        # 使用matplotlib的colormap
        cmap = plt.cm.RdYlBu_r  # 红黄蓝反向
        colors = cmap(temp_norm)[:, :, :3]  # 去掉alpha通道
        image = (colors * 255).astype(np.uint8)
        
        return image
    
    def _render_precipitation(self, geo_map: GeoMap) -> np.ndarray:
        """渲染降水图"""
        precip = geo_map.precipitation.copy()
        
        # 使用颜色映射：棕色（干）-> 绿色 -> 蓝色（湿）
        precip_max = 3000
        precip_norm = np.clip(precip / precip_max, 0, 1)
        
        image = np.zeros((*precip.shape, 3), dtype=np.uint8)
        
        cmap = plt.cm.YlGnBu  # 黄绿蓝
        colors = cmap(precip_norm)[:, :, :3]
        image = (colors * 255).astype(np.uint8)
        
        return image
    
    def _render_vegetation(self, geo_map: GeoMap) -> np.ndarray:
        """渲染植被图"""
        veg = geo_map.vegetation_amount.copy()
        
        # 归一化
        veg_norm = np.clip(veg / 100, 0, 1)
        
        image = np.zeros((*veg.shape, 3), dtype=np.uint8)
        
        cmap = plt.cm.YlGn  # 黄绿
        colors = cmap(veg_norm)[:, :, :3]
        image = (colors * 255).astype(np.uint8)
        
        return image
    
    def _render_habitability(self, geo_map: GeoMap) -> np.ndarray:
        """渲染宜居度图"""
        hab = geo_map.habitability.copy()
        
        # 归一化
        hab_norm = np.clip(hab / 100, 0, 1)
        
        image = np.zeros((*hab.shape, 3), dtype=np.uint8)
        
        cmap = plt.cm.RdYlGn  # 红黄绿
        colors = cmap(hab_norm)[:, :, :3]
        image = (colors * 255).astype(np.uint8)
        
        return image
    
    def _apply_temperature_tint(self, geo_map: GeoMap, image: np.ndarray) -> np.ndarray:
        """应用温度色调"""
        size = geo_map.size
        result = image.copy()
        
        for y in range(size):
            for x in range(size):
                zone_idx = geo_map.temperature_zone[y, x]
                zone = list(TemperatureZone)[zone_idx]
                
                if zone == TemperatureZone.FRIGID:
                    # 蓝色调
                    result[y, x, 2] = min(255, int(result[y, x, 2] * 1.2))  # 增加蓝色
                    result[y, x, 0] = int(result[y, x, 0] * 0.9)  # 减少红色
                elif zone == TemperatureZone.TROPICAL:
                    # 红色调
                    result[y, x, 0] = min(255, int(result[y, x, 0] * 1.2))  # 增加红色
                    result[y, x, 2] = int(result[y, x, 2] * 0.9)  # 减少蓝色
                # TEMPERATE 不变
        
        return result
    
    def _overlay_roads(self, geo_map: GeoMap, image: np.ndarray) -> np.ndarray:
        """叠加道路"""
        size = geo_map.size
        result = image.copy()
        
        for y in range(size):
            for x in range(size):
                traffic = geo_map.road_traffic[y, x]
                
                if traffic > 0:
                    # 灰色，流量越高越粗（这里通过颜色深度表示）
                    gray = max(100, 200 - traffic * 20)  # 流量高的更深
                    result[y, x] = (gray, gray, gray)
        
        return result
    
    def _overlay_settlements(self, geo_map: GeoMap, image: np.ndarray) -> np.ndarray:
        """叠加城镇"""
        size = geo_map.size
        result = image.copy()
        
        # 遍历所有城镇
        for settlement_id, settlement_info in geo_map.settlements.items():
            cx, cy = settlement_info['center']
            settlement_type = settlement_info['type']
            
            # 根据类型确定半径
            if '首都' in settlement_type:
                radius = 3
                color = (255, 215, 0)  # 金黄色
            elif '城镇' in settlement_type:
                radius = 2
                color = (255, 255, 0)  # 黄色
            else:  # 村庄
                radius = 1
                color = (255, 255, 100)  # 浅黄色
            
            # 绘制圆点
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    x, y = cx + dx, cy + dy
                    if 0 <= x < size and 0 <= y < size:
                        if dx**2 + dy**2 <= radius**2:
                            result[y, x] = color
        
        return result
    
    def save_image(self, image: np.ndarray, filepath: Union[str, Path]):
        """
        保存渲染结果为PNG图片
        
        Args:
            image: RGB图像数组
            filepath: 保存路径
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        plt.figure(figsize=(10, 10))
        plt.imshow(image)
        plt.axis('off')
        plt.tight_layout(pad=0)
        plt.savefig(filepath, dpi=150, bbox_inches='tight', pad_inches=0)
        plt.close()
    
    def show_image(self, image: np.ndarray, title: str = "Map"):
        """
        显示渲染结果
        
        Args:
            image: RGB图像数组
            title: 窗口标题
        """
        plt.figure(figsize=(10, 10))
        plt.imshow(image)
        plt.title(title)
        plt.axis('off')
        plt.tight_layout()
        plt.show()
