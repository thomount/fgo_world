"""
字体管理器 - 处理中文字体兼容性
"""

import pygame
import platform
import os
import shutil
from typing import Dict, Optional


class FontManager:
    """字体管理器，自动检测并加载中文字体"""
    
    def __init__(self):
        """初始化字体管理器"""
        pygame.font.init()
        self._fonts: Dict[tuple, pygame.font.Font] = {}
        self._default_font_path = self._get_default_chinese_font()
    
    def _get_default_chinese_font(self) -> Optional[str]:
        """
        根据操作系统获取默认中文字体路径
        
        Returns:
            字体文件路径，如果没有找到则返回None
        """
        system = platform.system()
        
        if system == 'Windows':
            # Windows系统字体路径
            font_paths = [
                r'C:\Windows\Fonts\msyh.ttc',  # 微软雅黑
                r'C:\Windows\Fonts\simhei.ttf',  # 黑体
                r'C:\Windows\Fonts\simsun.ttc',  # 宋体
            ]
        elif system == 'Darwin':  # macOS
            # macOS系统字体路径
            font_paths = [
                '/System/Library/Fonts/PingFang.ttc',  # 苹方
                '/System/Library/Fonts/STHeiti Light.ttc',  # 黑体
            ]
        else:  # Linux
            # Linux系统字体路径
            font_paths = [
                '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
                '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
            ]
        
        # 查找存在的字体文件
        for font_path in font_paths:
            if os.path.exists(font_path):
                # 为pygame_gui准备字体副本
                self._prepare_font_for_pygame_gui(font_path)
                return font_path
        
        return None
    
    def _prepare_font_for_pygame_gui(self, font_path: str) -> None:
        """
        为pygame_gui准备字体文件
        
        Args:
            font_path: 系统字体路径
        """
        # 在assets目录创建字体文件链接或复制
        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets')
        if not os.path.exists(assets_dir):
            os.makedirs(assets_dir)
        
        # 目标字体文件名
        target_font = os.path.join(assets_dir, 'msyh.ttc')
        
        # 如果目标字体不存在，创建符号链接或复制
        if not os.path.exists(target_font):
            try:
                # Windows上创建符号链接可能需要管理员权限，所以直接复制
                shutil.copy2(font_path, target_font)
                print(f"已复制字体文件到: {target_font}")
            except Exception as e:
                print(f"字体文件准备失败: {e}")
    
    def get_font(self, size: int, bold: bool = False) -> pygame.font.Font:
        """
        获取指定大小和样式的字体
        
        Args:
            size: 字体大小
            bold: 是否加粗
        
        Returns:
            pygame.font.Font对象
        """
        key = (size, bold)
        
        if key not in self._fonts:
            if self._default_font_path:
                try:
                    font = pygame.font.Font(self._default_font_path, size)
                    if bold:
                        font.set_bold(True)
                    self._fonts[key] = font
                except Exception as e:
                    print(f"Warning: Failed to load font {self._default_font_path}: {e}")
                    self._fonts[key] = pygame.font.SysFont('Arial', size, bold=bold)
            else:
                # 如果没有找到中文字体，尝试使用系统字体
                font_names = ['Microsoft YaHei', 'SimHei', 'PingFang SC', 'STHeiti', 
                             'WenQuanYi Micro Hei', 'Arial Unicode MS']
                self._fonts[key] = pygame.font.SysFont(font_names, size, bold=bold)
        
        return self._fonts[key]
    
    def render_text(self, text: str, size: int, color: tuple, 
                   bold: bool = False, antialias: bool = True) -> pygame.Surface:
        """
        渲染文本到Surface
        
        Args:
            text: 要渲染的文本
            size: 字体大小
            color: 文本颜色 (R, G, B)
            bold: 是否加粗
            antialias: 是否抗锯齿
        
        Returns:
            渲染后的Surface
        """
        font = self.get_font(size, bold)
        return font.render(text, antialias, color)


# 全局字体管理器实例
_font_manager: Optional[FontManager] = None


def get_font_manager() -> FontManager:
    """获取全局字体管理器实例"""
    global _font_manager
    if _font_manager is None:
        _font_manager = FontManager()
    return _font_manager
