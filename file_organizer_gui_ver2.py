import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk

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

    # 收集要整理的類型
    selected_types = [key for key, var in type_vars.items() if var.get() == 1]
    if not selected_types:
        messagebox.showwarning("提醒", "請至少選擇一種檔案類型")
        return

    files = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
    total_files = len(files)
    progress["maximum"] = total_files
    progress["value"] = 0

    # 確保分類資料夾存在
    for folder in selected_types:
        os.makedirs(os.path.join(folder_path, folder), exist_ok=True)
    if "Others" in selected_types:
        os.makedirs(os.path.join(folder_path, other_folder), exist_ok=True)

    for i, filename in enumerate(files, 1):
        file_path = os.path.join(folder_path, filename)
        moved = False
        for folder in selected_types:
            if folder == "Others":
                continue
            if any(filename.lower().endswith(ext) for ext in file_types.get(folder, [])):
                dest_path = os.path.join(folder_path, folder, filename)
                if os.path.exists(dest_path) and not overwrite_var.get():
                    # 跳過同名檔案
                    moved = True
                    break
                shutil.move(file_path, dest_path)
                moved = True
                break
        if not moved and "Others" in selected_types:
            dest_path = os.path.join(folder_path, other_folder, filename)
            if os.path.exists(dest_path) and not overwrite_var.get():
                continue
            shutil.move(file_path, dest_path)
        progress["value"] = i
        root.update_idletasks()

    messagebox.showinfo("完成", "檔案整理完成！")

# GUI 主視窗
root = tk.Tk()
root.title("檔案整理工具 Ver 2")

# 標題
tk.Label(root, text="Python 檔案整理工具", font=("Arial", 14, "bold")).grid(row=0, column=0, columnspan=3, pady=10)

# 路徑輸入
tk.Label(root, text="選擇資料夾:").grid(row=1, column=0, padx=5, pady=5)
folder_entry = tk.Entry(root, width=50)
folder_entry.grid(row=1, column=1, padx=5, pady=5)
tk.Button(root, text="瀏覽", command=browse_folder).grid(row=1, column=2, padx=5, pady=5)

# 檔案類型選擇
tk.Label(root, text="選擇整理檔案類型:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
type_vars = {}
for i, folder in enumerate(list(file_types.keys()) + [other_folder]):
    var = tk.IntVar(value=1)
    chk = tk.Checkbutton(root, text=folder, variable=var)
    chk.grid(row=2, column=1, sticky="w", padx=20 + i*100)
    type_vars[folder] = var

# 覆蓋選項
overwrite_var = tk.IntVar(value=0)
chk_overwrite = tk.Checkbutton(root, text="同名檔案自動覆蓋", variable=overwrite_var)
chk_overwrite.grid(row=3, column=1, sticky="w", padx=20, pady=5)

# 進度條
progress = ttk.Progressbar(root, orient="horizontal", length=400, mode="determinate")
progress.grid(row=4, column=0, columnspan=3, padx=10, pady=10)

# 開始整理按鈕
tk.Button(root, text="整理檔案", width=20, command=organize_files).grid(row=5, column=0, columnspan=3, pady=10)

root.mainloop()
