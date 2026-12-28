"""全局 fixture：开工体检、造数据、清数据"""
import os
import pytest                          # 测试框架本体：fixture 装饰器、pytest.exit 都从这里来
import requests                        # 发 HTTP 请求（开工体检那次，故意不用 session）

from api.cart_api import add_shop_cart  # 加购接口：造订单和造购物车数据前，都先要让购物车里有东西
from api.order_api import save_order    # 下单接口：用来造一笔新订单
from config import BASE_URL, COOKIES    # 服务器地址、登录用的 cookie
from data import GOODS_ONLINE, USER_ID  # 上架商品 id（10004）、前台登录用户的 user_id（9）
from db import execute, query_one       # 数据库工具：execute 做增删改，query_one 查一条
from log import get_logger              # 日志工具，替代 print

logger = get_logger(__name__)  # 用当前模块名当日志来源，日志里能看到 conftest


@pytest.fixture(scope="session", autouse=True)               # scope=session：整个测试只跑一次；autouse=True：用例不用声明
def check_login():                                           # 体检函数，函数名就是 fixture 名
    """开工体检：cookie 失效时给人话提示，而不是每条用例各自报怪错"""
    request_url = f"{BASE_URL}/personal"                     # 拼出"个人中心"地址，这页面必须登录才能看

    response = requests.get(                                 # 发请求，参数分行写更清楚
        request_url,                                         # 要请求的地址
        cookies=COOKIES,                                     # 带上 JSESSIONID，模拟"已登录的人"
        timeout=10,                                          # 最多等 10 秒，避免网络卡住时一直挂着
        allow_redirects=False,                               # 关键：不自动跟随 302，否则会被跳到登录页并返回 200，就看不出失效了
    )                                                        # 请求结束

    logger.info("【体检】请求地址: %s", request_url)            # 记地址（logger 自带换行，不需要 \n）
    logger.info("【体检】HTTP 状态码: %s", response.status_code)  # 记状态码：200 有效，302 已失效

    if response.status_code != 200:                           # 只要不是 200，就认为 cookie 有问题
        pytest.exit(                                          # 立即终止整个测试会话，一条用例都不跑
            "\n【JSESSIONID 已失效】浏览器登录后重新抓 cookie，更新 config.py，再跑用例\n",  # 给用户看的人话
            returncode=1,                                     # 退出码 1，表示"异常结束"，不是"全部通过"
        )                                                     # 结束 exit 调用

    logger.info("【体检】cookie 有效，开始执行用例")             # 能走到这行说明是 200，放行


@pytest.fixture                                               # 普通 fixture：每条用到它的用例各跑一次
def new_order():                                              # fixture 名 new_order，用例里写参数名就能用
    """造一笔新订单，返回订单号；用例结束后自动清掉这笔订单"""
    _reset_cart(0)                                            # 新增：先清空购物车，保证下面这次加购是「新建一行」，不会和车里已有的同商品累加数量，导致下单金额翻倍
    add_shop_cart(GOODS_ONLINE, goods_count=1)                # 再补 1 件：购物车为空时下单会跳回购物车页，不会生成订单

    response = save_order()                                   # 下单，返回 302 响应
    assert response.status_code == 302, f"前置下单失败，状态码 {response.status_code}"  # 前置检查：不是 302 就停下

    location = response.headers.get("Location", "")           # 取出跳转地址（订单号藏在里面），没有就给空串
    order_no = location.rstrip("/").split("/orders/")[-1]     # 去掉尾部斜杠 → 按 /orders/ 切开 → 取最后一段
    assert order_no.isdigit(), f"前置下单没取到订单号：{location}"  # 确认切出来的是纯数字，不是空串或整条 URL

    yield order_no                                            # 把订单号交给用例，并在这里"暂停"，等用例跑完再回来

    execute(                                                  # 用例跑完后执行清理：删订单项（子表）
        "DELETE FROM tb_newbee_mall_order_item "              # 要删的表
        "WHERE order_id IN (SELECT order_id FROM tb_newbee_mall_order WHERE order_no = %s)",  # 只删这笔订单的明细
        (order_no,),                                          # %s 的值，必须是元组，所以有那个逗号
    )                                                         # 子表删完
    execute(                                                  # 再删订单主表
        "DELETE FROM tb_newbee_mall_order WHERE order_no = %s",  # 按订单号删这一条
        (order_no,),                                          # 同样用元组传参
    )                                                         # 清理结束


