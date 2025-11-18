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
    folders = filedialog.askdirectory(mustexist=True)
    if folders:
        folder_listbox.insert(tk.END, folders)

def organize_files():
    selected_types = [key for key, var in type_vars.items() if var.get() == 1]
    if not selected_types:
        messagebox.showwarning("提醒", "請至少選擇一種檔案類型")
        return

    folders_to_process = folder_listbox.get(0, tk.END)
    if not folders_to_process:
        messagebox.showwarning("提醒", "請加入至少一個資料夾")
        return

    total_files = 0
    files_map = {}
    # 計算總檔案數
    for folder_path in folders_to_process:
        if os.path.exists(folder_path):
            files = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
            files_map[folder_path] = files
            total_files += len(files)
    if total_files == 0:
        messagebox.showinfo("提醒", "沒有檔案可整理")
        return

    progress["maximum"] = total_files
    progress["value"] = 0
    log_lines = []

    for folder_path, files in files_map.items():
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
                    log_lines.append(f"{filename} -> {folder} ({folder_path})")
                    moved = True
                    break
            if not moved and "Others" in selected_types:
                dest_path = os.path.join(folder_path, other_folder, filename)
                if os.path.exists(dest_path) and not overwrite_var.get():
                    continue
                shutil.move(file_path, dest_path)
                log_lines.append(f"{filename} -> {other_folder} ({folder_path})")
            progress["value"] += 1
            root.update_idletasks()

    # 寫入 log
    for folder_path in folders_to_process:
        log_path = os.path.join(folder_path, "organize_log.txt")
        with open(log_path, "w", encoding="utf-8") as log_file:
            log_file.write("\n".join(log_lines))

    # 保存設定
    config_to_save = {k: var.get() for k, var in type_vars.items()}
    config_to_save["overwrite"] = overwrite_var.get()
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_to_save, f)

    messagebox.showinfo("完成", "所有資料夾整理完成！")

# GUI 主視窗
root = tk.Tk()
root.title("檔案整理工具 Ver 4")
root.geometry("600x400")
root.resizable(False, False)

tk.Label(root, text="Python 檔案整理工具 Ver 4", font=("Arial", 16, "bold")).pack(pady=10)

# 資料夾列表 + 按鈕
frame_top = tk.Frame(root)
frame_top.pack(pady=5, fill="x")

folder_listbox = tk.Listbox(frame_top, width=50, height=5)
folder_listbox.pack(side="left", padx=10)

scrollbar = tk.Scrollbar(frame_top, command=folder_listbox.yview)
scrollbar.pack(side="left", fill="y")
folder_listbox.config(yscrollcommand=scrollbar.set)

tk.Button(frame_top, text="加入資料夾", command=browse_folder, bg="#4CAF50", fg="white").pack(side="left", padx=10)

# 檔案類型選擇
type_frame = tk.LabelFrame(root, text="選擇整理檔案類型")
type_frame.pack(padx=10, pady=5, fill="x")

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
chk_overwrite.pack(anchor="w", padx=20, pady=5)

# 進度條
progress = ttk.Progressbar(root, orient="horizontal", length=550, mode="determinate")
progress.pack(padx=10, pady=10)

# 開始整理按鈕
tk.Button(root, text="整理檔案", width=25, command=organize_files, bg="#2196F3", fg="white").pack(pady=10)

root.mainloop()
