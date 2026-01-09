"""
地形生成器 - 步骤1
基于版块漂移模拟生成海拔地图
"""

import numpy as np
from scipy.ndimage import gaussian_filter
from ...common import GeoMap, TerrainTemplate, TerrainType


class Plate:
    """版块类，表示一个地质板块"""
    
    def __init__(self, center_x: int, center_y: int, is_oceanic: bool, elevation: float, 
                 velocity_x: float = 0.0, velocity_y: float = 0.0, weight: float = 1.0):
        self.center_x = center_x
        self.center_y = center_y
        self.is_oceanic = is_oceanic  # 海洋板块或大陆板块
        self.elevation = elevation  # 基础海拔
        self.velocity_x = velocity_x  # X方向漂移速度
        self.velocity_y = velocity_y  # Y方向漂移速度
        self.weight = weight  # 板块质量因子（影响力大小）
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
            
        # debug plates
        for i, plate in enumerate(plates):
            print(f"Plate {i}: Center=({plate.center_x},{plate.center_y}), "
                  f"{'Oceanic' if plate.is_oceanic else 'Continental'}, Elevation={plate.elevation:.1f}m")
        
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
    
    def _generate_oceanic_plates(self, geo_map: GeoMap) -> list:
        """四个角和边中心生成海洋板块（向外漂移）"""
        params = geo_map.parameters
        size = geo_map.size
        plates = []
        
        positions = [
            (0, 0), (size - 1, 0), (0, size - 1), (size - 1, size - 1),  # 四角
        ]
        # (size // 2, 0), (size // 2, size - 1), (0, size // 2), (size - 1, size // 2)  # 边中心
        directions = [
            (-1, -1), (1, -1), (-1, 1), (1, 1),
        ]
        side_directions = [
            (0, -1), (0, 1), (-1, 0), (1, 0),
        ]
        for (cx, cy), (vx, vy) in zip(positions, directions):
            elevation = np.random.uniform(params.ocean_depth * 0.5, params.ocean_depth)
            plates.append(Plate(cx, cy, True, elevation, vx * 0.5, vy * 0.5, 3))
        
        center_count = max(3, params.num_plates // 2)
        for i in range(center_count):
            on_side = i % 4
            if on_side == 0:
                cx = 0
                cy = np.random.randint(0, size-1)
                vx, vy = side_directions[2]
            elif on_side == 1:
                cx = size - 1
                cy = np.random.randint(0, size-1)
                vx, vy = side_directions[3]
            elif on_side == 2:
                cx = np.random.randint(0, size-1)
                cy = 0
                vx, vy = side_directions[0]
            else:
                cx = np.random.randint(0, size-1)
                cy = size - 1
                vx, vy = side_directions[1]
            elevation = np.random.uniform(params.ocean_depth * 0.5, params.ocean_depth)
            # 板块质量中等
            plates.append(Plate(cx, cy, True, elevation, vx, vy, 3))
        
        return plates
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
            elevation = np.random.uniform(params.plain_min_height, params.plain_max_height)
            # 随机漂移方向
            vx = np.random.uniform(-1, 1)
            vy = np.random.uniform(-1, 1)
            # 板块质量中等
            weight = np.random.uniform(0.8, 1.5)
            plates.append(Plate(cx, cy, False, elevation, vx, vy, weight))
        
        plates += self._generate_oceanic_plates(geo_map)
        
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
            elevation = np.random.uniform(params.plain_min_height, params.plain_max_height)
            # 随机漂移方向
            vx = np.random.uniform(-1, 1)
            vy = np.random.uniform(-1, 1)
            # 小大陆板块质量中等
            weight = np.random.uniform(0.8, 1.5)
            plates.append(Plate(cx, cy, False, elevation, vx, vy, weight))
        
        # 大量海洋板块
        ocean_count = params.num_plates - land_count
        for i in range(ocean_count):
            cx = np.random.randint(0, size)
            cy = np.random.randint(0, size)
            elevation = np.random.uniform(params.ocean_depth * 0.5, params.ocean_depth)
            # 随机漂移方向
            vx = np.random.uniform(-1, 1)
            vy = np.random.uniform(-1, 1)
            # 海洋板块质量较小
            weight = np.random.uniform(0.5, 0.9)
            plates.append(Plate(cx, cy, True, elevation, vx, vy, weight))
        
        plates += self._generate_oceanic_plates(geo_map)
        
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
            elevation = np.random.uniform(params.plain_min_height, params.plain_max_height)
            # 随机漂移方向
            vx = np.random.uniform(-1, 1)
            vy = np.random.uniform(-1, 1)
            # 内陆板块质量均匀
            weight = np.random.uniform(0.8, 1.2)
            plates.append(Plate(cx, cy, False, elevation, vx, vy, weight))
        
        return plates
    
    def _generate_large_island_plates(self, geo_map: GeoMap) -> list:
        """生成大岛板块：中央一个大陆板块，周围海洋"""
        params = geo_map.parameters
        size = geo_map.size
        plates = []
        
        # 中央一个大陆板块（静止或缓慢旋转）
        elevation = np.random.uniform(params.plain_min_height, params.plain_max_height)
        # 主岛板块质量很大
        plates.append(Plate(size // 2, size // 2, False, elevation, 0.1, 0.1, 2.5))
        
        # 周围海洋板块（向外漂移）
        ocean_count = params.num_plates - 1
        for i in range(ocean_count):
            angle = 2 * np.pi * i / ocean_count
            cx = int(size // 2 + size // 3 * np.cos(angle))
            cy = int(size // 2 + size // 3 * np.sin(angle))
            elevation = np.random.uniform(params.ocean_depth * 0.5, params.ocean_depth)
            # 海洋板块向外漂移
            vx = np.cos(angle) * 0.8
            vy = np.sin(angle) * 0.8
            # 海洋板块质量较小
            weight = np.random.uniform(0.4, 0.7)
            plates.append(Plate(cx, cy, True, elevation, vx, vy, weight))
            
        plates += self._generate_oceanic_plates(geo_map)
        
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
            elevation = np.random.uniform(params.plain_min_height, params.plain_max_height)
            # 随机漂移方向
            vx = np.random.uniform(-1, 1)
            vy = np.random.uniform(-1, 1)
            # 大陆板块质量较大
            weight = np.random.uniform(1.0, 1.8)
            plates.append(Plate(cx, cy, False, elevation, vx, vy, weight))
        
        # 70%海洋板块
        ocean_count = params.num_plates - land_count
        for i in range(ocean_count):
            cx = np.random.randint(0, size)
            cy = np.random.randint(0, size)
            elevation = np.random.uniform(params.ocean_depth * 0.5, params.ocean_depth)
            # 随机漂移方向
            vx = np.random.uniform(-1, 1)
            vy = np.random.uniform(-1, 1)
            # 海洋板块质量较小
            weight = np.random.uniform(0.5, 0.9)
            plates.append(Plate(cx, cy, True, elevation, vx, vy, weight))
        
        plates += self._generate_oceanic_plates(geo_map)
        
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
        """模拟板块边界效应：基于板块漂移方向计算挤压和拉扯力"""
        size = geo_map.size
        params = geo_map.parameters
        
        # 创建板块ID映射
        plate_map = np.zeros((size, size), dtype=int)
        for i, plate in enumerate(plates):
            for x, y in plate.cells:
                plate_map[y, x] = i
        
        # 检测板块边界并计算力学效应
        for y in range(1, size - 1):
            for x in range(1, size - 1):
                current_plate_id = plate_map[y, x]
                current_plate = plates[current_plate_id]
                
                # 检查四邻域
                neighbors = [
                    (x - 1, y), (x + 1, y),
                    (x, y - 1), (x, y + 1)
                ]
                
                total_force = 0.0  # 累计作用力
                
                for nx, ny in neighbors:
                    neighbor_plate_id = plate_map[ny, nx]
                    
                    # 如果邻居属于不同板块
                    if neighbor_plate_id != current_plate_id:
                        neighbor_plate = plates[neighbor_plate_id]
                        
                        # 计算边界方向向量（从当前格子指向邻居）
                        boundary_dx = nx - x
                        boundary_dy = ny - y
                        
                        # 计算相对速度（邻居板块速度 - 当前板块速度）
                        rel_vx = neighbor_plate.velocity_x - current_plate.velocity_x
                        rel_vy = neighbor_plate.velocity_y - current_plate.velocity_y
                        
                        # 计算相对速度在边界法线方向上的投影
                        # 正值表示挤压（convergent），负值表示拉扯（divergent）
                        dot_product = rel_vx * boundary_dx + rel_vy * boundary_dy
                        
                        # 计算质量因子：质量比决定哪个板块影响更大
                        mass_ratio = neighbor_plate.weight / (current_plate.weight + neighbor_plate.weight)
                        
                        # 挤压力：抬升地形
                        if dot_product > 0:
                            # 两个大陆板块碰撞：形成高山
                            if not current_plate.is_oceanic and not neighbor_plate.is_oceanic:
                                # 质量因子影响山脉高度
                                total_force += dot_product * params.mountain_height * 0.4 * mass_ratio
                            # 大陆板块与海洋板块碰撞：形成中等高度山脉或俯冲带
                            elif not current_plate.is_oceanic:
                                total_force += dot_product * params.mountain_height * 0.25 * mass_ratio
                            else:
                                # 海洋板块被挤压：形成海沟
                                total_force -= dot_product * abs(params.ocean_depth) * 0.15 * mass_ratio
                        
                        # 拉扯力：降低地形
                        elif dot_product < 0:
                            # 板块分离：形成裂谷或海盆
                            if not current_plate.is_oceanic:
                                total_force += dot_product * params.plain_max_height * 0.3 * (1 - mass_ratio)
                            else:
                                total_force += dot_product * abs(params.ocean_depth) * 0.2 * (1 - mass_ratio)
                
                # 应用累计的地形变化
                geo_map.elevation[y, x] += total_force
    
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
