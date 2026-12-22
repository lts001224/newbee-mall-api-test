"""个人中心模块接口"""
import requests

from config import BASE_URL, COOKIES, TIMEOUT


def get_personal_page():
    """打开个人中心页面，返回响应对象"""
    return requests.get(
        BASE_URL + "/personal",   # 拼接完整地址：http://localhost:28089/personal
        cookies=COOKIES,          # 带上你 config.py 里那串 JSESSIONID
        timeout=TIMEOUT,          # 超时时间，防止卡死
    )

def get_personal_page_without_cookie():

    """不带 cookie 打开个人中心，用来验证登录拦截"""
    return requests.get(
        BASE_URL + "/personal",
        timeout=TIMEOUT,
        allow_redirects=False,    # allow_redirects=False 是告诉 requests：服务器让我跳转，我也不跟着跳。
    )

def update_user_info(nick_name,introduce_sign):
    """"修改昵称和个性签名"""
    payload = {
        "nickName": nick_name,
        "introduceSign": introduce_sign,
    }
    return requests.post(
        BASE_URL + "/personal/updateInfo",
        json=payload,
        cookies=COOKIES,
        timeout=TIMEOUT,
    )

def update_user_info_without_cookie(nick_name,introduce_sign):
    """不带cookie,验证登录拦截是否生效"""
    payload = {
        "nickName": nick_name,
        "introduceSign": introduce_sign,
    }
    return requests.post(
        BASE_URL + "/personal/updateInfo",
        json=payload,
        allow_redirects=False,  # allow_redirects=False 是告诉 requests：服务器让我跳转，我也不跟着跳。
        timeout=TIMEOUT,
    )

