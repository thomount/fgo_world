"""
角色定义模块 - 存放具体角色实现

角色文件命名规范: {id}_{rare}_{name}.py
但Python模块导入不支持数字开头，所以使用动态导入
"""

import importlib.util
import sys
from pathlib import Path

# 动态导入角色模块
_module_dir = Path(__file__).parent

def _load_character_module(filename, class_name):
    """动态加载角色模块"""
    module_path = _module_dir / filename
    if not module_path.exists():
        return None
    
    spec = importlib.util.spec_from_file_location(f"wargame.characters.{filename[:-3]}", module_path)
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return getattr(module, class_name, None)
    return None

# 导入所有角色
Altria = _load_character_module("001_SSR_altria.py", "Altria")
Swordsman = _load_character_module("006_SR_swordsman.py", "Swordsman")
Ranger = _load_character_module("007_SR_ranger.py", "Ranger")
Beastmaster = _load_character_module("008_SR_beastmaster.py", "Beastmaster")
Lancer = _load_character_module("009_SR_lancer.py", "Lancer")
Paladin = _load_character_module("010_SR_paladin.py", "Paladin")
Ninja = _load_character_module("011_SR_ninja.py", "Ninja")
Demon = _load_character_module("012_SR_demon.py", "Demon")
Priest = _load_character_module("013_SR_priest.py", "Priest")

__all__ = ['Altria', 'Swordsman', 'Ranger', 'Beastmaster', 'Lancer', 'Paladin', 'Ninja', 'Demon', 'Priest']
