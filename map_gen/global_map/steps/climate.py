"""
气候模拟器 - 步骤3
模拟大气循环和水循环，生成降水量和水文地图
"""

import numpy as np
from scipy.ndimage import gaussian_filter, convolve


class ClimateSimulator:
    """
    气候模拟器
    模拟大气循环、水循环，迭代更新降水、蒸发、水分布等
    """
    
    def simulate(self, geo_map: 'GeoMap', verbose: bool = False):
        """
        运行气候模拟
        
        Args:
            geo_map: 地理信息地图对象
            verbose: 是否输出详细信息
        """
        params = geo_map.parameters
        
        # 初始化水汽和水文数据
        self._initialize_water_cycle(geo_map)
        
        # 迭代模拟
        for iteration in range(params.climate_iterations):
            if verbose and iteration % 5 == 0:
                print(f"  气候模拟迭代 {iteration + 1}/{params.climate_iterations}")
            
            # 保存上一次状态用于收敛判断
            old_precipitation = geo_map.precipitation.copy()
            
            # 单次迭代
            self._simulate_iteration(geo_map)
            
            # 检查收敛
            if iteration > 5:
                change = np.mean(np.abs(geo_map.precipitation - old_precipitation))
                if change < params.climate_convergence_threshold:
                    if verbose:
                        print(f"  气候系统已收敛（迭代{iteration + 1}次）")
                    break
    
    def _initialize_water_cycle(self, geo_map: 'GeoMap'):
        """初始化水循环相关数据"""
        size = geo_map.size
        params = geo_map.parameters
        
        # 海洋区域初始水汽较高
        is_ocean = geo_map.elevation < 0
        
        # 初始化土壤含水量：海洋为0，陆地根据位置随机
        geo_map.soil_moisture = np.where(is_ocean, 0, np.random.uniform(0.3, 0.7, (size, size)))
        
        # 初始化地表积水：海洋区域为1（完全水体），陆地为0
        geo_map.surface_water = is_ocean.astype(float)
        
        # 初始化降水量和蒸发量为0
        geo_map.precipitation = np.zeros((size, size))
        geo_map.evaporation = np.zeros((size, size))
    
    def _simulate_iteration(self, geo_map: 'GeoMap'):
        """单次气候模拟迭代"""
        # 1. 计算蒸发
        self._simulate_evaporation(geo_map)
        
        # 2. 模拟大气循环和水汽输送
        water_vapor = self._simulate_atmospheric_circulation(geo_map)
        
        # 3. 模拟降水
        self._simulate_precipitation(geo_map, water_vapor)
        
        # 4. 地表水文模拟
        self._simulate_surface_hydrology(geo_map)
        
        # 5. 温度调整
        self._adjust_temperature(geo_map)
    
    def _simulate_evaporation(self, geo_map: 'GeoMap'):
        """模拟蒸发过程"""
        size = geo_map.size
        
        # 蒸发量取决于温度和水分可用性
        avg_temp = (geo_map.min_temp + geo_map.max_temp) / 2
        
        # 温度越高，蒸发越强
        temp_factor = np.clip((avg_temp - 0) / 30, 0, 3)
        
        # 水体蒸发
        ocean_evap = geo_map.surface_water * temp_factor * 100
        
        # 土壤蒸发
        soil_evap = geo_map.soil_moisture * temp_factor * 50
        
        # 总蒸发量
        geo_map.evaporation = ocean_evap + soil_evap
        
        # 更新土壤含水量
        geo_map.soil_moisture = np.clip(geo_map.soil_moisture - soil_evap / 1000, 0, 1)
    
    def _simulate_atmospheric_circulation(self, geo_map: 'GeoMap') -> np.ndarray:
        """模拟大气循环和水汽输送"""
        size = geo_map.size
        params = geo_map.parameters
        
        # 水汽来源：蒸发
        water_vapor = geo_map.evaporation / 100
        
        # 模拟风场输送（简化：使用高斯模糊模拟扩散）
        water_vapor = gaussian_filter(water_vapor, sigma=2)
        
        # 基础降水潜力
        base_precipitation = water_vapor * params.precipitation_level / 1000
        
        return base_precipitation
    
    def _simulate_precipitation(self, geo_map: 'GeoMap', water_vapor: np.ndarray):
        """模拟降水过程"""
        size = geo_map.size
        
        # 地形抬升效应：海拔越高，降水越多
        # 计算海拔梯度
        elevation_gradient = np.gradient(geo_map.elevation)
        gradient_magnitude = np.sqrt(elevation_gradient[0]**2 + elevation_gradient[1]**2)
        orographic_factor = 1 + np.clip(gradient_magnitude / 100, 0, 2)
        
        # 温度影响：温度适中的地区降水多
        avg_temp = (geo_map.min_temp + geo_map.max_temp) / 2
        temp_factor = np.exp(-((avg_temp - 15) / 15) ** 2) + 0.5  # 15度附近降水最多
        
        # 计算降水量
        geo_map.precipitation = water_vapor * orographic_factor * temp_factor * 1000
        
        # 确保非负
        geo_map.precipitation = np.maximum(geo_map.precipitation, 0)
    
    def _simulate_surface_hydrology(self, geo_map: 'GeoMap'):
        """地表水文模拟：产流、汇流、湖泊形成"""
        size = geo_map.size
        
        # 降水转化为地表径流和土壤入渗
        is_land = geo_map.elevation >= 0
        
        # 土壤入渗：部分降水补充土壤水分
        infiltration = geo_map.precipitation * 0.3 / 1000
        geo_map.soil_moisture = np.clip(geo_map.soil_moisture + infiltration, 0, 1)
        
        # 地表径流：剩余降水形成径流
        runoff = geo_map.precipitation * 0.7 / 1000
        
        # 简化的汇流模拟：使用高斯模糊模拟水流扩散
        runoff_accumulated = gaussian_filter(runoff, sigma=1.5)
        
        # 更新地表积水（仅陆地）
        geo_map.surface_water = np.where(
            is_land,
            np.clip(geo_map.surface_water + runoff_accumulated * 0.1, 0, 0.5),
            1.0  # 海洋保持1
        )
        
        # 湖泊形成：地表积水超过阈值的低洼地区
        is_depression = self._find_depressions(geo_map)
        geo_map.surface_water = np.where(
            is_depression & is_land,
            np.maximum(geo_map.surface_water, 0.3),
            geo_map.surface_water
        )
    
    def _find_depressions(self, geo_map: 'GeoMap') -> np.ndarray:
        """查找低洼地区（可能形成湖泊）"""
        size = geo_map.size
        is_depression = np.zeros((size, size), dtype=bool)
        
        # 简化判断：海拔低于周围平均值
        kernel = np.ones((3, 3)) / 9
        avg_elevation = convolve(geo_map.elevation, kernel, mode='constant')
        
        is_depression = (geo_map.elevation < avg_elevation - 50) & (geo_map.elevation >= 0)
        
        return is_depression
    
    def _adjust_temperature(self, geo_map: 'GeoMap'):
        """根据水分和降水调整温度"""
        # 水体调节温度：水体多的地方温度更稳定
        water_factor = geo_map.surface_water
        
        # 降水增加会略微降低温度
        precip_cooling = -geo_map.precipitation / 5000
        
        # 调整温度
        geo_map.min_temp += precip_cooling
        geo_map.max_temp += precip_cooling
        
        # 水体调节：减少温差
        temp_range = geo_map.max_temp - geo_map.min_temp
        new_range = temp_range * (1 - water_factor * 0.3)
        avg_temp = (geo_map.min_temp + geo_map.max_temp) / 2
        
        geo_map.min_temp = avg_temp - new_range / 2
        geo_map.max_temp = avg_temp + new_range / 2
