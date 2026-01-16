"""
伤害显示系统 - 战场伤害数字和伤害范围提示

包含：
- 伤害范围高亮显示
- 浮动伤害数字
- 伤害类型标识（普通、暴击、治疗等）
"""

import pygame
from typing import List, Tuple, Optional, Set
from enum import Enum
from ..utils.logger import get_logger

logger = get_logger('System.DamageDisplay')


class DamageType(Enum):
    """伤害类型"""
    NORMAL = "normal"      # 普通伤害
    CRITICAL = "critical"  # 暴击伤害
    HEAL = "heal"          # 治疗
    SHIELD = "shield"      # 护盾
    MISS = "miss"          # 未命中


class DamageNumber:
    """浮动伤害数字"""
    
    def __init__(
        self,
        value: int,
        position: Tuple[float, float],
        damage_type: DamageType = DamageType.NORMAL,
        duration: float = 1.0
    ):
        """
        Args:
            value: 伤害/治疗数值
            position: 显示位置 (x, y)
            damage_type: 伤害类型
            duration: 显示持续时间（秒）
        """
        self.value = value
        self.position = list(position)  # [x, y]
        self.damage_type = damage_type
        self.duration = duration
        self.elapsed_time = 0.0
        self.alpha = 255
    
    def update(self, dt: float) -> bool:
        """
        更新数字
        
        Args:
            dt: 时间增量
        
        Returns:
            是否仍在显示（False表示已过期）
        """
        self.elapsed_time += dt
        
        # 逐帧向上移动
        self.position[1] -= 50 * dt
        
        # 淡出效果
        progress = self.elapsed_time / self.duration
        self.alpha = int(255 * (1 - progress))
        
        return self.elapsed_time < self.duration
    
    def get_text(self) -> str:
        """获取显示文本"""
        if self.damage_type == DamageType.CRITICAL:
            return f"暴击! {self.value}"
        elif self.damage_type == DamageType.HEAL:
            return f"+{self.value}"
        elif self.damage_type == DamageType.SHIELD:
            return f"护盾 {self.value}"
        elif self.damage_type == DamageType.MISS:
            return "未命中"
        else:
            return str(self.value)
    
    def get_color(self) -> Tuple[int, int, int]:
        """获取显示颜色"""
        if self.damage_type == DamageType.CRITICAL:
            return (255, 100, 0)  # 橙色
        elif self.damage_type == DamageType.HEAL:
            return (100, 255, 100)  # 绿色
        elif self.damage_type == DamageType.SHIELD:
            return (100, 149, 237)  # 蓝色
        elif self.damage_type == DamageType.MISS:
            return (200, 200, 200)  # 灰色
        else:
            return (255, 255, 255)  # 白色


class RangeHighlight:
    """伤害范围高亮"""
    
    def __init__(self, positions: Set[Tuple[int, int]], highlight_type: str = "attack"):
        """
        Args:
            positions: 高亮的格子位置集合
            highlight_type: 高亮类型 ("move", "attack", "skill")
        """
        self.positions = positions
        self.highlight_type = highlight_type
        self.pulse_time = 0.0
        self.pulse_speed = 2.0  # 脉冲速度
    
    def update(self, dt: float) -> None:
        """更新高亮动画"""
        self.pulse_time += dt * self.pulse_speed
        if self.pulse_time >= 1.0:
            self.pulse_time -= 1.0
    
    def get_alpha(self) -> int:
        """获取当前透明度（用于脉冲效果）"""
        # 正弦波脉冲
        import math
        alpha = int(100 + 50 * math.sin(self.pulse_time * math.pi))
        return alpha
    
    def get_color(self) -> Tuple[int, int, int]:
        """获取高亮颜色"""
        if self.highlight_type == "move":
            return (100, 200, 100)  # 绿色
        elif self.highlight_type == "attack":
            return (220, 100, 100)  # 红色
        elif self.highlight_type == "skill":
            return (100, 150, 220)  # 蓝色
        else:
            return (200, 200, 100)  # 黄色


