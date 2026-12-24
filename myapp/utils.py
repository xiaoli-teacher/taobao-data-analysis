import pandas as pd
import os
from django.conf import settings

# 动态获取 media/file 目录路径
FILE_DIR = os.path.join(settings.MEDIA_ROOT, 'file')
if not os.path.exists(FILE_DIR):
    os.makedirs(FILE_DIR)  # 如果文件夹不存在，则创建它

USER_FILE_PATH = os.path.join(FILE_DIR, 'users.csv')

# 检查 CSV 文件是否存在，如果不存在则创建它
def init_user_file():
    if not os.path.exists(USER_FILE_PATH):
        df = pd.DataFrame(columns=["username", "email", "password"])
        df.to_csv(USER_FILE_PATH, index=False)

# 从 CSV 文件加载用户数据
def load_users():
    init_user_file()
    return pd.read_csv(USER_FILE_PATH)

# 将新用户保存到 CSV 文件
def save_user(username, email, password):
    users = load_users()
    new_user = pd.DataFrame([[username, email, password]], columns=["username", "email", "password"])
    users = pd.concat([users, new_user], ignore_index=True)
    users.to_csv(USER_FILE_PATH, index=False)
