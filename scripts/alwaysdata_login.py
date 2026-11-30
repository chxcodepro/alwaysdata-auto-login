"""Log in to alwaysdata with a fresh, in-memory session."""

import os
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener


BASE_URL = "https://admin.alwaysdata.com"
LOGIN_URL = f"{BASE_URL}/login/"


class AdminPage(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.csrf_token = ""
        self.login_form = False
        self.logout_link = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "input" and attrs.get("name") == "csrfmiddlewaretoken":
            self.csrf_token = attrs.get("value", "")
        if tag == "form" and attrs.get("id") == "form-login":
            self.login_form = True
        if tag == "a" and attrs.get("href"):
            self.logout_link |= urlsplit(attrs["href"]).path == "/logout/"


def read_page(opener, request):
    with opener.open(request, timeout=30) as response:
        if urlsplit(response.url).netloc != "admin.alwaysdata.com":
            raise RuntimeError("登录跳转到外部认证页面，请在浏览器完成账号设置。")
        return AdminPage(response.read().decode("utf-8"))


def require_authenticated(page):
    if page.login_form or not page.logout_link:
        raise RuntimeError(
            "登录未完成。请检查 alwaysdata 独立密码、两步验证及 IP 限制，"
            "并在浏览器处理验证提示。"
        )


def login(email, password):
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    opener.addheaders = [
        ("User-Agent", "alwaysdata-monthly-login/1.0"),
        ("Accept-Language", "en"),
    ]
    page = read_page(opener, LOGIN_URL)
    if not page.login_form or not page.csrf_token:
        raise RuntimeError("登录表单已变化，请检查 /login/ 页面的字段。")

    request = Request(
        LOGIN_URL,
        data=urlencode(
            {
                "csrfmiddlewaretoken": page.csrf_token,
                "login": email,
                "password": password,
            }
        ).encode("utf-8"),
        headers={"Referer": LOGIN_URL},
    )
    require_authenticated(read_page(opener, request))
    require_authenticated(read_page(opener, f"{BASE_URL}/"))


def main():
    email = os.environ.get("ALWAYSDATA_EMAIL", "").strip()
    password = os.environ.get("ALWAYSDATA_PASSWORD", "")
    if not email or not password:
        print("缺少 ALWAYSDATA_EMAIL 或 ALWAYSDATA_PASSWORD Secret。", file=sys.stderr)
        return 1

    try:
        login(email, password)
    except HTTPError as error:
        print(f"alwaysdata 返回 HTTP {error.code}，请检查服务状态及登录限制。", file=sys.stderr)
        return 1
    except (URLError, TimeoutError, OSError):
        print("连接 alwaysdata 失败，请稍后手动重跑工作流。", file=sys.stderr)
        return 1
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    message = f"已使用新会话登录 alwaysdata，并确认管理首页登录态。时间：{timestamp}"
    print(message)
    if summary_path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary_path).open("a", encoding="utf-8") as summary:
            summary.write(f"## alwaysdata 登录成功\n\n{message}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
