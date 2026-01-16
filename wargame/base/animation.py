"""
动画系统 - 角色动画管理和控制

设计思路：
- AnimationManager: 单例，管理所有角色动画资源的加载和缓存
- AnimationController: 角色动画控制器，负责动画播放、切换和状态管理
- 支持帧动画（图片序列）
- 支持角色专属动画和通用动画的回退
- 提供动画事件回调机制
"""

import pygame
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Callable
from enum import Enum
import json
from ..utils.logger import get_logger

logger = get_logger('System.Animation')


class AnimationType(Enum):
    """动画类型"""
    STAND = "stand"       # 站立/待命
    MOVE = "move"         # 移动
    ATTACK = "attack"     # 攻击
    SKILL = "skill"       # 技能释放
    HURT = "hurt"         # 受伤
    DIE = "die"           # 死亡


class AnimationFrame:
    """动画帧"""
    
    def __init__(self, image: pygame.Surface, duration: float = 0.1):
        """
        Args:
            image: 帧图像
            duration: 帧持续时间（秒）
        """
        self.image = image
        self.duration = duration


class Animation:
    """动画序列"""
    
    def __init__(self, name: str, frames: List[AnimationFrame], loop: bool = False):
        """
        Args:
            name: 动画名称
            frames: 帧列表
            loop: 是否循环播放
        """
        self.name = name
        self.frames = frames
        self.loop = loop
        self.total_duration = sum(f.duration for f in frames)
    
    def get_frame(self, time: float) -> Tuple[pygame.Surface, bool]:
        """
        获取指定时间的帧
        
        Args:
            time: 当前播放时间
        
        Returns:
            (frame_image, is_finished) 元组
        """
        if not self.frames:
            return None, True
        
        # 检查是否播放完毕
        if time >= self.total_duration:
            if self.loop:
                time = time % self.total_duration
            else:
                return self.frames[-1].image, True
        
        # 查找当前帧
        elapsed = 0
        for frame in self.frames:
            elapsed += frame.duration
            if time < elapsed:
                return frame.image, False
        
        return self.frames[-1].image, False


