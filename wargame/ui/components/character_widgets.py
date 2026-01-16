"""
通用UI组件
"""

import pygame
import pygame_gui
from pygame_gui.elements import UIPanel, UILabel, UIButton, UIScrollingContainer, UIImage
from typing import Optional
from ...utils.i18n import tr
from ...base.character import Character


class CharacterCardPanel(UIPanel):
    """角色卡片面板 - 显示角色基本信息"""
    
    def __init__(self, relative_rect: pygame.Rect, character: Optional[Character],
                 manager: pygame_gui.UIManager, container: Optional[pygame_gui.core.UIContainer] = None):
        """
        初始化角色卡片
        
        Args:
            relative_rect: 相对位置和大小
            character: 角色对象
            manager: UI管理器
            container: 父容器
        """
        super().__init__(relative_rect, manager=manager, container=container)
        
        self.character = character
        self._build_ui()
    
    def _build_ui(self) -> None:
        """构建UI元素"""
        if not self.character:
            return
        
        # 头像区域（左侧）
        avatar_rect = pygame.Rect(5, 5, 60, 60)
        self.avatar_panel = UIPanel(avatar_rect, manager=self.ui_manager, container=self)
        # 显示头像图片
        try:
            avatar_surface = self.character.get_avatar(size=(60, 60))
            if avatar_surface is not None:
                UIImage(pygame.Rect(0, 0, 60, 60), avatar_surface,
                        manager=self.ui_manager, container=self.avatar_panel)
        except Exception:
            pass
        
        # 名称和等级（右侧）
        name_rect = pygame.Rect(70, 5, self.relative_rect.width - 75, 30)
        name_text = self.character.name
        self.name_label = UILabel(name_rect, name_text, manager=self.ui_manager, container=self)
        
        level_rect = pygame.Rect(70, 35, self.relative_rect.width - 75, 30)
        level_text = f"{tr('level')}: {self.character.ascension_level}"
        self.level_label = UILabel(level_rect, level_text, manager=self.ui_manager, container=self)
        
        # 血量条（底部）
        hp_label_rect = pygame.Rect(5, 70, 40, 25)
        self.hp_label = UILabel(hp_label_rect, tr('hp'), manager=self.ui_manager, container=self)
        
        hp_bar_bg_rect = pygame.Rect(50, 70, self.relative_rect.width - 150, 25)
        self.hp_bar_bg = UIPanel(hp_bar_bg_rect, manager=self.ui_manager, container=self)
        
        # 血量条前景
        hp_percentage = self.character.current_hp / max(self.character.get_max_hp(), 1)
        hp_bar_width = int((self.relative_rect.width - 150) * hp_percentage)
        hp_bar_fg_rect = pygame.Rect(50, 70, hp_bar_width, 25)
        self.hp_bar_fg = UIPanel(hp_bar_fg_rect, manager=self.ui_manager, container=self)
        
        # 血量文本
        hp_text_rect = pygame.Rect(self.relative_rect.width - 95, 70, 90, 25)
        hp_text = f"{self.character.current_hp}/{self.character.get_max_hp()}"
        self.hp_text = UILabel(hp_text_rect, hp_text, manager=self.ui_manager, container=self)
    
    def update_character(self, character: Optional[Character]) -> None:
        """更新显示的角色"""
        self.character = character
        self.kill()
        self._build_ui()


