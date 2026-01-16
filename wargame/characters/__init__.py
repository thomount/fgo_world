"""
角色定义模块 - 存放具体角色实现

角色文件命名规范: {id}_{rarity}_{name}.py
例如：001_SSR_altria.py

使用CharacterLoader自动扫描和加载所有角色
"""

from .character_loader import get_character_loader, CharacterLoader, CharacterInfo

# 获取角色加载器单例并自动加载所有角色
_loader = get_character_loader()

# 导出主要接口
__all__ = [
    'get_character_loader',
    'CharacterLoader', 
    'CharacterInfo'
]
