import PyInstaller.__main__
import os
import base64
from PIL import Image
import io

# 创建支付二维码图片（示例）
def create_pay_image():
    try:
        # 创建一个简单的二维码图片
        from PIL import Image, ImageDraw, ImageFont
        
        img = Image.new('RGB', (180, 180), color='white')
        draw = ImageDraw.Draw(img)
        
        # 绘制二维码边框
        draw.rectangle([20, 20, 160, 160], outline="#00A1D6", width=2)
        
        # 添加文字
        try:
            font = ImageFont.truetype("simkai.ttf", 20)
        except:
            font = ImageFont.load_default()
        draw.text((50, 75), "微信支付", fill="#00A1D6", font=font)
        draw.text((40, 110), "支持开发者", fill="#FF3270", font=font)
        
        return img
    except:
        return None

# 创建必要的资源文件
def create_resources():
    # 创建输出目录
    os.makedirs("resources", exist_ok=True)
    
    # 创建支付二维码图片
    pay_img = create_pay_image()
    if pay_img:
        pay_img.save("resources/pay.jpg")
    
    # 创建B站图标
    try:
        icon_url = "https://www.bilibili.com/favicon.ico"
        response = requests.get(icon_url, timeout=5)
        with open("resources/bilibili.ico", "wb") as f:
            f.write(response.content)
    except:
        pass

# 打包应用
def build_app():
    # 创建资源文件
    create_resources()
    
    # 打包参数
    PyInstaller.__main__.run([
        'bilibili_downloader.py',
        '--onefile',
        '--windowed',
        '--icon=resources/bilibili.ico',
        '--name=哔哩哔哩全能下载器_四方之极_5.0',
        '--add-data=resources;resources',
        '--hidden-import=requests',
        '--hidden-import=PIL',
        '--hidden-import=ffmpeg',
        '--hidden-import=yt_dlp',
        '--clean'
    ])

if __name__ == "__main__":
    build_app()