class CharacterDetailPanel(UIPanel):
    """角色详细信息面板 - 支持滚动"""
    
    def __init__(self, relative_rect: pygame.Rect, character: Optional[Character],
                 manager: pygame_gui.UIManager, container: Optional[pygame_gui.core.UIContainer] = None):
        """
        初始化详细信息面板
        
        Args:
            relative_rect: 相对位置和大小
            character: 角色对象
            manager: UI管理器
            container: 父容器
        """
        super().__init__(relative_rect, manager=manager, container=container)
        
        self.character = character
        self.labels = []
        
        # 创建内部滚动容器来显示内容
        scroll_rect = pygame.Rect(0, 0, relative_rect.width, relative_rect.height)
        self.scroll_container = UIScrollingContainer(
            scroll_rect, 
            manager=manager, 
            container=self
        )
        
        self._build_ui()
    
    def _build_ui(self) -> None:
        """构建UI元素"""
        # 清除旧的标签
        for label in self.labels:
            label.kill()
        self.labels.clear()
        
        if not self.character:
            return
        
        y_offset = 10
        line_height = 25
        content_width = self.relative_rect.width - 40  # 留出滚动条空间
        
        # 标题
        title_rect = pygame.Rect(10, y_offset, content_width, line_height)
        title_label = UILabel(title_rect, tr('attributes'), manager=self.ui_manager, container=self.scroll_container)
        self.labels.append(title_label)
        y_offset += line_height + 5
        
        # 属性
        stats = [
            (tr('hp'), f"{self.character.current_hp}/{self.character.get_max_hp()}"),
            (tr('attack'), f"{self.character.get_stat('ATK')}"),
            (tr('defense'), f"{self.character.get_stat('DEF')}"),
            (tr('speed'), f"{self.character.get_stat('SPD')}"),
            (tr('range'), f"{self.character.get_stat('RNG')}"),
        ]
        
        for stat_name, stat_value in stats:
            stat_rect = pygame.Rect(10, y_offset, content_width, line_height)
            stat_label = UILabel(stat_rect, f"{stat_name}: {stat_value}", 
                               manager=self.ui_manager, container=self.scroll_container)
            self.labels.append(stat_label)
            y_offset += line_height
        
        # 技能列表标题
        y_offset += 10
        skills_title_rect = pygame.Rect(10, y_offset, content_width, line_height)
        skills_title_label = UILabel(skills_title_rect, tr('skills'), 
                                     manager=self.ui_manager, container=self.scroll_container)
        self.labels.append(skills_title_label)
        y_offset += line_height + 5
        
        # 普通攻击
        if self.character.basic_attack:
            skill = self.character.basic_attack
            skill_text = f"{tr('basic_attack')}: {skill.name}"
            skill_rect = pygame.Rect(10, y_offset, content_width, line_height)
            skill_label = UILabel(skill_rect, skill_text, manager=self.ui_manager, container=self.scroll_container)
            self.labels.append(skill_label)
            y_offset += line_height
        
        # 技能
        for i, skill in enumerate(self.character.skills, 1):
            max_cd = skill.cool_down_turn() if hasattr(skill, 'cool_down_turn') else 0
            cd_text = f" {skill.current_cooldown}/{max_cd}" if max_cd > 0 else ""
            skill_text = f"{tr('skill')}{i}: {skill.name}{cd_text}"
            skill_rect = pygame.Rect(10, y_offset, content_width, line_height)
            skill_label = UILabel(skill_rect, skill_text, manager=self.ui_manager, container=self.scroll_container)
            self.labels.append(skill_label)
            y_offset += line_height
        
        # 宝具技能
        for i, skill in enumerate(self.character.ultimate_skills, 1):
            max_cd = skill.cool_down_turn() if hasattr(skill, 'cool_down_turn') else 0
            cd_text = f" {skill.current_cooldown}/{max_cd}" if max_cd > 0 else ""
            skill_text = f"{tr('ultimate')}{i}: {skill.name}{cd_text}"
            skill_rect = pygame.Rect(10, y_offset, content_width, line_height)
            skill_label = UILabel(skill_rect, skill_text, manager=self.ui_manager, container=self.scroll_container)
            self.labels.append(skill_label)
            y_offset += line_height
        
        # Buff列表标题
        if self.character.buffs:
            y_offset += 10
            buffs_title_rect = pygame.Rect(10, y_offset, content_width, line_height)
            buffs_title_label = UILabel(buffs_title_rect, tr('buffs'), 
                                        manager=self.ui_manager, container=self.scroll_container)
            self.labels.append(buffs_title_label)
            y_offset += line_height + 5
            
            # Buff列表
            for buff in self.character.buffs:
                duration_text = f" {buff.duration}" if buff.duration > 0 else ""
                buff_text = f"{buff.name}{duration_text}"
                buff_rect = pygame.Rect(10, y_offset, content_width, line_height)
                buff_label = UILabel(buff_rect, buff_text, manager=self.ui_manager, container=self.scroll_container)
                self.labels.append(buff_label)
                y_offset += line_height
        
        # 设置滚动容器的内容高度
        self.scroll_container.set_scrollable_area_dimensions((self.relative_rect.width, y_offset + 10))
    
    def update_character(self, character: Optional[Character]) -> None:
        """更新显示的角色"""
        self.character = character
        self._build_ui()
