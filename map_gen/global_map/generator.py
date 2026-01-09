"""
全局地图生成器
整合所有生成步骤，提供统一的生成接口
"""

from typing import Optional
import numpy as np
from ..common import GeoMap, MapParameters
from .steps import (
    TerrainGenerator,
    TemperatureGenerator,
    ClimateSimulator,
    VegetationGenerator,
    HabitabilityCalculator,
    SettlementGenerator,
    RoadGenerator,
)


class GlobalMapGenerator:
    """
    全局地图生成器
    负责协调各个生成步骤，按顺序生成完整的地理信息地图
    """
    
    def __init__(self, parameters: Optional[MapParameters] = None):
        """
        初始化生成器
        
        Args:
            parameters: 地图生成参数，如果为None则使用默认参数
        """
        self.parameters = parameters or MapParameters()
        
        # 初始化各个生成步骤
        self.terrain_gen = TerrainGenerator()
        self.temperature_gen = TemperatureGenerator()
        self.climate_sim = ClimateSimulator()
        self.vegetation_gen = VegetationGenerator()
        self.habitability_calc = HabitabilityCalculator()
        self.settlement_gen = SettlementGenerator()
        self.road_gen = RoadGenerator()
    
    def generate(self, verbose: bool = False) -> GeoMap:
        """
        生成完整的地理信息地图
        
        Args:
            verbose: 是否输出详细信息
        
        Returns:
            生成的地理信息地图
        """
        # 设置随机种子
        np.random.seed(self.parameters.random_seed)
        
        # 创建地图对象
        geo_map = GeoMap(
            size=self.parameters.map_size,
            parameters=self.parameters
        )
        
        # 步骤1: 生成海拔地图（版块漂移模拟）
        if verbose:
            print(f"步骤1/7: 生成海拔地图 ({self.parameters.terrain_template.value})")
        self.terrain_gen.generate(geo_map)
        
        # 步骤2: 生成气温地图
        if verbose:
            print(f"步骤2/7: 生成气温地图 ({self.parameters.latitude_distribution.value})")
        self.temperature_gen.generate(geo_map)
        
        # 步骤3: 模拟大气和水循环
        if verbose:
            print(f"步骤3/7: 模拟大气和水循环 (迭代{self.parameters.climate_iterations}次)")
        self.climate_sim.simulate(geo_map, verbose=verbose)
        
        # 步骤4: 生成植被地图
        if verbose:
            print("步骤4/7: 生成植被地图")
        self.vegetation_gen.generate(geo_map)
        
        # 步骤5: 计算宜居度
        if verbose:
            print("步骤5/7: 计算宜居度")
        self.habitability_calc.calculate(geo_map)
        
        # 步骤6: 生成城镇分布
        if verbose:
            print("步骤6/7: 生成城镇分布")
        self.settlement_gen.generate(geo_map)
        
        # 步骤7: 生成道路网络
        if verbose:
            print(f"步骤7/7: 生成道路网络 (蚁群算法迭代{self.parameters.road_iterations}次)")
        self.road_gen.generate(geo_map, verbose=verbose)
        
        if verbose:
            print("地图生成完成！")
        
        return geo_map
    
    def generate_partial(self, geo_map: GeoMap, start_step: int, end_step: int, 
                        verbose: bool = False) -> GeoMap:
        """
        部分生成（用于调试和渐进式生成）
        
        Args:
            geo_map: 已有的地图数据
            start_step: 起始步骤（1-7）
            end_step: 结束步骤（1-7）
            verbose: 是否输出详细信息
        
        Returns:
            更新后的地理信息地图
        """
        steps = {
            1: (self.terrain_gen.generate, "生成海拔地图"),
            2: (self.temperature_gen.generate, "生成气温地图"),
            3: (lambda m: self.climate_sim.simulate(m, verbose=verbose), "模拟大气和水循环"),
            4: (self.vegetation_gen.generate, "生成植被地图"),
            5: (self.habitability_calc.calculate, "计算宜居度"),
            6: (self.settlement_gen.generate, "生成城镇分布"),
            7: (lambda m: self.road_gen.generate(m, verbose=verbose), "生成道路网络"),
        }
        
        for step_num in range(start_step, end_step + 1):
            if step_num in steps:
                func, desc = steps[step_num]
                if verbose:
                    print(f"步骤{step_num}/7: {desc}")
                func(geo_map)
        
        return geo_map
