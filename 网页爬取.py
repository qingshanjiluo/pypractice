import os
import re
import time
import threading
import queue
import requests
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import webbrowser  # 导入webbrowser模块

class GameSourceExtractor:
    def __init__(self, root):
        self.root = root
        self.root.title("网页游戏源码提取工具 v3.0")
        self.root.geometry("1000x700")
        self.root.configure(bg="#2c3e50")
        
        # 创建UI元素
        self.create_widgets()
        
        # 初始化变量
        self.scraping = False
        self.queue = queue.Queue()
        self.visited = set()
        self.downloaded = set()
        self.output_folder = ""
        self.start_time = 0
        self.threads = []
        self.max_depth = 5
        self.concurrency = 8
        self.delay = 0.1
        self.current_domain = ""
        
        # 支持的扩展名
        self.supported_extensions = {
            '.html', '.htm', '.js', '.css', '.json', '.svg', '.png', 
            '.jpg', '.jpeg', '.gif', '.ico', '.woff', '.woff2', '.ttf', 
            '.eot', '.mp3', '.wav', '.ogg', '.mp4', '.webm', '.txt', '.xml',
            '.wasm', '.webp', '.map', '.data', '.bin', '.glsl', '.frag', '.vert'
        }
        
        # 状态统计
        self.stats = {
            'total_files': 0,
            'downloaded': 0,
            'skipped': 0,
            'errors': 0,
            'size_downloaded': 0,
            'connections': 0
        }
        
        # 用户代理池
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/103.0.5060.134 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 12_5_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6 Safari/605.1.15",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:103.0) Gecko/20100101 Firefox/103.0",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 15_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6 Mobile/15E148/604.1"
        ]
        
        # 源码分析数据
        self.source_analysis = {
            'html_files': 0,
            'js_files': 0,
            'css_files': 0,
            'image_files': 0,
            'media_files': 0,
            'font_files': 0,
            'other_files': 0,
            'total_size': 0,
            'main_script': '',
            'game_engine': '未知',
            'vulnerabilities': []
        }

    def create_widgets(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建左侧面板
        left_panel = ttk.Frame(main_frame)
        left_panel.grid(row=0, column=0, sticky='nsew')
        
        # 创建右侧面板
        right_panel = ttk.LabelFrame(main_frame, text="源码分析结果")
        right_panel.grid(row=0, column=1, sticky='nsew')
        
        # 配置网格权重
        main_frame.grid_columnconfigure(0, weight=3)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        
        # 标题
        title_label = ttk.Label(left_panel, text="网页游戏源码提取工具", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 15))
        
        # URL输入部分
        url_frame = ttk.Frame(left_panel)
        url_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(url_frame, text="游戏网址:", font=("Arial", 10)).pack(side=tk.LEFT, padx=(0, 5))
        self.url_entry = ttk.Entry(url_frame, width=40)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.url_entry.insert(0, "https://")
        
        # 输出目录部分
        output_frame = ttk.Frame(left_panel)
        output_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(output_frame, text="保存位置:", font=("Arial", 10)).pack(side=tk.LEFT, padx=(0, 5))
        self.output_entry = ttk.Entry(output_frame, width=40)
        self.output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.output_entry.insert(0, os.path.expanduser("~/GameSource"))
        
        browse_btn = ttk.Button(output_frame, text="浏览...", width=8, command=self.browse_output)
        browse_btn.pack(side=tk.LEFT)
        
        # 控制按钮
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.start_btn = ttk.Button(btn_frame, text="开始提取", command=self.start_scraping)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_btn = ttk.Button(btn_frame, text="停止", state=tk.DISABLED, command=self.stop_scraping)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.analyze_btn = ttk.Button(btn_frame, text="分析源码", state=tk.DISABLED, command=self.analyze_source)
        self.analyze_btn.pack(side=tk.LEFT)
        
        # 高级选项
        advanced_frame = ttk.LabelFrame(left_panel, text="高级选项")
        advanced_frame.pack(fill=tk.X, pady=10)
        
        # 并发数
        concurrency_frame = ttk.Frame(advanced_frame)
        concurrency_frame.pack(fill=tk.X, pady=5)
        ttk.Label(concurrency_frame, text="并发数:", width=10).pack(side=tk.LEFT)
        self.concurrency_var = tk.IntVar(value=8)
        concurrency_spin = ttk.Spinbox(concurrency_frame, from_=1, to=20, width=5, textvariable=self.concurrency_var)
        concurrency_spin.pack(side=tk.LEFT)
        
        # 爬取深度
        depth_frame = ttk.Frame(advanced_frame)
        depth_frame.pack(fill=tk.X, pady=5)
        ttk.Label(depth_frame, text="爬取深度:", width=10).pack(side=tk.LEFT)
        self.depth_var = tk.IntVar(value=5)
        depth_spin = ttk.Spinbox(depth_frame, from_=1, to=10, width=5, textvariable=self.depth_var)
        depth_spin.pack(side=tk.LEFT)
        
        # 请求延迟
        delay_frame = ttk.Frame(advanced_frame)
        delay_frame.pack(fill=tk.X, pady=5)
        ttk.Label(delay_frame, text="请求延迟(秒):", width=10).pack(side=tk.LEFT)
        self.delay_var = tk.DoubleVar(value=0.1)
        delay_spin = ttk.Spinbox(delay_frame, from_=0.01, to=1.0, increment=0.05, width=5, textvariable=self.delay_var)
        delay_spin.pack(side=tk.LEFT)
        
        # 重试次数
        retry_frame = ttk.Frame(advanced_frame)
        retry_frame.pack(fill=tk.X, pady=5)
        ttk.Label(retry_frame, text="重试次数:", width=10).pack(side=tk.LEFT)
        self.retry_var = tk.IntVar(value=3)
        retry_spin = ttk.Spinbox(retry_frame, from_=1, to=10, width=5, textvariable=self.retry_var)
        retry_spin.pack(side=tk.LEFT)
        
        # 进度条
        self.progress = ttk.Progressbar(left_panel, orient=tk.HORIZONTAL, mode='determinate')
        self.progress.pack(fill=tk.X, pady=5)
        
        # 状态标签
        self.status_var = tk.StringVar(value="准备就绪")
        status_label = ttk.Label(left_panel, textvariable=self.status_var, font=("Arial", 9))
        status_label.pack(fill=tk.X)
        
        # 统计标签
        stats_frame = ttk.Frame(left_panel)
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_var = tk.StringVar(value="总文件: 0 | 已下载: 0 | 跳过: 0 | 错误: 0 | 大小: 0 KB")
        stats_label = ttk.Label(stats_frame, textvariable=self.stats_var, font=("Arial", 9))
        stats_label.pack(side=tk.LEFT)
        
        self.time_var = tk.StringVar(value="用时: 00:00:00")
        time_label = ttk.Label(stats_frame, textvariable=self.time_var, font=("Arial", 9))
        time_label.pack(side=tk.RIGHT)
        
        # 日志区域
        log_frame = ttk.LabelFrame(left_panel, text="操作日志")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.config(state=tk.DISABLED)
        
        # 分析结果树状视图
        self.analysis_tree = ttk.Treeview(right_panel)
        self.analysis_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 添加根节点
        structure_node = self.analysis_tree.insert("", "end", text="文件结构", open=True)
        self.analysis_tree.insert(structure_node, "end", text="HTML文件", values=("0",))
        self.analysis_tree.insert(structure_node, "end", text="JS文件", values=("0",))
        self.analysis_tree.insert(structure_node, "end", text="CSS文件", values=("0",))
        self.analysis_tree.insert(structure_node, "end", text="图片文件", values=("0",))
        self.analysis_tree.insert(structure_node, "end", text="媒体文件", values=("0",))
        self.analysis_tree.insert(structure_node, "end", text="字体文件", values=("0",))
        self.analysis_tree.insert(structure_node, "end", text="其他文件", values=("0",))
        self.analysis_tree.insert(structure_node, "end", text="总大小", values=("0 KB",))
        
        tech_node = self.analysis_tree.insert("", "end", text="技术分析", open=True)
        self.analysis_tree.insert(tech_node, "end", text="主脚本文件", values=("未知",))
        self.analysis_tree.insert(tech_node, "end", text="游戏引擎", values=("未知",))
        
        sec_node = self.analysis_tree.insert("", "end", text="安全分析", open=True)
        self.analysis_tree.insert(sec_node, "end", text="潜在漏洞", values=("0",))
        
        # 底部按钮
        bottom_frame = ttk.Frame(right_panel)
        bottom_frame.pack(fill=tk.X, pady=5)
        
        open_btn = ttk.Button(bottom_frame, text="打开目录", command=self.open_output_folder)
        open_btn.pack(side=tk.LEFT, padx=5)
        
        export_btn = ttk.Button(bottom_frame, text="导出报告", command=self.export_report)
        export_btn.pack(side=tk.RIGHT, padx=5)
        
        # 添加示例网址
        example_frame = ttk.Frame(left_panel)
        example_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(example_frame, text="示例游戏:", font=("Arial", 9)).pack(side=tk.LEFT, padx=(0, 5))
        example_urls = [
            "https://playcanv.as/e/p/Puzzle/",
            "https://playcanv.as/e/p/FlappyBird/",
            "https://playcanv.as/e/p/Blackhole/"
        ]
        
        for url in example_urls:
            example_btn = ttk.Button(example_frame, text=url.split('/')[-2], width=10, 
                                    command=lambda u=url: self.set_example_url(u))
            example_btn.pack(side=tk.LEFT, padx=2)
    
    def set_example_url(self, url):
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, url)
    
    def browse_output(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder)
    
    def log_message(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def update_stats(self):
        size_mb = self.stats['size_downloaded'] / 1024
        self.stats_var.set(
            f"总文件: {self.stats['total_files']} | " 
            f"已下载: {self.stats['downloaded']} | "
            f"跳过: {self.stats['skipped']} | "
            f"错误: {self.stats['errors']} | "
            f"大小: {size_mb:.2f} KB"
        )
        
        # 更新用时
        if self.scraping:
            elapsed = time.time() - self.start_time
            self.time_var.set(f"用时: {time.strftime('%H:%M:%S', time.gmtime(elapsed))}")
            self.root.after(1000, self.update_stats)
    
    def start_scraping(self):
        url = self.url_entry.get().strip()
        if not url or not url.startswith(('http://', 'https://')):
            messagebox.showerror("错误", "请输入有效的网址（以http://或https://开头）")
            return
            
        self.output_folder = self.output_entry.get().strip()
        if not self.output_folder:
            messagebox.showerror("错误", "请选择输出文件夹")
            return
            
        # 创建输出文件夹
        try:
            os.makedirs(self.output_folder, exist_ok=True)
        except Exception as e:
            messagebox.showerror("错误", f"无法创建输出文件夹: {str(e)}")
            return
        
        # 解析域名
        parsed_url = urlparse(url)
        self.current_domain = parsed_url.netloc
        
        # 重置状态
        self.scraping = True
        self.queue = queue.Queue()
        self.visited = set()
        self.downloaded = set()
        self.start_time = time.time()
        self.retry_count = self.retry_var.get()  # 获取重试次数
        
        # 重置统计
        self.stats = {
            'total_files': 0,
            'downloaded': 0,
            'skipped': 0,
            'errors': 0,
            'size_downloaded': 0,
            'connections': 0
        }
        
        # 重置源码分析
        self.source_analysis = {
            'html_files': 0,
            'js_files': 0,
            'css_files': 0,
            'image_files': 0,
            'media_files': 0,
            'font_files': 0,
            'other_files': 0,
            'total_size': 0,
            'main_script': '',
            'game_engine': '未知',
            'vulnerabilities': []
        }
        
        self.update_stats()
        
        # 清除日志
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        
        self.log_message(f"开始提取: {url}")
        self.log_message(f"保存到: {self.output_folder}")
        self.log_message(f"并发数: {self.concurrency_var.get()}, 深度: {self.depth_var.get()}, 延迟: {self.delay_var.get()}秒, 重试次数: {self.retry_count}")
        
        # 更新UI状态
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.analyze_btn.config(state=tk.DISABLED)
        self.status_var.set("连接服务器...")
        self.progress['value'] = 0
        
        # 设置高级选项
        self.concurrency = self.concurrency_var.get()
        self.max_depth = self.depth_var.get()
        self.delay = self.delay_var.get()
        
        # 将初始URL加入队列
        self.queue.put((url, 0, 0))  # 格式：(url, depth, retry)
        
        # 启动爬虫线程
        for i in range(self.concurrency):
            t = threading.Thread(target=self.scraper_worker, daemon=True)
            t.start()
            self.threads.append(t)
        
        # 启动统计更新
        self.update_stats()
    
    def stop_scraping(self):
        self.scraping = False
        self.status_var.set("正在停止...")
        self.log_message("提取已停止")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.analyze_btn.config(state=tk.NORMAL)
        
    def open_output_folder(self):
        if os.path.exists(self.output_folder):
            webbrowser.open(self.output_folder)
        else:
           
