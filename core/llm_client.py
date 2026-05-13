import json
from openai import OpenAI

class LLMClient:
    def __init__(self, config: dict, tools: list = None):
        provider = config["provider"]
        api_key = config.get("api_key", "sk-29ad060afc484f73adc267bad53c6f29")
        base_url = config.get("base_url", "https://api.deepseek.com")
        model = config["model"]

        if not base_url:
            self.client = OpenAI(api_key=api_key)
        else:
            self.client = OpenAI(base_url=base_url, api_key=api_key)

        self.model = model
        self.tools = tools or []

    def chat(self, messages: list) -> dict:
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.1,
                "timeout": 90                 # 增加超时
            }
            if self.tools:
                kwargs["tools"] = self.tools
                kwargs["tool_choice"] = "auto"

            response = self.client.chat.completions.create(**kwargs)
            msg = response.choices[0].message

            if msg.tool_calls:
                tool_calls = []
                for tc in msg.tool_calls:
                    try:
                        arguments = json.loads(tc.function.arguments)
                    except json.JSONDecodeError:
                        # 尝试修复截断
                        cleaned = tc.function.arguments.strip()
                        if cleaned.startswith('{'):
                            end = cleaned.find('}') + 1
                            try:
                                arguments = json.loads(cleaned[:end])
                            except:
                                arguments = {}
                        else:
                            arguments = {}
                    tool_calls.append({
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": json.dumps(arguments, ensure_ascii=False)
                        }
                    })
                return {"content": msg.content, "tool_calls": tool_calls}
            else:
                return {"content": msg.content, "tool_calls": []}
        except Exception as e:
            print(f"[LLM ERROR] {e}")
            return {"content": f"模型调用失败: {str(e)}", "tool_calls": []}

    def stream_chat(self, messages: list):
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.1,
                "timeout": 90,
                "stream": True
            }
            if self.tools:
                kwargs["tools"] = self.tools
                kwargs["tool_choice"] = "auto"

            stream = self.client.chat.completions.create(**kwargs)
            tool_calls_acc = {}
            for chunk in stream:
                delta = chunk.choices[0].delta if chunk.choices else None
                if delta and delta.content:
                    yield delta.content
                if delta and delta.tool_calls:
                    for tc_chunk in delta.tool_calls:
                        idx = tc_chunk.index
                        if idx not in tool_calls_acc:
                            tool_calls_acc[idx] = {
                                "id": tc_chunk.id or "",
                                "function": {
                                    "name": "",
                                    "arguments": ""
                                }
                            }
                        if tc_chunk.id:
                            tool_calls_acc[idx]["id"] += tc_chunk.id
                        if tc_chunk.function:
                            if tc_chunk.function.name:
                                tool_calls_acc[idx]["function"]["name"] += tc_chunk.function.name
                            if tc_chunk.function.arguments:
                                tool_calls_acc[idx]["function"]["arguments"] += tc_chunk.function.arguments

            final_tool_calls = []
            for idx in sorted(tool_calls_acc.keys()):
                tc = tool_calls_acc[idx]
                final_tool_calls.append({
                    "id": tc["id"],
                    "type": "function",
                    "function": {
                        "name": tc["function"]["name"],
                        "arguments": tc["function"]["arguments"]
                    }
                })
            return final_tool_calls
        except Exception as e:
            print(f"[LLM ERROR] {e}")
            yield f"模型调用失败: {str(e)}"
            return []