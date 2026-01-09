"""
全局地图可视化工具
基于tkinter和matplotlib的交互式地图查看器
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from map_gen.common import MapParameters, MapSerializer, TerrainTemplate, LatitudeDistribution
from map_gen.global_map import GlobalMapGenerator
from map_gen.global_map.render import MapRenderer
from common.ui_config import setup_matplotlib_chinese

# 配置matplotlib中文显示
setup_matplotlib_chinese()


class MapViewerApp:
    """地图查看器应用"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("全局地图生成器 - 可视化工具")
        self.root.geometry("1200x800")
        
        self.geo_map = None
        self.renderer = MapRenderer()
        self.current_mode = 'terrain'
        
        self._setup_ui()
    
    def _setup_ui(self):
        """设置UI界面"""
        # 主容器
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # 左侧控制面板
        left_panel = ttk.Frame(main_container, width=300)
        main_container.add(left_panel, weight=0)
        
        # 右侧画布
        right_panel = ttk.Frame(main_container)
        main_container.add(right_panel, weight=1)
        
        # 设置左侧面板
        self._setup_control_panel(left_panel)
        
        # 设置右侧画布
        self._setup_canvas(right_panel)
    
    def _setup_control_panel(self, parent):
        """设置控制面板"""
        # 标题
        title = ttk.Label(parent, text="地图生成参数", font=('Arial', 14, 'bold'))
        title.pack(pady=10)
        
        # 滚动容器
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 基础参数
        params_frame = ttk.LabelFrame(scrollable_frame, text="基础参数", padding=10)
        params_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 地图尺寸
        ttk.Label(params_frame, text="地图尺寸:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.size_var = tk.IntVar(value=50)
        ttk.Spinbox(params_frame, from_=10, to=500, textvariable=self.size_var, width=15).grid(row=0, column=1, pady=2)
        
        # 随机种子
        ttk.Label(params_frame, text="随机种子:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.seed_var = tk.IntVar(value=42)
        ttk.Entry(params_frame, textvariable=self.seed_var, width=15).grid(row=1, column=1, pady=2)
        
        # 地形参数
        terrain_frame = ttk.LabelFrame(scrollable_frame, text="地形参数", padding=10)
        terrain_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 地形模版
        ttk.Label(terrain_frame, text="地形模版:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.template_var = tk.StringVar(value='盘古大陆')
        ttk.Combobox(terrain_frame, textvariable=self.template_var, 
                    values=['盘古大陆', '群岛', '内陆', '大岛', '类地球'],
                    width=13, state='readonly').grid(row=0, column=1, pady=2)
        
        # 维度分布
        ttk.Label(terrain_frame, text="维度分布:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.latitude_var = tk.StringVar(value='上冷下热')
        ttk.Combobox(terrain_frame, textvariable=self.latitude_var,
                    values=['不变', '上冷下热', '上热下冷', '上下冷中间热'],
                    width=13, state='readonly').grid(row=1, column=1, pady=2)
        
        # 平均温度
        ttk.Label(terrain_frame, text="平均温度(°C):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.temp_var = tk.DoubleVar(value=15.0)
        ttk.Spinbox(terrain_frame, from_=-20, to=40, increment=1, textvariable=self.temp_var, width=15).grid(row=2, column=1, pady=2)
        
        # 降水量
        ttk.Label(terrain_frame, text="降水量(mm):").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.precip_var = tk.DoubleVar(value=1000.0)
        ttk.Spinbox(terrain_frame, from_=0, to=5000, increment=100, textvariable=self.precip_var, width=15).grid(row=3, column=1, pady=2)
        
        # 文明密度
        ttk.Label(terrain_frame, text="文明密度:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.civ_var = tk.DoubleVar(value=0.5)
        ttk.Scale(terrain_frame, from_=0, to=1, variable=self.civ_var, orient=tk.HORIZONTAL).grid(row=4, column=1, pady=2)
        
        # 板块数量
        ttk.Label(terrain_frame, text="板块数量:").grid(row=5, column=0, sticky=tk.W, pady=2)
        self.plates_var = tk.IntVar(value=20)
        ttk.Spinbox(terrain_frame, from_=5, to=50, textvariable=self.plates_var, width=15).grid(row=5, column=1, pady=2)
        
        # 渲染选项
        render_frame = ttk.LabelFrame(scrollable_frame, text="渲染选项", padding=10)
        render_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(render_frame, text="渲染模式:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.mode_var = tk.StringVar(value='terrain')
        mode_combo = ttk.Combobox(render_frame, textvariable=self.mode_var,
                                 values=['terrain', 'elevation', 'temperature', 'precipitation', 'vegetation', 'habitability'],
                                 width=13, state='readonly')
        mode_combo.grid(row=0, column=1, pady=2)
        mode_combo.bind('<<ComboboxSelected>>', self._on_mode_change)
        
        self.show_settlements_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(render_frame, text="显示城镇", variable=self.show_settlements_var,
                       command=self._update_display).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        self.show_roads_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(render_frame, text="显示道路", variable=self.show_roads_var,
                       command=self._update_display).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        # 按钮
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="生成地图", command=self._generate_map).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="保存地图数据", command=self._save_map).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="加载地图数据", command=self._load_map).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="保存图片", command=self._save_image).pack(fill=tk.X, pady=2)
        
        # 信息显示
        self.info_var = tk.StringVar(value="未生成地图")
        info_label = ttk.Label(scrollable_frame, textvariable=self.info_var, 
                              wraplength=280, justify=tk.LEFT)
        info_label.pack(fill=tk.X, padx=10, pady=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def _setup_canvas(self, parent):
        """设置画布"""
        # 创建matplotlib图形
        self.fig = Figure(figsize=(8, 8))
        self.ax = self.fig.add_subplot(111)
        self.ax.set_title("未生成地图")
        self.ax.axis('off')
        
        # 创建tkinter画布
        self.canvas = FigureCanvasTkAgg(self.fig, parent)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 添加工具栏
        toolbar = NavigationToolbar2Tk(self.canvas, parent)
        toolbar.update()
        
        # 绑定鼠标事件
        self.canvas.mpl_connect('motion_notify_event', self._on_mouse_move)
        self.canvas.mpl_connect('button_press_event', self._on_mouse_click)
    
    def _generate_map(self):
        """生成地图"""
        try:
            # 创建参数
            template_map = {
                '盘古大陆': TerrainTemplate.PANGAEA,
                '群岛': TerrainTemplate.ARCHIPELAGO,
                '内陆': TerrainTemplate.INLAND,
                '大岛': TerrainTemplate.LARGE_ISLAND,
                '类地球': TerrainTemplate.EARTH_LIKE,
            }
            
            latitude_map = {
                '不变': LatitudeDistribution.UNIFORM,
                '上冷下热': LatitudeDistribution.COLD_NORTH,
                '上热下冷': LatitudeDistribution.COLD_SOUTH,
                '上下冷中间热': LatitudeDistribution.COLD_POLES,
            }
            
            params = MapParameters(
                map_size=self.size_var.get(),
                random_seed=self.seed_var.get(),
                terrain_template=template_map[self.template_var.get()],
                latitude_distribution=latitude_map[self.latitude_var.get()],
                average_temperature=self.temp_var.get(),
                precipitation_level=self.precip_var.get(),
                civilization_density=self.civ_var.get(),
                num_plates=self.plates_var.get(),
            )
            
            # 显示进度
            self.info_var.set("正在生成地图...")
            self.root.update()
            
            # 生成
            generator = GlobalMapGenerator(params)
            self.geo_map = generator.generate(verbose=True)
            
            # 更新显示
            self._update_display()
            
            # 更新信息
            info = f"地图尺寸: {self.geo_map.size}x{self.geo_map.size}\n"
            info += f"城镇数量: {len(self.geo_map.settlements)}\n"
            if self.geo_map.settlements:
                total_pop = sum(s['population'] for s in self.geo_map.settlements.values())
                info += f"总人口: {total_pop:,}"
            
            self.info_var.set(info)
            
        except Exception as e:
            messagebox.showerror("错误", f"生成地图失败:\n{str(e)}")
    
    def _update_display(self):
        """更新显示"""
        if self.geo_map is None:
            return
        
        try:
            # 渲染
            image = self.renderer.render(
                self.geo_map,
                mode=self.mode_var.get(),
                show_settlements=self.show_settlements_var.get(),
                show_roads=self.show_roads_var.get()
            )
            
            # 显示
            self.ax.clear()
            self.ax.imshow(image)
            self.ax.axis('off')
            self.canvas.draw()
            
        except Exception as e:
            messagebox.showerror("错误", f"渲染失败:\n{str(e)}")
    
    def _show_info_window(self, x: int, y: int, cell):
        """弹出窗口显示详细地理信息"""
        # 创建新窗口
        info_window = tk.Toplevel(self.root)
        info_window.title(f"地理信息详情 - 坐标({x}, {y})")
        info_window.geometry("450x600")
        
        # 创建文本框显示详细信息
        text_frame = ttk.Frame(info_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        info_text = tk.Text(text_frame, wrap=tk.WORD, font=('Consolas', 10), 
                           yscrollcommand=scrollbar.set)
        info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=info_text.yview)
        
        # 构建详细信息文本
        info_lines = [
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            f"坐标: ({x}, {y})",
            f"",
            f"【地形信息】",
            f"  地形类型: {cell.terrain.value}",
            f"  海拔高度: {cell.elevation:.1f} 米",
            f"",
            f"【气候信息】",
            f"  温度带: {cell.temperature_zone.value}",
            f"  最低温度: {cell.min_temperature:.1f} °C",
            f"  最高温度: {cell.max_temperature:.1f} °C",
            f"  平均温度: {(cell.min_temperature + cell.max_temperature) / 2:.1f} °C",
            f"  年降水量: {cell.precipitation:.1f} mm",
            f"  年蒸发量: {cell.evaporation:.1f} mm",
            f"",
            f"【水文信息】",
            f"  土壤含水量: {cell.soil_moisture:.3f}",
            f"  地表积水量: {cell.surface_water:.3f}",
            f"",
            f"【植被信息】",
            f"  植被类型: {cell.vegetation.value}",
            f"  植被覆盖度: {cell.vegetation_amount:.1f}%",
            f"",
            f"【宜居度】",
            f"  宜居度评分: {cell.habitability:.1f}/100",
        ]
        
        # 城镇信息
        if cell.settlement_id is not None and cell.settlement_id >= 0:
            settlement = self.geo_map.settlements.get(cell.settlement_id)
            if settlement:
                info_lines.extend([
                    f"",
                    f"【城镇信息】",
                    f"  城镇名称: {settlement['name']}",
                    f"  城镇类型: {settlement['type']}",
                    f"  城镇中心: {settlement['center']}",
                    f"  总人口: {settlement['population']:,} 人",
                    f"  本格人口: {cell.settlement_population:,} 人",
                ])
        else:
            info_lines.extend([
                f"",
                f"【城镇信息】",
                f"  城镇类型: {cell.settlement_type.value}",
            ])
        
        # 道路信息
        if cell.road_traffic > 0:
            info_lines.extend([
                f"",
                f"【道路信息】",
                f"  道路类型: {cell.road_type.value}",
                f"  道路流量: {cell.road_traffic}",
            ])
        
        info_lines.append(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        info_text.insert('1.0', '\n'.join(info_lines))
        info_text.config(state=tk.DISABLED)
        
        # 添加关闭按钮
        button_frame = ttk.Frame(info_window)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        ttk.Button(button_frame, text="关闭", command=info_window.destroy).pack()
    
    def _on_mode_change(self, event):
        """渲染模式改变"""
        self._update_display()
    
    def _on_mouse_move(self, event):
        """鼠标移动事件 - 显示格子信息"""
        if self.geo_map is None or event.xdata is None or event.ydata is None:
            return
        
        x = int(event.xdata)
        y = int(event.ydata)
        
        if 0 <= x < self.geo_map.size and 0 <= y < self.geo_map.size:
            cell = self.geo_map.get_cell(x, y)
            
            # 更新标题显示简要信息
            info = f"({x},{y}) - {cell.terrain.value}, 海拔:{cell.elevation:.0f}m, 温度:{cell.min_temperature:.1f}~{cell.max_temperature:.1f}°C"
            self.ax.set_title(info)
            self.canvas.draw_idle()
    
    def _on_mouse_click(self, event):
        """鼠标点击事件 - 右键显示详细信息"""
        # 右键点击（button=3）
        if event.button != 3 or self.geo_map is None or event.xdata is None or event.ydata is None:
            return
        
        x = int(event.xdata)
        y = int(event.ydata)
        
        if 0 <= x < self.geo_map.size and 0 <= y < self.geo_map.size:
            cell = self.geo_map.get_cell(x, y)
            self._show_info_window(x, y, cell)
    
    def _save_map(self):
        """保存地图数据"""
        if self.geo_map is None:
            messagebox.showwarning("警告", "请先生成地图")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("Pickle文件", "*.pkl"), ("所有文件", "*.*")]
        )
        
        if filename:
            try:
                MapSerializer.save(self.geo_map, filename)
                messagebox.showinfo("成功", f"地图已保存到:\n{filename}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败:\n{str(e)}")
    
    def _load_map(self):
        """加载地图数据"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON文件", "*.json"), ("Pickle文件", "*.pkl"), ("所有文件", "*.*")]
        )
        
        if filename:
            try:
                self.geo_map = MapSerializer.load(filename)
                self._update_display()
                
                info = f"地图尺寸: {self.geo_map.size}x{self.geo_map.size}\n"
                info += f"城镇数量: {len(self.geo_map.settlements)}"
                self.info_var.set(info)
                
                messagebox.showinfo("成功", f"地图已加载:\n{filename}")
            except Exception as e:
                messagebox.showerror("错误", f"加载失败:\n{str(e)}")
    
    def _save_image(self):
        """保存图片"""
        if self.geo_map is None:
            messagebox.showwarning("警告", "请先生成地图")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG图片", "*.png"), ("所有文件", "*.*")]
        )
        
        if filename:
            try:
                image = self.renderer.render(
                    self.geo_map,
                    mode=self.mode_var.get(),
                    show_settlements=self.show_settlements_var.get(),
                    show_roads=self.show_roads_var.get()
                )
                self.renderer.save_image(image, filename)
                messagebox.showinfo("成功", f"图片已保存到:\n{filename}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败:\n{str(e)}")


def main():
    root = tk.Tk()
    app = MapViewerApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
