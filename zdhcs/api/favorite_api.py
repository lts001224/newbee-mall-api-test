"""
商品收藏模块接口封装
"""

import requests

from config import BASE_URL
from . import session


def _get_client(anonymous=False):
    """
    获取请求客户端。

    默认使用 api 包中统一的 Session，自动携带登录 Cookie。
    未登录测试时使用一个全新的 Session，避免带上已有 JSESSIONID。
    """
    if anonymous:
        return requests.Session()

    return session


def add_favorite(goods_id, anonymous=False):
    """添加收藏。"""
    client = _get_client(anonymous)

    return client.post(
        f"{BASE_URL}/favorite/add",
        json={"goodsId": goods_id},
        timeout=10
    )


def cancel_favorite(goods_id, anonymous=False):
    """取消收藏。"""
    client = _get_client(anonymous)

    return client.post(
        f"{BASE_URL}/favorite/cancel",
        json={"goodsId": goods_id},
        timeout=10
    )


def get_favorite_list(anonymous=False):
    """查询收藏列表。"""
    client = _get_client(anonymous)

    return client.get(
        f"{BASE_URL}/favorite/list",
        timeout=10
    )


def get_favorite_status(goods_id, anonymous=False):
    """查询商品收藏状态。"""
    client = _get_client(anonymous)

    return client.get(
        f"{BASE_URL}/favorite/status/{goods_id}",
        timeout=10
    )
