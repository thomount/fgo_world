"""
地形生成器 - 步骤1
基于版块漂移模拟生成海拔地图
"""

import numpy as np
from scipy.ndimage import gaussian_filter
from ...common import GeoMap, TerrainTemplate, TerrainType


class Plate:
    """版块类，表示一个地质板块"""
    
    def __init__(self, center_x: int, center_y: int, is_oceanic: bool, elevation: float):
        self.center_x = center_x
        self.center_y = center_y
        self.is_oceanic = is_oceanic  # 海洋板块或大陆板块
        self.elevation = elevation  # 基础海拔
        self.cells = []  # 属于该板块的格子坐标


class TerrainGenerator:
    """
    地形生成器
    基于地形模版，模拟版块漂移生成海拔地图
    """
    
    def generate(self, geo_map: GeoMap):
        """
        生成海拔地图
        
        Args:
            geo_map: 地理信息地图对象，会直接修改其中的数据
        """
        params = geo_map.parameters
        template = params.terrain_template
        
        # 根据不同模版生成板块分布
        if template == TerrainTemplate.PANGAEA:
            plates = self._generate_pangaea_plates(geo_map)
        elif template == TerrainTemplate.ARCHIPELAGO:
            plates = self._generate_archipelago_plates(geo_map)
        elif template == TerrainTemplate.INLAND:
            plates = self._generate_inland_plates(geo_map)
        elif template == TerrainTemplate.LARGE_ISLAND:
            plates = self._generate_large_island_plates(geo_map)
        elif template == TerrainTemplate.EARTH_LIKE:
            plates = self._generate_earth_like_plates(geo_map)
        else:
            plates = self._generate_pangaea_plates(geo_map)
        
        # 分配板块区域（Voronoi图）
        self._assign_plate_regions(geo_map, plates)
        
        # 生成基础海拔
        self._generate_base_elevation(geo_map, plates)
        
        # 模拟板块边界效应（山脉和海沟）
        self._simulate_plate_boundaries(geo_map, plates)
        
        # 平滑处理
        geo_map.elevation = gaussian_filter(geo_map.elevation, sigma=1.5)
        
        # 更新地形类型标签
        self._update_terrain_types(geo_map)
    
    def _generate_pangaea_plates(self, geo_map: GeoMap) -> list:
        """生成盘古大陆板块：中央大陆，周围海洋"""
        params = geo_map.parameters
        size = geo_map.size
        plates = []
        
        # 中央区域生成大陆板块
        center_count = max(3, params.num_plates // 2)
        for i in range(center_count):
            cx = size // 2 + np.random.randint(-size // 4, size // 4)
            cy = size // 2 + np.random.randint(-size // 4, size // 4)
            plates.append(Plate(cx, cy, False, params.mountain_height * 0.5))
        
        # 周围区域生成海洋板块
        ocean_count = params.num_plates - center_count
        for i in range(ocean_count):
            angle = 2 * np.pi * i / ocean_count
            cx = int(size // 2 + size // 3 * np.cos(angle))
            cy = int(size // 2 + size // 3 * np.sin(angle))
            plates.append(Plate(cx, cy, True, params.ocean_depth * 0.5))
        
        return plates
    
    def _generate_archipelago_plates(self, geo_map: GeoMap) -> list:
        """生成群岛板块：多个小的大陆板块，大量海洋板块"""
        params = geo_map.parameters
        size = geo_map.size
        plates = []
        
        # 少量大陆板块，分散分布
        land_count = max(3, params.num_plates // 3)
        for i in range(land_count):
            cx = np.random.randint(0, size)
            cy = np.random.randint(0, size)
            plates.append(Plate(cx, cy, False, params.mountain_height * 0.3))
        
        # 大量海洋板块
        ocean_count = params.num_plates - land_count
        for i in range(ocean_count):
            cx = np.random.randint(0, size)
            cy = np.random.randint(0, size)
            plates.append(Plate(cx, cy, True, params.ocean_depth * 0.5))
        
        return plates
    
    def _generate_inland_plates(self, geo_map: GeoMap) -> list:
        """生成内陆板块：所有板块海拔中等，无大海洋"""
        params = geo_map.parameters
        size = geo_map.size
        plates = []
        
        # 均匀分布的中等海拔板块
        for i in range(params.num_plates):
            cx = np.random.randint(0, size)
            cy = np.random.randint(0, size)
            # 海拔在0-500米之间
            elevation = np.random.uniform(0, 500)
            plates.append(Plate(cx, cy, False, elevation))
        
        return plates
    
    def _generate_large_island_plates(self, geo_map: GeoMap) -> list:
        """生成大岛板块：中央一个大陆板块，周围海洋"""
        params = geo_map.parameters
        size = geo_map.size
        plates = []
        
        # 中央一个大陆板块
        plates.append(Plate(size // 2, size // 2, False, params.mountain_height * 0.6))
        
        # 周围海洋板块
        ocean_count = params.num_plates - 1
        for i in range(ocean_count):
            angle = 2 * np.pi * i / ocean_count
            cx = int(size // 2 + size // 3 * np.cos(angle))
            cy = int(size // 2 + size // 3 * np.sin(angle))
            plates.append(Plate(cx, cy, True, params.ocean_depth * 0.6))
        
        return plates
    
    def _generate_earth_like_plates(self, geo_map: GeoMap) -> list:
        """生成类地球板块：海陆比例接近地球（约3:7）"""
        params = geo_map.parameters
        size = geo_map.size
        plates = []
        
        # 30%大陆板块
        land_count = max(2, int(params.num_plates * 0.3))
        for i in range(land_count):
            cx = np.random.randint(0, size)
            cy = np.random.randint(0, size)
            plates.append(Plate(cx, cy, False, params.mountain_height * 0.4))
        
        # 70%海洋板块
        ocean_count = params.num_plates - land_count
        for i in range(ocean_count):
            cx = np.random.randint(0, size)
            cy = np.random.randint(0, size)
            plates.append(Plate(cx, cy, True, params.ocean_depth * 0.5))
        
        return plates
    
    def _assign_plate_regions(self, geo_map: GeoMap, plates: list):
        """使用Voronoi图分配板块区域"""
        size = geo_map.size
        plate_map = np.zeros((size, size), dtype=int)
        
        # 为每个格子找到最近的板块
        for y in range(size):
            for x in range(size):
                min_dist = float('inf')
                nearest_plate = 0
                for i, plate in enumerate(plates):
                    dist = (x - plate.center_x) ** 2 + (y - plate.center_y) ** 2
                    if dist < min_dist:
                        min_dist = dist
                        nearest_plate = i
                plate_map[y, x] = nearest_plate
                plates[nearest_plate].cells.append((x, y))
        
        return plate_map
    
    def _generate_base_elevation(self, geo_map: GeoMap, plates: list):
        """根据板块类型生成基础海拔"""
        size = geo_map.size
        
        for plate in plates:
            for x, y in plate.cells:
                # 基础海拔
                base_elev = plate.elevation
                
                # 添加随机起伏
                noise = np.random.normal(0, abs(base_elev) * 0.2)
                
                # 距离板块中心越远，海拔变化越大（板块边缘效应）
                dist = np.sqrt((x - plate.center_x) ** 2 + (y - plate.center_y) ** 2)
                max_dist = size * 0.5
                edge_factor = min(1.0, dist / max_dist)
                
                geo_map.elevation[y, x] = base_elev * (1 - edge_factor * 0.3) + noise
    
    def _simulate_plate_boundaries(self, geo_map: GeoMap, plates: list):
        """模拟板块边界效应：碰撞产生山脉，分离产生海沟"""
        size = geo_map.size
        params = geo_map.parameters
        
        # 检测板块边界
        for y in range(1, size - 1):
            for x in range(1, size - 1):
                # 检查四邻域
                neighbors = [
                    (x - 1, y), (x + 1, y),
                    (x, y - 1), (x, y + 1)
                ]
                
                current_elev = geo_map.elevation[y, x]
                
                for nx, ny in neighbors:
                    neighbor_elev = geo_map.elevation[ny, nx]
                    
                    # 如果相邻格子海拔差异大（不同板块）
                    if abs(current_elev - neighbor_elev) > params.mountain_height * 0.3:
                        # 两个都是陆地板块碰撞：形成山脉
                        if current_elev > 0 and neighbor_elev > 0:
                            geo_map.elevation[y, x] += params.mountain_height * 0.3
                        # 海洋和陆地板块碰撞：形成海沟或高山
                        elif current_elev * neighbor_elev < 0:
                            if current_elev > 0:
                                geo_map.elevation[y, x] += params.mountain_height * 0.2
                            else:
                                geo_map.elevation[y, x] -= abs(params.ocean_depth) * 0.2
    
    def _update_terrain_types(self, geo_map: GeoMap):
        """根据海拔更新地形类型标签"""
        size = geo_map.size
        
        for y in range(size):
            for x in range(size):
                elev = geo_map.elevation[y, x]
                
                if elev < -500:
                    terrain = TerrainType.DEEP_WATER
                elif elev < 0:
                    terrain = TerrainType.SHALLOW_WATER
                elif elev < 500:
                    terrain = TerrainType.PLAIN
                elif elev < 1500:
                    terrain = TerrainType.HILL
                else:
                    terrain = TerrainType.MOUNTAIN
                
                geo_map.terrain[y, x] = list(TerrainType).index(terrain)
