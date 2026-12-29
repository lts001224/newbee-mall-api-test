"""数据库工具：连接 MySQL，执行查询与更新"""                      # 文件说明，Python 不会执行引号里的内容
import pymysql                                                  # MySQL 驱动：把 SQL 翻译成 MySQL 能懂的协议
from config import DB_CONFIG                                    # 连接参数（地址/端口/账号/密码/库名）都在 config.py 里


def get_connection():                                           # 定义一个函数，作用是"给我一条新连接"
    """每次调用新建一个连接"""                                     # 函数的说明文字
    return pymysql.connect(**DB_CONFIG, charset="utf8mb4")      # ** 把字典展开成 5 个参数；charset 统一字符集，防中文乱码


def query_one(sql, params=None):                                # 查一行：sql 必传，params 可选（默认 None 表示没有参数）
    """执行 SELECT，返回第一行（字典形式）"""                        # 说明文字
    conn = get_connection()                                     # ① 连上数据库（拨号）
    try:                                                        # 从这里开始，无论后面成功还是报错
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:  # ② 建游标；DictCursor 让结果变成字典；with 结束时自动关游标
            cursor.execute(sql, params)                         # ③ 发 SQL，params 里的值会自动填进 %s
            return cursor.fetchone()                            # ④ 取第一行并返回（函数从这里出去）
    finally:                                                    # 不管上面成功还是抛异常，这里都一定会执行
        conn.close()                                            # ⑤ 关掉连接，把名额还给 MySQL（默认上限只有 151 条）


def execute(sql, params=None):                                  # 改数据用：UPDATE / DELETE / INSERT
    """执行 UPDATE / DELETE / INSERT，返回影响行数"""                # 说明文字
    conn = get_connection()                                     # ① 连上数据库
    try:                                                        # 保证无论成败都能走到 close
        with conn.cursor() as cursor:                           # ② 普通游标就够了（只要影响行数，不需要列名）
            affected = cursor.execute(sql, params)              # ③ 执行，返回值是"影响了几行"
        conn.commit()                                           # ④ 关键：提交！不提交的话改动只在本连接可见，关掉就没了
        return affected                                         # ⑤ 把影响行数交回去
    finally:                                                    # 无论成败
        conn.close()                                            # ⑥ 都断开连接


if __name__ == "__main__":                                      # 只有"直接运行本文件"时才执行下面两行；被别人 import 时不执行
    row = query_one("SELECT COUNT(*) AS total FROM tb_newbee_mall_order")  # 自测：数订单表行数，AS total 给结果起列名
    print("数据库连接成功，订单表共", row["total"], "条")                  # 打印；row 是字典，用列名当键取值