class DamageDisplayManager:
    """伤害显示管理器"""
    
    def __init__(self):
        """初始化伤害显示管理器"""
        self.damage_numbers: List[DamageNumber] = []
        self.range_highlights: Dict[str, RangeHighlight] = {}
        
        logger.info("✓ DamageDisplayManager 已初始化")
    
    def add_damage_number(
        self,
        value: int,
        position: Tuple[float, float],
        damage_type: DamageType = DamageType.NORMAL,
        duration: float = 1.0
    ) -> None:
        """
        添加浮动伤害数字
        
        Args:
            value: 伤害/治疗数值
            position: 显示位置
            damage_type: 伤害类型
            duration: 显示持续时间
        """
        damage_num = DamageNumber(value, position, damage_type, duration)
        self.damage_numbers.append(damage_num)
    
    def set_range_highlight(
        self,
        highlight_id: str,
        positions: Set[Tuple[int, int]],
        highlight_type: str = "attack"
    ) -> None:
        """
        设置范围高亮
        
        Args:
            highlight_id: 高亮唯一标识
            positions: 高亮的格子位置
            highlight_type: 高亮类型
        """
        self.range_highlights[highlight_id] = RangeHighlight(positions, highlight_type)
    
    def clear_range_highlight(self, highlight_id: str) -> None:
        """清除指定的范围高亮"""
        if highlight_id in self.range_highlights:
            del self.range_highlights[highlight_id]
    
    def clear_all_highlights(self) -> None:
        """清除所有范围高亮"""
        self.range_highlights.clear()
    
    def update(self, dt: float) -> None:
        """
        更新所有显示元素
        
        Args:
            dt: 时间增量
        """
        # 更新伤害数字
        self.damage_numbers = [
            dn for dn in self.damage_numbers if dn.update(dt)
        ]
        
        # 更新范围高亮
        for highlight in self.range_highlights.values():
            highlight.update(dt)
    
    def draw_ranges(
        self,
        surface: pygame.Surface,
        grid_size: int,
        map_offset: Tuple[int, int] = (0, 0)
    ) -> None:
        """
        绘制范围高亮
        
        Args:
            surface: 绘制表面
            grid_size: 每个格子的像素大小
            map_offset: 地图偏移
        """
        for highlight in self.range_highlights.values():
            color = highlight.get_color()
            alpha = highlight.get_alpha()
            
            for x, y in highlight.positions:
                screen_x = x * grid_size + map_offset[0]
                screen_y = y * grid_size + map_offset[1]
                
                # 创建半透明覆盖层
                overlay = pygame.Surface((grid_size, grid_size))
                overlay.set_alpha(alpha)
                overlay.fill(color)
                
                surface.blit(overlay, (screen_x, screen_y))
    
    def draw_damage_numbers(
        self,
        surface: pygame.Surface,
        font: pygame.font.Font
    ) -> None:
        """
        绘制伤害数字
        
        Args:
            surface: 绘制表面
            font: 字体对象
        """
        for damage_num in self.damage_numbers:
            text = damage_num.get_text()
            color = damage_num.get_color()
            
            # 创建文本表面
            text_surface = font.render(text, True, color)
            text_surface.set_alpha(damage_num.alpha)
            
            # 计算显示位置（居中）
            x = damage_num.position[0] - text_surface.get_width() // 2
            y = damage_num.position[1]
            
            surface.blit(text_surface, (x, y))
    
    def get_stats(self) -> dict:
        """获取统计信息"""
        return {
            "damage_numbers_count": len(self.damage_numbers),
            "range_highlights_count": len(self.range_highlights),
        }


# 全局管理器实例
_damage_display_manager: Optional[DamageDisplayManager] = None


def get_damage_display_manager() -> DamageDisplayManager:
    """获取全局伤害显示管理器"""
    global _damage_display_manager
    if _damage_display_manager is None:
        _damage_display_manager = DamageDisplayManager()
    return _damage_display_manager
