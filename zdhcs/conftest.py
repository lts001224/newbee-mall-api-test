"""全局 fixture：开工体检、造数据、清数据"""                 # 文件说明，pytest 不执行引号里的内容

import pytest                                                # 测试框架本体：fixture 装饰器、pytest.exit 都来自这里
import requests                                              # 发 HTTP 请求用（体检那次请求，故意不用 session）

from api.cart_api import add_shop_cart                       # 加购接口：造订单前必须先让购物车有东西
from api.order_api import save_order                         # 下单接口：用来造一笔新订单
from config import BASE_URL, COOKIES                         # 服务器地址、登录用的 cookie
from data import GOODS_ONLINE                                # 上架商品 id（10004），加购时用
from db import execute                                       # 我自己写的数据库工具，执行 UPDATE / DELETE
from log import get_logger                                   # 日志工具，替代 print

logger = get_logger(__name__)                                # 用当前模块名当日志来源，输出里能看到 conftest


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
    add_shop_cart(GOODS_ONLINE, goods_count=1)                # 先加购：购物车空的话下单会直接报错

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
    return new_order                                          # 把订单号交给用例（准备完就返回，不用 yield 因为清理由 new_order 负责）
