"""
宜居度计算器 - 步骤5
根据植被、气温、降水、地形计算宜居度
"""

import numpy as np
from ...common import GeoMap, TerrainType


class HabitabilityCalculator:
    """
    宜居度计算器
    综合考虑植被、气温、降水、地形等因素计算宜居度
    """
    
    def calculate(self, geo_map: GeoMap):
        """
        计算宜居度地图
        
        Args:
            geo_map: 地理信息地图对象
        """
        size = geo_map.size
        
        for y in range(size):
            for x in range(size):
                # 考虑5x5范围内的环境
                habitability = self._calculate_cell_habitability(geo_map, x, y)
                geo_map.habitability[y, x] = habitability
    
    def _calculate_cell_habitability(self, geo_map: GeoMap, x: int, y: int) -> float:
        """
        计算单个格子的宜居度
        
        Args:
            geo_map: 地图对象
            x, y: 格子坐标
        
        Returns:
            宜居度分数 (0-100)
        """
        size = geo_map.size
        
        # 水体不宜居
        if geo_map.elevation[y, x] < 0:
            return 0
        
        # 收集5x5范围内的信息
        window_size = 5
        half_window = window_size // 2
        
        # 确保不越界
        y_start = max(0, y - half_window)
        y_end = min(size, y + half_window + 1)
        x_start = max(0, x - half_window)
        x_end = min(size, x + half_window + 1)
        
        # 提取窗口数据
        elevation_window = geo_map.elevation[y_start:y_end, x_start:x_end]
        temp_window = (geo_map.min_temp[y_start:y_end, x_start:x_end] + 
                      geo_map.max_temp[y_start:y_end, x_start:x_end]) / 2
        precip_window = geo_map.precipitation[y_start:y_end, x_start:x_end]
        veg_window = geo_map.vegetation_amount[y_start:y_end, x_start:x_end]
        
        # 1. 地形因子 (0-25分)
        terrain_score = self._evaluate_terrain(elevation_window, geo_map.elevation[y, x])
        
        # 2. 温度因子 (0-25分)
        temp_score = self._evaluate_temperature(temp_window.mean())
        
        # 3. 降水因子 (0-25分)
        precip_score = self._evaluate_precipitation(precip_window.mean())
        
        # 4. 植被因子 (0-25分)
        veg_score = self._evaluate_vegetation(veg_window.mean())
        
        # 总分
        total_score = terrain_score + temp_score + precip_score + veg_score
        
        return np.clip(total_score, 0, 100)
    
    def _evaluate_terrain(self, elevation_window: np.ndarray, current_elev: float) -> float:
        """评估地形适宜性"""
        # 平坦地形更适宜居住
        elevation_variance = np.var(elevation_window)
        
        # 海拔适中更好（0-500米最佳）
        if current_elev < 0:
            elev_score = 0
        elif current_elev < 500:
            elev_score = 15
        elif current_elev < 1500:
            elev_score = 10
        else:
            elev_score = 5
        
        # 平坦度评分
        if elevation_variance < 1000:
            flat_score = 10
        elif elevation_variance < 10000:
            flat_score = 5
        else:
            flat_score = 2
        
        return elev_score + flat_score
    
    def _evaluate_temperature(self, avg_temp: float) -> float:
        """评估温度适宜性"""
        # 10-25度最适宜
        if 10 <= avg_temp <= 25:
            return 25
        elif 5 <= avg_temp < 10 or 25 < avg_temp <= 30:
            return 20
        elif 0 <= avg_temp < 5 or 30 < avg_temp <= 35:
            return 15
        elif -5 <= avg_temp < 0 or 35 < avg_temp <= 40:
            return 10
        else:
            return 5
    
    def _evaluate_precipitation(self, avg_precip: float) -> float:
        """评估降水适宜性"""
        # 500-1500mm最适宜
        if 500 <= avg_precip <= 1500:
            return 25
        elif 300 <= avg_precip < 500 or 1500 < avg_precip <= 2000:
            return 20
        elif 150 <= avg_precip < 300 or 2000 < avg_precip <= 2500:
            return 15
        elif 50 <= avg_precip < 150 or 2500 < avg_precip <= 3000:
            return 10
        else:
            return 5
    
    def _evaluate_vegetation(self, avg_veg: float) -> float:
        """评估植被适宜性"""
        # 适度植被最好
        if 30 <= avg_veg <= 70:
            return 25
        elif 20 <= avg_veg < 30 or 70 < avg_veg <= 85:
            return 20
        elif 10 <= avg_veg < 20 or 85 < avg_veg <= 95:
            return 15
        else:
            return 10
