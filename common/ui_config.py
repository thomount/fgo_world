"""
UI配置模块
解决matplotlib中文显示问题和其他UI相关配置
"""

import matplotlib.pyplot as plt
import platform


def setup_matplotlib_chinese():
    """
    配置matplotlib以正确显示中文
    自动检测操作系统并设置合适的中文字体
    """
    system = platform.system()
    
    if system == 'Windows':
        # Windows系统使用微软雅黑
        plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
    elif system == 'Darwin':  # macOS
        # macOS使用苹方或黑体
        plt.rcParams['font.sans-serif'] = ['PingFang SC', 'STHeiti', 'Arial Unicode MS']
    else:  # Linux
        # Linux尝试使用常见中文字体
        plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'Noto Sans CJK SC', 'Droid Sans Fallback', 'Arial Unicode MS']
    
    # 解决负号显示问题
    plt.rcParams['axes.unicode_minus'] = False
    
    # 设置默认字体大小
    plt.rcParams['font.size'] = 10
    
    # 设置图形样式
    plt.rcParams['figure.facecolor'] = 'white'
    plt.rcParams['axes.facecolor'] = 'white'
    
    return True
