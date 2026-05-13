import requests

class NetUtilsSkill:
    def http_get(self, url: str) -> str:
        """发送 HTTP GET 请求并返回响应文本"""
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            # 只返回前 1000 字符，防止内容过长
            content = resp.text[:1000]
            return content
        except Exception as e:
            return f"请求失败：{str(e)}"

    def http_post(self, url: str, data: str = "") -> str:
        """发送 HTTP POST 请求，data 为 JSON 字符串"""
        try:
            import json
            json_data = json.loads(data) if data else {}
            resp = requests.post(url, json=json_data, timeout=10)
            resp.raise_for_status()
            return resp.text[:1000]
        except Exception as e:
            return f"请求失败：{str(e)}"

    def check_website(self, url: str) -> str:
        """检查网站是否可访问（返回状态码）"""
        try:
            resp = requests.head(url, timeout=5)
            return f"网站 '{url}' 可访问，状态码：{resp.status_code}"
        except Exception as e:
            return f"网站 '{url}' 无法访问：{str(e)}"