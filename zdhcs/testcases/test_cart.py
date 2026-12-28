"""购物车模块用例：加购、改数量、列表页、删除"""
import pytest

from api.cart_api import (
    add_shop_cart,
    delete_shop_cart,
    get_shop_cart_list,
    update_shop_cart_count,
)
from data import (
    CART_COUNT_NORMAL,
    CART_COUNT_OVER,
    GOODS_ONLINE,
    GOODS_ONLINE_NAME,
)
from db import query_one  # 删除用例要用它做数据库二次校验

# 注意：原来这里还 import 了 CART_ITEM_ID，现在不需要了。
# 那个值是写死的常量，对应的记录早就被逻辑删除了，改用夹具现场查。

@pytest.mark.smoke
def test_shop_cart_add_success(empty_cart):
    """加购物车：上架商品 + 数量 1，resultCode 应为 200"""
    response = add_shop_cart(GOODS_ONLINE, goods_count=1)

    print(f"\n[加购] 最终地址: {response.url}")
    print(f"[加购] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, f"HTTP 层就不通：{response.status_code}"

    result = response.json()
    print(f"[加购] resultCode: {result['resultCode']} | message: {result['message']}")

    assert result["resultCode"] == 200, f"业务失败：{result['message']}"
    assert result["message"] == "SUCCESS", f"message 不对：{result['message']}"

@pytest.mark.regression
@pytest.mark.parametrize(
    "goods_count",
    [
        # 合法最小值：从夹具初始的 1 件改成 1 件
        1,

        # 合法最大值：后端允许的单个商品最大购买数量是 5
        5,
    ],
    ids=["min_count_1", "max_count_5"],
)
def test_shop_cart_update_count_success(cart_with_one_item, goods_count):
    """改数量：合法边界值 1 和 5 都应返回成功"""
    cart_item_id = cart_with_one_item  # 夹具已造好 1 件商品，这里拿到它的 id

    response = update_shop_cart_count(cart_item_id, goods_count)

    print(f"\n[改数量] cart_item_id: {cart_item_id}")
    print(f"[改数量] 提交数量: {goods_count}")
    print(f"[改数量] 最终地址: {response.url}")
    print(f"[改数量] HTTP 状态码: {response.status_code}")

    # HTTP 状态码为 200 只代表请求到达了后端，不代表业务成功
    assert response.status_code == 200, f"HTTP 层就不通：{response.status_code}"

    result = response.json()
    print(f"[改数量] resultCode: {result['resultCode']} | message: {result['message']}")

    assert result["resultCode"] == 200, f"业务失败：{result['message']}"


@pytest.mark.regression
@pytest.mark.parametrize(
    "goods_count, expected_result_code, expected_message_keyword",
    [
        # 超过后端最大购买数量 5：数量 6，应返回业务错误
        (CART_COUNT_OVER, 500, "超出单个商品的最大购买数量"),

        # 数量 10 同样超过上限，用于覆盖更大的非法数量
        (10, 500, "超出单个商品的最大购买数量"),

        # 数量 99 属于明显超大值，验证错误信息仍然稳定
        (99, 500, "超出单个商品的最大购买数量"),
    ],
    ids=["count_6", "count_10", "count_99"],
)
def test_shop_cart_update_count_over_limit(
    cart_with_one_item,
    goods_count,
    expected_result_code,
    expected_message_keyword,
):
    """改数量：超过单项上限时，应返回对应的业务错误"""
    cart_item_id = cart_with_one_item

    response = update_shop_cart_count(cart_item_id, goods_count)

    print(f"\n[超限] cart_item_id: {cart_item_id}")
    print(f"[超限] 提交数量: {goods_count}")
    print(f"[超限] 最终地址: {response.url}")
    print(f"[超限] HTTP 状态码: {response.status_code}")

    # HTTP 状态码仍应为 200：业务失败不代表 HTTP 协议失败
    assert response.status_code == 200, f"HTTP 层不通：{response.status_code}"

    result = response.json()
    print(
        f"[超限] resultCode: {result['resultCode']} | "
        f"message: {result['message']}"
    )

    assert result["resultCode"] == expected_result_code, (
        f"数量 {goods_count} 期望 resultCode={expected_result_code}，"
        f"实际返回：{result['resultCode']}"
    )
    assert expected_message_keyword in result["message"], (
        f"数量 {goods_count} 的错误信息不对：{result['message']}"
    )

@pytest.mark.regression
def test_shop_cart_list(cart_with_three_items):
    """购物车列表页：3 件商品，合计 135.00 元"""
    # 这个用例不需要夹具返回值，只要它把 3 件商品准备好就行
    response = get_shop_cart_list()

    print(f"\n[购物车] 最终地址: {response.url}")
    print(f"[购物车] HTTP 状态码: {response.status_code} | 正文长度: {len(response.text)}")

    assert response.status_code == 200, f"HTTP 层不通：{response.status_code}"
    assert "购物车" in response.text, "页面里没有『购物车』，可能被踢到登录页了"
    assert GOODS_ONLINE_NAME in response.text, "页面上没看到商品名，购物车可能是空的"
    assert "135.00元" in response.text, "合计金额不对，应该是 3 件 × 45 元"

@pytest.mark.regression
def test_shop_cart_delete_success(cart_with_one_item):
    """删除购物车项：接口返回 resultCode 200，且数据库里确实查不到了"""
    cart_item_id = cart_with_one_item
    response = delete_shop_cart(cart_item_id)

    print(f"\n[删除] cart_item_id: {cart_item_id}")
    print(f"[删除] 最终地址: {response.url}")
    print(f"[删除] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, f"HTTP 层不通：{response.status_code}"

    result = response.json()
    print(f"[删除] resultCode: {result['resultCode']} | message: {result['message']}")

    assert result["resultCode"] == 200, f"删除失败：{result['message']}"
    assert result["message"] == "SUCCESS", f"message 不对：{result['message']}"

    # 二次校验：接口说删了，数据库里是不是真的没了（只认 is_deleted = 0 的有效记录）
    row = query_one(
        "SELECT cart_item_id FROM tb_newbee_mall_shopping_cart_item "
        "WHERE cart_item_id = %s AND is_deleted = 0",
        (cart_item_id,),
    )
    assert row is None, f"接口说删成功了，但数据库里还能查到 cart_item_id={cart_item_id}"
