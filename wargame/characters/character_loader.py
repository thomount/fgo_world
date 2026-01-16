"""
角色加载器 - 自动扫描和加载角色模块

设计思路：
- 支持配置多个扫描目录
- 自动发现符合命名规范的角色文件
- 提供查询API供其他模块使用
- 单例模式确保全局唯一实例
"""

import importlib.util
import sys
import re
from pathlib import Path
from typing import Dict, List, Optional, Type, Set
from ..utils.logger import get_logger
from ..base.character import Character

logger = get_logger('System.CharacterLoader')


class CharacterInfo:
    """角色信息"""
    
    def __init__(self, id: str, rarity: str, name: str, class_type: Type[Character], file_path: Path):
        self.id = id
        self.rarity = rarity
        self.name = name
        self.class_type = class_type
        self.file_path = file_path
    
    def __repr__(self) -> str:
        return f"CharacterInfo(id={self.id}, rarity={self.rarity}, name={self.name})"


class CharacterLoader:
    """角色加载器 - 单例"""
    
    _instance: Optional['CharacterLoader'] = None
    _initialized: bool = False
    
    # 文件命名规范：{id}_{rarity}_{name}.py
    # 例如：001_SSR_altria.py
    FILE_PATTERN = re.compile(r'^(\d+)_([A-Z]+)_(\w+)\.py$')
    
    def __new__(cls) -> 'CharacterLoader':
        """确保单例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化角色加载器"""
        if CharacterLoader._initialized:
            return
        
        CharacterLoader._initialized = True
        
        # 角色存储：id -> CharacterInfo
        self.characters: Dict[str, CharacterInfo] = {}
        
        # 名称索引：name -> CharacterInfo
        self.name_index: Dict[str, CharacterInfo] = {}
        
        # 稀有度索引：rarity -> List[CharacterInfo]
        self.rarity_index: Dict[str, List[CharacterInfo]] = {}
        
        # 扫描目录列表
        self.scan_paths: List[Path] = []
        
        # 默认扫描当前目录
        self._add_default_scan_paths()
        
        logger.info("✓ CharacterLoader 已初始化")
    
    def _add_default_scan_paths(self) -> None:
        """添加默认扫描路径"""
        # 默认扫描 wargame/characters 目录
        default_path = Path(__file__).parent
        self.add_scan_path(default_path)
    
    def add_scan_path(self, path: Path | str) -> None:
        """
        添加扫描路径
        
        Args:
            path: 要扫描的目录路径
        """
        path = Path(path)
        if not path.exists():
            logger.warning(f"⚠ 扫描路径不存在: {path}")
            return
        
        if not path.is_dir():
            logger.warning(f"⚠ 扫描路径不是目录: {path}")
            return
        
        if path not in self.scan_paths:
            self.scan_paths.append(path)
            logger.info(f"✓ 添加扫描路径: {path}")
    
    def load_all(self) -> None:
        """扫描并加载所有角色"""
        logger.info("=" * 60)
        logger.info("开始扫描和加载角色")
        
        loaded_count = 0
        for scan_path in self.scan_paths:
            count = self._scan_directory(scan_path)
            loaded_count += count
        
        logger.info(f"✓ 总计加载 {loaded_count} 个角色")
        logger.info(f"  - 按ID索引: {len(self.characters)} 个")
        logger.info(f"  - 按名称索引: {len(self.name_index)} 个")
        logger.info(f"  - 稀有度分类: {list(self.rarity_index.keys())}")
        logger.info("=" * 60)
    
    def _scan_directory(self, directory: Path) -> int:
        """
        扫描目录并加载角色
        
        Args:
            directory: 要扫描的目录
            
        Returns:
            加载的角色数量
        """
        logger.info(f"扫描目录: {directory}")
        loaded_count = 0
        
        # 遍历目录中的所有.py文件
        for file_path in directory.glob("*.py"):
            # 跳过__init__.py和非角色文件
            if file_path.name.startswith('_'):
                continue
            
            # 检查文件名是否符合命名规范
            match = self.FILE_PATTERN.match(file_path.name)
            if not match:
                logger.debug(f"跳过不符合规范的文件: {file_path.name}")
                continue
            
            # 解析文件名
            char_id, rarity, class_name = match.groups()
            
            # 加载角色类
            char_class = self._load_character_class(file_path, class_name)
            if char_class:
                # 创建角色信息
                info = CharacterInfo(
                    id=char_id,
                    rarity=rarity,
                    name=class_name,
                    class_type=char_class,
                    file_path=file_path
                )
                
                # 存储到索引
                self.characters[char_id] = info
                self.name_index[class_name.lower()] = info
                
                # 更新稀有度索引
                if rarity not in self.rarity_index:
                    self.rarity_index[rarity] = []
                self.rarity_index[rarity].append(info)
                
                loaded_count += 1
                logger.info(f"✓ 加载角色: {char_id}_{rarity}_{class_name}")
        
        return loaded_count
    
    def _load_character_class(self, file_path: Path, class_name: str) -> Optional[Type[Character]]:
        """
        动态加载角色类
        
        Args:
            file_path: 角色文件路径
            class_name: 角色类名
            
        Returns:
            角色类型，失败返回None
        """
        try:
            # 创建模块规格
            module_name = f"wargame.characters.{file_path.stem}"
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            
            if not spec or not spec.loader:
                logger.error(f"✗ 无法创建模块规格: {file_path}")
                return None
            
            # 加载模块
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # 获取角色类（首字母大写）
            char_class = getattr(module, class_name.capitalize(), None)
            
            if not char_class:
                logger.error(f"✗ 模块中未找到类: {class_name.capitalize()}")
                return None
            
            # 验证是否继承自Character
            if not issubclass(char_class, Character):
                logger.error(f"✗ 类不是Character的子类: {class_name}")
                return None
            
            return char_class
            
        except Exception as e:
            logger.error(f"✗ 加载角色类失败 {file_path}: {e}")
            return None
    
    def get_character_by_id(self, char_id: str) -> Optional[CharacterInfo]:
        """
        根据ID获取角色信息
        
        Args:
            char_id: 角色ID
            
        Returns:
            角色信息，未找到返回None
        """
        return self.characters.get(char_id)
    
    def get_character_by_name(self, name: str) -> Optional[CharacterInfo]:
        """
        根据名称获取角色信息（不区分大小写）
        
        Args:
            name: 角色名称
            
        Returns:
            角色信息，未找到返回None
        """
        return self.name_index.get(name.lower())
    
    def get_all_characters(self) -> List[CharacterInfo]:
        """
        获取所有角色信息列表
        
        Returns:
            角色信息列表
        """
        return list(self.characters.values())
    
    def get_characters_by_rarity(self, rarity: str) -> List[CharacterInfo]:
        """
        根据稀有度获取角色列表
        
        Args:
            rarity: 稀有度（如"SSR", "SR"等）
            
        Returns:
            角色信息列表
        """
        return self.rarity_index.get(rarity, [])
    
    def get_character_ids(self) -> List[str]:
        """
        获取所有角色ID列表
        
        Returns:
            角色ID列表
        """
        return list(self.characters.keys())
    
    def get_character_names(self) -> List[str]:
        """
        获取所有角色名称列表
        
        Returns:
            角色名称列表
        """
        return [info.name for info in self.characters.values()]
    
    def create_character(self, char_id: str, **kwargs) -> Optional[Character]:
        """
        根据ID创建角色实例
        
        Args:
            char_id: 角色ID
            **kwargs: 传递给角色构造函数的参数
            
        Returns:
            角色实例，失败返回None
        """
        info = self.get_character_by_id(char_id)
        if not info:
            logger.warning(f"⚠ 未找到角色ID: {char_id}")
            return None
        
        try:
            return info.class_type(**kwargs)
        except Exception as e:
            logger.error(f"✗ 创建角色实例失败 {char_id}: {e}")
            return None
    
    def reload(self) -> None:
        """重新加载所有角色"""
        logger.info("重新加载所有角色...")
        
        # 清空索引
        self.characters.clear()
        self.name_index.clear()
        self.rarity_index.clear()
        
        # 重新扫描
        self.load_all()
    
    def get_stats(self) -> Dict:
        """
        获取加载统计信息
        
        Returns:
            统计信息字典
        """
        return {
            'total_characters': len(self.characters),
            'scan_paths': len(self.scan_paths),
            'rarities': list(self.rarity_index.keys()),
            'rarity_counts': {k: len(v) for k, v in self.rarity_index.items()}
        }


# 全局单例访问函数
_loader_instance: Optional[CharacterLoader] = None

def get_character_loader() -> CharacterLoader:
    """获取全局CharacterLoader单例"""
    global _loader_instance
    if _loader_instance is None:
        _loader_instance = CharacterLoader()
        # 自动加载一次
        _loader_instance.load_all()
    return _loader_instance
