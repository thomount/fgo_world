#!/usr/bin/env python
"""
FGO战棋 - 头像编辑工具启动脚本

使用方式：
    python start_avatar_editor.py
"""

import sys
from pathlib import Path

# 添加项目根目录到sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 尝试导入和启动编辑工具
try:
    from wargame.tools.avatar_editor import main
    
    print("=" * 60)
    print("FGO战棋 - 头像编辑工具 v1.0")
    print("=" * 60)
    print()
    print("功能:")
    print("  ✓ 导入图片")
    print("  ✓ 实时预览")
    print("  ✓ 矩形裁剪")
    print("  ✓ 自动保存")
    print("  ✓ 配置更新")
    print()
    print("操作说明:")
    print("  1. 点击 \"导入图片\" 选择要编辑的图片")
    print("  2. 在预览区中拖动鼠标选择裁剪区域")
    print("  3. 点击 \"裁剪选区\" 执行裁剪")
    print("  4. 填写角色ID、名称和皮肤名称")
    print("  5. 点击 \"保存头像\" 完成保存")
    print()
    print("启动编辑工具...")
    print()
    
    main()
    
except ImportError as e:
    print(f"✗ 导入失败: {e}")
    print()
    print("依赖检查:")
    print("  - tkinter (Python内置)")
    print("  - PIL/Pillow")
    print()
    print("解决方案:")
    print("  pip install Pillow")
    sys.exit(1)

except Exception as e:
    print(f"✗ 启动失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
