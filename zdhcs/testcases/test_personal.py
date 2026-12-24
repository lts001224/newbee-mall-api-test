"""个人中心模块用例"""
import time
import pytest


from api.personal_api import (
    get_personal_page,
    get_personal_page_without_cookie,
    update_user_info,
    update_user_info_without_cookie,
)
from log import get_logger          # ← 新增

logger = get_logger(__name__)       # ← 新增：用当前模块名当日志来源

@pytest.mark.smoke
def test_personal_page_success():
    """登录态下能打开个人中心"""
    response = get_personal_page()
    logger.info("HTTP 状态码: %s", response.status_code)   # ← print 换成 logger
    assert response.status_code == 200

@pytest.mark.regression
def test_personal_page_without_cookie_redirect():
    """不带 cookie 访问个人中心，应该被重定向到登录页"""
    response = get_personal_page_without_cookie()
    print("HTTP 状态码:", response.status_code)
    print("Location:", response.headers.get("Location"))
    assert response.status_code == 302
    assert "login" in response.headers.get("Location", "")

@pytest.mark.regression
def test_update_nick_name_success():
    """修改昵称成功，并且能从页面上读回新昵称"""
    new_nick_name = "测试昵称" + str(int(time.time()))   # 每次跑都不一样

    response = update_user_info(new_nick_name, "接口自动化测试")
    print("修改响应:", response.json())
    assert response.status_code == 200
    assert response.json()["resultCode"] == 200

    page = get_personal_page()                           # 回读页面
    print("页面里含新昵称吗:", new_nick_name in page.text)
    assert new_nick_name in page.text                    # 以回读为准

@pytest.mark.regression
def test_update_user_info_without_cookie_redirect():
    """不带 cookie 改资料，应该被拦截，且数据不能被改动"""
    response = update_user_info_without_cookie("未登录测试", "探测用")

    print("状态码:", response.status_code)
    print("Location:", response.headers.get("Location"))

    assert response.status_code == 302                       # 被拦截
    assert "login" in response.headers.get("Location", "")   # 跳到登录页

    # 关键：证明数据真的没被改
    page = get_personal_page()
    assert "未登录测试" not in page.text
