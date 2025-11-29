import requests
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import json
import time

class BiliFollowerCrawler:
    def __init__(self, root):
        self.root = root
        self.root.title("B站粉丝分析工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        self.create_widgets()
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://www.bilibili.com/'
        }
    
    def create_widgets(self):
        # 顶部输入区域
        input_frame = ttk.Frame(self.root, padding=10)
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Cookie:").grid(row=0, column=0, sticky=tk.W)
        self.cookie_entry = ttk.Entry(input_frame, width=70)
        self.cookie_entry.grid(row=0, column=1, padx=5, sticky=tk.W+tk.E)
        ttk.Label(input_frame, text="用户MID:").grid(row=1, column=0, sticky=tk.W)
        self.mid_entry = ttk.Entry(input_frame, width=20)
        self.mid_entry.grid(row=1, column=1, padx=5, sticky=tk.W)
        
        self.start_btn = ttk.Button(input_frame, text="开始获取", command=self.start_crawling)
        self.start_btn.grid(row=1, column=2, padx=10)
        
        # 进度条
        self.progress = ttk.Progressbar(self.root, orient=tk.HORIZONTAL, mode='determinate')
        self.progress.pack(fill=tk.X, padx=10, pady=5)
        
        # 结果展示区域
        result_frame = ttk.Frame(self.root, padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        self.tab_control = ttk.Notebook(result_frame)
        self.all_fans_tab = ttk.Frame(self.tab_control)
        self.mutual_fans_tab = ttk.Frame(self.tab_control)
        
        self.tab_control.add(self.all_fans_tab, text='所有粉丝')
        self.tab_control.add(self.mutual_fans_tab, text='互关粉丝')
        self.tab_control.pack(fill=tk.BOTH, expand=True)
        
        # 所有粉丝列表
        self.all_fans_text = scrolledtext.ScrolledText(
            self.all_fans_tab, wrap=tk.WORD, height=20
        )
        self.all_fans_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 互关粉丝列表
        self.mutual_fans_text = scrolledtext.ScrolledText(
            self.mutual_fans_tab, wrap=tk.WORD, height=20
        )
        self.mutual_fans_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 底部状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def start_crawling(self):
        cookie = self.cookie_entry.get().strip()
        mid = self.mid_entry.get().strip()
        
        if not cookie:
            messagebox.showerror("错误", "请输入Cookie")
            return
        if not mid:
            messagebox.showerror("错误", "请输入用户MID")
            return
        
        self.status_var.set("正在获取粉丝数据...")
        self.start_btn.config(state=tk.DISABLED)
        self.progress['value'] = 0
        
        # 在新线程中运行爬虫
        threading.Thread(
            target=self.crawl_followers,
            args=(mid, cookie),
            daemon=True
        ).start()
    
    def crawl_followers(self, mid, cookie):
        try:
            # 获取粉丝列表
            followers = self.get_followers(mid, cookie)
            if not followers:
                self.status_var.set("获取粉丝失败")
                return
                
            # 获取关注列表
            followings = self.get_followings(mid, cookie)
            
            # 找出互关粉丝
            mutual_fans = [fan for fan in followers if fan['mid'] in followings]
            
            # 更新UI
            self.root.after(0, self.update_results, followers, mutual_fans)
            self.root.after(0, lambda: self.status_var.set(f"完成! 总粉丝: {len(followers)}, 互关粉丝: {len(mutual_fans)}"))
            
        except Exception as e:
            self.root.after(0, lambda: self.status_var.set(f"错误: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.start_btn.config(state=tk.NORMAL))
    
    def get_followers(self, mid, cookie):
        followers = []
        page = 1
        total_pages = 1
        
        while page <= total_pages:
            url = f"https://api.bilibili.com/x/relation/followers"
            params = {
                'vmid': mid,
                'pn': page,
                'ps': 50,
                'order': 'desc',
                'jsonp': 'jsonp'
            }
            
            cookies = {'SESSDATA': cookie}
            response = self.session.get(url, headers=self.headers, params=params, cookies=cookies)
            
            if response.status_code != 200:
                raise Exception(f"请求失败: {response.status_code}")
                
            data = response.json()
            if data['code'] != 0:
                raise Exception(f"API错误: {data['message']}")
                
            total_pages = data['data']['total'] // 50 + 1
            for fan in data['data']['list']:
                followers.append({
                    'mid': fan['mid'],
                    'name': fan['uname'],
                    'sign': fan['sign']
                })
            
            # 更新进度
            progress_value = min(100, int(page / total_pages * 100))
            self.root.after(0, lambda: self.progress.config(value=progress_value))
            self.root.after(0, lambda: self.status_var.set(f"获取粉丝中: {page}/{total_pages}页"))
            
            page += 1
            time.sleep(0.5)  # 避免请求过快
        
        return followers
    
    def get_followings(self, mid, cookie):
        followings = set()
        page = 1
        total_pages = 1
        
        while page <= total_pages:
            url = f"https://api.bilibili.com/x/relation/followings"
            params = {
                'vmid': mid,
                'pn': page,
                'ps': 50,
                'order': 'desc',
                'jsonp': 'jsonp'
            }
            
            cookies = {'SESSDATA': cookie}
            response = self.session.get(url, headers=self.headers, params=params, cookies=cookies)
            
            if response.status_code != 200:
                raise Exception(f"请求失败: {response.status_code}")
                
            data = response.json()
            if data['code'] != 0:
                raise Exception(f"API错误: {data['message']}")
                
            total_pages = data['data']['total'] // 50 + 1
            for following in data['data']['list']:
                followings.add(following['mid'])
            
            page += 1
            time.sleep(0.5)
        
        return followings
    
    def update_results(self, all_fans, mutual_fans):
        # 更新所有粉丝标签页
        self.all_fans_text.delete(1.0, tk.END)
        for fan in all_fans:
            self.all_fans_text.insert(tk.END, f"{fan['name']} (ID: {fan['mid']})\n")
            self.all_fans_text.insert(tk.END, f"签名: {fan['sign']}\n")
            self.all_fans_text.insert(tk.END, "-"*50 + "\n")
        
        # 更新互关粉丝标签页
        self.mutual_fans_text.delete(1.0, tk.END)
        for fan in mutual_fans:
            self.mutual_fans_text.insert(tk.END, f"{fan['name']} (ID: {fan['mid']})\n")
            self.mutual_fans_text.insert(tk.END, f"签名: {fan['sign']}\n")
            self.mutual_fans_text.insert(tk.END, "-"*50 + "\n")
        
        self.progress['value'] = 100

if __name__ == "__main__":
    root = tk.Tk()
    app = BiliFollowerCrawler(root)
    root.mainloop()
