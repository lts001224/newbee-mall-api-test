"""购物车相关接口：只负责发请求，不写 assert，不写 print"""
from api import session
from config import BASE_URL, TIMEOUT


def add_shop_cart(goods_id, goods_count=1):
    """POST /shop-cart 加入购物车"""
    request_body = {"goodsId": goods_id, "goodsCount": goods_count}
    return session.post(f"{BASE_URL}/shop-cart", json=request_body, timeout=TIMEOUT)


def update_shop_cart_count(cart_item_id, goods_count):
    """PUT /shop-cart 修改购物车商品数量"""
    request_body = {"cartItemId": cart_item_id, "goodsCount": goods_count}
    return session.put(f"{BASE_URL}/shop-cart", json=request_body, timeout=TIMEOUT)


def delete_shop_cart(cart_item_id):
    """DELETE /shop-cart/{cartItemId} 删除购物车项"""
    request_url = f"{BASE_URL}/shop-cart/{cart_item_id}"
    return session.delete(request_url, timeout=TIMEOUT)

def get_shop_cart_list():
    """GET /shop-cart 购物车列表页（返回 HTML，不是 JSON）"""
    return session.get(f"{BASE_URL}/shop-cart", timeout=TIMEOUT)
