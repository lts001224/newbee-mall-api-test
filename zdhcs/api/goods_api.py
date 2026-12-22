"""商品相关接口：只负责发请求，不写 assert，不写 print"""
from api import session
from config import BASE_URL, TIMEOUT


def get_home_page():
    """GET / 商城首页"""
    return session.get(f"{BASE_URL}/", timeout=TIMEOUT)


def search_goods(keyword, page_number=1):
    """GET /search 商品搜索"""
    request_params = {"keyword": keyword, "pageNumber": page_number}
    return session.get(f"{BASE_URL}/search", params=request_params, timeout=TIMEOUT)


def get_goods_detail(goods_id):
    """GET /goods/detail/{goodsId} 商品详情"""
    request_url = f"{BASE_URL}/goods/detail/{goods_id}"
    return session.get(request_url, timeout=TIMEOUT)
