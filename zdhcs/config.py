"""全局配置：服务器地址、cookie、超时、数据库连接"""
import os

from dotenv import load_dotenv

load_dotenv()                                                      # 读取项目根的 .env 文件

# ---------- 接口 ----------
BASE_URL = os.getenv("MALL_BASE_URL", "http://localhost:28089")
JSESSIONID = os.getenv("MALL_JSESSIONID", "")
COOKIES = {"JSESSIONID": JSESSIONID}
TIMEOUT = int(os.getenv("MALL_TIMEOUT", "10"))

# ---------- 数据库 ----------
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "123456"),
    "database": os.getenv("DB_NAME", "newbee_mall_db_v2"),
}




# BASE_URL = "http://localhost:28089"
#
# # 浏览器登录后复制的 JSESSIONID，粘在引号里
# JSESSIONID = "255B22EE1CD7F78B9F5789956DF2DB7B"
#
# COOKIES = {"JSESSIONID": JSESSIONID}
# TIMEOUT = 10


# config.py     只管"连接参数"：地址、账号、密码、库名        （数据）
#    ↓
# db.py         只管"动作"：connect / execute / query_one     （工具）
#    ↓
# conftest.py   只管"用"：什么时候改状态、什么时候删数据        （业务）
#    ↓
# test_*.py     只管"验"：断言接口返回对不对                  （测试）
#

# ---------- 数据库 ----------
# DB_CONFIG = {
#     "host": "127.0.0.1",
#     "port": 3306,
#     "user": "root",
#     "password": "123456",
#     "database": "newbee_mall_db_v2",
# }
