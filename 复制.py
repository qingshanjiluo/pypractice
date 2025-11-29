import os
import shutil
from tkinter import Tk, Label, Entry, Button, StringVar, filedialog, messagebox

def select_source_folder():
    """选择源文件夹"""
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        source_folder.set(folder_selected)

def select_destination_folder():
    """选择目标文件夹"""
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        destination_folder.set(folder_selected)

def copy_files():
    """复制指定类型的文件"""
    src_folder = source_folder.get()
    dest_folder = destination_folder.get()
    file_type = file_type_var.get()

    if not src_folder or not dest_folder or not file_type:
        messagebox.showwarning("警告", "请确保源文件夹、目标文件夹和文件类型都已正确设置！")
        return

    try:
        # 遍历源文件夹中的文件
        for root, dirs, files in os.walk(src_folder):
            for file in files:
                if file.endswith(file_type):
                    src_file_path = os.path.join(root, file)
                    dest_file_path = os.path.join(dest_folder, file)
                    shutil.copy2(src_file_path, dest_file_path)  # 复制文件
        messagebox.showinfo("成功", "文件复制完成！")
    except Exception as e:
        messagebox.showerror("错误", f"复制文件时出错：{e}")

# 创建主窗口
root = Tk()
root.title("文件复制工具")

# 源文件夹
Label(root, text="源文件夹：").grid(row=0, column=0, padx=10, pady=10)
source_folder = StringVar()
Entry(root, textvariable=source_folder, width=50).grid(row=0, column=1, padx=10, pady=10)
Button(root, text="浏览", command=select_source_folder).grid(row=0, column=2, padx=10, pady=10)

# 目标文件夹
Label(root, text="目标文件夹：").grid(row=1, column=0, padx=10, pady=10)
destination_folder = StringVar()
Entry(root, textvariable=destination_folder, width=50).grid(row=1, column=1, padx=10, pady=10)
Button(root, text="浏览", command=select_destination_folder).grid(row=1, column=2, padx=10, pady=10)

# 文件类型
Label(root, text="文件类型（如.txt）：").grid(row=2, column=0, padx=10, pady=10)
file_type_var = StringVar()
Entry(root, textvariable=file_type_var, width=50).grid(row=2, column=1, padx=10, pady=10)

# 复制按钮
Button(root, text="复制文件", command=copy_files).grid(row=3, column=1, padx=10, pady=10)

# 启动主循环
root.mainloop()
