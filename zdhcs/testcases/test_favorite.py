"""
商品收藏模块接口自动化用例
"""

import pytest

from api import favorite_api
from favorite_db import (
    count_favorite,
    delete_favorite,
    get_favorite
)

# 主测试用户：user_id=9
TEST_USER_ID = 9

# 商品编号：10004，单价 45 元
TEST_GOODS_ID = 10004

# 不存在的商品编号
NOT_EXIST_GOODS_ID = 99999999

pytestmark = pytest.mark.regression


@pytest.fixture
def clean_favorite():
    """
    每条用例执行前后都清理当前测试商品的收藏数据。

    这样即使某条用例中途失败，也不会影响下一条用例。
    """
    delete_favorite(TEST_USER_ID, TEST_GOODS_ID)

    yield

    delete_favorite(TEST_USER_ID, TEST_GOODS_ID)


def test_add_favorite_success_and_save_to_db(clean_favorite):
    """正常收藏：接口返回成功，并且数据库存在对应记录。"""
    response = favorite_api.add_favorite(TEST_GOODS_ID)
    result = response.json()

    assert response.status_code == 200
    assert result["resultCode"] == 200
    assert result["message"] == "SUCCESS"

    favorite = get_favorite(TEST_USER_ID, TEST_GOODS_ID)

    assert favorite is not None
    assert favorite["user_id"] == TEST_USER_ID
    assert favorite["goods_id"] == TEST_GOODS_ID
    assert favorite["create_time"] is not None


def test_add_duplicate_favorite_should_fail(clean_favorite):
    """重复收藏：第二次请求失败，且数据库仍然只有一条记录。"""
    first_response = favorite_api.add_favorite(TEST_GOODS_ID)
    assert first_response.json()["resultCode"] == 200

    second_response = favorite_api.add_favorite(TEST_GOODS_ID)
    second_result = second_response.json()

    assert second_response.status_code == 200
    assert second_result["resultCode"] == 500
    assert second_result["message"] == "已收藏该商品！"

    assert count_favorite(TEST_USER_ID, TEST_GOODS_ID) == 1


def test_add_favorite_with_not_exist_goods(clean_favorite):
    """收藏不存在的商品：接口失败，数据库不产生记录。"""
    response = favorite_api.add_favorite(NOT_EXIST_GOODS_ID)
    result = response.json()

    assert result["resultCode"] == 500
    assert result["message"] == "商品不存在！"

    assert get_favorite(TEST_USER_ID, NOT_EXIST_GOODS_ID) is None


def test_add_favorite_without_login_should_return_401():
    """未登录收藏：返回 401，并且不能写入数据库。"""
    # 使用全新的 Session，不携带统一 Session 中的登录 Cookie
    response = favorite_api.add_favorite(
        TEST_GOODS_ID,
        anonymous=True
    )
    result = response.json()

    assert response.status_code == 200
    assert result["resultCode"] == 401
    assert "登录" in result["message"]

    assert get_favorite(TEST_USER_ID, TEST_GOODS_ID) is None



def test_favorite_list_contains_goods(clean_favorite):
    """收藏列表：收藏后列表中应包含目标商品的展示字段。"""
    add_response = favorite_api.add_favorite(TEST_GOODS_ID)
    assert add_response.json()["resultCode"] == 200

    response = favorite_api.get_favorite_list()
    result = response.json()

    assert result["resultCode"] == 200
    assert isinstance(result["data"], list)

    target_favorite = next(
        (item for item in result["data"]
         if item["goodsId"] == TEST_GOODS_ID),
        None
    )

    assert target_favorite is not None
    assert target_favorite["favoriteId"] is not None
    assert target_favorite["goodsName"]
    assert target_favorite["goodsCoverImg"]
    assert target_favorite["sellingPrice"] is not None
    assert target_favorite["createTime"]


def test_favorite_status_true_and_false(clean_favorite):
    """收藏状态：收藏后为 true，取消后为 false。"""
    add_response = favorite_api.add_favorite(TEST_GOODS_ID)
    assert add_response.json()["resultCode"] == 200

    true_response = favorite_api.get_favorite_status(TEST_GOODS_ID)
    true_result = true_response.json()

    assert true_result["resultCode"] == 200
    assert true_result["data"] is True

    cancel_response = favorite_api.cancel_favorite(TEST_GOODS_ID)
    assert cancel_response.json()["resultCode"] == 200

    false_response = favorite_api.get_favorite_status(TEST_GOODS_ID)
    false_result = false_response.json()

    assert false_result["resultCode"] == 200
    assert false_result["data"] is False


def test_cancel_favorite_success_and_delete_db(clean_favorite):
    """取消收藏：接口成功，数据库记录被删除。"""
    add_response = favorite_api.add_favorite(TEST_GOODS_ID)
    assert add_response.json()["resultCode"] == 200

    response = favorite_api.cancel_favorite(TEST_GOODS_ID)
    result = response.json()

    assert result["resultCode"] == 200
    assert result["message"] == "SUCCESS"

    assert get_favorite(TEST_USER_ID, TEST_GOODS_ID) is None


def test_cancel_not_exist_favorite_should_fail(clean_favorite):
    """取消未收藏的商品：接口提示未收藏，数据库记录数仍为 0。"""
    response = favorite_api.cancel_favorite(TEST_GOODS_ID)
    result = response.json()

    assert result["resultCode"] == 500
    assert result["message"] == "未收藏该商品！"

    assert count_favorite(TEST_USER_ID, TEST_GOODS_ID) == 0
