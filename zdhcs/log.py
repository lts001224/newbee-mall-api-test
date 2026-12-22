"""日志配置：每个 logger 自己带控制台和文件输出"""
import logging
import os

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "test.log")
os.makedirs(LOG_DIR, exist_ok=True)

FORMAT = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"


def get_logger(name):
    """取一个已配置好输出的 logger"""
    logger = logging.getLogger(name)      # 按名字取，同名会自动复用
    logger.setLevel(logging.INFO)         # 必须自己设级别

    if logger.handlers:                   # 已经配过就直接返回，避免重复输出
        return logger

    formatter = logging.Formatter(FORMAT)

    console = logging.StreamHandler()     # 控制台
    console.setFormatter(formatter)
    logger.addHandler(console)

    file = logging.FileHandler(LOG_FILE, encoding="utf-8")   # 文件
    file.setFormatter(formatter)
    logger.addHandler(file)

    return logger
