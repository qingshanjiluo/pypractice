import pyautogui
import cv2
import numpy as np
import time
import re
from geopy.distance import geodesic
from pynput import keyboard, mouse

# ===== 配置参数 =====
BASE_COORDS = (39.9042, 116.4074)  # 围栏中心坐标（北京）
GEO_FENCE_RANGE = (0.5, 0.3)       # 经纬度浮动范围
BLACKLIST = ["DestroyerX", "PirateKing"]
PRIORITY_SHIPS = ["Aircraft Carrier", "Supply Ship"]
EXECUTE_HP_THRESHOLD = 30  # 斩杀线阈值

# ===== 地理围栏控制 =====
def check_boundary(current_pos):
    """检查是否在电子围栏内"""
    dist = geodesic(current_pos, BASE_COORDS).kilometers
    return dist < 50  # 50公里范围内

def auto_return_if_outside():
    current_pos = get_current_gps()  # 从游戏API获取当前坐标
    if not check_boundary(current_pos):
        pyautogui.press('F3')  # 触发折跃技能
        time.sleep(2)
        pyautogui.click(x=800, y=600)  # 点击安全坐标
        log("触发越界折跃！")

# ===== 战斗AI核心 =====
def attack_target(target_type):
    """根据目标类型选择武器"""
    if target_type == "BLACKLIST":
        pyautogui.press('4')  # 超视距导弹
    elif target_type == "LOW_HP":
        pyautogui.press('3')  # 量子鱼雷
    else:
        pyautogui.press('1')  # 等离子炮

def find_and_attack():
    """通过图像识别定位目标"""
    screenshot = pyautogui.screenshot()
    img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    # 识别敌人轮廓（示例：红色血条）
    red_mask = cv2.inRange(img, (0, 0, 200), (100, 100, 255))
    contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > 50:  # 过滤小噪点
            center_x, center_y = x + w//2, y + h//2
            pyautogui.moveTo(center_x + np.random.randint(-12, 12), 
                             center_y + np.random.randint(-12, 12))
            pyautogui.click()
            attack_target(decide_target_type(img, x, y))  # 决策目标类型

# ===== 油井资源管理 =====
def capture_oil_well():
    """占领最近的可用油井"""
    oil_well_pos = detect_oil_well()  # 图像识别油井位置
    if oil_well_pos:
        pyautogui.moveTo(oil_well_pos)
        pyautogui.rightClick()  # 交互菜单
        time.sleep(0.5)
        pyautogui.click(x=oil_well_pos[0]+100, y=oil_well_pos[1])  # 点击"占领"

# ===== 通信自动化 =====
def handle_chat_message(msg):
    """处理聊天消息"""
    if "申请加入队伍" in msg and "Lv.17" in msg:
        pyautogui.press('F5')  # 通过申请
        
    if "@救援" in msg:
        send_response("支援已出发，预计到达时间：120秒")

# ===== 主循环 =====
def main_loop():
    log("脚本已启动！")
    while running:
        auto_return_if_outside()
        find_and_attack()
        capture_oil_well()
        time.sleep(max(0.5, np.random.normal(0.65, 0.12)))  # 随机延迟

# ===== 热键监听 =====
def on_press(key):
    if key == keyboard.Key.f10:
        global running
        running = not running
        log(f"脚本已 {'启动' if running else '停止'}")

# 启动监听
listener = keyboard.Listener(on_press=on_press)
listener.start()