@pytest.fixture                                               # 再定义一个 fixture
def shipped_order(new_order):                                 # 参数写 new_order 表示"依赖它"，pytest 会先跑 new_order
    """把新订单状态刷成"已出库(3)"，供确认收货用例使用"""
    execute(                                                  # 直接改库，把状态推到前台接口做不到的 3
        "UPDATE tb_newbee_mall_order SET order_status = 3 WHERE order_no = %s",  # 只改这一单，别漏 WHERE
        (new_order,),                                         # new_order 就是刚才拿到的订单号
    )                                                         # 改完
    return new_order                                          # 把订单号交给用例（准备完就返回，不用 yield，因为清理由 new_order 负责）


# ==================== 购物车夹具 ====================

def _reset_cart(goods_count):
    """把 user_id 的购物车恢复成「只有 goods_count 件 GOODS_ONLINE」的状态。

       goods_count 传 0 就是清空购物车。
       这里做物理删除（DELETE），连 is_deleted = 1 的历史垃圾一起清掉，避免表越跑越脏。
    """
    # 第一步：清空。不管里面有几条记录、是正常还是已逻辑删除，一律物理删除
    execute(
        "DELETE FROM tb_newbee_mall_shopping_cart_item WHERE user_id = %s",
        (USER_ID,),
    )

    # 第二步：按需要重新加购。传 0 就到此为止，购物车保持空
    if goods_count > 0:
        response = add_shop_cart(GOODS_ONLINE, goods_count=goods_count)
        result = response.json()
        # 前置数据造不出来就别让用例继续跑，否则失败信息会误导人
        assert result["resultCode"] == 200, f"夹具准备数据失败，加购返回：{result}"


def _current_cart_item_id():
    """查当前购物车里 GOODS_ONLINE 那条正常记录的 cart_item_id。

       前提：调用前已经通过 _reset_cart 加过购，且没有任何已删除记录干扰。
    """
    row = query_one(
        "SELECT cart_item_id FROM tb_newbee_mall_shopping_cart_item "
        "WHERE user_id = %s AND goods_id = %s AND is_deleted = 0 "
        "ORDER BY cart_item_id DESC LIMIT 1",
        (USER_ID, GOODS_ONLINE),
    )
    # 理论上加购成功后一定查得到；查不到说明前置环节出了问题，提前报清楚
    assert row is not None, "夹具准备数据失败：加购后数据库里查不到购物车记录"
    return row["cart_item_id"]


@pytest.fixture()
def cart_with_one_item():
    """购物车「1 件商品」夹具。

       前置：清空购物车 → 加购 1 件 → 把 cart_item_id 交给用例。
       后置：再清空一次，不给下一条用例留垃圾。
       适用用例：改数量（正例 / 超限）、删除购物车项。
    """
    _reset_cart(1)                          # 前置第一步：造 1 件
    cart_item_id = _current_cart_item_id()  # 前置第二步：拿到这条记录的 id
    yield cart_item_id                      # 把 id 交给用例，用例在这里执行
    _reset_cart(0)                          # 后置：清空（用例通过或失败都会执行）


@pytest.fixture()
def cart_with_three_items():
    """购物车「3 件商品」夹具。

       前置：清空购物车 → 加购 3 件（3 × 45 = 135.00 元）。
       后置：清空。
       适用用例：购物车列表页（要断言合计 135.00 元）。
    """
    _reset_cart(3)  # 前置：造 3 件
    yield           # 用例执行
    _reset_cart(0)  # 后置：清空


@pytest.fixture()
def empty_cart():
    """购物车「清空」夹具。

       前置：清空购物车，保证加购走的是「新增」分支，而不是「更新数量」分支。
       后置：清空，不给下一条用例留垃圾。
    """
    _reset_cart(0)  # 前置：先清空，确保购物车里干干净净
    yield           # 用例执行
    _reset_cart(0)  # 后置：再清空一次

def pytest_addoption(parser):
    """注册 --base-url 命令行参数。"""
    parser.addoption(
        "--base-url",
        action="store",
        default=None,
        help="覆盖被测系统地址，例如：http://192.168.1.10:28089",
    )


def pytest_configure(config):
    """在 config.py 读取 MALL_BASE_URL 前，写入命令行传入的地址。"""
    command_line_base_url = config.getoption("--base-url")

    if command_line_base_url:
        # config.py 稍后才导入，因此这里设置环境变量即可
        os.environ["MALL_BASE_URL"] = command_line_base_url.rstrip("/")
