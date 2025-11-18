import os
import shutil

# 目標資料夾
folder_path = input("請輸入要整理的資料夾路徑： ")

# 檔案類型對應資料夾
file_types = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Docs": [".pdf", ".docx", ".txt", ".xlsx"],
    "Videos": [".mp4", ".avi", ".mov"]
}

# 其他未分類的檔案
other_folder = "Others"

# 確保分類資料夾存在
for folder in file_types.keys():
    os.makedirs(os.path.join(folder_path, folder), exist_ok=True)
os.makedirs(os.path.join(folder_path, other_folder), exist_ok=True)

# 遍歷資料夾裡的檔案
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

print("整理完成！")