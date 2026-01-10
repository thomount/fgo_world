"""
国际化支持 - 多语言系统
"""

import json
import os
from typing import Dict, Optional

# 当前语言
_current_language = 'zh_CN'

# 翻译缓存
_translations: Dict[str, Dict[str, str]] = {}

# 语言文件路径
_locales_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'locales')


def set_language(language: str) -> None:
    """
    设置当前语言
    
    Args:
        language: 语言代码，如 'zh_CN', 'en_US'
    """
    global _current_language
    _current_language = language
    _load_translations(language)


def get_language() -> str:
    """
    获取当前语言
    
    Returns:
        当前语言代码
    """
    return _current_language


def _load_translations(language: str) -> None:
    """
    加载语言文件
    
    Args:
        language: 语言代码
    """
    global _translations
    
    if language in _translations:
        return
    
    locale_file = os.path.join(_locales_dir, f'{language}.json')
    
    if os.path.exists(locale_file):
        try:
            with open(locale_file, 'r', encoding='utf-8') as f:
                _translations[language] = json.load(f)
        except Exception as e:
            print(f"Warning: Failed to load language file {locale_file}: {e}")
            _translations[language] = {}
    else:
        _translations[language] = {}


def tr(key: str, **kwargs) -> str:
    """
    翻译函数 - 根据key获取对应语言的文本
    
    Args:
        key: 翻译键
        **kwargs: 格式化参数
    
    Returns:
        翻译后的文本，如果没有找到翻译则返回key本身
    """
    # 确保翻译已加载
    if _current_language not in _translations:
        _load_translations(_current_language)
    
    # 获取翻译
    translation = _translations.get(_current_language, {}).get(key, key)
    
    # 格式化参数
    if kwargs:
        try:
            translation = translation.format(**kwargs)
        except Exception:
            pass
    
    return translation


# 初始化默认语言
_load_translations(_current_language)
