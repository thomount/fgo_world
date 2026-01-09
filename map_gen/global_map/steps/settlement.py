"""
城镇生成器 - 步骤6
基于宜居度生成城镇分布
"""

import numpy as np
from scipy.ndimage import label
from ...common import GeoMap, SettlementType


class SettlementGenerator:
    """
    城镇生成器
    基于迭代式发展模型生成城镇分布
    """
    
    def generate(self, geo_map: GeoMap):
        """
        生成城镇分布 - 迭代式发展模型
        
        Args:
            geo_map: 地理信息地图对象
        """
        params = geo_map.parameters
        size = geo_map.size
        
        # 清空现有城镇数据
        geo_map.settlements = {}
        geo_map.settlement_id.fill(-1)
        geo_map.settlement_population.fill(0)
        geo_map.settlement_type.fill(0)
        
        # 计算迭代次数（基于文明密度）
        num_iterations = max(3, int(10 * params.civilization_density))
        
        # 每轮撒点数量
        points_per_iteration = max(1, int(5 * params.civilization_density))
        
        # 存储所有定居点信息
        settlements = []  # 列表格式: [{'x': x, 'y': y, 'population': pop, 'area': area}, ...]
        
        for iteration in range(num_iterations):
            # 步骤1: 根据宜居度加权随机撒点
            new_settlements = self._spawn_settlements(
                geo_map, 
                settlements, 
                points_per_iteration
            )
            settlements.extend(new_settlements)
            
            # 步骤2: 定居点发展（人口增长）
            self._grow_settlements(geo_map, settlements)
            
            # 步骤3: 相近定居点兼并
            settlements = self._merge_settlements(geo_map, settlements)
        
        # 最终确定定居点类型并写入地图
        self._finalize_settlements(geo_map, settlements)
    
    def _spawn_settlements(self, geo_map: GeoMap, existing_settlements: list, 
                          num_points: int) -> list:
        """
        根据宜居度加权随机撒点生成新定居点
        
        Args:
            geo_map: 地图对象
            existing_settlements: 已有定居点列表
            num_points: 要生成的点数
        
        Returns:
            新定居点列表
        """
        size = geo_map.size
        params = geo_map.parameters
        
        # 构建权重地图
        weight_map = np.copy(geo_map.habitability)
        
        # 只在陆地上生成
        weight_map[geo_map.elevation < 0] = 0
        
        # 宜居度低于阈值的地方权重为0
        weight_map[weight_map < params.min_habitability_for_settlement] = 0
        
        # 降低已有定居点附近的权重
        for settlement in existing_settlements:
            sx, sy = settlement['x'], settlement['y']
            
            # 影响半径基于定居点规模
            influence_radius = min(10, max(3, int(np.sqrt(settlement['population'] / 100))))
            
            for dy in range(-influence_radius, influence_radius + 1):
                for dx in range(-influence_radius, influence_radius + 1):
                    x, y = sx + dx, sy + dy
                    if 0 <= x < size and 0 <= y < size:
                        dist = np.sqrt(dx**2 + dy**2)
                        if dist <= influence_radius:
                            # 距离越近，权重降低越多
                            reduction = (1 - dist / influence_radius) * 0.8
                            weight_map[y, x] *= (1 - reduction)
        
        # 归一化权重
        total_weight = np.sum(weight_map)
        if total_weight == 0:
            return []  # 没有合适的位置
        
        weight_map_flat = weight_map.flatten()
        probabilities = weight_map_flat / total_weight
        
        # 随机选择点
        new_settlements = []
        for _ in range(num_points):
            if total_weight == 0:
                break
                
            # 加权随机选择
            index = np.random.choice(len(weight_map_flat), p=probabilities)
            y, x = np.unravel_index(index, weight_map.shape)
            
            # 创建新定居点
            habitability = geo_map.habitability[y, x]
            initial_population = int(50 + habitability * 5)  # 基于宜居度的初始人口
            
            new_settlements.append({
                'x': int(x),
                'y': int(y),
                'population': initial_population,
                'area': 1
            })
            
            # 降低该点周围的权重，避免太密集
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < size and 0 <= ny < size:
                        weight_map[ny, nx] *= 0.3
            
            # 重新归一化
            total_weight = np.sum(weight_map)
            if total_weight > 0:
                weight_map_flat = weight_map.flatten()
                probabilities = weight_map_flat / total_weight
        
        return new_settlements
    
    def _grow_settlements(self, geo_map: GeoMap, settlements: list):
        """
        定居点根据周围宜居度发展
        
        Args:
            geo_map: 地图对象
            settlements: 定居点列表（会被修改）
        """
        size = geo_map.size
        
        for settlement in settlements:
            x, y = settlement['x'], settlement['y']
            
            # 计算周围5x5区域的平均宜居度
            window_size = 5
            half_window = window_size // 2
            
            y_start = max(0, y - half_window)
            y_end = min(size, y + half_window + 1)
            x_start = max(0, x - half_window)
            x_end = min(size, x + half_window + 1)
            
            habitability_window = geo_map.habitability[y_start:y_end, x_start:x_end]
            land_mask = geo_map.elevation[y_start:y_end, x_start:x_end] >= 0
            
            if np.sum(land_mask) > 0:
                avg_habitability = habitability_window[land_mask].mean()
                
                # 人口增长率基于宜居度
                growth_rate = 0.1 + (avg_habitability / 100) * 0.3
                settlement['population'] = int(settlement['population'] * (1 + growth_rate))
                
                # 区域扩张
                expansion_chance = avg_habitability / 200
                if np.random.random() < expansion_chance:
                    settlement['area'] += 1
    
    def _merge_settlements(self, geo_map: GeoMap, settlements: list) -> list:
        """
        合并相近的定居点
        
        Args:
            geo_map: 地图对象
            settlements: 定居点列表
        
        Returns:
            合并后的定居点列表
        """
        if len(settlements) <= 1:
            return settlements
        
        # 合并距离阈值
        merge_distance = 8
        
        merged = []
        used = set()
        
        for i, settlement1 in enumerate(settlements):
            if i in used:
                continue
            
            # 寻找附近的定居点
            nearby = [settlement1]
            
            for j, settlement2 in enumerate(settlements):
                if i == j or j in used:
                    continue
                
                dist = np.sqrt(
                    (settlement1['x'] - settlement2['x'])**2 + 
                    (settlement1['y'] - settlement2['y'])**2
                )
                
                if dist <= merge_distance:
                    nearby.append(settlement2)
                    used.add(j)
            
            # 合并
            if len(nearby) > 1:
                # 选择人口最多的作为中心
                center = max(nearby, key=lambda s: s['population'])
                total_population = sum(s['population'] for s in nearby)
                total_area = sum(s['area'] for s in nearby)
                
                merged.append({
                    'x': center['x'],
                    'y': center['y'],
                    'population': total_population,
                    'area': total_area
                })
            else:
                merged.append(settlement1)
            
            used.add(i)
        
        return merged
    
    def _finalize_settlements(self, geo_map: GeoMap, settlements: list):
        """
        确定最终定居点类型并写入地图
        
        Args:
            geo_map: 地图对象
            settlements: 定居点列表
        """
        size = geo_map.size
        
        # 按人口排序
        settlements.sort(key=lambda s: s['population'], reverse=True)
        
        # 确定首都数量（人口最多的前几个）
        num_capitals = max(1, len(settlements) // 10)
        
        for settlement_id, settlement in enumerate(settlements):
            x, y = settlement['x'], settlement['y']
            population = settlement['population']
            
            # 确定城镇类型
            if settlement_id < num_capitals and population >= 5000:
                settlement_type = SettlementType.CAPITAL
            elif population >= 500:
                settlement_type = SettlementType.TOWN
            else:
                settlement_type = SettlementType.VILLAGE
            
            # 生成城镇名称
            settlement_name = f"城镇_{settlement_id}"
            
            # 存储城镇信息
            geo_map.settlements[settlement_id] = {
                'name': settlement_name,
                'type': settlement_type.value,
                'center': (int(x), int(y)),
                'population': population,
                'area': settlement['area'],
            }
            
            # 分配城镇影响区域
            radius = self._get_settlement_radius(settlement_type)
            self._assign_settlement_area(
                geo_map, x, y, radius, settlement_id, settlement_type, population
            )
    
    def _determine_settlement_type(self, cluster_size: int, habitability: float, 
                                   civilization_density: float) -> tuple:
        """
        确定城镇类型和人口
        
        Args:
            cluster_size: 聚类大小
            habitability: 平均宜居度
            civilization_density: 文明密度
        
        Returns:
            (城镇类型, 人口数)
        """
        # 基础人口密度
        base_density = 100 * civilization_density
        
        # 根据聚类大小和宜居度计算总人口
        population = int(cluster_size * base_density * (habitability / 50))
        
        # 确定城镇类型
        if population < 500:
            return SettlementType.VILLAGE, population
        elif population < 5000:
            return SettlementType.TOWN, population
        else:
            # 最大的几个城镇设为首都
            return SettlementType.CAPITAL, population
    
    def _get_settlement_radius(self, settlement_type: SettlementType) -> int:
        """获取城镇影响半径"""
        if settlement_type == SettlementType.VILLAGE:
            return 2
        elif settlement_type == SettlementType.TOWN:
            return 3
        elif settlement_type == SettlementType.CAPITAL:
            return 5
        else:
            return 1
    
    def _assign_settlement_area(self, geo_map: GeoMap, center_x: int, center_y: int,
                               radius: int, settlement_id: int, 
                               settlement_type: SettlementType, population: int):
        """分配城镇影响区域"""
        size = geo_map.size
        
        # 计算人口密度
        area_cells = 0
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                x, y = center_x + dx, center_y + dy
                
                # 检查边界
                if 0 <= x < size and 0 <= y < size:
                    # 只在陆地上
                    if geo_map.elevation[y, x] >= 0:
                        dist = np.sqrt(dx**2 + dy**2)
                        if dist <= radius:
                            area_cells += 1
        
        # 分配人口
        cell_population = population // max(1, area_cells)
        
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                x, y = center_x + dx, center_y + dy
                
                if 0 <= x < size and 0 <= y < size:
                    if geo_map.elevation[y, x] >= 0:
                        dist = np.sqrt(dx**2 + dy**2)
                        if dist <= radius:
                            geo_map.settlement_id[y, x] = settlement_id
                            geo_map.settlement_population[y, x] = cell_population
                            
                            # 城镇中心使用相应类型
                            if dx == 0 and dy == 0:
                                geo_map.settlement_type[y, x] = list(SettlementType).index(settlement_type)
                            else:
                                # 周围区域标记为村庄
                                if geo_map.settlement_type[y, x] == 0:
                                    geo_map.settlement_type[y, x] = list(SettlementType).index(SettlementType.VILLAGE)
