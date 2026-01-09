"""
气温生成器 - 步骤2
基于维度分布和平均温度生成气温地图
"""

import numpy as np
from ...common import GeoMap, LatitudeDistribution, TemperatureZone


class TemperatureGenerator:
    """
    气温生成器
    根据维度分布和平均温度生成气温地图
    """
    
    def generate(self, geo_map: GeoMap):
        """
        生成气温地图
        
        Args:
            geo_map: 地理信息地图对象
        """
        params = geo_map.parameters
        size = geo_map.size
        
        # 根据维度分布生成基础温度
        base_temp = self._generate_latitude_temperature(geo_map)
        
        # 海拔影响：海拔每升高100米，温度下降约0.6度
        altitude_effect = -geo_map.elevation * 0.006
        
        # 水体影响：水体有温度调节作用
        water_effect = self._calculate_water_effect(geo_map)
        
        # 计算平均温度
        avg_temp = base_temp + altitude_effect + water_effect
        
        # 计算温度范围（日温差）
        temp_range = self._calculate_temperature_range(geo_map, avg_temp)
        
        # 设置最低温和最高温
        geo_map.min_temp = avg_temp - temp_range / 2
        geo_map.max_temp = avg_temp + temp_range / 2
        
        # 更新温度带标签
        self._update_temperature_zones(geo_map)
    
    def _generate_latitude_temperature(self, geo_map: GeoMap) -> np.ndarray:
        """根据维度分布生成基础温度场"""
        params = geo_map.parameters
        size = geo_map.size
        distribution = params.latitude_distribution
        avg_temp = params.average_temperature
        
        temp_map = np.zeros((size, size))
        
        for y in range(size):
            # 归一化纬度：0（底部）到1（顶部）
            lat = y / size
            
            if distribution == LatitudeDistribution.UNIFORM:
                # 不变：温度均匀分布
                lat_temp = avg_temp
            
            elif distribution == LatitudeDistribution.COLD_NORTH:
                # 上冷下热：线性递增
                lat_temp = avg_temp + (lat - 0.5) * 30
            
            elif distribution == LatitudeDistribution.COLD_SOUTH:
                # 上热下冷：线性递减
                lat_temp = avg_temp + (0.5 - lat) * 30
            
            elif distribution == LatitudeDistribution.COLD_POLES:
                # 上下冷中间热：抛物线分布
                # 北: avg_temp - 30
                # 中: avg_temp + 15
                # 南: avg_temp - 30
                lat_centered = lat - 0.5  # -0.5 到 0.5
                lat_temp = avg_temp + 15 - (lat_centered ** 2) * 180  # 两极冷45度
            
            else:
                lat_temp = avg_temp
            
            # 添加少量随机扰动
            noise = np.random.normal(0, 2, size)
            temp_map[y, :] = lat_temp + noise
        
        return temp_map
    
    def _calculate_water_effect(self, geo_map: GeoMap) -> np.ndarray:
        """计算水体对温度的调节作用"""
        size = geo_map.size
        water_effect = np.zeros((size, size))
        
        # 水体（海拔<0）有温度调节作用
        is_water = geo_map.elevation < 0
        
        # 使用卷积计算水体影响范围
        from scipy.ndimage import gaussian_filter
        
        water_influence = gaussian_filter(is_water.astype(float), sigma=3)
        
        # 水体附近温度更稳定（减少极端温度）
        # 这里暂时简化，后续在气候模拟中会更详细处理
        water_effect = water_influence * 2  # 水体附近温度略微升高（平均效应）
        
        return water_effect
    
    def _calculate_temperature_range(self, geo_map: GeoMap, avg_temp: np.ndarray) -> np.ndarray:
        """计算温度范围（日温差和季节温差）"""
        size = geo_map.size
        
        # 基础温差
        base_range = np.ones((size, size)) * 15
        
        # 海拔越高，温差越大
        altitude_factor = np.clip(geo_map.elevation / 2000, 0, 2)
        
        # 水体附近温差小
        is_water = geo_map.elevation < 0
        from scipy.ndimage import gaussian_filter
        water_influence = gaussian_filter(is_water.astype(float), sigma=3)
        water_factor = 1 - water_influence * 0.5
        
        # 综合计算
        temp_range = base_range * (1 + altitude_factor) * water_factor
        
        return temp_range
    
    def _update_temperature_zones(self, geo_map: GeoMap):
        """更新温度带标签"""
        size = geo_map.size
        
        avg_temp = (geo_map.min_temp + geo_map.max_temp) / 2
        
        for y in range(size):
            for x in range(size):
                temp = avg_temp[y, x]
                
                if temp < 5:
                    zone = TemperatureZone.FRIGID
                elif temp < 18:
                    zone = TemperatureZone.TEMPERATE
                else:
                    zone = TemperatureZone.TROPICAL
                
                geo_map.temperature_zone[y, x] = list(TemperatureZone).index(zone)
