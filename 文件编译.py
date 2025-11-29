import base64
import tkinter as tk
from tkinter import filedialog, messagebox

class Base64Tool:
    def __init__(self, root):
        self.root = root
        self.root.title("Base64 编码与解码工具")

        # 创建按钮
        self.load_button = tk.Button(root, text="加载文件", command=self.load_file)
        self.load_button.pack(pady=10)

        # 创建文本框用于显示文件内容
        self.text_area = tk.Text(root, height=15, width=60)
        self.text_area.pack(pady=10)

        # 创建编码和解码按钮
        self.encode_button = tk.Button(root, text="编码为 Base64", command=self.encode_to_base64)
        self.encode_button.pack(side=tk.LEFT, padx=10, pady=10)

        self.decode_button = tk.Button(root, text="解码 Base64", command=self.decode_from_base64)
        self.decode_button.pack(side=tk.RIGHT, padx=10, pady=10)

    def load_file(self):
        """加载文件并显示内容"""
        file_path = filedialog.askopenfilename()
        if file_path:
            with open(file_path, 'rb') as file:
                self.file_content = file.read()
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, self.file_content.decode('utf-8', errors='ignore'))

    def encode_to_base64(self):
        """将文件内容编码为 Base64"""
        if hasattr(self, 'file_content'):
            encoded_data = base64.b64encode(self.file_content)
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, encoded_data.decode('utf-8'))
        else:
            messagebox.showwarning("警告", "请先加载文件！")

    def decode_from_base64(self):
        """将 Base64 内容解码"""
        try:
            decoded_data = base64.b64decode(self.text_area.get(1.0, tk.END).strip())
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, decoded_data.decode('utf-8', errors='ignore'))
        except base64.binascii.Error:
            messagebox.showerror("错误", "解码失败！请确保输入的是有效的 Base64 编码。")

if __name__ == "__main__":
    root = tk.Tk()
    app = Base64Tool(root)
    root.mainloop()
