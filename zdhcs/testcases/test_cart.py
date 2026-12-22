"""购物车模块用例：加购、改数量、列表页、删除"""
from api.cart_api import (
    add_shop_cart,
    delete_shop_cart,
    get_shop_cart_list,
    update_shop_cart_count,
)
from data import (
    CART_COUNT_NORMAL,
    CART_COUNT_OVER,
    CART_ITEM_ID,
    GOODS_ONLINE,
    GOODS_ONLINE_NAME,
)


def test_shop_cart_add_success():
    """加购物车：上架商品 + 数量 1，resultCode 应为 200"""
    response = add_shop_cart(GOODS_ONLINE, goods_count=1)

    print(f"\n[加购] 最终地址: {response.url}")
    print(f"[加购] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, f"HTTP 层就不通：{response.status_code}"

    result = response.json()
    print(f"[加购] resultCode: {result['resultCode']} | message: {result['message']}")

    assert result["resultCode"] == 200, f"业务失败：{result['message']}"
    assert result["message"] == "SUCCESS", f"message 不对：{result['message']}"


def test_shop_cart_update_count_success():
    """改数量：把购物车项数量改为 3，resultCode 应为 200"""
    response = update_shop_cart_count(CART_ITEM_ID, CART_COUNT_NORMAL)

    print(f"\n[改数量] 最终地址: {response.url}")
    print(f"[改数量] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, f"HTTP 层就不通：{response.status_code}"

    result = response.json()
    print(f"[改数量] resultCode: {result['resultCode']} | message: {result['message']}")

    assert result["resultCode"] == 200, f"业务失败：{result['message']}"


def test_shop_cart_update_count_over_limit():
    """改数量：超过单项上限 5 件，应返回 resultCode=500"""
    response = update_shop_cart_count(CART_ITEM_ID, CART_COUNT_OVER)

    print(f"\n[超限] 最终地址: {response.url}")
    print(f"[超限] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, f"HTTP 层不通：{response.status_code}"

    result = response.json()
    print(f"[超限] resultCode: {result['resultCode']} | message: {result['message']}")

    assert result["resultCode"] == 500, f"期望业务失败，实际返回：{result['resultCode']}"
    assert "超出单个商品的最大购买数量" in result["message"], f"错误信息不对：{result['message']}"


def test_shop_cart_list():
    """购物车列表页：3 件商品，合计 135.00 元"""
    response = get_shop_cart_list()

    print(f"\n[购物车] 最终地址: {response.url}")
    print(f"[购物车] HTTP 状态码: {response.status_code} | 正文长度: {len(response.text)}")

    assert response.status_code == 200, f"HTTP 层不通：{response.status_code}"
    assert "购物车" in response.text, "页面里没有『购物车』，可能被踢到登录页了"
    assert GOODS_ONLINE_NAME in response.text, "页面上没看到商品名，购物车可能是空的"
    assert "135.00元" in response.text, "合计金额不对，应该是 3 件 × 45 元"


def test_shop_cart_delete_success():
    """删除购物车项：成功返回 resultCode 200（跑完这条数据就没了）"""
    response = delete_shop_cart(CART_ITEM_ID)

    print(f"\n[删除] 最终地址: {response.url}")
    print(f"[删除] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, f"HTTP 层不通：{response.status_code}"

    result = response.json()
    print(f"[删除] resultCode: {result['resultCode']} | message: {result['message']}")

    assert result["resultCode"] == 200, f"删除失败：{result['message']}"
    assert result["message"] == "SUCCESS", f"message 不对：{result['message']}"
