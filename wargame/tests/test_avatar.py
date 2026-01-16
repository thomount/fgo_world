"""
头像系统单元测试
"""

import unittest
import pygame
from pathlib import Path
from wargame.base.avatar import AvatarManager, get_avatar_manager


class TestAvatarManager(unittest.TestCase):
    """头像管理器测试"""
    
    def test_singleton_pattern(self):
        """测试单例模式"""
        manager1 = get_avatar_manager()
        manager2 = AvatarManager()
        self.assertIs(manager1, manager2)
    
    def test_avatars_dir_exists(self):
        """测试资源目录存在"""
        manager = get_avatar_manager()
        self.assertTrue(manager.avatars_dir.exists())
    
    def test_get_nonexistent_avatar(self):
        """测试获取不存在的头像返回备用头像"""
        manager = get_avatar_manager()
        fallback = manager.get_avatar("nonexistent_character")
        
        # 应该返回备用头像（灰色矩形）
        self.assertIsNotNone(fallback)
        self.assertIsInstance(fallback, pygame.Surface)
        self.assertEqual(fallback.get_size(), (80, 80))
    
    def test_avatar_caching(self):
        """测试头像缓存"""
        manager = get_avatar_manager()
        manager.clear_cache()
        
        # 获取两次同一个头像
        avatar1 = manager.get_avatar("test_char")
        avatar2 = manager.get_avatar("test_char")
        
        # 应该是同一个对象（缓存命中）
        self.assertIs(avatar1, avatar2)
    
    def test_avatar_resizing(self):
        """测试头像缩放"""
        manager = get_avatar_manager()
        
        avatar_normal = manager.get_avatar("test_char")
        avatar_large = manager.get_avatar("test_char", size=(160, 160))
        avatar_small = manager.get_avatar("test_char", size=(40, 40))
        
        # 检查尺寸
        self.assertEqual(avatar_normal.get_size(), (80, 80))
        self.assertEqual(avatar_large.get_size(), (160, 160))
        self.assertEqual(avatar_small.get_size(), (40, 40))
    
    def test_get_cache_info(self):
        """测试获取缓存信息"""
        manager = get_avatar_manager()
        manager.clear_cache()
        
        # 加载几个头像
        manager.get_avatar("char1")
        manager.get_avatar("char2")
        
        info = manager.get_cache_info()
        self.assertGreaterEqual(info["cached_avatars"], 2)
        self.assertGreaterEqual(info["cache_size_mb"], 0)


if __name__ == "__main__":
    unittest.main()
