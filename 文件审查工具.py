import os
import shutil
import sys
from datetime import datetime
from PIL import Image
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QListWidget, QMessageBox, QCheckBox, QGroupBox,
                             QLineEdit, QTextEdit, QSplitter, QProgressBar, 
                             QListWidgetItem, QTreeWidget, QTreeWidgetItem,
                             QComboBox, QTabWidget, QRadioButton, QButtonGroup,
                             QFrame, QSizePolicy, QScrollArea)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize, QDate
from PyQt5.QtGui import QFont, QColor, QPixmap, QIcon, QPalette
from PyQt5.QtGui import QImage

class FileReviewWorker(QThread):
    progress = pyqtSignal(int)
    result = pyqtSignal(list)
    finished = pyqtSignal()
    
    def __init__(self, folder_a, folder_b, file_extensions, include_subdirs):
        super().__init__()
        self.folder_a = folder_a
        self.folder_b = folder_b
        self.file_extensions = file_extensions
        self.include_subdirs = include_subdirs
        self.cancel = False
        
    def run(self):
        try:
            files_a = self.get_files_with_metadata(self.folder_a, True)
            files_b = self.get_files_with_metadata(self.folder_b, True)
            
            missing_files = []
            total = len(files_a)
            for i, (file_path, file_info) in enumerate(files_a.items()):
                if self.cancel:
                    return
                    
                self.progress.emit(int((i + 1) * 100 / total))
                
                if self.file_extensions:
                    ext = os.path.splitext(file_path)[1].lower()
                    if ext not in self.file_extensions:
                        continue
                
                file_basename = os.path.basename(file_path)
                file_found = False
                
                for b_file_path, b_file_info in files_b.items():
                    b_file_basename = os.path.basename(b_file_path)
                    if file_basename == b_file_basename:
                        file_found = True
                        break
                
                if not file_found:
                    missing_files.append((file_path, file_info))
            
            self.result.emit(missing_files)
        except Exception as e:
            self.result.emit([(f"错误: {str(e)}", {})])
        finally:
            self.finished.emit()
            
    def get_files_with_metadata(self, folder, include_subdirs):
        file_dict = {}
        for root, dirs, files in os.walk(folder):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, folder)
                stat = os.stat(full_path)
                file_dict[rel_path] = {
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime),
                    'created': datetime.fromtimestamp(stat.st_ctime),
                    'extension': os.path.splitext(file)[1].lower()
                }
                    
        return file_dict
        
    def cancel_operation(self):
        self.cancel = True

class FilePreviewWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout(self)
        
        self.preview_title = QLabel("文件预览")
        self.preview_title.setAlignment(Qt.AlignCenter)
        self.preview_title.setStyleSheet("font-weight: bold; font-size: 14px; margin: 10px;")
        layout.addWidget(self.preview_title)
        
        self.preview_area = QLabel()
        self.preview_area.setAlignment(Qt.AlignCenter)
        self.preview_area.setMinimumSize(300, 300)
        self.preview_area.setStyleSheet("border: 1px solid #ccc; background-color: #f8f8f8;")
        self.preview_area.setText("选择文件进行预览")
        layout.addWidget(self.preview_area)
        
        info_group = QGroupBox("文件信息")
        info_layout = QVBoxLayout()
        
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(150)
        info_layout.addWidget(self.info_text)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        btn_layout = QHBoxLayout()
        self.copy_btn = QPushButton("复制此文件")
        self.copy_btn.setEnabled(False)
        self.copy_btn.clicked.connect(self.copy_file)
        btn_layout.addWidget(self.copy_btn)
        
        self.open_btn = QPushButton("打开所在文件夹")
        self.open_btn.setEnabled(False)
        self.open_btn.clicked.connect(self.open_folder)
        btn_layout.addWidget(self.open_btn)
        
        layout.addLayout(btn_layout)
        
    def set_file_info(self, file_path, file_info, source_folder):
        self.current_file_path = file_path
        self.source_folder = source_folder
        self.full_path = os.path.join(source_folder, file_path)
        
        info_text = f"文件名: {os.path.basename(file_path)}\n"
        info_text += f"路径: {file_path}\n"
        info_text += f"大小: {self.format_size(file_info['size'])}\n"
        info_text += f"修改时间: {file_info['modified'].strftime('%Y-%m-%d %H:%M:%S')}\n"
        info_text += f"创建时间: {file_info['created'].strftime('%Y-%m-%d %H:%M:%S')}\n"
        info_text += f"类型: {file_info['extension']}"
        
        self.info_text.setText(info_text)
        
        self.preview_file(file_path)
        
        self.copy_btn.setEnabled(True)
        self.open_btn.setEnabled(True)
        
    def format_size(self, size):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"
        
    def preview_file(self, file_path):
        file_ext = os.path.splitext(file_path)[1].lower()
        full_path = os.path.join(self.source_folder, file_path)
        
        try:
            if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff']:
                img = Image.open(full_path)
                img.thumbnail((400, 400), Image.Resampling.LANCZOS)
                
                if img.mode == "RGB":
                    r, g, b = img.split()
                    img = Image.merge("RGB", (b, g, r))
                elif img.mode == "RGBA":
                    r, g, b, a = img.split()
                    img = Image.merge("RGBA", (b, g, r, a))
                elif img.mode == "L":
                    img = img.convert("RGBA")
                
                img_data = img.tobytes("raw", "RGBA")
                qimg = QImage(img_data, img.size[0], img.size[1], QImage.Format_RGBA8888)
                pixmap = QPixmap.fromImage(qimg)
                self.preview_area.setPixmap(pixmap)
                
            elif file_ext in ['.txt', '.log', '.csv', '.xml', '.json', '.html', '.htm', '.md']:
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read(1000)
                        if len(content) >= 1000:
                            content += "..."
                        self.preview_area.setText(content)
                except:
                    self.preview_area.setText("无法预览文本内容")
                    
            else:
                self.preview_area.setText(f"不支持预览 {file_ext} 格式的文件")
                
        except Exception as e:
            self.preview_area.setText(f"预览错误: {str(e)}")
            
    def copy_file(self):
        target_folder = QFileDialog.getExistingDirectory(self, "选择目标文件夹")
        if not target_folder:
            return
            
        dst_path = os.path.join(target_folder, os.path.basename(self.current_file_path))
        
        dst_dir = os.path.dirname(dst_path)
        if not os.path.exists(dst_dir):
            os.makedirs(dst_dir)
            
        try:
            shutil.copy2(self.full_path, dst_path)
            QMessageBox.information(self, "成功", f"文件已复制到:\n{dst_path}")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"复制文件时出错: {str(e)}")
            
    def open_folder(self):
        folder_path = os.path.dirname(self.full_path)
        if os.path.exists(folder_path):
            if sys.platform == 'win32':
                os.startfile(folder_path)
            elif sys.platform == 'darwin':
                os.system(f'open "{folder_path}"')
            else:
                os.system(f'xdg-open "{folder_path}"')
        else:
            QMessageBox.warning(self, "错误", "文件夹不存在")

