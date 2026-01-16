"""
头像编辑工具 - 支持导入、裁剪和保存角色头像

功能：
1. 导入图片
2. 显示和预览
3. 矩形裁剪
4. 保存头像
5. 自动更新avatar_config.json
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageDraw
from pathlib import Path
import json
from typing import Optional, Tuple
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('AvatarEditor')


class AvatarEditor:
    """头像编辑器"""
    
    def __init__(self, root: tk.Tk):
        """初始化编辑器"""
        self.root = root
        self.root.title("FGO战棋 - 头像编辑工具")
        self.root.geometry("1000x700")
        
        # 路径设置
        self.base_dir = Path(__file__).parent.parent
        self.assets_dir = self.base_dir / "assets"
        self.avatars_dir = self.assets_dir / "avatars"
        self.config_path = self.assets_dir / "avatar_config.json"
        
        # 确保目录存在
        self.avatars_dir.mkdir(parents=True, exist_ok=True)
        
        # 状态变量
        self.image: Optional[Image.Image] = None
        self.photo: Optional[ImageTk.PhotoImage] = None
        self.crop_start: Optional[Tuple[int, int]] = None
        self.crop_end: Optional[Tuple[int, int]] = None
        self.config: Dict = {}
        
        # 加载配置
        self._load_config()
        
        # 创建UI
        self._create_ui()
    
    def _load_config(self) -> None:
        """加载avatar_config.json"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.config = data.get('avatars', {})
                    logger.info(f"✓ 已加载配置，包含 {len(self.config)} 个角色")
            except Exception as e:
                logger.error(f"✗ 加载配置失败: {e}")
                self.config = {}
    
    def _save_config(self) -> None:
        """保存avatar_config.json"""
        try:
            data = {
                "version": "1.0",
                "description": "角色头像配置文件",
                "avatars": self.config
            }
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info("✓ 已保存配置")
        except Exception as e:
            logger.error(f"✗ 保存配置失败: {e}")
    
    def _create_ui(self) -> None:
        """创建用户界面"""
        # 顶部控制栏
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 导入按钮
        ttk.Button(
            control_frame, 
            text="导入图片", 
            command=self._import_image
        ).pack(side=tk.LEFT, padx=5)
        
        # 角色ID输入
        ttk.Label(control_frame, text="角色ID:").pack(side=tk.LEFT, padx=5)
        self.char_id_var = tk.StringVar()
        self.char_id_var.trace('w', self._on_id_changed)  # 监听ID变化
        char_id_entry = ttk.Entry(control_frame, textvariable=self.char_id_var, width=10)
        char_id_entry.pack(side=tk.LEFT, padx=5)
        
        # 角色名称输入
        ttk.Label(control_frame, text="角色名称:").pack(side=tk.LEFT, padx=5)
        self.char_name_var = tk.StringVar()
        ttk.Entry(control_frame, textvariable=self.char_name_var, width=15).pack(side=tk.LEFT, padx=5)
        
        # 皮肤名称输入
        ttk.Label(control_frame, text="皮肤名称:").pack(side=tk.LEFT, padx=5)
        self.skin_var = tk.StringVar(value="default")
        ttk.Entry(control_frame, textvariable=self.skin_var, width=10).pack(side=tk.LEFT, padx=5)
        
        # 第二行控制栏
        control_frame2 = ttk.Frame(self.root)
        control_frame2.pack(fill=tk.X, padx=10, pady=5)
        
        # 裁剪按钮
        ttk.Button(
            control_frame2, 
            text="裁剪选区", 
            command=self._crop_image
        ).pack(side=tk.LEFT, padx=5)
        
        # 重置
        ttk.Button(
            control_frame2, 
            text="重置", 
            command=self._reset
        ).pack(side=tk.LEFT, padx=5)
        
        # 保存按钮
        ttk.Button(
            control_frame2, 
            text="保存头像", 
            command=self._save_avatar
        ).pack(side=tk.LEFT, padx=5)
        
        # 状态信息
        self.status_var = tk.StringVar(value="准备就绪")
        ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN).pack(fill=tk.X, padx=10, pady=5)
        
        # 中央显示区域
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧：图片显示
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        ttk.Label(left_frame, text="图片预览 (点击并拖动裁剪)").pack()
        
        self.canvas = tk.Canvas(left_frame, bg='gray', cursor="crosshair", height=500)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self._on_canvas_press)
        self.canvas.bind("<B1-Motion>", self._on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_canvas_release)
        
        # 右侧：信息显示
        right_frame = ttk.Frame(main_frame, width=200)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        right_frame.pack_propagate(False)
        
        ttk.Label(right_frame, text="图片信息").pack(pady=10)
        
        self.info_text = tk.Text(right_frame, height=10, width=30, state=tk.DISABLED)
        self.info_text.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(right_frame, text="保存信息").pack(pady=(20, 5))
        
        self.save_text = tk.Text(right_frame, height=8, width=30, state=tk.DISABLED)
        self.save_text.pack(fill=tk.BOTH, expand=True)
    
    def _import_image(self) -> None:
        """导入图片"""
        filepath = filedialog.askopenfilename(
            title="选择头像图片",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp"), ("所有文件", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            self.image = Image.open(filepath)
            self._update_canvas()
            self.status_var.set(f"✓ 已导入: {Path(filepath).name}")
            logger.info(f"✓ 已导入图片: {filepath}")
        except Exception as e:
            messagebox.showerror("错误", f"导入失败: {e}")
            logger.error(f"✗ 导入失败: {e}")
    
    def _update_canvas(self) -> None:
        """更新canvas显示"""
        if not self.image:
            return
        
        # 获取canvas尺寸
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = 500
        if canvas_height <= 1:
            canvas_height = 500
        
        # 按比例缩放图片
        img_copy = self.image.copy()
        img_copy.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        
        self.photo = ImageTk.PhotoImage(img_copy)
        self.canvas.delete("all")
        self.canvas.create_image(canvas_width//2, canvas_height//2, image=self.photo)
        
        # 显示图片信息
        self._update_info()
    
    def _update_info(self) -> None:
        """更新图片信息显示"""
        if not self.image:
            return
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)
        
        width, height = self.image.size
        info = f"""
原始尺寸: {width}x{height}
文件大小: {self.image.format or '未知'}
模式: {self.image.mode}

推荐尺寸: 200x200
        """.strip()
        
        self.info_text.insert("1.0", info)
        self.info_text.config(state=tk.DISABLED)
    
    def _on_id_changed(self, *args) -> None:
        """当角色ID改变时，自动查询并填充角色名称"""
        char_id = self.char_id_var.get().strip()
        
        # 如果ID为空，清空名称
        if not char_id:
            self.char_name_var.set('')
            self.status_var.set("准备就绪")
            return
        
        # 查询配置文件
        if char_id in self.config:
            char_name = self.config[char_id].get('name', '')
            self.char_name_var.set(char_name)
            self.status_var.set(f"✓ 已找到角色: {char_name}")
            logger.info(f"✓ 角色ID {char_id} 对应名称: {char_name}")
        else:
            # 如果配置中没有该ID，清空名称并提示
            self.char_name_var.set('')
            self.status_var.set(f"⚠ 配置中未找到ID: {char_id} (新角色)")
            logger.info(f"⚠ 配置中未找到角色ID: {char_id}")
    
    def _on_canvas_press(self, event) -> None:
        """处理canvas按下事件"""
        self.crop_start = (event.x, event.y)
    
    def _on_canvas_drag(self, event) -> None:
        """处理canvas拖动事件"""
        if not self.crop_start:
            return
        
        # 在canvas上绘制选区
        self.canvas.delete("rect")
        x1, y1 = self.crop_start
        x2, y2 = event.x, event.y
        
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            outline="yellow", width=2,
            tags="rect"
        )
    
    def _on_canvas_release(self, event) -> None:
        """处理canvas释放事件"""
        if not self.crop_start:
            return
        
        self.crop_end = (event.x, event.y)
    
    def _crop_image(self) -> None:
        """裁剪选中区域"""
        if not self.image or not self.crop_start or not self.crop_end:
            messagebox.showwarning("警告", "请先选择要裁剪的区域")
            return
        
        try:
            # 计算缩放比例
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            img_width, img_height = self.image.size
            scale_x = img_width / canvas_width
            scale_y = img_height / canvas_height
            
            # 将canvas坐标转换为图片坐标
            x1 = int(self.crop_start[0] * scale_x)
            y1 = int(self.crop_start[1] * scale_y)
            x2 = int(self.crop_end[0] * scale_x)
            y2 = int(self.crop_end[1] * scale_y)
            
            # 确保坐标有序
            x1, x2 = min(x1, x2), max(x1, x2)
            y1, y2 = min(y1, y2), max(y1, y2)
            
            # 执行裁剪
            self.image = self.image.crop((x1, y1, x2, y2))
            self.crop_start = None
            self.crop_end = None
            
            self._update_canvas()
            self.status_var.set(f"✓ 已裁剪为 {self.image.width}x{self.image.height}")
            logger.info(f"✓ 已裁剪图片为 {self.image.width}x{self.image.height}")
        except Exception as e:
            messagebox.showerror("错误", f"裁剪失败: {e}")
            logger.error(f"✗ 裁剪失败: {e}")
    
    def _reset(self) -> None:
        """重置编辑"""
        self.crop_start = None
        self.crop_end = None
        self.canvas.delete("rect")
        self.status_var.set("准备就绪")
    
    def _save_avatar(self) -> None:
        """保存头像"""
        if not self.image:
            messagebox.showwarning("警告", "请先导入图片")
            return
        
        char_id = self.char_id_var.get().strip()
        char_name = self.char_name_var.get().strip()
        skin = self.skin_var.get().strip() or "default"
        
        if not char_id:
            messagebox.showwarning("警告", "请输入角色ID")
            return
        
        if not char_name:
            messagebox.showwarning("警告", "请输入角色名称")
            return
        
        try:
            # 生成文件名
            filename = f"avatar_{char_id}_{skin}.png" if skin != "default" else f"avatar_{char_id}.png"
            filepath = self.avatars_dir / filename
            
            # 保存图片
            self.image.save(str(filepath), "PNG")
            logger.info(f"✓ 已保存头像: {filepath}")
            
            # 更新配置
            if char_id not in self.config:
                self.config[char_id] = {
                    "name": char_name,
                    "skins": {}
                }
            else:
                self.config[char_id]["name"] = char_name
            
            self.config[char_id]["skins"][skin] = filename
            self._save_config()
            
            # 更新显示信息
            self.save_text.config(state=tk.NORMAL)
            self.save_text.delete("1.0", tk.END)
            
            save_info = f"""
✓ 保存成功！

文件: {filename}
路径: {filepath}
角色: {char_name}
ID: {char_id}
皮肤: {skin}

图片尺寸: {self.image.width}x{self.image.height}
        """.strip()
            
            self.save_text.insert("1.0", save_info)
            self.save_text.config(state=tk.DISABLED)
            
            self.status_var.set(f"✓ 已保存: {filename}")
            messagebox.showinfo("成功", f"头像已保存!\n\n文件: {filename}")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")
            logger.error(f"✗ 保存失败: {e}")


def main():
    """启动编辑器"""
    root = tk.Tk()
    app = AvatarEditor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
