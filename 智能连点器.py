import pyautogui
import time
import threading
import json
import os
import keyboard
import tkinter as tk
from tkinter import filedialog

PRESET_FILE = "clicker_presets.json"
stop_flag = False
recorded_trajectory = []

def save_preset(name, interval, count, mode):
    presets = load_presets()
    presets[name] = {"interval": interval, "count": count, "mode": mode}
    with open(PRESET_FILE, "w") as f:
        json.dump(presets, f)
    print(f"预设 '{name}' 已保存！")

def load_presets():
    if os.path.exists(PRESET_FILE):
        with open(PRESET_FILE, "r") as f:
            return json.load(f)
    return {}

def import_presets():
    file_path = filedialog.askopenfilename(title="选择预设文件", filetypes=[("JSON 文件", "*.json")])
    if file_path:
        try:
            with open(file_path, "r") as f:
                imported_presets = json.load(f)
            presets = load_presets()
            presets.update(imported_presets)
            with open(PRESET_FILE, "w") as f:
                json.dump(presets, f)
            print(f"成功导入预设文件：{file_path}")
        except Exception as e:
            print(f"导入失败：{e}")

def record_trajectory():
    global recorded_trajectory
    recorded_trajectory = []
    print("开始记录轨迹，按下 'ESC' 键停止记录。")
    while True:
        if keyboard.is_pressed('esc'):
            print("轨迹记录完成。")
            break
        x, y = pyautogui.position()
        recorded_trajectory.append((x, y))
        time.sleep(0.1)

def clicker(interval, count, mode, trajectory=False, repeat_trajectory=False, repeat_times=1, double_click=False):
    global stop_flag
    print(f"开始连点：模式={mode}，间隔={interval}秒，共点击={count}次。")
    for i in range(count):
        if stop_flag:
            print("连点已停止！")
            break
        if trajectory and recorded_trajectory:
            for _ in range(repeat_times):
                for x, y in recorded_trajectory:
                    if stop_flag:
                        break
                    pyautogui.moveTo(x, y, duration=0.1)
                    if double_click:
                        pyautogui.doubleClick()
                    elif mode == "single":
                        pyautogui.click()
                    elif mode == "right":
                        pyautogui.rightClick()
                    time.sleep(interval)
        elif not trajectory:
            if double_click:
                pyautogui.doubleClick()
            elif mode == "single":
                pyautogui.click()
            elif mode == "right":
                pyautogui.rightClick()
        print(f"已点击 {i + 1} 次")
        time.sleep(interval)
    print("连点完成！")

def start_clicker(interval, count, mode, delay, trajectory, repeat_trajectory, repeat_times, double_click):
    global stop_flag
    stop_flag = False
    if delay > 0:
        print(f"将在 {delay} 秒后开始连点...")
        time.sleep(delay)
    clicker(interval, count, mode, trajectory, repeat_trajectory, repeat_times, double_click)

def stop_clicker():
    global stop_flag
    stop_flag = True

def show_timer_window(interval, count, mode, delay, trajectory, repeat_trajectory, repeat_times, double_click):
    def start_action():
        root.destroy()
        click_thread = threading.Thread(target=start_clicker, args=(interval, count, mode, delay, trajectory, repeat_trajectory, repeat_times, double_click))
        click_thread.start()

    root = tk.Tk()
    root.title("智能连点器")
    root.geometry("300x150")
    label = tk.Label(root, text=f"将在 {delay} 秒后启动", font=("Arial", 14))
    label.pack(pady=20)
    start_button = tk.Button(root, text="立即启动", command=start_action, font=("Arial", 12))
    start_button.pack(pady=10)
    stop_button = tk.Button(root, text="紧急停止", command=stop_clicker, font=("Arial", 12))
    stop_button.pack(pady=10)
    root.mainloop()

def main():
    global stop_flag
    while True:
        print("欢迎使用智能连点器！")
        presets = load_presets()
        if presets:
            print("可用预设：")
            for name, preset in presets.items():
                print(f"- {name}: 间隔={preset['interval']}秒, 次数={preset['count']}, 模式={preset['mode']}")
        print("1. 使用预设")
        print("2. 自定义设置")
        print("3. 导入预设")
        print("4. 记录轨迹")
        print("5. 退出")
        choice = input("请选择操作（1/2/3/4/5）：")
        
        if choice == "1" and presets:
            preset_name = input("请输入预设名称：")
            if preset_name in presets:
                preset = presets[preset_name]
                interval = preset["interval"]
                count = preset["count"]
                mode = preset["mode"]
                delay = int(input("请输入延迟启动时间（秒，默认为 0）：") or 0)
                trajectory = input("是否启用轨迹模仿点击？（y/n，默认为 n）：").lower() == "y"
                repeat_trajectory = input("是否重复轨迹？（y/n，默认为 n）：").lower() == "y"
                repeat_times = int(input("轨迹重复次数（默认为 1）：") or 1)
                double_click = input("是否启用双击模式？（y/n，默认为 n）：").lower() == "y"
            else:
                print("预设不存在！")
                continue
        elif choice == "2":
            interval = float(input("请输入点击间隔时间（秒）："))
            count = int(input("请输入点击次数："))
            mode = input("请选择点击模式（single: 单击, double: 双击, right: 右键，默认为 single）：") or "single"
            delay = int(input("请输入延迟启动时间（秒，默认为 0）：") or 0)
            trajectory = input("是否启用轨迹模仿点击？（y/n，默认为 n）：").lower() == "y"
            repeat_trajectory = input("是否重复轨迹？（y/n，默认为 n）：").lower() == "y"
            repeat_times = int(input("轨迹重复次数（默认为 1）：") or 1)
            double_click = input("是否启用双击模式？（y/n，默认为 n）：").lower() == "y"
            save = input("是否保存为预设？（y/n）：").lower()
            if save == "y":
                preset_name = input("请输入预设名称：")
                save_preset(preset_name, interval, count, mode)
        elif choice == "3":
            import_presets()
            continue
        elif choice == "4":
            record_trajectory()
            continue
        elif choice == "5":
            print("退出程序。")
            break
        else:
            print("无效选择，请重新输入！")
            continue

        print("按下 'ESC' 键可随时停止连点！")
        keyboard.add_hotkey('esc', stop_clicker)
        show_timer_window(interval, count, mode, delay, trajectory, repeat_trajectory, repeat_times, double_click)

if __name__ == "__main__":
    main()