class AnimationManager:
    """动画管理器 - 单例"""
    
    _instance: Optional['AnimationManager'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'AnimationManager':
        """确保单例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化动画管理器"""
        if AnimationManager._initialized:
            return
        
        AnimationManager._initialized = True
        self.animations_cache: Dict[str, Animation] = {}
        self.assets_dir = Path(__file__).parent.parent / "assets"
        self.animations_dir = self.assets_dir / "animations"
        
        # 确保目录存在
        self.animations_dir.mkdir(parents=True, exist_ok=True)
        (self.animations_dir / "common").mkdir(parents=True, exist_ok=True)
        
        logger.info(f"✓ AnimationManager 已初始化，资源目录: {self.animations_dir}")
    
    def get_animation(
        self, 
        character_id: str, 
        animation_type: AnimationType
    ) -> Optional[Animation]:
        """
        获取动画
        
        优先级：
        1. 角色专属动画: animations/<character_id>/<type>.png
        2. 通用动画: animations/common/<type>.png
        
        Args:
            character_id: 角色ID
            animation_type: 动画类型
        
        Returns:
            Animation 对象或 None
        """
        cache_key = f"{character_id}_{animation_type.value}"
        
        if cache_key in self.animations_cache:
            return self.animations_cache[cache_key]
        
        # 尝试加载角色专属动画
        anim_path = self._get_animation_path(character_id, animation_type)
        if anim_path and anim_path.exists():
            anim = self._load_animation(anim_path, animation_type)
            if anim:
                self.animations_cache[cache_key] = anim
                logger.debug(f"✓ 已加载专属动画: {character_id}/{animation_type.value}")
                return anim
        
        # 尝试加载通用动画
        fallback_path = self.animations_dir / "common" / f"{animation_type.value}.png"
        if fallback_path.exists():
            anim = self._load_animation(fallback_path, animation_type)
            if anim:
                self.animations_cache[cache_key] = anim
                logger.debug(f"✓ 已加载通用动画: {animation_type.value}")
                return anim
        
        logger.warning(f"⚠ 动画不存在: {character_id}/{animation_type.value}")
        return None
    
    def _get_animation_path(self, character_id: str, animation_type: AnimationType) -> Optional[Path]:
        """获取动画文件路径"""
        path = self.animations_dir / str(character_id) / f"{animation_type.value}.png"
        return path if path.exists() else None
    
    def _load_animation(self, image_path: Path, animation_type: AnimationType) -> Optional[Animation]:
        """
        加载动画
        
        从PNG文件加载，支持以下格式：
        1. 单帧图像：返回包含单帧的动画
        2. 多帧序列（假设按行排列）：需要metadata.json指定帧数和时长
        
        Args:
            image_path: 图像文件路径
            animation_type: 动画类型
        
        Returns:
            Animation 对象或 None
        """
        try:
            image = pygame.image.load(str(image_path))
            
            # 检查是否有元数据文件
            metadata_path = image_path.parent / f"{image_path.stem}.json"
            
            if metadata_path.exists():
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                frames = self._load_frames_from_metadata(image, metadata, animation_type)
            else:
                # 默认为单帧动画
                frames = [AnimationFrame(image, duration=0.1)]
            
            # 某些动画类型默认循环
            loop = animation_type in [AnimationType.STAND, AnimationType.MOVE]
            
            return Animation(
                name=f"{animation_type.value}",
                frames=frames,
                loop=loop
            )
        
        except Exception as e:
            logger.error(f"✗ 加载动画失败 {image_path}: {e}")
            return None
    
    def _load_frames_from_metadata(
        self, 
        image: pygame.Surface, 
        metadata: dict, 
        animation_type: AnimationType
    ) -> List[AnimationFrame]:
        """
        从元数据加载帧
        
        metadata 格式:
        {
            "frame_count": 4,
            "frame_durations": [0.1, 0.2, 0.1, 0.15],  # 可选，默认都是0.1
            "rows": 1,  # 帧的排列方式
            "cols": 4
        }
        """
        frame_count = metadata.get("frame_count", 1)
        durations = metadata.get("frame_durations", [0.1] * frame_count)
        rows = metadata.get("rows", 1)
        cols = metadata.get("cols", frame_count)
        
        frame_width = image.get_width() // cols
        frame_height = image.get_height() // rows
        
        frames = []
        for i in range(frame_count):
            row = i // cols
            col = i % cols
            
            rect = pygame.Rect(
                col * frame_width,
                row * frame_height,
                frame_width,
                frame_height
            )
            
            frame_surface = image.subsurface(rect).copy()
            duration = durations[i] if i < len(durations) else 0.1
            
            frames.append(AnimationFrame(frame_surface, duration))
        
        return frames
    
    def clear_cache(self) -> None:
        """清空动画缓存"""
        self.animations_cache.clear()
        logger.info("✓ 动画缓存已清空")


class AnimationController:
    """角色动画控制器"""
    
    def __init__(self, character_id: str):
        """
        初始化动画控制器
        
        Args:
            character_id: 角色ID
        """
        self.character_id = character_id
        self.manager = AnimationManager()
        
        self.current_animation: Optional[Animation] = None
        self.current_animation_type: Optional[AnimationType] = None
        self.current_time: float = 0.0
        self.is_playing: bool = False
        self.paused: bool = False
        
        # 事件回调
        self.on_frame_changed: Optional[Callable[[pygame.Surface], None]] = None
        self.on_animation_finished: Optional[Callable[[], None]] = None
        
        logger.debug(f"✓ 创建动画控制器: {character_id}")
    
    def play(
        self, 
        animation_type: AnimationType, 
        force: bool = False
    ) -> bool:
        """
        播放动画
        
        Args:
            animation_type: 动画类型
            force: 是否强制中断当前动画
        
        Returns:
            是否成功播放
        """
        # 如果已经在播放这个动画且不强制，则跳过
        if self.current_animation_type == animation_type and not force:
            return True
        
        # 获取动画
        animation = self.manager.get_animation(self.character_id, animation_type)
        if animation is None:
            logger.warning(f"⚠ 无法播放动画: {animation_type.value}")
            return False
        
        # 切换动画
        self.current_animation = animation
        self.current_animation_type = animation_type
        self.current_time = 0.0
        self.is_playing = True
        self.paused = False
        
        # 触发帧变更事件
        if self.on_frame_changed and animation.frames:
            frame_image, _ = animation.get_frame(0)
            self.on_frame_changed(frame_image)
        
        logger.debug(f"▶ 播放动画: {animation_type.value}")
        return True
    
    def stop(self) -> None:
        """停止播放动画"""
        self.is_playing = False
        self.paused = False
        self.current_time = 0.0
    
    def pause(self) -> None:
        """暂停播放"""
        if self.is_playing:
            self.paused = True
    
    def resume(self) -> None:
        """恢复播放"""
        if self.is_playing:
            self.paused = False
    
    def update(self, dt: float) -> None:
        """
        更新动画
        
        Args:
            dt: 时间增量（秒）
        """
        if not self.is_playing or self.paused or self.current_animation is None:
            return
        
        self.current_time += dt
        
        # 获取当前帧
        frame_image, is_finished = self.current_animation.get_frame(self.current_time)
        
        # 触发帧变更事件
        if self.on_frame_changed and frame_image:
            self.on_frame_changed(frame_image)
        
        # 检查动画是否完成
        if is_finished:
            if not self.current_animation.loop:
                self.is_playing = False
                if self.on_animation_finished:
                    self.on_animation_finished()
    
    def get_current_frame(self) -> Optional[pygame.Surface]:
        """获取当前帧图像"""
        if self.current_animation is None:
            return None
        
        frame_image, _ = self.current_animation.get_frame(self.current_time)
        return frame_image
    
    def get_state(self) -> Dict:
        """获取控制器状态"""
        return {
            "character_id": self.character_id,
            "current_animation": self.current_animation_type.value if self.current_animation_type else None,
            "is_playing": self.is_playing,
            "paused": self.paused,
            "current_time": self.current_time,
        }


def get_animation_manager() -> AnimationManager:
    """获取全局AnimationManager单例"""
    return AnimationManager()
