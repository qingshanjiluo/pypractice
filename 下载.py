import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import hashlib
import time
import random

def download_images(url, output_folder='images', headers=None, max_images=50):
    """
    下载网页中的所有图片，特别优化用于目标网站
    :param url: 目标网页URL
    :param output_folder: 图片保存目录
    :param headers: 自定义请求头
    :param max_images: 最大下载图片数量
    """
    # 创建输出文件夹
    os.makedirs(output_folder, exist_ok=True)
    
    # 默认请求头
    if not headers:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://www.jiesfrv.top/',
            'Connection': 'keep-alive'
        }
    
    # 获取网页内容
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        html_content = response.text
    except Exception as e:
        print(f"网页请求失败: {e}")
        return
    
    # 解析HTML
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 识别文章正文区域 - 根据目标网站结构调整
    content_areas = []
    
    # 尝试常见文章容器选择器
    possible_selectors = [
        'article.post',  # 文章容器
        'div.post-content',  # 文章内容
        'div.entry-content',  # 内容区域
        'div.content',  # 通用内容
        'div.article',  # 文章区域
        'div#content'  # 内容ID
    ]
    
    for selector in possible_selectors:
        content_areas = soup.select(selector)
        if content_areas:
            break
    
    # 如果没有找到特定区域，使用整个页面
    if not content_areas:
        content_areas = [soup]
    
    # 收集所有图片URL
    image_urls = set()
    
    # 提取正文区域内的图片
    for content in content_areas:
        # 提取img标签
        for img in content.find_all('img'):
            src = img.get('src') or img.get('data-src') or img.get('data-original')
            if src and not src.startswith('data:image'):  # 排除Base64图片
                full_url = urljoin(url, src)
                image_urls.add(full_url)
    
    # 提取meta标签中的图片
    for meta in soup.find_all('meta'):
        if 'property' in meta.attrs and meta['property'].lower() in ['og:image', 'twitter:image']:
            img_url = urljoin(url, meta['content'])
            image_urls.add(img_url)
    
    # 下载图片
    downloaded = 0
    for img_url in image_urls:
        if downloaded >= max_images:
            break
            
        try:
            # 获取图片内容
            img_response = requests.get(img_url, headers=headers, stream=True, timeout=15)
            img_response.raise_for_status()
            
            # 从URL生成唯一文件名
            url_hash = hashlib.md5(img_url.encode()).hexdigest()[:8]
            ext = os.path.splitext(img_url)[1][:5]  # 获取扩展名
            if not ext or '.' not in ext:
                ext = '.jpg'  # 默认扩展名
            filename = f"{url_hash}{ext}"
            filepath = os.path.join(output_folder, filename)
            
            # 如果文件已存在，跳过下载
            if os.path.exists(filepath):
                print(f"文件已存在，跳过: {filename}")
                continue
                
            # 保存图片
            with open(filepath, 'wb') as f:
                for chunk in img_response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"下载成功: {img_url} -> {filename}")
            downloaded += 1
            
            # 随机延迟避免被封
            time.sleep(random.uniform(0.5, 1.5))
            
        except Exception as e:
            print(f"下载失败 {img_url}: {str(e)}")
    
    print(f"\n下载完成! 共成功下载 {downloaded}/{len(image_urls)} 张图片到 {output_folder} 目录")

def main():
    # 目标网址
    target_url = "https://h4jxz6.jiesfrv.top/archives/126615/"
    
    # 自定义请求头
    custom_headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://www.jiesfrv.top/',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-User': '?1',
        'Pragma': 'no-cache',
        'Cache-Control': 'no-cache'
    }
    
    # 下载图片
    download_images(
        target_url,
        output_folder='Fansly_写真合集',
        headers=custom_headers,
        max_images=100
    )

if __name__ == "__main__":
    main()
