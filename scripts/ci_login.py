"""GitHub Actions 自动化测试登录脚本。

CI 环境中后端关闭登录验证码，脚本调用登录接口获取 JSESSIONID，
并写入 GitHub Actions 的 GITHUB_ENV，使后续 pytest 可以读取。
"""

import os
import sys

import requests


def main():
    base_url = os.getenv(
        "MALL_BASE_URL",
        "http://127.0.0.1:28089",
    ).rstrip("/")

    username = os.getenv("MALL_TEST_USERNAME", "13800000000")
    password = os.getenv("MALL_TEST_PASSWORD", "123456")

    login_url = f"{base_url}/login"
    print(f"正在登录：{login_url}，账号：{username}")

    session = requests.Session()

    try:
        response = session.post(
            login_url,
            data={
                "loginName": username,
                "password": password,
            },
            timeout=10,
        )
    except requests.RequestException as error:
        print(f"登录请求异常：{error}")
        sys.exit(1)

    print(f"登录接口状态码：{response.status_code}")
    print(f"登录接口响应：{response.text}")

    try:
        response_data = response.json()
    except ValueError:
        print("登录接口返回的不是 JSON，无法继续")
        sys.exit(1)

    if response_data.get("resultCode") != 200:
        print(f"登录失败：{response_data.get('message')}")
        sys.exit(1)

    jsession_id = session.cookies.get("JSESSIONID")

    if not jsession_id:
        print("登录成功，但没有获取到 JSESSIONID Cookie")
        sys.exit(1)

    print("登录成功，已获取 JSESSIONID")

    # 本地运行时直接打印；GitHub Actions 中写入 GITHUB_ENV。
    github_env = os.getenv("GITHUB_ENV")

    if github_env:
        with open(github_env, "a", encoding="utf-8") as env_file:
            env_file.write(f"MALL_JSESSIONID={jsession_id}\n")
        print("JSESSIONID 已写入 GITHUB_ENV")
    else:
        print("当前不是 GitHub Actions 环境，以下为环境变量内容：")
        print(f"MALL_JSESSIONID={jsession_id}")


if __name__ == "__main__":
    main()
