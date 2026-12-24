"""订单模块：下单 / 详情 / 列表 / 取消 / 支付 / 越权"""
import pytest

from api.cart_api import add_shop_cart
from api.order_api import (
    save_order,
    get_order_detail,
    get_order_list,
    cancel_order,
    finish_order,
    pay_success,
    select_pay_type,
    get_pay_page,
)
from data import GOODS_ONLINE, OTHER_USER_ORDER_NO, SHIPPED_ORDER_NO


def create_order():
    """前置动作：加购 1 件 → 下单 → 从 Location 取出订单号

    订单号只能由服务器生成，凡是需要"一笔新订单"的用例都得先走这一遍。
    """
    add_shop_cart(GOODS_ONLINE, goods_count=1)

    response = save_order()
    assert response.status_code == 302, f"前置下单失败，状态码 {response.status_code}"

    location = response.headers.get("Location", "")
    order_no = location.rstrip("/").split("/orders/")[-1]
    assert order_no.isdigit(), f"前置下单没取到订单号：{location}"

    return order_no

@pytest.mark.smoke
def test_save_order_and_detail():
    """下单主流程：下单拿到订单号 → 打开订单详情页"""
    order_no = create_order()
    print(f"\n[下单] 订单号: {order_no}")

    detail = get_order_detail(order_no)
    print(f"[详情] HTTP 状态码: {detail.status_code}")
    print(f"[详情] 最终地址: {detail.url}")

    assert detail.status_code == 200, f"详情页打不开，实际 {detail.status_code}"
    assert order_no in detail.url, f"被重定向走了：{detail.url}"
    assert order_no in detail.text, "详情页上没显示这个订单号"
    assert "待支付" in detail.text, "新订单的状态不是待支付"
    assert "order-detail.css" in detail.text, "打开的不是订单详情页模板"

@pytest.mark.regression
def test_order_list_contains_new_order():
    """我的订单列表：刚下的单必须能在列表页看到"""
    order_no = create_order()
    print(f"\n[列表] 前置下单，订单号: {order_no}")

    response = get_order_list(page=1)
    print(f"[列表] HTTP 状态码: {response.status_code}")
    print(f"[列表] 页面长度: {len(response.text)}")

    assert response.status_code == 200, f"订单列表打不开，实际 {response.status_code}"
    assert order_no in response.text, "订单列表里找不到刚下的单"

@pytest.mark.regression
def test_cancel_order_success():
    """取消订单：待支付订单可取消，返回 resultCode 200"""
    order_no = create_order()
    print(f"\n[取消] 前置下单，订单号: {order_no}")

    response = cancel_order(order_no)
    print(f"[取消] HTTP 状态码: {response.status_code}")
    print(f"[取消] 响应内容: {response.text}")

    assert response.status_code == 200, f"期望 200，实际 {response.status_code}"

    body = response.json()
    assert body["resultCode"] == 200, f"取消失败：{body.get('message')}"

@pytest.mark.regression
def test_cancel_order_twice_fail():
    """取消订单反例：同一单取消两次，第二次必须失败"""
    order_no = create_order()
    print(f"\n[重复取消] 前置下单，订单号: {order_no}")

    first = cancel_order(order_no)
    print(f"[重复取消] 第一次: {first.text}")

    second = cancel_order(order_no)
    print(f"[重复取消] 第二次: {second.text}")

    body = second.json()
    assert body["resultCode"] == 500, f"已取消的订单居然能再取消一次：{body}"
    assert "订单状态异常" in body.get("message", ""), f"错误文案不对：{body.get('message')}"

@pytest.mark.regression
def test_pay_success():
    """支付：待支付订单支付成功，之后再支付必须被拒（证明状态真的变了）"""
    order_no = create_order()
    print(f"\n[支付] 前置下单，订单号: {order_no}")

    response = pay_success(order_no)
    print(f"[支付] HTTP 状态码: {response.status_code}")
    print(f"[支付] 响应内容: {response.text}")

    body = response.json()
    assert body["resultCode"] == 200, f"支付失败：{body.get('message')}"

    again = pay_success(order_no)
    print(f"[支付] 重复支付: {again.text}")

    again_body = again.json()
    assert again_body["resultCode"] == 500, "已支付的订单居然能再支付一次"
    assert "订单状态异常" in again_body.get("message", ""), \
        f"错误文案不对：{again_body.get('message')}"

@pytest.mark.regression
def test_pay_page_before_pay():
    """支付页：待支付订单能打开支付方式页和支付页"""
    order_no = create_order()
    print(f"\n[支付页] 前置下单，订单号: {order_no}")

    select = select_pay_type(order_no)
    print(f"[支付页] /selectPayType 状态码: {select.status_code}，页面长度: {len(select.text)}")

    page = get_pay_page(order_no, pay_type=1)
    print(f"[支付页] /payPage 状态码: {page.status_code}，页面长度: {len(page.text)}")

    assert select.status_code == 200, f"支付方式页打不开：{select.status_code}"
    assert page.status_code == 200, f"支付页打不开：{page.status_code}"

@pytest.mark.regression
def test_pay_page_after_pay_rejected():
    """支付页反例：已支付的订单不该还能打开支付页"""
    order_no = create_order()
    print(f"\n[支付页反例] 前置下单，订单号: {order_no}")

    pay_success(order_no)

    response = get_pay_page(order_no, pay_type=1)
    print(f"[支付页反例] 状态码: {response.status_code}")
    print(f"[支付页反例] 页面长度: {len(response.text)}")

    assert response.status_code != 200 or "订单状态异常" in response.text, \
        "已支付的订单居然还能打开支付页"

@pytest.mark.regression
def test_cancel_other_user_order_forbidden():
    """水平越权：用自己的登录态取消别人的订单，必须被拒"""
    print(f"\n[越权] 目标订单号: {OTHER_USER_ORDER_NO}")

    response = cancel_order(OTHER_USER_ORDER_NO)
    print(f"[越权] HTTP 状态码: {response.status_code}")
    print(f"[越权] 响应内容: {response.text[:500]}")

    assert "无权限" in response.text, "居然取消了别人的订单"

@pytest.mark.regression
def test_finish_order_success(shipped_order):
    """确认收货：已出库订单可确认收货（数据由 fixture 造，跑几次都行）"""
    print(f"\n[确认收货] 目标订单号: {shipped_order}")

    response = finish_order(shipped_order)
    print(f"[确认收货] HTTP 状态码: {response.status_code}")
    print(f"[确认收货] 响应内容: {response.text}")

    body = response.json()
    assert body["resultCode"] == 200, f"确认收货失败：{body.get('message')}"
