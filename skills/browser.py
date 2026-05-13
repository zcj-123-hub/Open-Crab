from playwright.sync_api import sync_playwright

class BrowserSkill:
    def open_and_get_title(self, url: str) -> str:
        """打开网页并返回标题"""
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, timeout=10000)
                title = page.title()
                browser.close()
                return f"网页标题：{title}"
        except Exception as e:
            return f"浏览器操作失败：{str(e)}"