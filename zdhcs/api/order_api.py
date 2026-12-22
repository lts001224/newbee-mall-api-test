"""订单模块接口"""
import requests
from api import session
from config import BASE_URL, TIMEOUT


def save_order():
    """GET /saveOrder 提交订单：取购物车全部商品下单，成功 302 跳转详情页"""
    return session.get(f"{BASE_URL}/saveOrder", timeout=TIMEOUT, allow_redirects=False)


def get_order_detail(order_no):
    """GET /orders/{orderNo} 订单详情页（HTML）"""
    return session.get(f"{BASE_URL}/orders/{order_no}", timeout=TIMEOUT)


def get_order_list(page=1):
    """GET /orders 我的订单列表（HTML），注意分页参数名是 page，不是 pageNumber"""
    return session.get(f"{BASE_URL}/orders", params={"page": page}, timeout=TIMEOUT)


def cancel_order(order_no):
    """PUT /orders/{orderNo}/cancel 取消订单（JSON）"""
    return session.put(f"{BASE_URL}/orders/{order_no}/cancel", timeout=TIMEOUT)


def finish_order(order_no):
    """PUT /orders/{orderNo}/finish 确认收货（JSON），要求订单状态为 3 出库成功"""
    return session.put(f"{BASE_URL}/orders/{order_no}/finish", timeout=TIMEOUT)


# ↓↓↓ 支付三兄弟：接口函数先备着，用例等前面跑通再做 ↓↓↓

def select_pay_type(order_no):
    """GET /selectPayType 支付方式选择页（HTML），只收 orderNo"""
    return session.get(f"{BASE_URL}/selectPayType", params={"orderNo": order_no}, timeout=TIMEOUT)


def get_pay_page(order_no, pay_type=1):
    """GET /payPage 支付页（HTML），payType=1 支付宝，其它走微信"""
    return session.get(f"{BASE_URL}/payPage", params={"orderNo": order_no, "payType": pay_type}, timeout=TIMEOUT)


def pay_success(order_no, pay_type=1):
    """GET /paySuccess 支付成功（JSON），注意：该接口未校验订单归属，也未在登录拦截名单"""
    return session.get(f"{BASE_URL}/paySuccess", params={"orderNo": order_no, "payType": pay_type}, timeout=TIMEOUT)

def pay_success_without_cookie(order_no, pay_type=1):
    """缺陷验证专用：绕开会话，用裸请求打 /paySuccess"""
    return requests.get(
        f"{BASE_URL}/paySuccess",
        params={"orderNo": order_no, "payType": pay_type},
        timeout=TIMEOUT,
    )

def test_cancel_other_user_order_forbidden():
    """水平越权：用自己的登录态取消别人的订单，必须被拒"""
    print(f"\n[越权] 目标订单号: {OTHER_USER_ORDER_NO}")

    response = cancel_order(OTHER_USER_ORDER_NO)

    print(f"[越权] HTTP 状态码: {response.status_code}")
    print(f"[越权] 响应内容: {response.text[:500]}")

    assert "无权限" in response.text, "居然取消了别人的订单"