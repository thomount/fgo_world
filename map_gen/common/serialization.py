"""
地图数据序列化模块
支持JSON和Pickle两种格式
"""

import json
import pickle
import numpy as np
from pathlib import Path
from typing import Union
from .data_structures import GeoMap, MapParameters


class MapSerializer:
    """地图序列化工具"""
    
    @staticmethod
    def save_json(geo_map: GeoMap, filepath: Union[str, Path]):
        """保存为JSON格式"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'size': geo_map.size,
            'parameters': geo_map.parameters.to_dict(),
            'elevation': geo_map.elevation.tolist(),
            'min_temp': geo_map.min_temp.tolist(),
            'max_temp': geo_map.max_temp.tolist(),
            'precipitation': geo_map.precipitation.tolist(),
            'evaporation': geo_map.evaporation.tolist(),
            'soil_moisture': geo_map.soil_moisture.tolist(),
            'surface_water': geo_map.surface_water.tolist(),
            'vegetation_amount': geo_map.vegetation_amount.tolist(),
            'habitability': geo_map.habitability.tolist(),
            'terrain': geo_map.terrain.tolist(),
            'temperature_zone': geo_map.temperature_zone.tolist(),
            'vegetation': geo_map.vegetation.tolist(),
            'settlement_type': geo_map.settlement_type.tolist(),
            'road_type': geo_map.road_type.tolist(),
            'settlement_id': geo_map.settlement_id.tolist(),
            'settlement_population': geo_map.settlement_population.tolist(),
            'road_traffic': geo_map.road_traffic.tolist(),
            'settlements': geo_map.settlements,
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def load_json(filepath: Union[str, Path]) -> GeoMap:
        """从JSON格式加载"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        parameters = MapParameters.from_dict(data['parameters'])
        
        # JSON会将整数键转为字符串，需要转回
        settlements = {int(k): v for k, v in data['settlements'].items()} if data['settlements'] else {}
        
        geo_map = GeoMap(
            size=data['size'],
            parameters=parameters,
            elevation=np.array(data['elevation'], dtype=np.float32),
            min_temp=np.array(data['min_temp'], dtype=np.float32),
            max_temp=np.array(data['max_temp'], dtype=np.float32),
            precipitation=np.array(data['precipitation'], dtype=np.float32),
            evaporation=np.array(data['evaporation'], dtype=np.float32),
            soil_moisture=np.array(data['soil_moisture'], dtype=np.float32),
            surface_water=np.array(data['surface_water'], dtype=np.float32),
            vegetation_amount=np.array(data['vegetation_amount'], dtype=np.float32),
            habitability=np.array(data['habitability'], dtype=np.float32),
            terrain=np.array(data['terrain'], dtype=np.int8),
            temperature_zone=np.array(data['temperature_zone'], dtype=np.int8),
            vegetation=np.array(data['vegetation'], dtype=np.int8),
            settlement_type=np.array(data['settlement_type'], dtype=np.int8),
            road_type=np.array(data['road_type'], dtype=np.int8),
            settlement_id=np.array(data['settlement_id'], dtype=np.int32),
            settlement_population=np.array(data['settlement_population'], dtype=np.int32),
            road_traffic=np.array(data['road_traffic'], dtype=np.int32),
            settlements=settlements,
        )
        
        return geo_map
    
    @staticmethod
    def save_pickle(geo_map: GeoMap, filepath: Union[str, Path]):
        """保存为Pickle格式"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump(geo_map, f)
    
    @staticmethod
    def load_pickle(filepath: Union[str, Path]) -> GeoMap:
        """从Pickle格式加载"""
        with open(filepath, 'rb') as f:
            return pickle.load(f)
    
    @staticmethod
    def save(geo_map: GeoMap, filepath: Union[str, Path], format: str = 'json'):
        """
        保存地图数据
        
        Args:
            geo_map: 地理信息地图
            filepath: 文件路径
            format: 格式，'json' 或 'pickle'
        """
        if format.lower() == 'json':
            MapSerializer.save_json(geo_map, filepath)
        elif format.lower() == 'pickle':
            MapSerializer.save_pickle(geo_map, filepath)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    @staticmethod
    def load(filepath: Union[str, Path], format: str = None) -> GeoMap:
        """
        加载地图数据
        
        Args:
            filepath: 文件路径
            format: 格式，'json' 或 'pickle'，如果为None则根据扩展名判断
        
        Returns:
            地理信息地图
        """
        filepath = Path(filepath)
        
        if format is None:
            ext = filepath.suffix.lower()
            if ext == '.json':
                format = 'json'
            elif ext in ['.pkl', '.pickle']:
                format = 'pickle'
            else:
                raise ValueError(f"Cannot determine format from extension: {ext}")
        
        if format.lower() == 'json':
            return MapSerializer.load_json(filepath)
        elif format.lower() == 'pickle':
            return MapSerializer.load_pickle(filepath)
        else:
            raise ValueError(f"Unsupported format: {format}")
