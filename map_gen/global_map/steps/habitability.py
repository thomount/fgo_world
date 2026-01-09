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
    
    def __init__(self):
        """初始化插值表"""
        # 海拔评分表 (海拔米, 分数)
        self.elevation_score_table = [
            (-100, 0),
            (0, 5),
            (250, 15),
            (500, 15),
            (1000, 12),
            (1500, 10),
            (2000, 7),
            (3000, 5),
            (5000, 2)
        ]
        
        # 地形平坦度评分表 (方差, 分数)
        self.flatness_score_table = [
            (0, 10),
            (1000, 10),
            (5000, 8),
            (10000, 5),
            (50000, 3),
            (100000, 2)
        ]
        
        # 温度评分表 (摄氏度, 分数)
        self.temperature_score_table = [
            (-30, 2),
            (-10, 5),
            (-5, 10),
            (0, 15),
            (10, 25),
            (17.5, 25),
            (25, 25),
            (30, 20),
            (35, 10),
            (40, 5),
            (50, 2)
        ]
        
        # 降水评分表 (毫米/年, 分数)
        self.precipitation_score_table = [
            (0, 3),
            (50, 5),
            (150, 10),
            (300, 15),
            (500, 25),
            (1000, 25),
            (1500, 25),
            (2000, 20),
            (2500, 15),
            (3000, 10),
            (4000, 5),
            (5000, 3)
        ]
        
        # 植被评分表 (百分比, 分数)
        self.vegetation_score_table = [
            (0, 8),
            (10, 10),
            (20, 15),
            (30, 25),
            (50, 25),
            (70, 25),
            (85, 20),
            (95, 15),
            (100, 12)
        ]
    
    def _interpolate_score(self, value: float, score_table: list) -> float:
        """
        根据插值表计算分数
        
        Args:
            value: 输入值
            score_table: 插值表，格式为 [(x1, y1), (x2, y2), ...]
        
        Returns:
            插值后的分数
        """
        # 提取x和y坐标
        x_points = [point[0] for point in score_table]
        y_points = [point[1] for point in score_table]
        
        # 使用numpy的线性插值
        score = np.interp(value, x_points, y_points)
        return float(score)
    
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
        
        # 收集3x3范围内的信息
        window_size = 3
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
        total_score = terrain_score / 25 * temp_score / 25 * precip_score / 25 * veg_score / 25 * 100
        
        return np.clip(total_score, 0, 100)
    
    def _evaluate_terrain(self, elevation_window: np.ndarray, current_elev: float) -> float:
        """评估地形适宜性"""
        # 海拔评分
        elev_score = self._interpolate_score(current_elev, self.elevation_score_table)
        
        # 平坦度评分
        elevation_variance = np.var(elevation_window)
        flat_score = self._interpolate_score(elevation_variance, self.flatness_score_table)
        
        return elev_score + flat_score
    
    def _evaluate_temperature(self, avg_temp: float) -> float:
        """评估温度适宜性"""
        return self._interpolate_score(avg_temp, self.temperature_score_table)
    
    def _evaluate_precipitation(self, avg_precip: float) -> float:
        """评估降水适宜性"""
        return self._interpolate_score(avg_precip, self.precipitation_score_table)
    
    def _evaluate_vegetation(self, avg_veg: float) -> float:
        """评估植被适宜性"""
        return self._interpolate_score(avg_veg, self.vegetation_score_table)
