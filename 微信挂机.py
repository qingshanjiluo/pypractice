import sys
import os
import time
import math
import pyautogui
import pygetwindow as gw
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QListWidget, QFileDialog, 
                             QTextEdit, QProgressBar, QMessageBox, QDesktopWidget,
                             QGroupBox, QGridLayout, QCheckBox, QLineEdit, QComboBox)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QIcon, QFont

class WeChatSender:
    """专门针对微信 4.0.5.18 版本的发送引擎"""
    def __init__(self):
        self.wechat_window = None
        self.input_box_pos = None
        self.send_button_pos = None
        self.search_box_pos = None
        self.wechat_title = "微信"  # 微信窗口标题
        
    def locate_wechat(self):
        """定位微信窗口"""
        try:
            # 查找微信窗口
            windows = gw.getWindowsWithTitle(self.wechat_title)
            if windows:
                self.wechat_window = windows[0]
                return True
            return False
        except Exception as e:
            print(f"定位微信窗口失败: {str(e)}")
            return False
            
    def activate_wechat(self):
        """激活微信窗口"""
        if self.wechat_window:
            try:
                if not self.wechat_window.isActive:
                    self.wechat_window.activate()
                    time.sleep(0.5)
                return True
            except Exception as e:
                print(f"激活微信窗口失败: {str(e)}")
                return False
        return False
        
    def locate_ui_elements(self):
        """定位微信界面元素"""
        if not self.activate_wechat():
            return False
            
        try:
            # 获取微信窗口位置
            x, y, width, height = (
                self.wechat_window.left,
                self.wechat_window.top,
                self.wechat_window.width,
                self.wechat_window.height
            )
            
            # 计算输入框位置（通常在窗口底部）
            self.input_box_pos = (x + 100, y + height - 50)
            
            # 计算发送按钮位置（在输入框右侧）
            self.send_button_pos = (x + width - 100, y + height - 40)
            
            # 计算搜索框位置（在窗口顶部）
            self.search_box_pos = (x + 100, y + 30)
            
            return True
        except Exception as e:
            print(f"定位界面元素失败: {str(e)}")
            return False
            
    def send_images(self, image_paths, receiver=None, group_size=9):
        """发送图片到微信"""
        if not self.locate_wechat() or not self.locate_ui_elements():
            return False
            
        try:
            # 如果有指定接收人，先切换到对应聊天
            if receiver:
                self.switch_to_receiver(receiver)
                
            # 计算分组
            total_images = len(image_paths)
            total_groups = math.ceil(total_images / group_size)
            
            # 分组发送
            for group_idx in range(total_groups):
                start_idx = group_idx * group_size
                end_idx = min((group_idx + 1) * group_size, total_images)
                group_images = image_paths[start_idx:end_idx]
                
                # 发送单组图片
                self.send_single_group(group_images)
                
                # 每组间隔
                time.sleep(1.5)
                
                # 发送进度（每组完成后更新）
                group_progress = int(((group_idx + 1) / total_groups) * 100)
                total_progress = int((end_idx / total_images) * 100)
                if self.update_callback:
                    self.update_callback(group_progress, total_progress, group_idx + 1)
                
            return True
        except Exception as e:
            print(f"发送图片失败: {str(e)}")
            return False
            
    def switch_to_receiver(self, receiver):
        """切换到指定聊天"""
        if not self.activate_wechat():
            return False
            
        try:
            # 点击搜索框
            pyautogui.click(*self.search_box_pos)
            time.sleep(0.5)
            
            # 清空搜索框
            pyautogui.hotkey('ctrl', 'a')
            pyautogui.press('backspace')
            time.sleep(0.3)
            
            # 输入接收人名称
            pyautogui.write(receiver)
            time.sleep(1)  # 等待搜索结果
            
            # 回车选择第一个结果
            pyautogui.press('enter')
            time.sleep(1)
            
            return True
        except Exception as e:
            print(f"切换聊天失败: {str(e)}")
            return False
            
    def send_single_group(self, image_paths):
        """发送单组图片"""
        if not self.activate_wechat():
            return False
            
        try:
            # 点击输入框激活
            pyautogui.click(*self.input_box_pos)
            time.sleep(0.3)
            
            # 打开文件选择对话框
            pyautogui.hotkey('ctrl', 'alt', 'f')  # 微信的文件选择快捷键
            time.sleep(1)
            
            # 输入文件路径
            for path in image_paths:
                # 确保路径是绝对路径
                abs_path = os.path.abspath(path)
                pyautogui.write(f'"{abs_path}"')  # 用引号包裹路径，防止空格问题
                pyautogui.press('space')  # 用空格分隔多个文件
                
            # 回车确认选择
            pyautogui.press('enter')
            time.sleep(1.5)  # 等待文件加载
            
            # 点击发送按钮
            pyautogui.click(*self.send_button_pos)
            time.sleep(0.5)
            
            return True
        except Exception as e:
            print(f"发送单组失败: {str(e)}")
            return False

    def set_update_callback(self, callback):
        """设置进度更新回调"""
        self.update_callback = callback

