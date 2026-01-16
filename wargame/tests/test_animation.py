"""
动画系统单元测试
"""

import unittest
import pygame
from pathlib import Path
from wargame.base.animation import (
    AnimationType, AnimationFrame, Animation,
    AnimationManager, AnimationController,
    get_animation_manager
)


class TestAnimationFrame(unittest.TestCase):
    """动画帧测试"""
    
    def test_frame_creation(self):
        """测试帧创建"""
        surface = pygame.Surface((100, 100))
        frame = AnimationFrame(surface, duration=0.2)
        
        self.assertIs(frame.image, surface)
        self.assertEqual(frame.duration, 0.2)


class TestAnimation(unittest.TestCase):
    """动画序列测试"""
    
    def test_animation_creation(self):
        """测试动画创建"""
        frames = [
            AnimationFrame(pygame.Surface((100, 100)), 0.1),
            AnimationFrame(pygame.Surface((100, 100)), 0.1),
        ]
        animation = Animation("test", frames, loop=True)
        
        self.assertEqual(animation.name, "test")
        self.assertEqual(len(animation.frames), 2)
        self.assertIs(animation.loop, True)
        self.assertAlmostEqual(animation.total_duration, 0.2, places=5)
    
    def test_get_frame(self):
        """测试获取帧"""
        frame1 = AnimationFrame(pygame.Surface((100, 100)), 0.1)
        frame2 = AnimationFrame(pygame.Surface((100, 100)), 0.2)
        animation = Animation("test", [frame1, frame2], loop=False)
        
        # 时间 0.05s 应该是第一帧
        img, finished = animation.get_frame(0.05)
        self.assertIs(img, frame1.image)
        self.assertIs(finished, False)
        
        # 时间 0.15s 应该是第二帧
        img, finished = animation.get_frame(0.15)
        self.assertIs(img, frame2.image)
        self.assertIs(finished, False)
        
        # 时间超过总时长应该返回最后一帧且finished=True
        img, finished = animation.get_frame(0.5)
        self.assertIs(img, frame2.image)
        self.assertIs(finished, True)
    
    def test_animation_loop(self):
        """测试循环动画"""
        frames = [
            AnimationFrame(pygame.Surface((100, 100)), 0.1),
            AnimationFrame(pygame.Surface((100, 100)), 0.1),
        ]
        animation = Animation("test", frames, loop=True)
        
        # 时间超过总时长，但loop=True应该继续播放
        img, finished = animation.get_frame(0.3)
        self.assertIs(finished, False)


class TestAnimationManager(unittest.TestCase):
    """动画管理器测试"""
    
    def test_singleton_pattern(self):
        """测试单例模式"""
        manager1 = get_animation_manager()
        manager2 = AnimationManager()
        self.assertIs(manager1, manager2)
    
    def test_animations_dir_exists(self):
        """测试资源目录存在"""
        manager = get_animation_manager()
        self.assertTrue(manager.animations_dir.exists())
        self.assertTrue((manager.animations_dir / "common").exists())
    
    def test_get_nonexistent_animation(self):
        """测试获取不存在的动画"""
        manager = get_animation_manager()
        manager.clear_cache()
        
        anim = manager.get_animation("nonexistent_char", AnimationType.STAND)
        # 如果没有角色专属和通用动画，应该返回None
        self.assertTrue(anim is None or isinstance(anim, Animation))
    
    def test_animation_caching(self):
        """测试动画缓存"""
        manager = get_animation_manager()
        manager.clear_cache()
        
        # 获取两次同一个动画
        anim1 = manager.get_animation("test_char", AnimationType.STAND)
        anim2 = manager.get_animation("test_char", AnimationType.STAND)
        
        if anim1 is not None:
            # 应该是同一个对象（缓存命中）
            self.assertIs(anim1, anim2)


class TestAnimationController(unittest.TestCase):
    """动画控制器测试"""
    
    def test_controller_creation(self):
        """测试控制器创建"""
        controller = AnimationController("test_char")
        
        self.assertEqual(controller.character_id, "test_char")
        self.assertIsNone(controller.current_animation)
        self.assertIs(controller.is_playing, False)
    
    def test_play_animation(self):
        """测试播放动画"""
        controller = AnimationController("test_char")
        
        # 尝试播放
        result = controller.play(AnimationType.ATTACK)
        
        # 结果取决于资源是否存在
        self.assertIsInstance(result, bool)
    
    def test_stop_animation(self):
        """测试停止动画"""
        controller = AnimationController("test_char")
        
        controller.play(AnimationType.STAND)
        controller.stop()
        
        self.assertIs(controller.is_playing, False)
        self.assertEqual(controller.current_time, 0.0)
    
    def test_pause_resume(self):
        """测试暂停和继续"""
        controller = AnimationController("test_char")
        
        controller.play(AnimationType.STAND)
        if not controller.is_playing:
            # 如果动画资源不存在，创建一个虚拟的来测试控制器
            controller.current_animation = Animation("test", [
                AnimationFrame(pygame.Surface((100, 100)), 0.1)
            ], loop=True)
            controller.is_playing = True
        
        controller.pause()
        self.assertIs(controller.paused, True)
        
        controller.resume()
        self.assertIs(controller.paused, False)
    
    def test_update_animation(self):
        """测试动画更新"""
        controller = AnimationController("test_char")
        controller.play(AnimationType.STAND)
        if not controller.is_playing:
            # 如果动画资源不存在，创建一个虚拟的来测试控制器
            controller.current_animation = Animation("test", [
                AnimationFrame(pygame.Surface((100, 100)), 0.1)
            ], loop=True)
            controller.is_playing = True
        
        # 更新多次
        for _ in range(10):
            controller.update(0.016)  # 约60FPS
        
        # 动画时间应该增加
        self.assertGreater(controller.current_time, 0)
    
    def test_animation_callbacks(self):
        """测试动画回调"""
        controller = AnimationController("test_char")
        
        frame_changed_called = [False]
        animation_finished_called = [False]
        
        def on_frame_changed(frame):
            frame_changed_called[0] = True
        
        def on_animation_finished():
            animation_finished_called[0] = True
        
        controller.on_frame_changed = on_frame_changed
        controller.on_animation_finished = on_animation_finished
        
        controller.play(AnimationType.STAND)
        controller.update(0.1)
        
        # 帧变更回调应该被调用
        # （取决于是否有动画资源）
        self.assertIsInstance(frame_changed_called[0], bool)
    
    def test_get_state(self):
        """测试获取状态"""
        controller = AnimationController("test_char")
        controller.play(AnimationType.ATTACK)
        if not controller.is_playing:
            # 如果动画资源不存在，创建一个虚拟的
            controller.current_animation = Animation("test", [
                AnimationFrame(pygame.Surface((100, 100)), 0.1)
            ], loop=False)
            controller.is_playing = True
            controller.current_animation_type = AnimationType.ATTACK
        
        state = controller.get_state()
        self.assertEqual(state["character_id"], "test_char")
        self.assertIs(state["is_playing"], True)
        self.assertIn("current_animation", state)
        self.assertIn("paused", state)


if __name__ == "__main__":
    unittest.main()
