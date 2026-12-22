"""测试数据：集中管理，用例里只出现名字，不出现具体值"""

# ---------- 商品 ----------
GOODS_ONLINE = 10004                 # 上架商品（无印良品 柔和洁面泡沫，单价 45 元）
GOODS_ONLINE_NAME = "无印良品"
GOODS_OFFLINE = 10003                # 下架商品
GOODS_NOT_EXIST = 999999             # 不存在的商品

# ---------- 购物车 ----------
CART_ITEM_ID = 75                    # 跑前查库确认 is_deleted = 0（值会变，需实查）
CART_COUNT_NORMAL = 3
CART_COUNT_OVER = 6

# ---------- 用户 ----------
USER_ID = 9

# ---------- 越权验证 ----------
# 另一个用户的订单号：库里 user_id != 9 的订单，或把某单 user_id 改成 999 后取它的 order_no
OTHER_USER_ORDER_NO = "17975912115856051"

# 已出库订单（order_status = 3），确认收货用；这条跑一次就变成 4，不可重复跑
SHIPPED_ORDER_NO = "17975912118472893"

