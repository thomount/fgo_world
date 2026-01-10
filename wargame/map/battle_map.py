"""
战斗地图 - 处理地图逻辑和寻路
"""

from typing import List, Tuple, Dict, Optional, Set, Callable
import heapq
from collections import deque

from .terrain import Terrain, Barrier, TerrainType
from ..base.character import Character


class BattleMap:
    """战斗地图类"""
    
    def __init__(self, width: int, height: int, map_id: str = "", name: str = ""):
        """
        初始化战斗地图
        
        Args:
            width: 地图宽度（格子数）
            height: 地图高度（格子数）
            map_id: 地图ID
            name: 地图名称
        """
        self.map_id = map_id
        self.name = name
        self.width = width
        self.height = height
        
        # 地形布局 - 二维数组
        self.terrain_grid: List[List[Terrain]] = [
            [Terrain(TerrainType.GRASS) for _ in range(width)]
            for _ in range(height)
        ]
        
        # 结界布局 - 二维数组，每个格子可以有多个结界
        self.barrier_grid: List[List[List[Barrier]]] = [
            [[] for _ in range(width)]
            for _ in range(height)
        ]
        
        # 交互点 - {(x, y): callback}
        self.triggers: Dict[Tuple[int, int], Callable] = {}
    
    def is_valid_position(self, x: int, y: int) -> bool:
        """
        判断坐标是否在地图范围内
        
        Args:
            x, y: 坐标
        
        Returns:
            是否有效
        """
        return 0 <= x < self.width and 0 <= y < self.height
    
    def get_terrain(self, x: int, y: int) -> Optional[Terrain]:
        """
        获取指定位置的地形
        
        Args:
            x, y: 坐标
        
        Returns:
            地形对象，若坐标无效则返回None
        """
        if not self.is_valid_position(x, y):
            return None
        return self.terrain_grid[y][x]
    
    def set_terrain(self, x: int, y: int, terrain: Terrain) -> bool:
        """
        设置指定位置的地形
        
        Args:
            x, y: 坐标
            terrain: 地形对象
        
        Returns:
            是否成功
        """
        if not self.is_valid_position(x, y):
            return False
        self.terrain_grid[y][x] = terrain
        return True
    
    def get_barriers(self, x: int, y: int) -> List[Barrier]:
        """
        获取指定位置的结界列表
        
        Args:
            x, y: 坐标
        
        Returns:
            结界列表
        """
        if not self.is_valid_position(x, y):
            return []
        return self.barrier_grid[y][x].copy()
    
    def add_barrier(self, x: int, y: int, barrier: Barrier) -> bool:
        """
        在指定位置添加结界
        
        Args:
            x, y: 坐标
            barrier: 结界对象
        
        Returns:
            是否成功
        """
        if not self.is_valid_position(x, y):
            return False
        
        # 检查是否可叠加
        if not barrier.is_stackable:
            # 移除同名结界
            self.barrier_grid[y][x] = [
                b for b in self.barrier_grid[y][x] if b.name != barrier.name
            ]
        
        self.barrier_grid[y][x].append(barrier)
        return True
    
    def remove_barrier(self, x: int, y: int, barrier_name: str) -> bool:
        """
        移除指定位置的结界
        
        Args:
            x, y: 坐标
            barrier_name: 结界名称
        
        Returns:
            是否成功
        """
        if not self.is_valid_position(x, y):
            return False
        
        original_count = len(self.barrier_grid[y][x])
        self.barrier_grid[y][x] = [
            b for b in self.barrier_grid[y][x] if b.name != barrier_name
        ]
        return len(self.barrier_grid[y][x]) < original_count
    
    def update_barriers(self) -> None:
        """更新所有结界（每回合调用）"""
        for y in range(self.height):
            for x in range(self.width):
                # 更新结界并移除过期的
                self.barrier_grid[y][x] = [
                    b for b in self.barrier_grid[y][x] if b.update()
                ]
    
    def add_trigger(self, x: int, y: int, callback: Callable) -> bool:
        """
        添加交互点
        
        Args:
            x, y: 坐标
            callback: 触发时的回调函数
        
        Returns:
            是否成功
        """
        if not self.is_valid_position(x, y):
            return False
        self.triggers[(x, y)] = callback
        return True
    
    def trigger_at(self, x: int, y: int, game, character: Character) -> bool:
        """
        触发指定位置的交互点
        
        Args:
            x, y: 坐标
            game: 游戏实例
            character: 触发的角色
        
        Returns:
            是否有交互点被触发
        """
        pos = (x, y)
        if pos in self.triggers:
            self.triggers[pos](game, character, x, y)
            return True
        return False
    
    def is_passable(self, x: int, y: int, character: Optional[Character] = None) -> bool:
        """
        判断位置是否可通行
        
        Args:
            x, y: 坐标
            character: 角色（可选）
        
        Returns:
            是否可通行
        """
        if not self.is_valid_position(x, y):
            return False
        
        terrain = self.get_terrain(x, y)
        if terrain is None:
            return False
        
        return terrain.is_passable(character)
    
    def get_move_cost(self, x: int, y: int, character: Optional[Character] = None) -> int:
        """
        获取移动到指定位置的消耗
        
        Args:
            x, y: 坐标
            character: 角色（可选）
        
        Returns:
            移动消耗
        """
        if not self.is_valid_position(x, y):
            return 999
        
        terrain = self.get_terrain(x, y)
        if terrain is None:
            return 999
        
        return terrain.get_move_cost(character)
    
    def get_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """
        获取相邻格子（上下左右）
        
        Args:
            x, y: 坐标
        
        Returns:
            相邻格子坐标列表
        """
        neighbors = []
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]  # 上下左右
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if self.is_valid_position(nx, ny):
                neighbors.append((nx, ny))
        
        return neighbors
    
    def calculate_move_range(
        self,
        start_x: int,
        start_y: int,
        move_points: int,
        character: Optional[Character] = None,
        occupied_positions: Optional[Set[Tuple[int, int]]] = None
    ) -> Dict[Tuple[int, int], int]:
        """
        计算移动范围（BFS算法，考虑地形消耗）
        
        Args:
            start_x, start_y: 起始坐标
            move_points: 移动力
            character: 角色（用于判断可通行性）
            occupied_positions: 被占用的位置集合
        
        Returns:
            {(x, y): remaining_points} 可达位置及剩余移动力
        """
        if occupied_positions is None:
            occupied_positions = set()
        
        # {(x, y): remaining_points}
        reachable = {(start_x, start_y): move_points}
        
        # BFS队列：(x, y, remaining_points)
        queue = deque([(start_x, start_y, move_points)])
        
        while queue:
            x, y, remaining = queue.popleft()
            
            # 检查相邻格子
            for nx, ny in self.get_neighbors(x, y):
                # 跳过被占用的位置（除非是起点）
                if (nx, ny) != (start_x, start_y) and (nx, ny) in occupied_positions:
                    continue
                
                # 检查是否可通行
                if not self.is_passable(nx, ny, character):
                    continue
                
                # 计算移动消耗
                cost = self.get_move_cost(nx, ny, character)
                new_remaining = remaining - cost
                
                # 如果移动力不足，跳过
                if new_remaining < 0:
                    continue
                
                # 如果这个位置未访问过，或者找到了更好的路径
                if (nx, ny) not in reachable or new_remaining > reachable[(nx, ny)]:
                    reachable[(nx, ny)] = new_remaining
                    queue.append((nx, ny, new_remaining))
        
        return reachable
    
    def find_path(
        self,
        start_x: int,
        start_y: int,
        end_x: int,
        end_y: int,
        character: Optional[Character] = None,
        occupied_positions: Optional[Set[Tuple[int, int]]] = None
    ) -> Optional[List[Tuple[int, int]]]:
        """
        寻找路径（A*算法）
        
        Args:
            start_x, start_y: 起点
            end_x, end_y: 终点
            character: 角色
            occupied_positions: 被占用的位置集合
        
        Returns:
            路径列表[(x, y), ...]，若无法到达则返回None
        """
        if occupied_positions is None:
            occupied_positions = set()
        
        # 终点被占用或不可通行
        if (end_x, end_y) in occupied_positions or not self.is_passable(end_x, end_y, character):
            return None
        
        # A*算法
        def heuristic(x1: int, y1: int, x2: int, y2: int) -> int:
            """曼哈顿距离启发函数"""
            return abs(x1 - x2) + abs(y1 - y2)
        
        # 优先队列：(f_score, counter, x, y)
        # counter用于在f_score相同时保持稳定排序
        counter = 0
        heap = [(0, counter, start_x, start_y)]
        counter += 1
        
        # g_score: 从起点到该点的实际消耗
        g_score = {(start_x, start_y): 0}
        
        # 记录路径
        came_from = {}
        
        while heap:
            _, _, x, y = heapq.heappop(heap)
            
            # 到达终点
            if (x, y) == (end_x, end_y):
                # 重建路径
                path = [(x, y)]
                while (x, y) in came_from:
                    x, y = came_from[(x, y)]
                    path.append((x, y))
                path.reverse()
                return path
            
            # 检查相邻格子
            for nx, ny in self.get_neighbors(x, y):
                # 跳过被占用的位置（除非是终点）
                if (nx, ny) != (end_x, end_y) and (nx, ny) in occupied_positions:
                    continue
                
                # 检查是否可通行
                if not self.is_passable(nx, ny, character):
                    continue
                
                # 计算新的g_score
                move_cost = self.get_move_cost(nx, ny, character)
                tentative_g = g_score[(x, y)] + move_cost
                
                # 如果找到更好的路径
                if (nx, ny) not in g_score or tentative_g < g_score[(nx, ny)]:
                    came_from[(nx, ny)] = (x, y)
                    g_score[(nx, ny)] = tentative_g
                    f_score = tentative_g + heuristic(nx, ny, end_x, end_y)
                    heapq.heappush(heap, (f_score, counter, nx, ny))
                    counter += 1
        
        # 无法到达
        return None
    
    def __repr__(self) -> str:
        return f"<BattleMap {self.name} {self.width}x{self.height}>"
