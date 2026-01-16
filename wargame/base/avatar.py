"""
头像系统 - 角色头像管理和加载

设计思路：
- AvatarManager: 单例，管理所有角色头像的加载、缓存和管理
- 支持多皮肤，可扩展为不同的头像
- 支持缓存以减少重复IO
- 支持从配置文件加载头像映射
"""

import pygame
import os
import json
from pathlib import Path
from typing import Dict, Optional, Tuple, List
from ..utils.logger import get_logger

logger = get_logger('System.Avatar')


class AvatarManager:
    """头像管理器 - 单例"""
    
    _instance: Optional['AvatarManager'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'AvatarManager':
        """确保单例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化头像管理器"""
        if AvatarManager._initialized:
            return
        
        AvatarManager._initialized = True
        self.avatar_cache: Dict[str, pygame.Surface] = {}
        self.assets_dir = Path(__file__).parent.parent / "assets"
        self.avatars_dir = self.assets_dir / "avatars"
        
        # 确保目录存在
        self.avatars_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载配置文件
        self.config: Dict = {}
        self.avatar_config_path = self.assets_dir / "avatar_config.json"
        self._load_config()
        
        logger.info(f"✓ AvatarManager 已初始化，资源目录: {self.avatars_dir}")
    
    def _load_config(self) -> None:
        """加载头像配置文件"""
        if not self.avatar_config_path.exists():
            logger.warning(f"⚠ 头像配置文件不存在: {self.avatar_config_path}")
            return
        
        try:
            with open(self.avatar_config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.config = data.get('avatars', {})
                logger.info(f"✓ 已加载头像配置，包含 {len(self.config)} 个角色")
        except Exception as e:
            logger.error(f"✗ 加载头像配置失败: {e}")
    
    def _save_config(self) -> None:
        """保存头像配置文件"""
        try:
            data = {
                "version": "1.0",
                "description": "角色头像配置文件 - 映射角色ID和皮肤到头像资源文件",
                "avatars": self.config
            }
            with open(self.avatar_config_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"✓ 已保存头像配置")
        except Exception as e:
            logger.error(f"✗ 保存头像配置失败: {e}")
    
    def register_avatar(self, character_id: str, name: str, skin: str, filename: str) -> None:
        """
        注册角色头像
        
        Args:
            character_id: 角色ID
            name: 角色名称
            skin: 皮肤名称（如 "default"）
            filename: 头像文件名
        """
        character_id_str = str(character_id)
        
        if character_id_str not in self.config:
            self.config[character_id_str] = {
                "name": name,
                "skins": {}
            }
        
        self.config[character_id_str]["skins"][skin] = filename
        self._save_config()
        
        # 清除相关缓存
        cache_keys = [k for k in self.avatar_cache.keys() if k.startswith(f"{character_id_str}_")]
        for key in cache_keys:
            del self.avatar_cache[key]
        
        logger.info(f"✓ 已注册头像: {character_id}-{skin} -> {filename}")
    
    def get_avatar(
        self, 
        character_id: str, 
        skin: str = "default",
        size: Optional[Tuple[int, int]] = None
    ) -> Optional[pygame.Surface]:
        """
        获取角色头像
        
        Args:
            character_id: 角色ID
            skin: 皮肤名称，默认为 "default"
            size: 目标尺寸 (width, height)，如为None则返回原始尺寸
        
        Returns:
            pygame.Surface 或 None
        """
        # 构建缓存key
        cache_key = f"{character_id}_{skin}"
        if size:
            cache_key += f"_{size[0]}x{size[1]}"
        
        # 检查缓存
        if cache_key in self.avatar_cache:
            return self.avatar_cache[cache_key]
        
        # 从配置文件获取文件名
        character_id_str = str(character_id)
        filename = self._get_avatar_filename(character_id_str, skin)
        
        if not filename:
            logger.warning(f"⚠ 配置中未找到头像: {character_id} (皮肤: {skin})")
            fallback = self._get_fallback_avatar(size)
            # 缓存备用头像
            self.avatar_cache[cache_key] = fallback
            return fallback
        
        # 构建完整路径
        avatar_path = self.avatars_dir / filename
        
        if not avatar_path.exists():
            logger.warning(f"⚠ 头像文件不存在: {avatar_path}")
            fallback = self._get_fallback_avatar(size)
            self.avatar_cache[cache_key] = fallback
            return fallback
        
        try:
            # 加载头像
            avatar = pygame.image.load(str(avatar_path))
            
            # 缩放到目标尺寸
            if size:
                avatar = pygame.transform.scale(avatar, size)
            
            # 缓存
            self.avatar_cache[cache_key] = avatar
            logger.debug(f"✓ 已加载头像: {character_id}/{skin}")
            
            return avatar
        except Exception as e:
            logger.error(f"✗ 加载头像失败 {character_id}: {e}")
            fallback = self._get_fallback_avatar(size)
            self.avatar_cache[cache_key] = fallback
            return fallback
    
    def _get_avatar_filename(self, character_id: str, skin: str) -> Optional[str]:
        """
        从配置获取头像文件名
        
        优先级：
        1. 指定皮肤的文件
        2. 默认皮肤的文件
        3. 返回None
        """
        if character_id not in self.config:
            return None
        
        skins = self.config[character_id].get("skins", {})
        
        # 尝试获取指定皮肤
        if skin in skins:
            return skins[skin]
        
        # 尝试获取默认皮肤
        if "default" in skins:
            logger.debug(f"皮肤 {skin} 不存在，使用默认皮肤")
            return skins["default"]
        
        return None
    
    def _get_fallback_avatar(self, size: Optional[Tuple[int, int]] = None) -> pygame.Surface:
        """
        获取备用头像（占位符）
        
        返回一个纯色矩形作为占位符
        """
        if size is None:
            size = (80, 80)
        
        fallback = pygame.Surface(size)
        fallback.fill((128, 128, 128))  # 灰色
        
        return fallback
    
    def preload_avatars(self, character_ids: List[str]) -> None:
        """
        预加载一组角色的头像
        
        Args:
            character_ids: 角色ID列表
        """
        for char_id in character_ids:
            avatar = self.get_avatar(char_id)
            logger.debug(f"✓ 预加载头像: {char_id}")
    
    def get_all_avatars_config(self) -> Dict:
        """获取所有头像配置"""
        return self.config.copy()
    
    def clear_cache(self) -> None:
        """清空头像缓存"""
        self.avatar_cache.clear()
        logger.info("✓ 头像缓存已清空")
    
    def get_cache_info(self) -> Dict[str, int]:
        """获取缓存信息"""
        return {
            "cached_avatars": len(self.avatar_cache),
            "cache_size_mb": sum(
                av.get_size()[0] * av.get_size()[1] * 4 / (1024 * 1024)
                for av in self.avatar_cache.values()
            )
        }


def get_avatar_manager() -> AvatarManager:
    """获取全局AvatarManager单例"""
    return AvatarManager()
