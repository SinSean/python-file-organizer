import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

# 分類對應副檔名
file_types = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Docs": [".pdf", ".docx", ".txt", ".xlsx"],
    "Videos": [".mp4", ".avi", ".mov"]
}
other_folder = "Others"

def browse_folder():
    folder_path = filedialog.askdirectory()
    if folder_path:
        folder_entry.delete(0, tk.END)
        folder_entry.insert(0, folder_path)

def organize_files():
    folder_path = folder_entry.get()
    if not folder_path or not os.path.exists(folder_path):
        messagebox.showerror("錯誤", "請選擇有效資料夾")
        return

    # 確保分類資料夾存在
    for folder in file_types.keys():
        os.makedirs(os.path.join(folder_path, folder), exist_ok=True)
    os.makedirs(os.path.join(folder_path, other_folder), exist_ok=True)

    # 遍歷資料夾
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            moved = False
            for folder, extensions in file_types.items():
                if any(filename.lower().endswith(ext) for ext in extensions):
                    shutil.move(file_path, os.path.join(folder_path, folder, filename))
                    moved = True
                    break
            if not moved:
                shutil.move(file_path, os.path.join(folder_path, other_folder, filename))

    messagebox.showinfo("完成", "檔案整理完成！")

# GUI 主視窗
root = tk.Tk()
root.title("檔案整理工具")

# 路徑輸入
tk.Label(root, text="選擇資料夾:").grid(row=0, column=0, padx=5, pady=5)
folder_entry = tk.Entry(root, width=50)
folder_entry.grid(row=0, column=1, padx=5, pady=5)
tk.Button(root, text="瀏覽", command=browse_folder).grid(row=0, column=2, padx=5, pady=5)

# 開始整理按鈕
tk.Button(root, text="整理檔案", width=20, command=organize_files).grid(row=1, column=0, columnspan=3, pady=10)

root.mainloop()
