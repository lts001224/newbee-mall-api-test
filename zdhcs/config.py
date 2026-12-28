"""全局配置：服务器地址、cookie、超时、数据库连接"""

import os

from dotenv import load_dotenv


# 读取项目根目录的 .env 文件
load_dotenv()


# ==================== 被测系统配置 ====================

# 默认地址来自 .env；如果 .env 没配置，就使用本地地址
BASE_URL = os.getenv("MALL_BASE_URL", "http://localhost:28089")

# 登录后的 JSESSIONID，具体值保存在 .env 中
JSESSIONID = os.getenv("MALL_JSESSIONID", "")

# 把 Cookie 整理成 requests 可以直接使用的字典
COOKIES = {"JSESSIONID": JSESSIONID}

# HTTP 请求超时时间，单位：秒
TIMEOUT = int(os.getenv("MALL_TIMEOUT", "10"))


# ==================== 数据库配置 ====================

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "123456"),
    "database": os.getenv("DB_NAME", "newbee_mall_db_v2"),
    "charset": "utf8mb4",
}
