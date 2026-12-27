"""商品模块用例：首页、搜索、详情 whereevery"""
import pytest

from api.goods_api import get_goods_detail, get_home_page, search_goods
from data import GOODS_NOT_EXIST, GOODS_OFFLINE, GOODS_ONLINE, GOODS_ONLINE_NAME

@pytest.mark.regression
def test_home_page():
    """首页：不需要登录"""
    response = get_home_page()

    print(f"\n[首页] 最终地址: {response.url}")
    print(f"[首页] HTTP 状态码: {response.status_code} | 正文长度: {len(response.text)}")

    assert response.status_code == 200, f"首页状态码不对：{response.status_code}"
    assert "新蜂商城" in response.text, "首页正文里没找到『新蜂商城』"

@pytest.mark.regression
def test_search():
    """搜索：能搜到上架商品"""
    response = search_goods(keyword=GOODS_ONLINE_NAME)

    print(f"\n[搜索] 最终地址: {response.url}")
    print(f"[搜索] HTTP 状态码: {response.status_code} | 正文长度: {len(response.text)}")

    assert response.status_code == 200, f"搜索状态码不对：{response.status_code}"
    assert GOODS_ONLINE_NAME in response.text, "搜索结果里没出现商品名"

@pytest.mark.smoke
def test_goods_detail_online():
    """商品详情：上架商品，需要登录"""
    response = get_goods_detail(GOODS_ONLINE)

    print(f"\n[详情-上架] 最终地址: {response.url}")
    print(f"[详情-上架] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, f"状态码不对：{response.status_code}"
    assert "商品详情" in response.text, "没进详情页，可能被踢到登录页了"
    assert GOODS_ONLINE_NAME in response.text, "详情页里没出现商品名"

@pytest.mark.regression
def test_goods_detail_offline():
    """商品详情：下架商品，返回错误页"""
    response = get_goods_detail(GOODS_OFFLINE)

    print(f"\n[详情-下架] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, "注意：业务错误也返回 200，这是接口缺陷"
    assert "商品已下架" in response.text, "错误页文案不对"

@pytest.mark.regression
def test_goods_detail_not_exist():
    """商品详情：不存在的商品，返回错误页"""
    response = get_goods_detail(GOODS_NOT_EXIST)

    print(f"\n[详情-不存在] HTTP 状态码: {response.status_code}")

    assert response.status_code == 200, "注意：业务错误也返回 200，这是接口缺陷"
    assert "商品不存在" in response.text, "错误页文案不对"
