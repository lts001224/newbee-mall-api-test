# NewBee Mall 接口自动化测试框架

基于 **pytest + requests + PyMySQL** 搭建的商城系统接口自动化测试项目，覆盖商品、购物车、订单、个人中心等核心模块，并支持测试数据自清理、数据库二次校验、用例分级、参数化、多环境地址切换和测试报告生成。

## 项目简介

本项目针对本地部署的 **newbee-mall 商城系统**进行接口自动化测试。测试过程中不仅验证 HTTP 状态码和响应体，还会通过 MySQL 查询订单、购物车等表的数据，确认接口操作是否真正落库。

项目目前包含 **26 条参数化后的测试用例**，覆盖正常流程、边界值、异常场景、未登录跳转、越权操作和业务状态流转等场景。

## 技术栈

| 分类 | 技术 |
| --- | --- |
| 编程语言 | Python 3.13 |
| 测试框架 | pytest 9.x |
| HTTP 请求 | requests |
| 数据库操作 | PyMySQL |
| 配置管理 | python-dotenv |
| HTML 报告 | pytest-html |
| 可视化报告 | Allure + allure-pytest |
| 版本控制 | Git / GitHub |
| 被测系统 | newbee-mall、Spring Boot、JDK 8 |
| 数据库 | MySQL 5.7（Docker 容器） |

## 目录结构

```text
PythonProject/
├── pytest.ini                  # pytest 配置、marker 注册、报告参数
├── requirements.txt            # Python 依赖清单
├── .env                         # 本地环境变量（不提交到 Git）
├── .gitignore                   # Git 忽略规则
├── API.md                       # 被测接口说明
├── README.md                    # 项目说明
├── 功能实现手册.md             # 实现细节、踩坑记录和面试复习文档
├── report.html                  # pytest-html 报告（运行后生成）
├── allure-results/              # Allure 原始结果（运行后生成）
├── logs/                        # 运行日志
└── zdhcs/
    ├── config.py               # 地址、Cookie、超时、数据库配置
    ├── data.py                  # 测试常量
    ├── db.py                    # 数据库连接、查询和执行工具
    ├── log.py                   # 日志工具
    ├── conftest.py              # 全局 fixture、命令行参数和数据清理
    ├── api/                     # 接口封装层
    │   ├── goods_api.py
    │   ├── cart_api.py
    │   ├── order_api.py
    │   └── personal_api.py
    └── testcases/               # 测试用例层
        ├── test_goods.py
        ├── test_cart.py
        ├── test_order.py
        └── test_personal.py
```

## 环境准备

### 1. 启动 MySQL

```powershell
docker start newbee-mysql
```

数据库信息：

```text
主机：127.0.0.1
端口：3306
数据库：newbee_mall_db_v2
用户名：root
```

### 2. 启动被测商城系统

```powershell
java -jar C:\Users\16592\Desktop\newbee-mall\newbee-mall-1.0.0-SNAPSHOT.jar
```

默认服务地址：

```text
http://localhost:28089
```

### 3. 安装 Python 依赖

```powershell
python -m pip install -r requirements.txt
```

如果机器上有多个 Python 版本，建议使用当前项目对应的解释器：

```powershell
C:\Users\16592\AppData\Local\Programs\Python\Python313\python.exe -m pip install -r requirements.txt
```

### 4. 配置登录 Cookie

浏览器登录商城前台后，从开发者工具中复制 `JSESSIONID`，在项目根目录创建 `.env`：

```ini
MALL_BASE_URL=http://localhost:28089
MALL_JSESSIONID=你的JSESSIONID
MALL_TIMEOUT=10

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=123456
DB_NAME=newbee_mall_db_v2
```

`.env` 已被 `.gitignore` 忽略，不会提交到远程仓库。

## 运行测试

以下命令均建议在**项目根目录**执行，也就是能看到 `pytest.ini` 的目录。

### 全量执行

```powershell
pytest
```

### 只执行冒烟用例

```powershell
pytest -m smoke
```

### 只执行回归用例

```powershell
pytest -m regression
```

### 执行某个模块

```powershell
pytest zdhcs/testcases/test_cart.py -v
```

### 执行某条参数化用例

```powershell
pytest "zdhcs/testcases/test_cart.py::test_shop_cart_update_count_success[max_count_5]" -v
```

### 切换被测环境地址

```powershell
pytest --base-url http://192.168.1.10:28089
```

不传 `--base-url` 时，使用 `.env` 中的 `MALL_BASE_URL`；如果未配置，则使用默认的 `http://localhost:28089`。

