"""
api 包：统一的会话对象放这里，所有接口模块共用
好处：cookie 只挂一次，将来换登录方式只改这一个文件
"""
import requests

from config import COOKIES

session = requests.Session()
session.cookies.update(COOKIES)
