"""
商品收藏模块接口封装
"""

import requests

from config import BASE_URL
from . import session


def _get_client(client=None, anonymous=False):
    """
    获取实际发送请求的 Session。

    优先级：
    1. 调用方显式传入的 client，例如第二个用户的 Session；
    2. anonymous=True 时创建无登录态的新 Session；
    3. 默认使用 api 包中的主测试用户 Session。
    """
    if client is not None:
        return client

    if anonymous:
        return requests.Session()

    return session


def add_favorite(goods_id, client=None, anonymous=False):
    """添加收藏。"""
    request_client = _get_client(client, anonymous)

    return request_client.post(
        f"{BASE_URL}/favorite/add",
        json={"goodsId": goods_id},
        timeout=10
    )


def cancel_favorite(goods_id, client=None, anonymous=False):
    """取消收藏。"""
    request_client = _get_client(client, anonymous)

    return request_client.post(
        f"{BASE_URL}/favorite/cancel",
        json={"goodsId": goods_id},
        timeout=10
    )


def get_favorite_list(client=None, anonymous=False):
    """查询收藏列表。"""
    request_client = _get_client(client, anonymous)

    return request_client.get(
        f"{BASE_URL}/favorite/list",
        timeout=10
    )


def get_favorite_status(goods_id, client=None, anonymous=False):
    """查询商品收藏状态。"""
    request_client = _get_client(client, anonymous)

    return request_client.get(
        f"{BASE_URL}/favorite/status/{goods_id}",
        timeout=10
    )
