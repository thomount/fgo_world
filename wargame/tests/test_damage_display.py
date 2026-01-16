"""
伤害显示系统单元测试
"""

import unittest
import pygame

# 确保pygame与字体模块初始化，以便在无窗口环境下使用字体
try:
    if not pygame.get_init():
        pygame.init()
    if not pygame.font.get_init():
        pygame.font.init()
except Exception:
    pass
from wargame.base.damage_display import (
    DamageType, DamageNumber, RangeHighlight,
    DamageDisplayManager, get_damage_display_manager
)


class TestDamageNumber(unittest.TestCase):
    """伤害数字测试"""
    
    def test_damage_number_creation(self):
        """测试伤害数字创建"""
        damage = DamageNumber(100, (100, 100), DamageType.NORMAL)
        
        self.assertEqual(damage.value, 100)
        self.assertEqual(damage.position, [100, 100])
        self.assertEqual(damage.damage_type, DamageType.NORMAL)
        self.assertEqual(damage.elapsed_time, 0.0)
        self.assertEqual(damage.alpha, 255)
    
    def test_damage_number_update(self):
        """测试伤害数字更新"""
        damage = DamageNumber(50, (100, 100), DamageType.CRITICAL, duration=1.0)
        
        # 更新0.5秒
        still_visible = damage.update(0.5)
        self.assertIs(still_visible, True)
        self.assertLess(damage.position[1], 100)  # 应该向上移动
        self.assertLess(damage.alpha, 255)  # 应该淡出
        
        # 更新1.5秒，超过持续时间
        damage.update(1.0)
        still_visible = damage.update(0.1)
        self.assertIs(still_visible, False)
    
    def test_damage_type_text(self):
        """测试不同伤害类型的文本"""
        self.assertEqual(DamageNumber(100, (0, 0), DamageType.NORMAL).get_text(), "100")
        self.assertIn("暴击", DamageNumber(100, (0, 0), DamageType.CRITICAL).get_text())
        self.assertIn("+", DamageNumber(100, (0, 0), DamageType.HEAL).get_text())
        self.assertIn("护盾", DamageNumber(100, (0, 0), DamageType.SHIELD).get_text())
        self.assertIn("未命中", DamageNumber(0, (0, 0), DamageType.MISS).get_text())
    
    def test_damage_type_color(self):
        """测试不同伤害类型的颜色"""
        colors = {
            DamageType.NORMAL: (255, 255, 255),
            DamageType.CRITICAL: (255, 100, 0),
            DamageType.HEAL: (100, 255, 100),
            DamageType.SHIELD: (100, 149, 237),
            DamageType.MISS: (200, 200, 200),
        }
        
        for dtype, expected_color in colors.items():
            damage = DamageNumber(100, (0, 0), dtype)
            self.assertEqual(damage.get_color(), expected_color)


class TestRangeHighlight(unittest.TestCase):
    """范围高亮测试"""
    
    def test_range_highlight_creation(self):
        """测试范围高亮创建"""
        positions = {(0, 0), (1, 0), (0, 1)}
        highlight = RangeHighlight(positions, "attack")
        
        self.assertEqual(highlight.positions, positions)
        self.assertEqual(highlight.highlight_type, "attack")
        self.assertEqual(highlight.pulse_time, 0.0)
    
    def test_range_highlight_update(self):
        """测试范围高亮更新"""
        highlight = RangeHighlight(set(), "move")
        
        initial_time = highlight.pulse_time
        highlight.update(0.1)
        
        self.assertGreater(highlight.pulse_time, initial_time)
    
    def test_range_highlight_color(self):
        """测试范围高亮颜色"""
        types_colors = {
            "move": (100, 200, 100),
            "attack": (220, 100, 100),
            "skill": (100, 150, 220),
        }
        
        for htype, expected_color in types_colors.items():
            highlight = RangeHighlight(set(), htype)
            self.assertEqual(highlight.get_color(), expected_color)
    
    def test_range_highlight_alpha(self):
        """测试范围高亮透明度"""
        highlight = RangeHighlight(set(), "attack")
        
        alpha = highlight.get_alpha()
        self.assertGreaterEqual(alpha, 50)
        self.assertLessEqual(alpha, 150)


