"""
测试角色加载器

测试要点：
1. 自动扫描和加载角色
2. 按ID查询角色
3. 按名称查询角色
4. 按稀有度查询角色
5. 创建角色实例
6. 获取统计信息
"""

import unittest
from pathlib import Path
from wargame.characters.character_loader import CharacterLoader, get_character_loader, CharacterInfo
from wargame.base.character import Character


class TestCharacterLoader(unittest.TestCase):
    """测试CharacterLoader"""
    
    def test_singleton_pattern(self):
        """测试单例模式"""
        loader1 = get_character_loader()
        loader2 = get_character_loader()
        self.assertIs(loader1, loader2, "应该返回同一个实例")
    
    def test_auto_load_characters(self):
        """测试自动加载角色"""
        loader = get_character_loader()
        
        # 应该加载了一些角色
        self.assertGreater(len(loader.characters), 0, "应该加载了至少一个角色")
        self.assertGreater(len(loader.name_index), 0, "名称索引应该有内容")
        self.assertGreater(len(loader.rarity_index), 0, "稀有度索引应该有内容")
    
    def test_get_character_by_id(self):
        """测试按ID查询角色"""
        loader = get_character_loader()
        
        # 查询已知角色
        char_info = loader.get_character_by_id("001")
        self.assertIsNotNone(char_info, "应该找到ID为001的角色")
        self.assertIsInstance(char_info, CharacterInfo, "返回类型应该是CharacterInfo")
        
        # 查询不存在的角色
        char_info = loader.get_character_by_id("999")
        self.assertIsNone(char_info, "不存在的角色应该返回None")
    
    def test_get_character_by_name(self):
        """测试按名称查询角色（不区分大小写）"""
        loader = get_character_loader()
        
        # 查询已知角色
        char_info = loader.get_character_by_name("Altria")
        self.assertIsNotNone(char_info, "应该找到名为Altria的角色")
        
        # 测试不区分大小写
        char_info2 = loader.get_character_by_name("altria")
        self.assertIsNotNone(char_info2, "查询应该不区分大小写")
        self.assertEqual(char_info.id, char_info2.id, "应该是同一个角色")
    
    def test_get_characters_by_rarity(self):
        """测试按稀有度查询角色"""
        loader = get_character_loader()
        
        # 查询SSR角色
        ssr_chars = loader.get_characters_by_rarity("SSR")
        self.assertIsInstance(ssr_chars, list, "应该返回列表")
        if len(ssr_chars) > 0:
            self.assertEqual(ssr_chars[0].rarity, "SSR", "稀有度应该正确")
        
        # 查询SR角色
        sr_chars = loader.get_characters_by_rarity("SR")
        self.assertIsInstance(sr_chars, list, "应该返回列表")
    
    def test_get_all_characters(self):
        """测试获取所有角色"""
        loader = get_character_loader()
        
        all_chars = loader.get_all_characters()
        self.assertIsInstance(all_chars, list, "应该返回列表")
        self.assertGreater(len(all_chars), 0, "应该至少有一个角色")
        self.assertTrue(all(isinstance(c, CharacterInfo) for c in all_chars), "所有元素应该是CharacterInfo")
    
    def test_get_character_ids(self):
        """测试获取所有ID"""
        loader = get_character_loader()
        
        ids = loader.get_character_ids()
        self.assertIsInstance(ids, list, "应该返回列表")
        self.assertGreater(len(ids), 0, "应该至少有一个ID")
        self.assertTrue(all(isinstance(id, str) for id in ids), "所有ID应该是字符串")
    
    def test_get_character_names(self):
        """测试获取所有名称"""
        loader = get_character_loader()
        
        names = loader.get_character_names()
        self.assertIsInstance(names, list, "应该返回列表")
        self.assertGreater(len(names), 0, "应该至少有一个名称")
        self.assertTrue(all(isinstance(name, str) for name in names), "所有名称应该是字符串")
    
    def test_create_character(self):
        """测试创建角色实例"""
        loader = get_character_loader()
        
        # 创建已知角色
        char = loader.create_character("001")
        self.assertIsNotNone(char, "应该能创建角色实例")
        self.assertIsInstance(char, Character, "应该是Character的实例")
        
        # 创建不存在的角色
        char = loader.create_character("999")
        self.assertIsNone(char, "不存在的角色应该返回None")
    
    def test_get_stats(self):
        """测试获取统计信息"""
        loader = get_character_loader()
        
        stats = loader.get_stats()
        self.assertIsInstance(stats, dict, "应该返回字典")
        self.assertIn('total_characters', stats, "应该包含角色总数")
        self.assertIn('scan_paths', stats, "应该包含扫描路径数")
        self.assertIn('rarities', stats, "应该包含稀有度列表")
        self.assertIn('rarity_counts', stats, "应该包含各稀有度数量")
        
        self.assertGreater(stats['total_characters'], 0, "角色总数应该大于0")
        self.assertGreater(stats['scan_paths'], 0, "扫描路径数应该大于0")
    
    def test_character_info_structure(self):
        """测试CharacterInfo结构"""
        loader = get_character_loader()
        
        char_info = loader.get_character_by_id("001")
        if char_info:
            self.assertTrue(hasattr(char_info, 'id'), "应该有id属性")
            self.assertTrue(hasattr(char_info, 'rarity'), "应该有rarity属性")
            self.assertTrue(hasattr(char_info, 'name'), "应该有name属性")
            self.assertTrue(hasattr(char_info, 'class_type'), "应该有class_type属性")
            self.assertTrue(hasattr(char_info, 'file_path'), "应该有file_path属性")
            
            self.assertIsInstance(char_info.file_path, Path, "file_path应该是Path类型")
    
    def test_integration_with_battle_screen(self):
        """集成测试：确保battle.py可以使用加载器"""
        loader = get_character_loader()
        
        # 模拟battle.py中的使用场景
        char_names = [info.name for info in loader.get_all_characters()]
        self.assertGreater(len(char_names), 0, "应该能获取角色名称列表")
        
        # 模拟创建角色
        if len(char_names) > 0:
            first_char_name = char_names[0]
            # 按名称查找
            char_info = loader.get_character_by_name(first_char_name)
            if char_info:
                char = char_info.class_type()
                self.assertIsInstance(char, Character, "应该能创建角色实例")


if __name__ == "__main__":
    # 运行测试
    unittest.main()