class SendThread(QThread):
    update_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int, int, int)  # (组进度, 总进度, 当前组号)
    finish_signal = pyqtSignal(bool)

    def __init__(self, image_paths, receiver=None, group_size=9):
        super().__init__()
        self.image_paths = image_paths
        self.receiver = receiver
        self.group_size = group_size
        self.sender = WeChatSender()
        self.sender.set_update_callback(self.update_progress)

    def run(self):
        try:
            # 尝试定位微信
            if not self.sender.locate_wechat():
                self.update_signal.emit("错误: 未找到微信窗口，请确保微信已打开并可见")
                self.finish_signal.emit(False)
                return
                
            # 发送图片
            success = self.sender.send_images(
                self.image_paths, 
                self.receiver,
                self.group_size
            )
            self.finish_signal.emit(success)
        except Exception as e:
            self.update_signal.emit(f"错误: {str(e)}")
            self.finish_signal.emit(False)
            
    def update_progress(self, group_progress, total_progress, group_number):
        """更新进度"""
        self.progress_signal.emit(group_progress, total_progress, group_number)

class WeChatSenderUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("微信4.0.5.18专版传图工具 v6.0")
        self.setGeometry(0, 0, 800, 600)
        self.center_window()
        self.initUI()
        self.image_paths = []
        self.total_images = 0
        self.total_groups = 0
        self.group_size = 9

    def center_window(self):
        """将窗口置于屏幕中央"""
        screen = QDesktopWidget().screenGeometry()
        size = self.geometry()
        self.move((screen.width() - size.width()) // 2, 
                  (screen.height() - size.height()) // 3)
    
    def initUI(self):
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # 标题
        title_label = QLabel("微信4.0.5.18专版传图工具")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50;")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 说明区域
        info_box = QGroupBox("使用说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "1. 打开微信并保持窗口可见（不要最小化）\n"
            "2. 添加要发送的图片\n"
            "3. (可选) 输入接收人名称（默认发送到当前聊天）\n"
            "4. 点击发送按钮，图片将自动分组发送\n"
            "5. 发送过程中不要操作鼠标键盘"
        )
        info_text.setFont(QFont("Arial", 10))
        info_layout.addWidget(info_text)
        info_box.setLayout(info_layout)
        main_layout.addWidget(info_box)

        # 接收人设置
        receiver_box = QGroupBox("接收人设置")
        receiver_layout = QVBoxLayout()
        self.receiver_input = QLineEdit()
        self.receiver_input.setPlaceholderText("留空则发送到当前聊天窗口")
        receiver_layout.addWidget(self.receiver_input)
        
        self.current_chat_check = QCheckBox("发送到当前聊天窗口（推荐）")
        self.current_chat_check.setChecked(True)
        receiver_layout.addWidget(self.current_chat_check)
        
        receiver_box.setLayout(receiver_layout)
        main_layout.addWidget(receiver_box)

        # 图片列表区域
        list_box = QGroupBox("图片管理")
        list_layout = QVBoxLayout()
        
        # 分组设置
        group_layout = QHBoxLayout()
        group_layout.addWidget(QLabel("每组图片数量:"))
        self.group_size_combo = QComboBox()
        self.group_size_combo.addItems(["1", "3", "6", "9"])
        self.group_size_combo.setCurrentText("9")
        group_layout.addWidget(self.group_size_combo)
        group_layout.addStretch()
        list_layout.addLayout(group_layout)
        
        # 图片计数和分组信息
        count_layout = QHBoxLayout()
        self.image_count_label = QLabel("已选择: 0 张图片")
        self.group_count_label = QLabel("将分为: 0 组发送")
        count_layout.addWidget(self.image_count_label)
        count_layout.addStretch()
        count_layout.addWidget(self.group_count_label)
        list_layout.addLayout(count_layout)
        
        self.image_list = QListWidget()
        self.image_list.setMinimumHeight(150)
        list_layout.addWidget(self.image_list)
        
        # 按钮组
        btn_layout = QGridLayout()
        btn_layout.setHorizontalSpacing(10)
        btn_layout.setVerticalSpacing(10)
        
        self.add_btn = QPushButton("添加图片")
        self.add_btn.setIcon(QIcon.fromTheme("document-open"))
        self.add_btn.setStyleSheet("padding: 8px;")
        self.add_btn.clicked.connect(self.add_images)
        btn_layout.addWidget(self.add_btn, 0, 0)
        
        self.add_folder_btn = QPushButton("添加文件夹")
        self.add_folder_btn.setIcon(QIcon.fromTheme("folder"))
        self.add_folder_btn.setStyleSheet("padding: 8px;")
        self.add_folder_btn.clicked.connect(self.add_folder)
        btn_layout.addWidget(self.add_folder_btn, 0, 1)
        
        self.clear_btn = QPushButton("清空列表")
        self.clear_btn.setIcon(QIcon.fromTheme("edit-clear"))
        self.clear_btn.setStyleSheet("padding: 8px; background-color: #e74c3c; color: white;")
        self.clear_btn.clicked.connect(self.clear_images)
        btn_layout.addWidget(self.clear_btn, 1, 0)
        
        self.send_btn = QPushButton("开始发送")
        self.send_btn.setIcon(QIcon.fromTheme("mail-send"))
        self.send_btn.setStyleSheet("padding: 8px; background-color: #27ae60; color: white; font-weight: bold;")
        self.send_btn.clicked.connect(self.send_images)
        btn_layout.addWidget(self.send_btn, 1, 1)
        
        list_layout.addLayout(btn_layout)
        list_box.setLayout(list_layout)
        main_layout.addWidget(list_box)

        # 进度区域
        progress_box = QGroupBox("发送进度")
        progress_layout = QVBoxLayout()
        
        # 组进度
        group_layout = QHBoxLayout()
        group_layout.addWidget(QLabel("当前组进度:"))
        self.group_progress_bar = QProgressBar()
        group_layout.addWidget(self.group_progress_bar, 1)
        progress_layout.addLayout(group_layout)
        
        # 总进度
        total_layout = QHBoxLayout()
        total_layout.addWidget(QLabel("总进度:"))
        self.total_progress_bar = QProgressBar()
        total_layout.addWidget(self.total_progress_bar, 1)
        progress_layout.addLayout(total_layout)
        
        # 当前组信息
        self.current_group_label = QLabel("准备发送...")
        self.current_group_label.setAlignment(Qt.AlignCenter)
        self.current_group_label.setStyleSheet("font-weight: bold; color: #e67e22;")
        progress_layout.addWidget(self.current_group_label)
        
        progress_box.setLayout(progress_layout)
        main_layout.addWidget(progress_box)

        # 日志输出
        log_box = QGroupBox("操作日志")
        log_layout = QVBoxLayout()
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9f9;
                border: 1px solid #ecf0f1;
                border-radius: 3px;
                padding: 8px;
                font-family: Consolas, Monaco, monospace;
                font-size: 11px;
            }
        """)
        log_layout.addWidget(self.log_output)
        log_box.setLayout(log_layout)
        main_layout.addWidget(log_box)

        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)
        
        # 初始化进度条
        self.group_progress_bar.setValue(0)
        self.total_progress_bar.setValue(0)
        
        # 设置样式
        self.apply_styles()

    def apply_styles(self):
        """应用统一样式"""
        # 进度条样式
        progress_style = """
            QProgressBar {
                border: 1px solid #3498db;
                border-radius: 5px;
                text-align: center;
                height: 20px;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                width: 10px;
            }
        """
        self.group_progress_bar.setStyleSheet(progress_style)
        self.total_progress_bar.setStyleSheet(progress_style.replace("#3498db", "#2ecc71"))
        
        # 按钮样式
        button_style = """
            QPushButton {
                padding: 6px;
                border-radius: 4px;
                border: 1px solid #bdc3c7;
            }
            QPushButton:hover {
                background-color: #ecf0f1;
            }
        """
        self.add_btn.setStyleSheet(button_style)
        self.add_folder_btn.setStyleSheet(button_style)
        self.clear_btn.setStyleSheet(button_style + "background-color: #e74c3c; color: white;")
        self.send_btn.setStyleSheet(button_style + "background-color: #27ae60; color: white; font-weight: bold;")

    def add_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择图片", "", 
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if files:
            self.add_files_to_list(files)
    
    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择图片文件夹")
        if folder:
            # 获取文件夹中所有图片
            image_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.gif')
            files = []
            for root, _, filenames in os.walk(folder):
                for filename in filenames:
                    if filename.lower().endswith(image_extensions):
                        files.append(os.path.join(root, filename))
            
            if files:
                self.add_files_to_list(files)
            else:
                QMessageBox.warning(self, "提示", "文件夹中没有找到图片文件")

    def add_files_to_list(self, files):
        """添加文件到列表并更新计数"""
        self.image_paths.extend(files)
        
        # 更新列表显示
        for file in files:
            self.image_list.addItem(os.path.basename(file))
            
        # 更新计数
        self.update_image_count()
        
        self.log(f"已添加 {len(files)} 张图片")

    def update_image_count(self):
        """更新图片计数和分组信息"""
        self.total_images = len(self.image_paths)
        self.group_size = int(self.group_size_combo.currentText())
        self.total_groups = math.ceil(self.total_images / self.group_size) if self.group_size > 0 else 0
        
        self.image_count_label.setText(f"已选择: {self.total_images} 张图片")
        self.group_count_label.setText(f"将分为: {self.total_groups} 组发送")

    def clear_images(self):
        self.image_paths.clear()
        self.image_list.clear()
        self.total_images = 0
        self.total_groups = 0
        self.update_image_count()
        self.log("已清空图片列表")

    def send_images(self):
        if not self.image_paths:
            QMessageBox.warning(self, "错误", "请先添加图片")
            return
            
        # 获取接收人
        receiver = None
        if not self.current_chat_check.isChecked():
            receiver = self.receiver_input.text().strip()
            if not receiver:
                QMessageBox.warning(self, "错误", "请输入接收人名称或选择发送到当前聊天")
                return
        
        self.log(f"开始发送 {self.total_images} 张图片，共分为 {self.total_groups} 组")
        self.send_btn.setEnabled(False)
        self.group_progress_bar.setValue(0)
        self.total_progress_bar.setValue(0)
        
        # 启动发送线程
        self.thread = SendThread(
            self.image_paths, 
            receiver,
            self.group_size
        )
        self.thread.update_signal.connect(self.log)
        self.thread.progress_signal.connect(self.update_progress)
        self.thread.finish_signal.connect(self.send_finished)
        self.thread.start()

    def update_progress(self, group_progress, total_progress, group_number):
        """更新进度条"""
        self.group_progress_bar.setValue(group_progress)
        self.total_progress_bar.setValue(total_progress)
        total_groups = math.ceil(len(self.image_paths) / self.group_size)
        self.current_group_label.setText(f"正在发送第 {group_number}/{total_groups} 组")

    def send_finished(self, success):
        self.send_btn.setEnabled(True)
        if success:
            self.log("所有图片发送完成！")
            QMessageBox.information(self, "成功", "所有图片已成功发送！")
        else:
            self.log("发送失败，请检查微信状态")
            QMessageBox.critical(self, "失败", "图片发送失败，请检查微信是否已打开并可见")

    def log(self, message):
        timestamp = time.strftime("%H:%M:%S", time.localtime())
        self.log_output.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        self.log_output.verticalScrollBar().setValue(
            self.log_output.verticalScrollBar().maximum()
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用样式
    app.setStyle("Fusion")
    
    # 设置高DPI支持
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    window = WeChatSenderUI()
    window.show()
    sys.exit(app.exec_())
