import requests
import re
from fontTools.ttLib import TTFont
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin
import xml.etree.ElementTree as ET

def get_bilibili_homepage():
    """获取B站首页HTML"""
    url = "https://www.bilibili.com/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.text

def find_font_css(html):
    """从HTML中找到包含字体图标的CSS文件链接"""
    soup = BeautifulSoup(html, 'html.parser')
    # 查找包含字体图标的CSS文件
    css_links = []
    for link in soup.find_all('link', rel='stylesheet'):
        href = link.get('href')
        if href and 'css' in href:
            css_links.append(href)
    
    # 优先选择可能包含图标的CSS
    for css_link in css_links:
        if 'min' in css_link or 'index' in css_link:
            return css_link
    return css_links[0] if css_links else None

def extract_font_url(css_url):
    """从CSS文件中提取WOFF字体URL"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    response = requests.get(css_url, headers=headers)
    response.raise_for_status()
    css_content = response.text
    
    # 使用正则表达式查找WOFF字体URL
    woff_pattern = r"url\(['\"]?(.*?\.woff)['\"]?\)"
    woff_matches = re.findall(woff_pattern, css_content)
    
    if woff_matches:
        # 取最后一个匹配项（通常是最新的字体文件）
        return woff_matches[-1]
    return None

def download_font(font_url, output_dir='output'):
    """下载WOFF字体文件"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Referer": "https://www.bilibili.com/"
    }
    
    response = requests.get(font_url, headers=headers)
    response.raise_for_status()
    
    font_filename = os.path.basename(font_url).split('?')[0]  # 去除查询参数
    font_path = os.path.join(output_dir, font_filename)
    
    with open(font_path, 'wb') as f:
        f.write(response.content)
    
    return font_path

def find_icon_glyph(font_path, icon_name='tv'):
    """在字体文件中查找小电视图标对应的字符编码"""
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    reverse_cmap = {v: k for k, v in cmap.items()}
    
    # 尝试查找可能的图标名称
    possible_names = [icon_name, 'television', 'bilibili', 'logo', 'icon']
    
    for name in possible_names:
        for glyph_name in reverse_cmap:
            if name in glyph_name.lower():
                unicode_value = reverse_cmap[glyph_name]
                return unicode_value, glyph_name
    
    # 如果没有找到，返回第一个图标
    first_glyph = list(font.getGlyphOrder())[1]  # 跳过第一个通常是.notdef
    return reverse_cmap.get(first_glyph, None), first_glyph

def extract_glyph_to_svg(font_path, glyph_name, output_dir='output'):
    """将指定字形提取为SVG文件"""
    font = TTFont(font_path)
    
    # 创建SVG结构
    svg = ET.Element('svg', xmlns="http://www.w3.org/2000/svg", viewBox="0 0 1000 1000")
    
    # 获取字形轮廓
    glyph_set = font.getGlyphSet()
    glyph = glyph_set[glyph_name]
    
    # 解析轮廓数据
    if hasattr(glyph, '_glyph'):
        contours = glyph._glyph.coordinates
        end_pts = glyph._glyph.endPtsOfContours
        flags = glyph._glyph.flags
        
        path_data = []
        start_idx = 0
        
        for end_idx in end_pts:
            contour = contours[start_idx:end_idx+1]
            contour_flags = flags[start_idx:end_idx+1]
            
            # 移动到第一个点
            path_data.append(f"M{contour[0][0]},{contour[0][1]}")
            
            # 处理曲线和直线
            for i in range(1, len(contour)):
                x, y = contour[i]
                # 简单处理 - 实际应该根据flags判断曲线类型
                path_data.append(f"L{x},{y}")
            
            # 闭合路径
            path_data.append("Z")
            start_idx = end_idx + 1
        
        path_str = " ".join(path_data)
        
        # 添加路径到SVG
        ET.SubElement(svg, 'path', d=path_str, fill="#000000")
    
    # 保存SVG文件
    svg_filename = f"bilibili_{glyph_name}.svg"
    svg_path = os.path.join(output_dir, svg_filename)
    
    # 美化XML输出
    ET.indent(svg)
    tree = ET.ElementTree(svg)
    tree.write(svg_path, encoding='utf-8', xml_declaration=True)
    
    return svg_path

def extract_bilibili_tv_icon():
    """主函数：提取B站小电视图标"""
    print("正在获取B站首页...")
    html = get_bilibili_homepage()
    
    print("查找CSS文件...")
    css_url = find_font_css(html)
    if not css_url:
        print("未找到CSS文件!")
        return
    
    # 确保URL是完整的
    if not css_url.startswith('http'):
        css_url = urljoin("https://www.bilibili.com/", css_url)
    
    print(f"找到CSS文件: {css_url}")
    
    print("提取字体URL...")
    font_url = extract_font_url(css_url)
    if not font_url:
        print("未找到字体文件!")
        return
    
    # 确保字体URL是完整的
    if not font_url.startswith('http'):
        font_url = urljoin(css_url, font_url)
    
    print(f"找到字体文件: {font_url}")
    
    print("下载字体文件...")
    font_path = download_font(font_url)
    print(f"字体已保存到: {font_path}")
    
    print("查找小电视图标...")
    unicode_value, glyph_name = find_icon_glyph(font_path)
    
    if not unicode_value:
        print("未找到小电视图标!")
        return
    
    print(f"找到图标: Unicode U+{hex(unicode_value)[2:].upper()}, 字形名称: {glyph_name}")
    
    print("提取图标为SVG...")
    svg_path = extract_glyph_to_svg(font_path, glyph_name)
    
    print(f"小电视图标已保存为: {svg_path}")
    print("完成!")

if __name__ == "__main__":
    extract_bilibili_tv_icon()