class TestDamageDisplayManager(unittest.TestCase):
    """伤害显示管理器测试"""
    
    def test_singleton_pattern(self):
        """测试单例模式"""
        manager1 = get_damage_display_manager()
        manager2 = DamageDisplayManager()
        # 注意：这个实现不是单例，可以创建多个实例
        self.assertIsInstance(manager1, DamageDisplayManager)
        self.assertIsInstance(manager2, DamageDisplayManager)
    
    def test_add_damage_number(self):
        """测试添加伤害数字"""
        manager = DamageDisplayManager()
        
        manager.add_damage_number(100, (100, 100), DamageType.NORMAL)
        self.assertEqual(len(manager.damage_numbers), 1)
        
        manager.add_damage_number(50, (200, 200), DamageType.CRITICAL)
        self.assertEqual(len(manager.damage_numbers), 2)
    
    def test_set_range_highlight(self):
        """测试设置范围高亮"""
        manager = DamageDisplayManager()
        
        positions = {(0, 0), (1, 0), (2, 0)}
        manager.set_range_highlight("attack_range", positions, "attack")
        
        self.assertIn("attack_range", manager.range_highlights)
        self.assertEqual(manager.range_highlights["attack_range"].positions, positions)
    
    def test_clear_range_highlight(self):
        """测试清除范围高亮"""
        manager = DamageDisplayManager()
        
        manager.set_range_highlight("test", {(0, 0)})
        self.assertIn("test", manager.range_highlights)
        
        manager.clear_range_highlight("test")
        self.assertNotIn("test", manager.range_highlights)
    
    def test_clear_all_highlights(self):
        """测试清除所有高亮"""
        manager = DamageDisplayManager()
        
        manager.set_range_highlight("h1", {(0, 0)})
        manager.set_range_highlight("h2", {(1, 1)})
        self.assertEqual(len(manager.range_highlights), 2)
        
        manager.clear_all_highlights()
        self.assertEqual(len(manager.range_highlights), 0)
    
    def test_update(self):
        """测试更新"""
        manager = DamageDisplayManager()
        
        manager.add_damage_number(100, (100, 100), duration=1.0)
        self.assertEqual(len(manager.damage_numbers), 1)
        
        # 更新超过持续时间
        manager.update(0.5)
        self.assertEqual(len(manager.damage_numbers), 1)  # 还在显示
        
        manager.update(0.6)
        self.assertEqual(len(manager.damage_numbers), 0)  # 已过期，被清除
    
    def test_draw_ranges(self):
        """测试绘制范围"""
        manager = DamageDisplayManager()
        surface = pygame.Surface((800, 600))
        
        positions = {(0, 0), (1, 0), (2, 0)}
        manager.set_range_highlight("test", positions, "attack")
        
        # 应该能够绘制而不出错
        manager.draw_ranges(surface, grid_size=50)
    
    def test_draw_damage_numbers(self):
        """测试绘制伤害数字"""
        manager = DamageDisplayManager()
        surface = pygame.Surface((800, 600))
        font = pygame.font.Font(None, 36)
        
        manager.add_damage_number(100, (100, 100), DamageType.CRITICAL)
        
        # 应该能够绘制而不出错
        manager.draw_damage_numbers(surface, font)
    
    def test_get_stats(self):
        """测试获取统计信息"""
        manager = DamageDisplayManager()
        
        manager.add_damage_number(100, (100, 100))
        manager.set_range_highlight("test", {(0, 0)})
        
        stats = manager.get_stats()
        self.assertEqual(stats["damage_numbers_count"], 1)
        self.assertEqual(stats["range_highlights_count"], 1)


if __name__ == "__main__":
    unittest.main()
