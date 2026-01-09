"""
植被生成器 - 步骤4
根据降水量和气温生成植被地图
"""

import numpy as np
from ...common import GeoMap, VegetationType


class VegetationGenerator:
    """
    植被生成器
    根据降水量和温度条件生成植被分布
    """
    
    def generate(self, geo_map: GeoMap):
        """
        生成植被地图
        
        Args:
            geo_map: 地理信息地图对象
        """
        size = geo_map.size
        
        # 计算植物生长条件
        avg_temp = (geo_map.min_temp + geo_map.max_temp) / 2
        
        # 植物量取决于降水和温度
        for y in range(size):
            for x in range(size):
                # 水体没有植被
                if geo_map.elevation[y, x] < 0:
                    geo_map.vegetation_amount[y, x] = 0
                    geo_map.vegetation[y, x] = list(VegetationType).index(VegetationType.DESERT)
                    continue
                
                precip = geo_map.precipitation[y, x]
                temp = avg_temp[y, x]
                
                # 计算植物量
                veg_amount = self._calculate_vegetation_amount(precip, temp)
                geo_map.vegetation_amount[y, x] = veg_amount
                
                # 确定植被类型
                veg_type = self._determine_vegetation_type(veg_amount, precip)
                geo_map.vegetation[y, x] = list(VegetationType).index(veg_type)
    
    def _calculate_vegetation_amount(self, precipitation: float, temperature: float) -> float:
        """
        计算植物量
        
        Args:
            precipitation: 降水量 (mm/年)
            temperature: 平均温度 (°C)
        
        Returns:
            植物量 (0-100)
        """
        # 降水因子：降水越多，植物量越大
        if precipitation < 100:
            precip_factor = 0
        elif precipitation < 500:
            precip_factor = (precipitation - 100) / 400  # 0-1
        elif precipitation < 2000:
            precip_factor = 1 + (precipitation - 500) / 1500  # 1-2
        else:
            precip_factor = 2
        
        # 温度因子：15-25度最适宜，过冷或过热都不利
        if temperature < -10:
            temp_factor = 0
        elif temperature < 5:
            temp_factor = (temperature + 10) / 15
        elif temperature < 25:
            temp_factor = 1
        elif temperature < 40:
            temp_factor = 1 - (temperature - 25) / 15
        else:
            temp_factor = 0
        
        # 综合计算
        vegetation_amount = precip_factor * temp_factor * 50
        
        return np.clip(vegetation_amount, 0, 100)
    
    def _determine_vegetation_type(self, veg_amount: float, precipitation: float) -> VegetationType:
        """
        根据植物量确定植被类型
        
        Args:
            veg_amount: 植物量
            precipitation: 降水量
        
        Returns:
            植被类型
        """
        if veg_amount < 10 or precipitation < 200:
            return VegetationType.DESERT
        elif veg_amount < 40 or precipitation < 600:
            return VegetationType.SPARSE
        else:
            return VegetationType.DENSE
