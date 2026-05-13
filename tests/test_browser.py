import pytest
from skills.browser import BrowserSkill

class TestBrowserSkill:
    def setup_method(self):
        self.browser = BrowserSkill()

    def test_open_and_get_title_valid(self):
        # 使用一个常驻的简单页面，避免依赖外部服务
        result = self.browser.open_and_get_title("https://httpbin.org")
        assert "httpbin.org" in result or "网页标题" in result

    def test_open_invalid_url(self):
        result = self.browser.open_and_get_title("not-a-valid-url")
        # 应返回错误信息
        assert "失败" in result