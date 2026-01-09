"""
道路生成器 - 步骤7
使用蚁群算法生成城镇间的道路网络
"""

import numpy as np
from ...common import GeoMap, RoadType, TerrainType


class RoadGenerator:
    """
    道路生成器
    使用蚁群算法连接城镇，考虑地形难度
    """
    
    def generate(self, geo_map: GeoMap, verbose: bool = False):
        """
        生成道路网络
        
        Args:
            geo_map: 地理信息地图对象
            verbose: 是否输出详细信息
        """
        params = geo_map.parameters
        
        # 获取所有城镇中心
        settlements = list(geo_map.settlements.items())
        
        if len(settlements) < 2:
            if verbose:
                print("  城镇数量不足，跳过道路生成")
            return
        
        # 初始化信息素矩阵
        pheromone = np.ones_like(geo_map.elevation, dtype=float) * 0.1
        
        # 计算地形通行难度
        terrain_cost = self._calculate_terrain_cost(geo_map)
        
        # 蚁群算法迭代
        best_paths = {}  # 存储城镇对之间的最佳路径
        
        for iteration in range(params.road_iterations):
            if verbose and iteration % 20 == 0:
                print(f"  道路生成迭代 {iteration + 1}/{params.road_iterations}")
            
            # 为每对城镇派遣蚂蚁
            for i in range(len(settlements)):
                for j in range(i + 1, len(settlements)):
                    sid1, settlement1 = settlements[i]
                    sid2, settlement2 = settlements[j]
                    
                    start = settlement1['center']
                    end = settlement2['center']
                    
                    # 使用A*算法找路径（蚂蚁行为）
                    path = self._find_path_astar(
                        start, end, terrain_cost, pheromone, geo_map.size
                    )
                    
                    if path:
                        # 更新最佳路径
                        path_key = (min(sid1, sid2), max(sid1, sid2))
                        if path_key not in best_paths or len(path) < len(best_paths[path_key]):
                            best_paths[path_key] = path
                        
                        # 在路径上释放信息素
                        self._deposit_pheromone(pheromone, path, params.pheromone_strength)
            
            # 信息素挥发
            pheromone *= params.pheromone_decay
        
        # 根据最佳路径生成道路
        self._build_roads(geo_map, best_paths)
        
        if verbose:
            print(f"  生成了 {len(best_paths)} 条道路连接")
    
    def _calculate_terrain_cost(self, geo_map: GeoMap) -> np.ndarray:
        """计算地形通行成本"""
        size = geo_map.size
        cost = np.ones((size, size), dtype=float)
        
        for y in range(size):
            for x in range(size):
                terrain_idx = geo_map.terrain[y, x]
                terrain = list(TerrainType)[terrain_idx]
                
                if terrain == TerrainType.PLAIN:
                    cost[y, x] = 1.0
                elif terrain == TerrainType.HILL:
                    cost[y, x] = 2.0
                elif terrain == TerrainType.MOUNTAIN:
                    cost[y, x] = 5.0
                elif terrain in [TerrainType.SHALLOW_WATER, TerrainType.DEEP_WATER]:
                    cost[y, x] = 100.0  # 水体难以通行
                
                # 植被也影响通行
                veg_amount = geo_map.vegetation_amount[y, x]
                cost[y, x] *= (1 + veg_amount / 200)
        
        return cost
    
    def _find_path_astar(self, start: tuple, end: tuple, terrain_cost: np.ndarray,
                        pheromone: np.ndarray, size: int) -> list:
        """
        使用A*算法寻找路径（考虑信息素）
        
        Args:
            start: 起点 (x, y)
            end: 终点 (x, y)
            terrain_cost: 地形成本矩阵
            pheromone: 信息素矩阵
            size: 地图尺寸
        
        Returns:
            路径坐标列表
        """
        from heapq import heappush, heappop
        
        # A*算法
        open_set = []
        heappush(open_set, (0, start))
        
        came_from = {}
        g_score = {start: 0}
        
        def heuristic(pos):
            return abs(pos[0] - end[0]) + abs(pos[1] - end[1])
        
        f_score = {start: heuristic(start)}
        
        while open_set:
            current = heappop(open_set)[1]
            
            if current == end:
                # 重建路径
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start)
                return path[::-1]
            
            # 检查邻居
            x, y = current
            neighbors = [
                (x + 1, y), (x - 1, y),
                (x, y + 1), (x, y - 1),
                (x + 1, y + 1), (x - 1, y - 1),
                (x + 1, y - 1), (x - 1, y + 1)
            ]
            
            for nx, ny in neighbors:
                if 0 <= nx < size and 0 <= ny < size:
                    neighbor = (nx, ny)
                    
                    # 计算移动成本（考虑地形和信息素）
                    move_cost = terrain_cost[ny, nx]
                    # 信息素高的路径更吸引（成本降低）
                    move_cost /= (1 + pheromone[ny, nx])
                    
                    # 对角线移动成本更高
                    if nx != x and ny != y:
                        move_cost *= 1.4
                    
                    tentative_g = g_score[current] + move_cost
                    
                    if neighbor not in g_score or tentative_g < g_score[neighbor]:
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g
                        f_score[neighbor] = tentative_g + heuristic(neighbor)
                        heappush(open_set, (f_score[neighbor], neighbor))
        
        return []  # 没有找到路径
    
    def _deposit_pheromone(self, pheromone: np.ndarray, path: list, strength: float):
        """在路径上释放信息素"""
        for x, y in path:
            pheromone[y, x] += strength / len(path)
    
    def _build_roads(self, geo_map: GeoMap, paths: dict):
        """根据路径构建道路"""
        # 统计每个格子的路径通过次数（流量）
        traffic = np.zeros_like(geo_map.elevation, dtype=int)
        
        for path in paths.values():
            for x, y in path:
                traffic[y, x] += 1
        
        # 更新道路数据
        for y in range(geo_map.size):
            for x in range(geo_map.size):
                if traffic[y, x] > 0:
                    geo_map.road_traffic[y, x] = traffic[y, x]
                    
                    # 根据流量确定道路类型
                    if traffic[y, x] >= 3:
                        road_type = RoadType.ROAD  # 大路
                    else:
                        road_type = RoadType.TRAIL  # 小路
                    
                    geo_map.road_type[y, x] = list(RoadType).index(road_type)
