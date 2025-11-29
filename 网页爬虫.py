import os
import requests
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from threading import Thread
from queue import Queue
from concurrent.futures import ThreadPoolExecutor

class MediaDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("网页媒体下载器 v3.0")
        self.root.geometry("1000x700")
        
        # 初始化变量
        self.media_types = [("图片", "image", True), ("视频", "video", False), ("音频", "audio", False), ("文档", "document", False)]
        self.download_queue = Queue()
        self.running = False
        self.max_recursion_depth = 3
        self.max_links_per_page = 10
        self.max_threads = 5
        self.retry_count = 3
        self.proxies = None
        self.log_file = "download_log.txt"
        self.downloaded_files = 0
        self.total_size = 0
        self.avg_speed = 0
        
        # 创建UI组件
        self.create_widgets()
        self.setup_logging()

    def create_widgets(self):
        """创建界面组件"""
        # 顶部控制面板
        control_frame = ttk.Frame(self.root, padding=10)
        control_frame.pack(fill=tk.X)

        # URL输入
        ttk.Label(control_frame, text="目标URL:").grid(row=0, column=0, sticky=tk.W)
        self.url_entry = ttk.Entry(control_frame, width=60)
        self.url_entry.grid(row=0, column=1, padx=5, sticky=tk.EW)

        # 保存路径选择
        ttk.Label(control_frame, text="保存路径:").grid(row=1, column=0, sticky=tk.W)
        self.path_entry = ttk.Entry(control_frame, width=60)
        self.path_entry.grid(row=1, column=1, padx=5, sticky=tk.EW)
        ttk.Button(control_frame, text="浏览...", command=self.select_save_path).grid(row=1, column=2)

        # 媒体类型选择
        self.type_vars = []
        type_frame = ttk.LabelFrame(control_frame, text="下载类型", padding=10)
        type_frame.grid(row=2, column=0, columnspan=3, sticky=tk.EW, pady=5)
        for text, _, default in self.media_types:
            var = tk.BooleanVar(value=default)
            self.type_vars.append(var)
            ttk.Checkbutton(type_frame, text=text, variable=var).pack(side=tk.LEFT, padx=10)

        # 高级选项
        options_frame = ttk.LabelFrame(self.root, text="高级选项", padding=10)
        options_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(options_frame, text="最大递归深度:").grid(row=0, column=0, sticky=tk.W)
        self.recursion_depth_var = tk.IntVar(value=self.max_recursion_depth)
        ttk.Entry(options_frame, textvariable=self.recursion_depth_var, width=10).grid(row=0, column=1, padx=5)

        ttk.Label(options_frame, text="每页最大链接数:").grid(row=1, column=0, sticky=tk.W)
        self.links_per_page_var = tk.IntVar(value=self.max_links_per_page)
        ttk.Entry(options_frame, textvariable=self.links_per_page_var, width=10).grid(row=1, column=1, padx=5)

        ttk.Label(options_frame, text="最大重试次数:").grid(row=2, column=0, sticky=tk.W)
        self.retry_count_var = tk.IntVar(value=self.retry_count)
        ttk.Entry(options_frame, textvariable=self.retry_count_var, width=10).grid(row=2, column=1, padx=5)

        # 控制按钮
        btn_frame = ttk.Frame(control_frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=10)
        self.start_btn = ttk.Button(btn_frame, text="开始抓取", command=self.toggle_download, width=15)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="清除日志", command=self.clear_log, width=15).pack(side=tk.LEFT, padx=5)

        # 进度条
        self.progress = ttk.Progressbar(control_frame, orient=tk.HORIZONTAL, mode='determinate')
        self.progress.grid(row=4, column=0, columnspan=3, sticky=tk.EW, pady=5)

        # 日志区域
        log_frame = ttk.LabelFrame(self.root, text="下载日志", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.log_text = tk.Text(log_frame, wrap=tk.WORD, state='disabled')
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 下载统计
        stats_frame = ttk.LabelFrame(self.root, text="下载统计", padding=10)
        stats_frame.pack(fill=tk.X, padx=10, pady=5)
        self.stats_label = ttk.Label(stats_frame, text="已下载文件: 0, 总大小: 0 MB, 平均速度: 0 KB/s")
        self.stats_label.pack()

    def setup_logging(self):
        """配置日志队列处理"""
        self.root.after(100, self.process_log_queue)

    def select_save_path(self):
        """选择保存路径"""
        path = filedialog.askdirectory()
        if path:
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, path)

    def toggle_download(self):
        """切换下载状态"""
        if not self.running:
            self.start_download()
        else:
            self.stop_download()

    def start_download(self):
        """启动下载任务"""
        url = self.url_entry.get().strip()
        save_path = self.path_entry.get().strip()

        # 更新用户自定义选项
        self.max_recursion_depth = self.recursion_depth_var.get()
        self.max_links_per_page = self.links_per_page_var.get()
        self.retry_count = self.retry_count_var.get()

        # 输入验证
        if not self.validate_input(url, save_path):
            return

        self.running = True
        self.start_btn.config(text="停止抓取")
        self.progress['value'] = 0

        # 启动下载线程
        Thread(target=self.download_task, args=(url, save_path, 0), daemon=True).start()

    def validate_input(self, url, save_path):
        """验证用户输入"""
        if not url.startswith("http"):
            self.show_error("请输入有效的URL地址（以http/https开头）")
            return False

        if not os.path.exists(save_path):
            self.show_error("保存路径不存在，请重新选择")
            return False

        if not any(var.get() for var in self.type_vars):
            self.show_error("请至少选择一种下载类型")
            return False

        return True

    def stop_download(self):
        """停止下载"""
        self.running = False
        self.start_btn.config(text="开始抓取")
        self.log("下载已停止")

    def download_task(self, url, save_path, depth=0):
        """下载任务主逻辑，支持递归深度限制和多线程下载"""
        if depth > self.max_recursion_depth:
            self.log(f"已达到最大递归深度：{depth}")
            return

        try:
            self.log(f"开始解析页面（深度 {depth}）：{url}")
            
            # 获取页面内容
            response = requests.get(url, timeout=15, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }, proxies=self.proxies)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 收集媒体链接
            media_links = []
            if self.type_vars[0].get():  # 图片
                media_links += self.find_images(soup, url)
            if self.type_vars[1].get():  # 视频
                media_links += self.find_videos(soup, url)
            if self.type_vars[2].get():  # 音频
                media_links += self.find_audios(soup, url)
            if self.type_vars[3].get():  # 文档
                media_links += self.find_documents(soup, url)
            
            if not media_links:
                self.log("未找到符合条件的媒体文件")
                return
            
            total = len(media_links)
            self.log(f"找到 {total} 个媒体文件，开始下载...")
            
            # 创建保存目录
            media_dir = os.path.join(save_path, "downloaded_media")
            os.makedirs(media_dir, exist_ok=True)
            
            # 多线程下载文件
            success_count = 0
            with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
                futures = {
                    executor.submit(self.retry_download, link, os.path.join(media_dir, self.get_filename(link))): link
                    for link in media_links
                }
                for idx, future in enumerate(futures, 1):
                    if not self.running:
                        break
                    try:
                        future.result()
                        success_count += 1
                        self.log(f"[{idx}/{total}] 下载成功：{futures[future]}")
                        self.update_progress(idx / total * 100)
                    except Exception as e:
                        self.log(f"[{idx}/{total}] 下载失败：{futures[future]}，错误：{str(e)}")
            
            self.log(f"下载完成，成功 {success_count}/{total} 个文件")
            
            # 递归爬取下一级链接
            self.log(f"开始爬取下一级链接（深度 {depth + 1}）...")
            next_links = self.find_next_links(soup, url)
            for idx, next_link in enumerate(next_links[:self.max_links_per_page], 1):
                if not self.running:
                    break
                self.log(f"递归爬取第 {idx} 个链接：{next_link}")
                self.download_task(next_link, save_path, depth + 1)
            
        except Exception as e:
            self.log(f"发生错误：{str(e)}")
        finally:
            if depth == 0:  # 仅在顶层任务完成时重置按钮状态
                self.running = False
                self.root.after(100, lambda: self.start_btn.config(text="开始抓取"))

    def retry_download(self, url, save_path):
        """带重试机制的文件下载"""
        for attempt in range(self.retry_count):
            try:
                self.download_file(url, save_path)
                return
            except Exception as e:
                self.log(f"下载失败，重试 {attempt + 1}/{self.retry_count}：{str(e)}")
        raise Exception("多次尝试下载失败")

    def find_next_links(self, soup, base_url):
        """查找页面中的下一级链接"""
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = urljoin(base_url, href)
            if self.is_valid_url(full_url):
                links.append(full_url)
        return links

    def is_valid_url(self, url):
        """验证URL是否有效"""
        parsed = urlparse(url)
        return bool(parsed.netloc) and bool(parsed.scheme)

    def find_images(self, soup, base_url):
        """查找所有图片链接（支持更多格式）"""
        links = []
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if src and src.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')):
                links.append(urljoin(base_url, src))
        return links

    def find_videos(self, soup, base_url):
        """查找所有视频链接（支持更多格式）"""
        links = []
        for video in soup.find_all('video'):
            src = video.get('src')
            if src and src.lower().endswith(('.mp4', '.webm', '.ogg', '.mkv', '.avi')):
                links.append(urljoin(base_url, src))
        return links

    def find_audios(self, soup, base_url):
        """查找所有音频链接"""
        links = []
        for audio in soup.find_all('audio'):
            src = audio.get('src')
            if src and src.lower().endswith(('.mp3', '.wav', '.flac')):
                links.append(urljoin(base_url, src))
        return links

    def find_documents(self, soup, base_url):
        """查找所有文档链接"""
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            if href and href.lower().endswith(('.pdf', '.docx', '.xlsx', '.pptx')):
                links.append(urljoin(base_url, href))
        return links

    def get_filename(self, url):
        """从URL提取文件名"""
        path = urlparse(url).path
        filename = os.path.basename(path)
        if not filename:
            filename = f"file_{hash(url)}"
        filename = "".join(c for c in filename if c.isalnum() or c in ('_', '-', '.'))
        return filename

    def download_file(self, url, save_path):
        """下载单个文件，支持断点续传"""
        headers = {}
        if os.path.exists(save_path):
            downloaded_size = os.path.getsize(save_path)
            headers['Range'] = f'bytes={downloaded_size}-'
        else:
            downloaded_size = 0

        with requests.get(url, stream=True, timeout=15, headers=headers, proxies=self.proxies) as r:
            r.raise_for_status()
            total_size = int(r.headers.get('Content-Length', 0)) + downloaded_size
            with open(save_path, 'ab') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if not self.running:
                        raise Exception("用户中断")
                    f.write(chunk)
                    self.update_progress((downloaded_size + f.tell()) / total_size * 100)

    def log(self, message):
        """线程安全日志记录并持久化"""
        self.download_queue.put(message)
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(message + '\n')

    def process_log_queue(self):
        """处理日志队列"""
        while not self.download_queue.empty():
            msg = self.download_queue.get()
            self.log_text.configure(state='normal')
            self.log_text.insert(tk.END, msg + '\n')
            self.log_text.see(tk.END)
            self.log_text.configure(state='disabled')
        self.root.after(100, self.process_log_queue)

    def update_progress(self, value):
        """更新进度条"""
        self.progress['value'] = value
        self.root.update_idletasks()

    def clear_log(self):
        """清除日志"""
        self.log_text.configure(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.configure(state='disabled')

    def show_error(self, message):
        """显示错误弹窗"""
        messagebox.showerror("输入错误", message)

if __name__ == "__main__":
    root = tk.Tk()
    app = MediaDownloaderApp(root)
    root.mainloop()