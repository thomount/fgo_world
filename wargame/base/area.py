"""
区域类型定义 - 用于技能范围等
"""

from typing import List, Tuple


class Area:
    """区域基类"""
    
    def contains(self, x: int, y: int) -> bool:
        """
        判断坐标是否在区域内
        
        Args:
            x: X坐标
            y: Y坐标
        
        Returns:
            是否在区域内
        """
        raise NotImplementedError
    
    def get_tiles(self) -> List[Tuple[int, int]]:
        """
        获取区域内的所有格子坐标
        
        Returns:
            坐标列表
        """
        raise NotImplementedError


class Rectangle(Area):
    """矩形区域"""
    
    def __init__(self, x1: int, y1: int, x2: int, y2: int):
        """
        初始化矩形区域
        
        Args:
            x1, y1: 左上角坐标
            x2, y2: 右下角坐标
        """
        self.x1 = min(x1, x2)
        self.y1 = min(y1, y2)
        self.x2 = max(x1, x2)
        self.y2 = max(y1, y2)
    
    def contains(self, x: int, y: int) -> bool:
        """判断坐标是否在矩形内"""
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2
    
    def get_tiles(self) -> List[Tuple[int, int]]:
        """获取矩形内的所有格子"""
        tiles = []
        for x in range(self.x1, self.x2 + 1):
            for y in range(self.y1, self.y2 + 1):
                tiles.append((x, y))
        return tiles


class Circle(Area):
    """圆形区域"""
    
    def __init__(self, center_x: int, center_y: int, radius: int):
        """
        初始化圆形区域
        
        Args:
            center_x, center_y: 圆心坐标
            radius: 半径
        """
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
    
    def contains(self, x: int, y: int) -> bool:
        """判断坐标是否在圆内（曼哈顿距离）"""
        distance = abs(x - self.center_x) + abs(y - self.center_y)
        return distance <= self.radius
    
    def get_tiles(self) -> List[Tuple[int, int]]:
        """获取圆内的所有格子"""
        tiles = []
        for x in range(self.center_x - self.radius, self.center_x + self.radius + 1):
            for y in range(self.center_y - self.radius, self.center_y + self.radius + 1):
                if self.contains(x, y):
                    tiles.append((x, y))
        return tiles


class Cross(Area):
    """十字区域"""
    
    def __init__(self, center_x: int, center_y: int, radius: int):
        """
        初始化十字区域
        
        Args:
            center_x, center_y: 中心坐标
            radius: 半径
        """
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
    
    def contains(self, x: int, y: int) -> bool:
        """判断坐标是否在十字内"""
        if x == self.center_x:
            return abs(y - self.center_y) <= self.radius
        if y == self.center_y:
            return abs(x - self.center_x) <= self.radius
        return False
    
    def get_tiles(self) -> List[Tuple[int, int]]:
        """获取十字内的所有格子"""
        tiles = [(self.center_x, self.center_y)]
        for i in range(1, self.radius + 1):
            tiles.append((self.center_x + i, self.center_y))
            tiles.append((self.center_x - i, self.center_y))
            tiles.append((self.center_x, self.center_y + i))
            tiles.append((self.center_x, self.center_y - i))
        return tiles

class DirectionalRectangle(Area):
    """方向性矩形区域 - 以某点为中心，面向某个方向的矩形"""
    
    @staticmethod
    def create(center_x: int, center_y: int, direction: 'Direction', length: int, width: int) -> 'Rectangle':
        """
        创建方向性矩形
        
        Args:
            center_x, center_y: 中心点坐标（位于矩形宽边中心）
            direction: 延伸方向（Up/Down/Left/Right）
            length: 沿方向的长度
            width: 垂直于方向的宽度（中心点两侧各width格，总宽度2*width+1）
        
        Returns:
            Rectangle对象
        
        示例：
            # 从(5,5)向右延伸5格，宽度为1（上下各1格，总宽3）
            # 实际覆盖: x=5~9, y=4~6
            DirectionalRectangle.create(5, 5, Direction.Right, 5, 1)
        """
        from wargame.base.enums import Direction
        
        # Right: x从center到center+length-1，y在center±width
        if direction == Direction.Right:
            return Rectangle(
                x1=center_x,
                y1=center_y - width,
                x2=center_x + length - 1,
                y2=center_y + width
            )
        # Left: x从center-length+1到center，y在center±width
        elif direction == Direction.Left:
            return Rectangle(
                x1=center_x - length + 1,
                y1=center_y - width,
                x2=center_x,
                y2=center_y + width
            )
        # Up: y从center-length+1到center，x在center±width
        elif direction == Direction.Up:
            return Rectangle(
                x1=center_x - width,
                y1=center_y - length + 1,
                x2=center_x + width,
                y2=center_y
            )
        # Down: y从center到center+length-1，x在center±width
        elif direction == Direction.Down:
            return Rectangle(
                x1=center_x - width,
                y1=center_y,
                x2=center_x + width,
                y2=center_y + length - 1
            )
        else:
            # 默认返回单点矩形
            return Rectangle(
                x1=center_x,
                y1=center_y,
                x2=center_x,
                y2=center_y
            )


# 为了兼容示例代码，添加到Area命名空间
Area.Rectangle = Rectangle
Area.Circle = Circle
Area.Cross = Cross
Area.DirectionalRectangle = DirectionalRectangle