class FileReviewTool(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.folder_a = ""
        self.folder_b = ""
        self.worker = None
        self.missing_files = []
        
    def initUI(self):
        self.setWindowTitle('文件审查工具 - 按文件名比较')
        self.setGeometry(100, 100, 1200, 800)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        splitter = QSplitter(Qt.Horizontal)
        
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        folder_group = QGroupBox("文件夹选择")
        folder_layout = QVBoxLayout()
        
        a_layout = QHBoxLayout()
        self.a_label = QLabel("源文件夹A: 未选择")
        self.a_label.setWordWrap(True)
        a_btn = QPushButton("选择文件夹A")
        a_btn.clicked.connect(self.select_folder_a)
        a_layout.addWidget(self.a_label, 4)
        a_layout.addWidget(a_btn, 1)
        folder_layout.addLayout(a_layout)
        
        b_layout = QHBoxLayout()
        self.b_label = QLabel("目标文件夹B: 未选择")
        self.b_label.setWordWrap(True)
        b_btn = QPushButton("选择文件夹B")
        b_btn.clicked.connect(self.select_folder_b)
        b_layout.addWidget(self.b_label, 4)
        b_layout.addWidget(b_btn, 1)
        folder_layout.addLayout(b_layout)
        
        folder_group.setLayout(folder_layout)
        left_layout.addWidget(folder_group)
        
        options_group = QGroupBox("审查选项")
        options_layout = QVBoxLayout()
        
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("文件格式过滤 (如: .jpg;.png;.nef):"))
        self.format_edit = QLineEdit()
        self.format_edit.setPlaceholderText("留空表示所有文件格式")
        format_layout.addWidget(self.format_edit)
        options_layout.addLayout(format_layout)
        
        options_group.setLayout(options_layout)
        left_layout.addWidget(options_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        left_layout.addWidget(self.progress_bar)
        
        btn_layout = QHBoxLayout()
        self.review_btn = QPushButton("开始审查")
        self.review_btn.clicked.connect(self.review_files)
        self.review_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.cancel_review)
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
        
        btn_layout.addWidget(self.review_btn)
        btn_layout.addWidget(self.cancel_btn)
        left_layout.addLayout(btn_layout)
        
        list_group = QGroupBox("缺失文件列表")
        list_layout = QVBoxLayout()
        
        self.display_tabs = QTabWidget()
        
        self.list_view = QListWidget()
        self.list_view.setSelectionMode(QListWidget.ExtendedSelection)
        self.list_view.itemSelectionChanged.connect(self.on_file_selected)
        self.display_tabs.addTab(self.list_view, "列表视图")
        
        self.tree_view = QTreeWidget()
        self.tree_view.setHeaderLabels(["文件名", "大小", "修改时间"])
        self.tree_view.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.tree_view.itemSelectionChanged.connect(self.on_file_selected)
        self.display_tabs.addTab(self.tree_view, "文件夹视图")
        
        list_layout.addWidget(self.display_tabs)
        
        group_layout = QHBoxLayout()
        group_layout.addWidget(QLabel("分组方式:"))
        
        self.group_combo = QComboBox()
        self.group_combo.addItems(["无分组", "按文件类型", "按修改日期", "按文件大小"])
        self.group_combo.currentTextChanged.connect(self.group_files)
        group_layout.addWidget(self.group_combo)
        
        list_layout.addLayout(group_layout)
        
        list_group.setLayout(list_layout)
        left_layout.addWidget(list_group)
        
        copy_btn_layout = QHBoxLayout()
        
        self.copy_to_b_btn = QPushButton("复制选中文件到B文件夹")
        self.copy_to_b_btn.clicked.connect(lambda: self.copy_missing_files(self.folder_b))
        self.copy_to_b_btn.setEnabled(False)
        self.copy_to_b_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; }")
        copy_btn_layout.addWidget(self.copy_to_b_btn)
        
        self.copy_custom_btn = QPushButton("复制选中文件到自定义位置")
        self.copy_custom_btn.clicked.connect(self.copy_to_custom_location)
        self.copy_custom_btn.setEnabled(False)
        self.copy_custom_btn.setStyleSheet("QPushButton { background-color: #9C27B0; color: white; }")
        copy_btn_layout.addWidget(self.copy_custom_btn)
        
        left_layout.addLayout(copy_btn_layout)
        
        splitter.addWidget(left_panel)
        
        self.preview_widget = FilePreviewWidget()
        splitter.addWidget(self.preview_widget)
        
        splitter.setSizes([800, 400])
        
        main_layout.addWidget(splitter)
        
        self.statusBar().showMessage('就绪')
        
    def select_folder_a(self):
        folder = QFileDialog.getExistingDirectory(self, "选择源文件夹A")
        if folder:
            self.folder_a = folder
            self.a_label.setText(f"源文件夹A: {folder}")
            
    def select_folder_b(self):
        folder = QFileDialog.getExistingDirectory(self, "选择目标文件夹B")
        if folder:
            self.folder_b = folder
            self.b_label.setText(f"目标文件夹B: {folder}")
            
    def review_files(self):
        if not self.folder_a or not self.folder_b:
            QMessageBox.warning(self, "警告", "请先选择文件夹A和文件夹B")
            return
            
        if self.folder_a == self.folder_b:
            QMessageBox.warning(self, "警告", "文件夹A和文件夹B不能相同")
            return
            
        format_text = self.format_edit.text().strip()
        file_extensions = []
        if format_text:
            formats = format_text.split(';')
            for fmt in formats:
                fmt = fmt.strip()
                if fmt and not fmt.startswith('.'):
                    fmt = '.' + fmt
                if fmt:
                    file_extensions.append(fmt.lower())
        
        self.list_view.clear()
        self.tree_view.clear()
        self.statusBar().showMessage('正在审查文件...')
        self.review_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        self.worker = FileReviewWorker(
            self.folder_a, 
            self.folder_b, 
            file_extensions,
            True
        )
        self.worker.progress.connect(self.update_progress)
        self.worker.result.connect(self.show_results)
        self.worker.finished.connect(self.review_finished)
        self.worker.start()
        
    def update_progress(self, value):
        self.progress_bar.setValue(value)
        
    def show_results(self, missing_files):
        self.missing_files = []
        
        if not missing_files:
            item = QListWidgetItem("没有缺失的文件！")
            item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
            item.setForeground(QColor(0, 128, 0))
            self.list_view.addItem(item)
            self.copy_to_b_btn.setEnabled(False)
            self.copy_custom_btn.setEnabled(False)
        else:
            for file_path, file_info in missing_files:
                self.missing_files.append((file_path, file_info))
                
                item = QListWidgetItem(file_path)
                self.list_view.addItem(item)
            
            self.update_tree_view()
            
            self.copy_to_b_btn.setEnabled(True)
            self.copy_custom_btn.setEnabled(True)
            
        self.statusBar().showMessage(f'审查完成，找到 {len(missing_files)} 个缺失文件')
        
    def update_tree_view(self):
        self.tree_view.clear()
        
        folder_structure = {}
        
        for file_path, file_info in self.missing_files:
            dir_name = os.path.dirname(file_path)
            file_name = os.path.basename(file_path)
            
            if dir_name not in folder_structure:
                folder_structure[dir_name] = []
                
            folder_structure[dir_name].append((file_name, file_info))
        
        for dir_name, files in folder_structure.items():
            dir_item = QTreeWidgetItem(self.tree_view, [dir_name if dir_name else "根目录", "", ""])
            
            for file_name, file_info in files:
                file_item = QTreeWidgetItem(dir_item, [
                    file_name, 
                    self.format_size(file_info['size']),
                    file_info['modified'].strftime('%Y-%m-%d %H:%M')
                ])
                file_item.setData(0, Qt.UserRole, (os.path.join(dir_name, file_name), file_info))
                
            dir_item.setExpanded(True)
            
    def format_size(self, size):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"
        
    def group_files(self, group_type):
        if not self.missing_files:
            return
            
        if group_type == "无分组":
            self.list_view.clear()
            for file_path, file_info in self.missing_files:
                item = QListWidgetItem(file_path)
                self.list_view.addItem(item)
                
        elif group_type == "按文件类型":
            file_types = {}
            
            for file_path, file_info in self.missing_files:
                file_ext = file_info['extension']
                if file_ext not in file_types:
                    file_types[file_ext] = []
                    
                file_types[file_ext].append(file_path)
            
            self.list_view.clear()
            for file_ext, files in file_types.items():
                header_item = QListWidgetItem(f"--- {file_ext or '无扩展名'} 文件 ({len(files)}个) ---")
                header_item.setFlags(header_item.flags() & ~Qt.ItemIsSelectable)
                header_item.setBackground(QColor(200, 200, 200))
                self.list_view.addItem(header_item)
                
                for file_path in files:
                    item = QListWidgetItem(f"  {file_path}")
                    self.list_view.addItem(item)
                    
        elif group_type == "按修改日期":
            date_groups = {}
            
            for file_path, file_info in self.missing_files:
                date_str = file_info['modified'].strftime('%Y-%m-%d')
                if date_str not in date_groups:
                    date_groups[date_str] = []
                    
                date_groups[date_str].append(file_path)
            
            self.list_view.clear()
            for date_str, files in date_groups.items():
                header_item = QListWidgetItem(f"--- {date_str} 修改的文件 ({len(files)}个) ---")
                header_item.setFlags(header_item.flags() & ~Qt.ItemIsSelectable)
                header_item.setBackground(QColor(200, 200, 200))
                self.list_view.addItem(header_item)
                
                for file_path in files:
                    item = QListWidgetItem(f"  {file_path}")
                    self.list_view.addItem(item)
                    
        elif group_type == "按文件大小":
            size_groups = {
                "小文件 (< 1MB)": [],
                "中等文件 (1MB - 10MB)": [],
                "大文件 (10MB - 100MB)": [],
                "超大文件 (> 100MB)": []
            }
            
            for file_path, file_info in self.missing_files:
                size = file_info['size']
                if size < 1024 * 1024:
                    size_groups["小文件 (< 1MB)"].append(file_path)
                elif size < 10 * 1024 * 1024:
                    size_groups["中等文件 (1MB - 10MB)"].append(file_path)
                elif size < 100 * 1024 * 1024:
                    size_groups["大文件 (10MB - 100MB)"].append(file_path)
                else:
                    size_groups["超大文件 (> 100MB)"].append(file_path)
            
            self.list_view.clear()
            for size_group, files in size_groups.items():
                if files:
                    header_item = QListWidgetItem(f"--- {size_group} ({len(files)}个) ---")
                    header_item.setFlags(header_item.flags() & ~Qt.ItemIsSelectable)
                    header_item.setBackground(QColor(200, 200, 200))
                    self.list_view.addItem(header_item)
                    
                    for file_path in files:
                        item = QListWidgetItem(f"  {file_path}")
                        self.list_view.addItem(item)
        
    def on_file_selected(self):
        current_tab = self.display_tabs.currentIndex()
        
        if current_tab == 0:
            selected_items = self.list_view.selectedItems()
            if not selected_items:
                return
                
            item = selected_items[0]
            item_text = item.text()
            
            if item_text.startswith("---") and item_text.endswith("---"):
                return
                
            clean_text = item_text.strip()
            
            for file_path, file_info in self.missing_files:
                if file_path == clean_text or file_path in clean_text:
                    self.preview_widget.set_file_info(file_path, file_info, self.folder_a)
                    break
                    
        elif current_tab == 1:
            selected_items = self.tree_view.selectedItems()
            if not selected_items:
                return
                
            item = selected_items[0]
            file_data = item.data(0, Qt.UserRole)
            if file_data:
                file_path, file_info = file_data
                self.preview_widget.set_file_info(file_path, file_info, self.folder_a)
        
    def review_finished(self):
        self.review_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        
    def cancel_review(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancel_operation()
            self.worker.wait()
            self.statusBar().showMessage('审查已取消')
            self.review_btn.setEnabled(True)
            self.cancel_btn.setEnabled(False)
            self.progress_bar.setVisible(False)
            
    def copy_to_custom_location(self):
        target_folder = QFileDialog.getExistingDirectory(self, "选择目标文件夹")
        if not target_folder:
            return
            
        self.copy_missing_files(target_folder)
            
    def copy_missing_files(self, target_folder):
        if not target_folder:
            return
            
        selected_items = self.get_selected_items()
        if not selected_items:
            QMessageBox.information(self, "信息", "请先选择要复制的文件")
            return
            
        reply = QMessageBox.question(
            self, 
            "确认复制", 
            f"确定要将 {len(selected_items)} 个文件复制到目标文件夹吗?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
            
        success_count = 0
        fail_count = 0
        fail_list = []
        
        for file_path in selected_items:
            src_path = os.path.join(self.folder_a, file_path)
            dst_path = os.path.join(target_folder, os.path.basename(file_path))
            
            dst_dir = os.path.dirname(dst_path)
            if not os.path.exists(dst_dir):
                os.makedirs(dst_dir)
                
            try:
                shutil.copy2(src_path, dst_path)
                success_count += 1
                
            except Exception as e:
                fail_count += 1
                fail_list.append(f"{os.path.basename(file_path)}: {str(e)}")
                
        if fail_count == 0:
            QMessageBox.information(self, "完成", f"所有 {success_count} 个文件已成功复制到:\n{target_folder}")
        else:
            error_msg = f"成功复制 {success_count} 个文件，失败 {fail_count} 个文件到:\n{target_folder}\n\n失败详情:\n" + "\n".join(fail_list[:10])
            if fail_count > 10:
                error_msg += f"\n...还有 {fail_count - 10} 个错误未显示"
            QMessageBox.warning(self, "复制完成但有错误", error_msg)
            
        self.review_files()
        
    def get_selected_items(self):
        selected_files = []
        current_tab = self.display_tabs.currentIndex()
        
        if current_tab == 0:
            selected_items = self.list_view.selectedItems()
            for item in selected_items:
                item_text = item.text()
                if item_text.startswith("---") and item_text.endswith("---"):
                    continue
                    
                clean_text = item_text.strip()
                
                for file_path, _ in self.missing_files:
                    if file_path == clean_text or file_path in clean_text:
                        selected_files.append(file_path)
                        break
                        
        elif current_tab == 1:
            selected_items = self.tree_view.selectedItems()
            for item in selected_items:
                file_data = item.data(0, Qt.UserRole)
                if file_data:
                    file_path, _ = file_data
                    selected_files.append(file_path)
                    
        return selected_files

if __name__ == '__main__':
    app = QApplication(sys.argv)
    font = QFont("Microsoft YaHei", 9)
    app.setFont(font)
    window = FileReviewTool()
    window.show()
    sys.exit(app.exec_())
