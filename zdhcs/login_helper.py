"""
测试用户登录工具。

用于创建不同用户的独立 Session，例如商品收藏水平越权测试中的第二个用户。
"""

import requests

from config import BASE_URL


def login_user(username, password):
    """
    使用指定账号登录，并返回携带 JSESSIONID 的 requests.Session。

    CI 环境中后端已关闭登录验证码；本地运行时也需要通过
    MALL_LOGIN_CAPTCHA_ENABLED=false 关闭验证码。
    """
    session = requests.Session()

    response = session.post(
        f"{BASE_URL}/login",
        data={
            "loginName": username,
            "password": password,
        },
        timeout=10
    )

    result = response.json()

    if result.get("resultCode") != 200:
        raise RuntimeError(
            f"用户 {username} 登录失败：{result.get('message')}"
        )

    return session
