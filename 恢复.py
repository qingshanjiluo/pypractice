import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk
import numpy as np
import os
import struct
import shutil
import threading
import time
import hashlib

class JPEGRepairTool:
    def __init__(self, root):
        self.root = root
        self.root.title("JPEG图片修复工具")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f0f0")
        
        # 设置应用图标
        try:
            self.root.iconbitmap("jpeg_icon.ico")
        except:
            pass
        
        # 初始化变量
        self.input_path = ""
        self.output_path = ""
        self.repair_method = tk.StringVar(value="auto")
        self.status = tk.StringVar(value="就绪")
        self.log_content = ""
        
        # 创建UI
        self.create_widgets()
        
        # 创建菜单
        self.create_menu()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="打开图片", command=self.open_image)
        file_menu.add_command(label="保存修复结果", command=self.save_image)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于", command=self.show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        self.root.config(menu=menubar)
    
    def create_widgets(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧图片预览区域
        left_frame = ttk.LabelFrame(main_frame, text="图片预览")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.original_label = ttk.Label(left_frame, text="原始图片", background="#e0e0e0")
        self.original_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.repaired_label = ttk.Label(left_frame, text="修复结果", background="#e0e0e0")
        self.repaired_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 右侧控制区域
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        # 文件选择区域
        file_frame = ttk.LabelFrame(right_frame, text="文件操作")
        file_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(file_frame, text="打开图片", command=self.open_image).pack(fill=tk.X, padx=5, pady=2)
        ttk.Button(file_frame, text="保存修复结果", command=self.save_image).pack(fill=tk.X, padx=5, pady=2)
        
        # 修复方法选择
        method_frame = ttk.LabelFrame(right_frame, text="修复方法")
        method_frame.pack(fill=tk.X, padx=5, pady=5)
        
        methods = [
            ("自动修复 (推荐)", "auto"),
            ("文件头修复", "header"),
            ("移除损坏段", "segment"),
            ("块插值修复", "interpolate"),
            ("强制解码", "force_decode")
        ]
        
        for text, mode in methods:
            ttk.Radiobutton(method_frame, text=text, variable=self.repair_method, 
                            value=mode).pack(anchor=tk.W, padx=5, pady=2)
        
        # 修复按钮
        ttk.Button(right_frame, text="执行修复", command=self.start_repair).pack(fill=tk.X, padx=5, pady=10)
        
        # 日志区域
        log_frame = ttk.LabelFrame(right_frame, text="操作日志")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, height=10)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)
        
        # 状态栏
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(status_frame, text="状态:").pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(status_frame, textvariable=self.status).pack(side=tk.LEFT)
        
        # 进度条
        self.progress = ttk.Progressbar(status_frame, mode='determinate')
        self.progress.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        
        # 绑定事件
        self.root.bind("<Configure>", self.on_resize)
    
    def on_resize(self, event):
        """调整窗口大小时更新图片预览"""
        if self.input_path:
            self.show_image(self.original_label, self.input_path)
        if self.output_path:
            self.show_image(self.repaired_label, self.output_path)
    
    def log_message(self, message):
        """记录日志消息"""
        self.log_content += f"{message}\n"
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def open_image(self):
        """打开图片文件"""
        file_path = filedialog.askopenfilename(
            filetypes=[("JPEG图片", "*.jpg *.jpeg"), ("所有文件", "*.*")]
        )
        
        if file_path:
            self.input_path = file_path
            self.output_path = ""
            self.status.set(f"已加载: {os.path.basename(file_path)}")
            self.log_message(f"打开文件: {file_path}")
            
            # 显示原始图片
            self.show_image(self.original_label, file_path)
            
            # 清修复结果预览
            self.repaired_label.config(image="", text="修复结果")
    
    def save_image(self):
        """保存修复结果"""
        if not self.output_path:
            messagebox.showwarning("保存失败", "请先执行修复操作")
            return
        
        save_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG图片", "*.jpg"), ("所有文件", "*.*")]
        )
        
        if save_path:
            shutil.copy2(self.output_path, save_path)
            self.log_message(f"已保存修复结果到: {save_path}")
            messagebox.showinfo("保存成功", f"图片已保存到:\n{save_path}")
    
    def show_image(self, label_widget, image_path):
        """在标签上显示图片"""
        try:
            img = Image.open(image_path)
            
            # 获取标签尺寸
            label_width = label_widget.winfo_width()
            label_height = label_widget.winfo_height()
            
            if label_width < 10 or label_height < 10:
                label_width = 300
                label_height = 200
            
            # 调整图片大小以适应标签
            img.thumbnail((label_width, label_height))
            
            # 转换为Tkinter可显示的格式
            photo = ImageTk.PhotoImage(img)
            
            # 更新标签
            label_widget.config(image=photo)
            label_widget.image = photo  # 保持引用
            
        except Exception as e:
            self.log_message(f"图片显示错误: {str(e)}")
    
    def start_repair(self):
        """开始修复过程"""
        if not self.input_path:
            messagebox.showwarning("错误", "请先选择要修复的图片")
            return
        
        # 创建临时输出文件
        temp_dir = "temp_repair"
        os.makedirs(temp_dir, exist_ok=True)
        self.output_path = os.path.join(temp_dir, f"repaired_{os.path.basename(self.input_path)}")
        
        # 获取选择的修复方法
        method = self.repair_method.get()
        
        # 在后台线程中执行修复
        self.status.set("正在修复...")
        self.progress["value"] = 0
        self.log_message(f"开始修复: {method} 模式")
        
        threading.Thread(target=self.repair_image, args=(method,), daemon=True).start()
    
    def repair_image(self, method):
        """执行图片修复"""
        try:
            # 计算文件哈希用于比较
            with open(self.input_path, "rb") as f:
                original_hash = hashlib.md5(f.read()).hexdigest()
            
            # 复制原始文件作为修复起点
            shutil.copy2(self.input_path, self.output_path)
            
            # 根据方法选择修复策略
            if method == "auto":
                self.log_message("尝试自动修复...")
                self.auto_repair()
            elif method == "header":
                self.log_message("尝试文件头修复...")
                self.repair_jpeg_header()
            elif method == "segment":
                self.log_message("尝试移除损坏段...")
                self.remove_corrupted_segment()
            elif method == "interpolate":
                self.log_message("尝试块插值修复...")
                self.interpolate_corrupted_blocks()
            elif method == "force_decode":
                self.log_message("尝试强制解码...")
                self.force_decode()
            
            # 检查修复结果
            with open(self.output_path, "rb") as f:
                repaired_hash = hashlib.md5(f.read()).hexdigest()
            
            if original_hash == repaired_hash:
                self.log_message("警告: 文件内容未改变，修复可能未成功")
            
            # 显示修复结果
            self.root.after(0, self.show_image, self.repaired_label, self.output_path)
            self.root.after(0, self.status.set, "修复完成")
            self.root.after(0, self.progress["value"], 100)
            self.root.after(0, self.log_message, "修复操作完成!")
            
            # 尝试打开修复后的图片
            try:
                Image.open(self.output_path).verify()
                self.root.after(0, self.log_message, "验证: 图片文件完整")
            except Exception as e:
                self.root.after(0, self.log_message, f"验证警告: {str(e)}")
        
        except Exception as e:
            self.root.after(0, self.status.set, "修复失败")
            self.root.after(0, self.log_message, f"修复错误: {str(e)}")
    
    def auto_repair(self):
        """自动修复策略"""
        # 尝试文件头修复
        self.update_progress(20)
        self.repair_jpeg_header()
        
        # 尝试移除损坏段
        self.update_progress(40)
        self.remove_corrupted_segment()
        
        # 尝试块插值修复
        self.update_progress(60)
        self.interpolate_corrupted_blocks()
        
        # 尝试强制解码
        self.update_progress(80)
        self.force_decode()
    
    def repair_jpeg_header(self):
        """修复JPEG文件头"""
        with open(self.output_path, "rb") as f:
            data = f.read()
        
        # 检查并修复起始标记
        if data[0:2] != b'\xFF\xD8':
            self.log_message("修复缺失的起始标记(FFD8)")
            data = b'\xFF\xD8' + data[2:]
        
        # 检查并修复结束标记
        if data[-2:] != b'\xFF\xD9':
            self.log_message("修复缺失的结束标记(FFD9)")
            data = data[:-2] + b'\xFF\xD9'
        
        # 保存修复结果
        with open(self.output_path, "wb") as f:
            f.write(data)
        
        self.log_message("文件头修复完成")
    
    def remove_corrupted_segment(self):
        """移除损坏的段"""
        with open(self.output_path, "rb") as f:
            data = bytearray(f.read())
        
        # 常见的损坏段标记
        corrupted_markers = [
            b'\x00\x00',  # 空块
            b'\xFF\x00',   # 填充字节
            b'\xFF\xFF'    # 无效标记
        ]
        
        for marker in corrupted_markers:
            start_idx = data.find(marker)
            while start_idx != -1:
                # 查找下一个标记的开始
                end_idx = start_idx + 2
                while end_idx < len(data) - 1:
                    if data[end_idx] == 0xFF and data[end_idx+1] != 0x00 and data[end_idx+1] != 0xFF:
                        break
                    end_idx += 1
                
                # 移除损坏段
                if end_idx < len(data):
                    self.log_message(f"移除损坏段: {start_idx}-{end_idx}")
                    del data[start_idx:end_idx]
                
                # 继续查找
                start_idx = data.find(marker)
        
        # 保存修复结果
        with open(self.output_path, "wb") as f:
            f.write(data)
        
        self.log_message("损坏段移除完成")
    
    def interpolate_corrupted_blocks(self):
        """块插值修复"""
        try:
            # 打开图片
            img = Image.open(self.output_path)
            pixels = np.array(img)
            
            # 如果图片是RGBA，转换为RGB
            if pixels.shape[-1] == 4:
                pixels = pixels[..., :3]
            
            block_size = 16
            corrupted_blocks = []
            
            # 扫描损坏块（全黑或全白）
            for y in range(0, pixels.shape[0], block_size):
                for x in range(0, pixels.shape[1], block_size):
                    # 获取当前块
                    block = pixels[y:y+block_size, x:x+block_size]
                    
                    # 检查是否损坏（全黑或全白）
                    if block.size > 0:
                        block_mean = np.mean(block)
                        if block_mean < 10 or block_mean > 245:  # 全黑或全白
                            corrupted_blocks.append((y, x))
            
            # 修复损坏块
            if corrupted_blocks:
                self.log_message(f"发现 {len(corrupted_blocks)} 个损坏块")
                
                for i, (y, x) in enumerate(corrupted_blocks):
                    # 更新进度
                    progress = 60 + int(40 * i / len(corrupted_blocks))
                    self.update_progress(progress)
                    
                    # 获取当前块
                    block = pixels[y:y+block_size, x:x+block_size]
                    
                    # 收集邻居块
                    neighbors = []
                    for dy, dx in [(-1,0), (1,0), (0,-1), (0,1)]:
                        ny, nx = y + dy*block_size, x + dx*block_size
                        if 0 <= ny < pixels.shape[0]-block_size and 0 <= nx < pixels.shape[1]-block_size:
                            neighbor_block = pixels[ny:ny+block_size, nx:nx+block_size]
                            neighbors.append(neighbor_block)
                    
                    # 计算邻居平均值
                    if neighbors:
                        avg_block = np.mean(neighbors, axis=0).astype(np.uint8)
                        pixels[y:y+block_size, x:x+block_size] = avg_block
            
            # 保存修复结果
            Image.fromarray(pixels).save(self.output_path)
            self.log_message("块插值修复完成")
            
        except Exception as e:
            self.log_message(f"块插值修复错误: {str(e)}")
    
    def force_decode(self):
        """强制解码图片"""
        try:
            # 使用PIL的容错能力
            img = Image.open(self.output_path)
            
            # 尝试加载图片以触发解码
            img.load()
            
            # 重新保存图片
            img.save(self.output_path)
            
            self.log_message("强制解码完成")
        
        except Exception as e:
            self.log_message(f"强制解码错误: {str(e)}")
    
    def update_progress(self, value):
        """更新进度条"""
        self.root.after(0, self.progress["value"], value)
        self.root.after(0, self.status.set, f"正在修复... {value}%")
    
    def show_about(self):
        """显示关于信息"""
        about_text = (
            "JPEG图片修复工具 v1.0\n\n"
            "功能:\n"
            "- 修复损坏的JPEG图片文件\n"
            "- 支持多种修复方法\n"
            "- 提供图片预览功能\n\n"
            "修复方法说明:\n"
            "1. 自动修复: 尝试所有修复方法\n"
            "2. 文件头修复: 修复JPEG文件头/尾标记\n"
            "3. 移除损坏段: 删除无效数据段\n"
            "4. 块插值修复: 修复损坏的图像块\n"
            "5. 强制解码: 使用容错解码器\n\n"
            "注意: 无法保证100%修复所有损坏图片"
        )
        
        messagebox.showinfo("关于", about_text)


if __name__ == "__main__":
    root = tk.Tk()
    app = JPEGRepairTool(root)
    root.mainloop()
