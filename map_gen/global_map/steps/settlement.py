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
    根据宜居度阈值聚类生成城镇
    """
    
    def generate(self, geo_map: GeoMap):
        """
        生成城镇分布
        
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
        
        # 找到宜居区域
        habitable_mask = geo_map.habitability >= params.min_habitability_for_settlement
        
        # 聚类：找到连续的宜居区域
        labeled_array, num_features = label(habitable_mask)
        
        if num_features == 0:
            return  # 没有适宜居住的区域
        
        # 为每个聚类创建城镇
        settlement_id = 0
        
        for cluster_id in range(1, num_features + 1):
            cluster_mask = labeled_array == cluster_id
            cluster_size = np.sum(cluster_mask)
            
            # 太小的聚类忽略
            if cluster_size < 5:
                continue
            
            # 找到聚类中宜居度最高的位置作为城镇中心
            cluster_habitability = np.where(cluster_mask, geo_map.habitability, -1)
            center_y, center_x = np.unravel_index(
                np.argmax(cluster_habitability), 
                cluster_habitability.shape
            )
            
            # 计算城镇等级和人口
            avg_habitability = geo_map.habitability[cluster_mask].mean()
            settlement_type, population = self._determine_settlement_type(
                cluster_size, 
                avg_habitability,
                params.civilization_density
            )
            
            # 生成城镇名称
            settlement_name = f"城镇_{settlement_id}"
            
            # 存储城镇信息
            geo_map.settlements[settlement_id] = {
                'name': settlement_name,
                'type': settlement_type.value,
                'center': (int(center_x), int(center_y)),
                'population': population,
                'area': int(cluster_size),
            }
            
            # 更新地图数据
            # 城镇中心周围区域归属该城镇
            radius = self._get_settlement_radius(settlement_type)
            self._assign_settlement_area(
                geo_map, 
                center_x, 
                center_y, 
                radius, 
                settlement_id, 
                settlement_type, 
                population
            )
            
            settlement_id += 1
    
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
