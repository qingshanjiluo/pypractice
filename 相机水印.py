import sys
import os
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QLineEdit, QComboBox, 
                             QPushButton, QHBoxLayout, QVBoxLayout, QGridLayout, QGroupBox, 
                             QFileDialog, QSlider, QCheckBox, QTextEdit, QMessageBox)
from PyQt5.QtGui import QPixmap, QImage, QPainter, QFont, QColor, QPen, QFontDatabase
from PyQt5.QtCore import Qt, QSize

class CameraWatermarkApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("专业相机水印生成器")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2c3e50;
                color: #ecf0f1;
            }
            QGroupBox {
                border: 1px solid #3498db;
                border-radius: 8px;
                margin-top: 1ex;
                font-size: 12px;
                color: #3498db;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 5px;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 12px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QLineEdit, QComboBox, QTextEdit {
                background-color: #34495e;
                color: #ecf0f1;
                border: 1px solid #3498db;
                border-radius: 4px;
                padding: 5px;
            }
            QSlider::groove:horizontal {
                border: 1px solid #bbb;
                background: #34495e;
                height: 8px;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #3498db;
                border: 1px solid #2980b9;
                width: 16px;
                margin: -4px 0;
                border-radius: 8px;
            }
            QCheckBox {
                color: #ecf0f1;
                font-size: 12px;
            }
        """)
        
        # 默认值
        self.defaults = {
            "brand": "SONY",
            "model": "ILCE-7M4",
            "iso": "100",
            "aperture": "f/1.8",
            "focal_length": "50mm",
            "author": "摄影艺术家",
            "title": "精美摄影作品",
            "location": "巴黎, 法国",
            "exposure": "+0.3",
            "note": "这张照片拍摄于清晨时分，捕捉了城市苏醒的瞬间",
            "bar_height": 100,
            "bar_opacity": 180,
            "text_color": "#ffffff",
            "bar_color": "#000000",
            "font_size": 16,
            "font_family": "Arial"
        }
        
        # 初始化UI
        self.init_ui()
        self.current_image = None
        self.logo_image = None
        
        # 加载默认图片
        self.load_default_image()
        
    def init_ui(self):
        # 主布局
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        
        # 左侧面板 - 预览
        left_panel = QVBoxLayout()
        left_panel.setContentsMargins(10, 10, 10, 10)
        
        # 图片预览区域
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(600, 400)
        self.image_label.setStyleSheet("background-color: #34495e; border-radius: 8px;")
        left_panel.addWidget(self.image_label)
        
        # 添加图片按钮
        self.add_image_btn = QPushButton("上传图片")
        self.add_image_btn.clicked.connect(self.load_image)
        left_panel.addWidget(self.add_image_btn)
        
        # 保存图片按钮
        self.save_btn = QPushButton("保存带水印图片")
        self.save_btn.clicked.connect(self.save_image)
        self.save_btn.setStyleSheet("background-color: #27ae60;")
        left_panel.addWidget(self.save_btn)
        
        # 右侧面板 - 控制
        right_panel = QVBoxLayout()
        right_panel.setContentsMargins(10, 10, 10, 10)
        
        # 基本参数组
        basic_group = QGroupBox("基本参数")
        basic_layout = QGridLayout()
        
        self.brand_edit = self.create_input("品牌:", self.defaults["brand"], 0, 0, basic_layout)
        self.model_edit = self.create_input("型号:", self.defaults["model"], 0, 1, basic_layout)
        self.iso_edit = self.create_input("ISO:", self.defaults["iso"], 1, 0, basic_layout)
        self.aperture_edit = self.create_input("光圈:", self.defaults["aperture"], 1, 1, basic_layout)
        self.focal_length_edit = self.create_input("焦距:", self.defaults["focal_length"], 2, 0, basic_layout)
        self.exposure_edit = self.create_input("曝光补偿:", self.defaults["exposure"], 2, 1, basic_layout)
        
        basic_group.setLayout(basic_layout)
        right_panel.addWidget(basic_group)
        
        # 自定义信息组
        custom_group = QGroupBox("自定义信息")
        custom_layout = QGridLayout()
        
        self.author_edit = self.create_input("作者:", self.defaults["author"], 0, 0, custom_layout)
        self.title_edit = self.create_input("标题:", self.defaults["title"], 0, 1, custom_layout)
        self.location_edit = self.create_input("位置:", self.defaults["location"], 1, 0, custom_layout)
        
        # 品牌标志上传
        self.logo_btn = QPushButton("上传品牌标志")
        self.logo_btn.clicked.connect(self.load_logo)
        custom_layout.addWidget(QLabel("品牌标志:"), 1, 1)
        custom_layout.addWidget(self.logo_btn, 1, 2)
        
        custom_group.setLayout(custom_layout)
        right_panel.addWidget(custom_group)
        
        # 备注信息
        note_group = QGroupBox("备注")
        note_layout = QVBoxLayout()
        self.note_edit = QTextEdit()
        self.note_edit.setPlainText(self.defaults["note"])
        self.note_edit.textChanged.connect(self.update_preview)
        note_layout.addWidget(self.note_edit)
        note_group.setLayout(note_layout)
        right_panel.addWidget(note_group)
        
        # 样式设置组
        style_group = QGroupBox("样式设置")
        style_layout = QGridLayout()
        
        # 字体设置
        self.font_family_combo = QComboBox()
        self.font_family_combo.addItems(["Arial", "Times New Roman", "Courier New", "Verdana", "Georgia", "Impact"])
        self.font_family_combo.setCurrentText(self.defaults["font_family"])
        self.font_family_combo.currentIndexChanged.connect(self.update_preview)
        style_layout.addWidget(QLabel("字体:"), 0, 0)
        style_layout.addWidget(self.font_family_combo, 0, 1)
        
        # 字体大小
        self.font_size_slider = QSlider(Qt.Horizontal)
        self.font_size_slider.setRange(8, 36)
        self.font_size_slider.setValue(self.defaults["font_size"])
        self.font_size_slider.valueChanged.connect(self.update_preview)
        style_layout.addWidget(QLabel("字体大小:"), 1, 0)
        style_layout.addWidget(self.font_size_slider, 1, 1)
        
        # 文字颜色
        self.text_color_btn = QPushButton("选择文字颜色")
        self.text_color_btn.clicked.connect(self.choose_text_color)
        style_layout.addWidget(QLabel("文字颜色:"), 2, 0)
        style_layout.addWidget(self.text_color_btn, 2, 1)
        
        # 水印条高度
        self.bar_height_slider = QSlider(Qt.Horizontal)
        self.bar_height_slider.setRange(60, 200)
        self.bar_height_slider.setValue(self.defaults["bar_height"])
        self.bar_height_slider.valueChanged.connect(self.update_preview)
        style_layout.addWidget(QLabel("水印条高度:"), 3, 0)
        style_layout.addWidget(self.bar_height_slider, 3, 1)
        
        # 水印条颜色
        self.bar_color_btn = QPushButton("选择水印条颜色")
        self.bar_color_btn.clicked.connect(self.choose_bar_color)
        style_layout.addWidget(QLabel("水印条颜色:"), 4, 0)
        style_layout.addWidget(self.bar_color_btn, 4, 1)
        
        # 水印条透明度
        self.bar_opacity_slider = QSlider(Qt.Horizontal)
        self.bar_opacity_slider.setRange(50, 255)
        self.bar_opacity_slider.setValue(self.defaults["bar_opacity"])
        self.bar_opacity_slider.valueChanged.connect(self.update_preview)
        style_layout.addWidget(QLabel("水印条透明度:"), 5, 0)
        style_layout.addWidget(self.bar_opacity_slider, 5, 1)
        
        style_group.setLayout(style_layout)
        right_panel.addWidget(style_group)
        
        # 添加布局到主窗口
        main_layout.addLayout(left_panel, 60)
        main_layout.addLayout(right_panel, 40)
        
        # 连接信号
        self.connect_input_signals()
        
    def create_input(self, label, default, row, col, layout):
        layout.addWidget(QLabel(label), row, col)
        edit = QLineEdit(default)
        edit.textChanged.connect(self.update_preview)
        layout.addWidget(edit, row, col+1)
        return edit
        
    def connect_input_signals(self):
        # 连接所有输入控件的信号
        inputs = [
            self.brand_edit, self.model_edit, self.iso_edit, 
            self.aperture_edit, self.focal_length_edit, self.exposure_edit,
            self.author_edit, self.title_edit, self.location_edit
        ]
        
        for input in inputs:
            input.textChanged.connect(self.update_preview)
    
    def load_default_image(self):
        # 创建默认图片
        width, height = 800, 600
        image = QImage(width, height, QImage.Format_RGB32)
        image.fill(QColor(70, 70, 70))
        
        # 绘制示例图片
        painter = QPainter(image)
        painter.setPen(QColor(150, 150, 150))
        painter.setFont(QFont("Arial", 24))
        painter.drawText(image.rect(), Qt.AlignCenter, "上传图片预览区域\n\n点击上方按钮上传您的照片")
        painter.end()
        
        self.current_image = image
        self.update_preview()
    
    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "", 
            "图片文件 (*.jpg *.jpeg *.png *.bmp)"
        )
        
        if file_path:
            image = QImage(file_path)
            if image.isNull():
                QMessageBox.warning(self, "错误", "无法加载图片")
                return
            
            # 保持原始方向
            self.current_image = image
            self.update_preview()
    
    def load_logo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择品牌标志", "", 
            "图片文件 (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if file_path:
            self.logo_image = QImage(file_path)
            if self.logo_image.isNull():
                QMessageBox.warning(self, "错误", "无法加载品牌标志")
                return
            
            self.update_preview()
    
    def choose_text_color(self):
        color = QColor(self.defaults["text_color"])
        new_color = QColorDialog.getColor(color, self, "选择文字颜色")
        if new_color.isValid():
            self.defaults["text_color"] = new_color.name()
            self.update_preview()
    
    def choose_bar_color(self):
        color = QColor(self.defaults["bar_color"])
        new_color = QColorDialog.getColor(color, self, "选择水印条颜色")
        if new_color.isValid():
            self.defaults["bar_color"] = new_color.name()
            self.update_preview()
    
    def update_preview(self):
        if self.current_image is None:
            return
        
        # 创建水印图片
        img = self.current_image.copy()
        
        # 获取参数
        bar_height = self.bar_height_slider.value()
        bar_opacity = self.bar_opacity_slider.value()
        font_size = self.font_size_slider.value()
        font_family = self.font_family_combo.currentText()
        text_color = QColor(self.defaults["text_color"])
        bar_color = QColor(self.defaults["bar_color"])
        
        # 调整图片大小以适应预览
        preview_width = self.image_label.width() - 20
        preview_height = self.image_label.height() - 20
        
        # 计算新尺寸，保持宽高比
        img_ratio = img.width() / img.height()
        preview_ratio = preview_width / preview_height
        
        if img_ratio > preview_ratio:
            # 图片比预览区域宽
            new_width = preview_width
            new_height = int(preview_width / img_ratio)
        else:
            # 图片比预览区域高
            new_height = preview_height
            new_width = int(preview_height * img_ratio)
        
        # 缩放图片
        scaled_img = img.scaled(new_width, new_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        
        # 创建完整预览图（带水印条）
        full_height = new_height + bar_height
        preview_img = QImage(new_width, full_height, QImage.Format_RGB32)
        preview_img.fill(QColor(50, 50, 50))
        
        # 绘制原始图片
        painter = QPainter(preview_img)
        painter.drawImage(0, 0, scaled_img)
        
        # 绘制顶部标题
        title = self.title_edit.text()
        if title:
            title_font = QFont(font_family, font_size + 4, QFont.Bold)
            painter.setFont(title_font)
            painter.setPen(text_color)
            
            title_rect = painter.boundingRect(0, 10, new_width, 50, Qt.AlignCenter, title)
            painter.drawText(title_rect, Qt.AlignCenter, title)
        
        # 绘制底部水印条
        bar_color.setAlpha(bar_opacity)
        painter.fillRect(0, new_height, new_width, bar_height, bar_color)
        
        # 设置水印文字字体
        info_font = QFont(font_family, font_size)
        painter.setFont(info_font)
        painter.setPen(text_color)
        
        # 绘制相机参数
        params = [
            self.brand_edit.text(),
            self.model_edit.text(),
            f"ISO {self.iso_edit.text()}",
            self.aperture_edit.text(),
            self.focal_length_edit.text(),
            f"EV {self.exposure_edit.text()}"
        ]
        
        # 过滤空参数
        params = [p for p in params if p]
        param_text = " | ".join(params)
        
        # 绘制参数
        param_y = new_height + 20
        painter.drawText(20, param_y, param_text)
        
        # 绘制作者（右侧）
        author = self.author_edit.text()
        if author:
            author_text = f"© {author}"
            author_width = painter.fontMetrics().width(author_text)
            painter.drawText(new_width - author_width - 20, param_y, author_text)
        
        # 绘制位置
        location = self.location_edit.text()
        if location:
            location_y = param_y + 30
            painter.drawText(20, location_y, location)
        
        # 绘制品牌标志
        if self.logo_image and not self.logo_image.isNull():
            logo_size = 40
            logo = self.logo_image.scaled(logo_size, logo_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            painter.drawImage(20, new_height + bar_height - logo_size - 10, logo)
        
        # 绘制备注
        note = self.note_edit.toPlainText()
        if note:
            note_font = QFont(font_family, font_size - 2)
            painter.setFont(note_font)
            
            note_y = new_height + bar_height - 40
            note_rect = painter.boundingRect(60, note_y, new_width - 80, 40, Qt.AlignLeft | Qt.AlignTop, note)
            painter.drawText(note_rect, note)
        
        painter.end()
        
        # 显示预览
        self.image_label.setPixmap(QPixmap.fromImage(preview_img))
    
    def save_image(self):
        if self.current_image is None:
            QMessageBox.warning(self, "错误", "请先上传图片")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存图片", "", 
            "JPEG 图片 (*.jpg);;PNG 图片 (*.png)"
        )
        
        if file_path:
            # 创建水印图片
            img = self.current_image.copy()
            
            # 获取参数
            bar_height = self.bar_height_slider.value()
            bar_opacity = self.bar_opacity_slider.value()
            font_size = self.font_size_slider.value()
            font_family = self.font_family_combo.currentText()
            text_color = QColor(self.defaults["text_color"])
            bar_color = QColor(self.defaults["bar_color"])
            
            # 创建完整图片（带水印条）
            full_height = img.height() + bar_height
            full_img = QImage(img.width(), full_height, QImage.Format_ARGB32)
            full_img.fill(Qt.transparent)
            
            # 绘制原始图片
            painter = QPainter(full_img)
            painter.drawImage(0, 0, img)
            
            # 绘制顶部标题
            title = self.title_edit.text()
            if title:
                title_font = QFont(font_family, font_size + 8, QFont.Bold)
                painter.setFont(title_font)
                painter.setPen(text_color)
                
                title_rect = painter.boundingRect(0, 20, img.width(), 70, Qt.AlignCenter, title)
                painter.drawText(title_rect, Qt.AlignCenter, title)
            
            # 绘制底部水印条
            bar_color.setAlpha(bar_opacity)
            painter.fillRect(0, img.height(), img.width(), bar_height, bar_color)
            
            # 设置水印文字字体
            info_font = QFont(font_family, font_size + 2)
            painter.setFont(info_font)
            painter.setPen(text_color)
            
            # 绘制相机参数
            params = [
                self.brand_edit.text(),
                self.model_edit.text(),
                f"ISO {self.iso_edit.text()}",
                self.aperture_edit.text(),
                self.focal_length_edit.text(),
                f"EV {self.exposure_edit.text()}"
            ]
            
            # 过滤空参数
            params = [p for p in params if p]
            param_text = " | ".join(params)
            
            # 绘制参数
            param_y = img.height() + 30
            painter.drawText(40, param_y, param_text)
            
            # 绘制作者（右侧）
            author = self.author_edit.text()
            if author:
                author_text = f"© {author}"
                author_width = painter.fontMetrics().width(author_text)
                painter.drawText(img.width() - author_width - 40, param_y, author_text)
            
            # 绘制位置
            location = self.location_edit.text()
            if location:
                location_y = param_y + 40
                painter.drawText(40, location_y, location)
            
            # 绘制品牌标志
            if self.logo_image and not self.logo_image.isNull():
                logo_size = 60
                logo = self.logo_image.scaled(logo_size, logo_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                painter.drawImage(40, img.height() + bar_height - logo_size - 20, logo)
            
            # 绘制备注
            note = self.note_edit.toPlainText()
            if note:
                note_font = QFont(font_family, font_size)
                painter.setFont(note_font)
                
                note_y = img.height() + bar_height - 50
                note_rect = painter.boundingRect(120, note_y, img.width() - 160, 50, Qt.AlignLeft | Qt.AlignTop, note)
                painter.drawText(note_rect, note)
            
            painter.end()
            
            # 保存图片
            if file_path.lower().endswith(".jpg") or file_path.lower().endswith(".jpeg"):
                full_img.save(file_path, "JPEG", 95)
            else:
                full_img.save(file_path, "PNG")
            
            QMessageBox.information(self, "保存成功", "图片已成功保存！")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CameraWatermarkApp()
    window.show()
    sys.exit(app.exec_())