> 当前环境切换只覆盖 HTTP 服务地址。连接远程数据库或使用远程账号时，还需要同步修改 `.env` 中的数据库、Cookie 和测试数据配置。

## 测试报告

### pytest-html

执行 `pytest` 后会在项目根目录生成：

```text
report.html
```

直接用浏览器打开即可。报告采用单文件形式，CSS 和 JavaScript 已内联，可单独发送给他人。

### Allure

pytest 执行时会生成 `allure-results` 原始结果。启动 Allure 报告服务：

```powershell
allure serve allure-results
```

生成静态报告目录：

```powershell
allure generate allure-results -o allure-report --clean
```

打开静态报告：

```powershell
allure open allure-report
```

`allure serve` 是启动时生成的临时快照；重新执行 pytest 后，需要停止当前服务并重新运行 `allure serve`。

## 用例覆盖情况

| 模块 | 覆盖内容 |
| --- | --- |
| 商品 | 首页、搜索、上架商品详情、下架商品详情、不存在商品详情 |
| 购物车 | 加购、合法数量修改、超限数量、购物车列表金额、删除购物车项 |
| 订单 | 下单及详情、订单列表、取消订单、重复取消、支付成功、支付页访问、重复支付、越权取消他人订单、确认收货 |
| 个人中心 | 个人中心页面、未登录跳转、修改昵称、未登录修改信息 |

### 边界值和参数化

购物车数量相关用例使用参数化覆盖：

- 合法边界：`1`、`5`
- 超限值：`6`、`10`、`99`

其中 `5` 是后端允许的单个商品最大购买数量，`6` 是最小非法超限值。

## 用例分级

项目使用自定义 marker 对用例进行分级：

- `smoke`：4 条核心链路，包括商品详情、加购、下单、个人中心；
- `regression`：其余边界值、异常、权限和状态流转场景。

pytest 配置中开启了 `--strict-markers`。如果 marker 名称拼写错误，pytest 会直接启动失败，避免错误标签导致用例静默不执行。

## 数据管理

项目通过 `conftest.py` 中的 fixture 管理测试数据：

- `check_login`：session 级自动执行登录态体检，Cookie 失效时终止测试；
- `new_order`：创建订单并在结束后删除订单明细和订单主表；
- `shipped_order`：依赖 `new_order`，将订单状态更新为“已出库”；
- `cart_with_one_item`：准备 1 件购物车数据；
- `cart_with_three_items`：准备 3 件购物车数据；
- `empty_cart`：保证加购前购物车为空。

购物车清理使用物理 `DELETE`，同时清理正常记录和历史逻辑删除记录，避免数据累积影响查询。

## 数据库校验

部分接口除了校验响应体，还会查询数据库确认数据真实落库。例如删除购物车项后，会检查对应记录是否仍为有效状态；订单清理时会先删除订单明细，再删除订单主表，避免外键关联问题。

需要注意，该系统的部分业务错误仍返回 HTTP 200，因此不能只判断 `status_code == 200`，还要校验响应中的 `resultCode` 和 `message`。

## 发现的主要问题

1. **支付成功接口缺少登录校验**：未携带有效 Cookie 的请求也可能将订单更新为已支付状态，存在越权修改订单状态的风险。
2. **支付页面访问控制不完整**：未登录用户可能直接访问支付页面。
3. **下单接口使用 GET 执行写操作**：不符合 HTTP 方法语义，可能被浏览器预取、爬虫或中间代理误触发。
4. **订单取消状态判断较分散**：状态判断逻辑位于 Controller 中，并依赖状态枚举和黑名单，边界场景的维护成本较高。

## 常用命令

```powershell
# 全量执行
pytest

# 冒烟测试
pytest -m smoke

# 回归测试
pytest -m regression

# 查看收集到的用例
pytest --collect-only -q

# 查看 marker
pytest --markers

# 生成 Allure 报告
allure serve allure-results

# 生成静态 Allure 报告
allure generate allure-results -o allure-report --clean
```

## 后续可扩展方向

- 增加 `--env test/prod` 参数，自动加载不同环境的数据库和 Cookie 配置；
- 接入 GitHub Actions 或 Jenkins，实现提交后自动执行和报告归档；
- 增加测试覆盖率统计；
- 抽离统一的响应断言工具和数据库断言工具；
- 增加失败自动重跑、并发执行和定时回归；
- 对接口响应结构增加 JSON Schema 校验；
- 补充测试数据构造器，减少对固定商品 ID、用户 ID 的依赖。

## 文档

更详细的实现过程、fixture 机制、参数化说明、环境切换原理、踩坑记录和面试问答，可查看：

```text
功能实现手册.md
```
