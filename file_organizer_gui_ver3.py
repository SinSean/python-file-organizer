import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import json

CONFIG_FILE = "config.json"

file_types = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Docs": [".pdf", ".docx", ".txt", ".xlsx"],
    "Videos": [".mp4", ".avi", ".mov"]
}
other_folder = "Others"

# 讀取設定
if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "r") as f:
        saved_config = json.load(f)
else:
    saved_config = {}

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

    selected_types = [key for key, var in type_vars.items() if var.get() == 1]
    if not selected_types:
        messagebox.showwarning("提醒", "請至少選擇一種檔案類型")
        return

    files = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
    total_files = len(files)
    progress["maximum"] = total_files
    progress["value"] = 0

    log_lines = []

    for folder in selected_types:
        if folder != other_folder:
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
                    moved = True
                    break
                shutil.move(file_path, dest_path)
                log_lines.append(f"{filename} -> {folder}")
                moved = True
                break
        if not moved and "Others" in selected_types:
            dest_path = os.path.join(folder_path, other_folder, filename)
            if os.path.exists(dest_path) and not overwrite_var.get():
                continue
            shutil.move(file_path, dest_path)
            log_lines.append(f"{filename} -> {other_folder}")
        progress["value"] = i
        root.update_idletasks()

    log_path = os.path.join(folder_path, "organize_log.txt")
    with open(log_path, "w", encoding="utf-8") as log_file:
        log_file.write("\n".join(log_lines))

    # 保存設定
    config_to_save = {k: var.get() for k, var in type_vars.items()}
    config_to_save["overwrite"] = overwrite_var.get()
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_to_save, f)

    messagebox.showinfo("完成", f"檔案整理完成！\n日誌已生成：{log_path}")

# GUI 主視窗
root = tk.Tk()
root.title("檔案整理工具 Ver 3")
root.geometry("550x300")
root.resizable(False, False)

# 標題
tk.Label(root, text="Python 檔案整理工具 Ver 4", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=3, pady=10)

# 路徑輸入
tk.Label(root, text="選擇資料夾:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
folder_entry = tk.Entry(root, width=50)
folder_entry.grid(row=1, column=1, padx=5, pady=5)
tk.Button(root, text="瀏覽", command=browse_folder, bg="#4CAF50", fg="white").grid(row=1, column=2, padx=5, pady=5)

# 檔案類型選擇
tk.Label(root, text="選擇整理檔案類型:").grid(row=2, column=0, padx=5, pady=5, sticky="nw")
type_frame = tk.Frame(root)
type_frame.grid(row=2, column=1, sticky="w", padx=20, pady=5)

type_vars = {}
folders = list(file_types.keys()) + [other_folder]
for i, folder in enumerate(folders):
    var = tk.IntVar(value=saved_config.get(folder, 1))
    chk = tk.Checkbutton(type_frame, text=folder, variable=var)
    chk.grid(row=i//2, column=i%2, sticky="w", padx=10, pady=2)
    type_vars[folder] = var

# 覆蓋選項
overwrite_var = tk.IntVar(value=saved_config.get("overwrite", 0))
chk_overwrite = tk.Checkbutton(root, text="同名檔案自動覆蓋", variable=overwrite_var)
chk_overwrite.grid(row=3, column=1, sticky="w", padx=20, pady=5)

# 進度條
progress = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate")
progress.grid(row=4, column=0, columnspan=3, padx=10, pady=10)

# 開始整理按鈕
tk.Button(root, text="整理檔案", width=20, command=organize_files, bg="#2196F3", fg="white").grid(row=5, column=0, columnspan=3, pady=10)

root.mainloop()
