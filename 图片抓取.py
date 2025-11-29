import os
import requests
from bs4 import BeautifulSoup
from tkinter import Tk, Label, Entry, Button, Text, filedialog, messagebox
from PIL import Image
from io import BytesIO

# 网络爬虫模块
def search_keyword(keyword):
    url = f"https://www.google.com/search?q={keyword}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    return response.text

def extract_links(html):
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    for link in soup.find_all('a'):
        href = link.get('href')
        if href and href.startswith('/url?q='):
            links.append(href.split('&sa=U&ved=')[0].replace('/url?q=', ''))
    return links

def download_page(url, save_path):
    response = requests.get(url)
    if response.status_code == 200:
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(response.text)
        return True
    return False

def download_image(url, save_path):
    response = requests.get(url)
    if response.status_code == 200:
        with open(save_path, 'wb') as f:
            f.write(response.content)
        return True
    return False

# 用户界面模块
class WebScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Web Scraper")

        self.keyword_label = Label(root, text="Keyword:")
        self.keyword_label.pack()

        self.keyword_entry = Entry(root, width=50)
        self.keyword_entry.pack()

        self.search_button = Button(root, text="Search", command=self.search)
        self.search_button.pack()

        self.result_text = Text(root, height=10, width=50)
        self.result_text.pack()

        self.download_button = Button(root, text="Download Pages", command=self.download_pages)
        self.download_button.pack()

        self.download_image_button = Button(root, text="Download Images", command=self.download_images)
        self.download_image_button.pack()

        self.save_path = os.getcwd()

    def search(self):
        keyword = self.keyword_entry.get()
        if not keyword:
            messagebox.showwarning("Warning", "Please enter a keyword.")
            return

        html = search_keyword(keyword)
        links = extract_links(html)
        self.result_text.delete(1.0, 'end')
        for link in links:
            self.result_text.insert('end', link + "\n")

    def download_pages(self):
        links = self.result_text.get(1.0, 'end').strip().split('\n')
        save_path = filedialog.askdirectory(initialdir=self.save_path)
        if not save_path:
            return

        for link in links:
            filename = link.split('/')[-1] + '.html'
            save_path_full = os.path.join(save_path, filename)
            if download_page(link, save_path_full):
                self.result_text.insert('end', f"Downloaded: {filename}\n")

    def download_images(self):
        links = self.result_text.get(1.0, 'end').strip().split('\n')
        save_path = filedialog.askdirectory(initialdir=self.save_path)
        if not save_path:
            return

        for link in links:
            try:
                html = requests.get(link).text
                soup = BeautifulSoup(html, 'html.parser')
                images = [img.get('src') for img in soup.find_all('img')]
                for img_url in images:
                    if img_url:
                        img_url = requests.compat.urljoin(link, img_url)
                        filename = img_url.split('/')[-1]
                        save_path_full = os.path.join(save_path, filename)
                        if download_image(img_url, save_path_full):
                            self.result_text.insert('end', f"Downloaded: {filename}\n")
            except Exception as e:
                print(f"Error downloading images from {link}: {e}")

if __name__ == "__main__":
    root = Tk()
    app = WebScraperApp(root)
    root.mainloop()
