from typing import Callable, Dict, Any

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, dict] = {}

    def register(self, name: str, description: str, func: Callable,
                 parameters: dict = None):
        """
        注册工具，可传入 OpenAI 格式的 parameters schema。
        如果没有提供 parameters，默认为空对象（无参数）。
        """
        self._tools[name] = {
            "description": description,
            "func": func,
            "parameters": parameters or {"type": "object", "properties": {}}
        }

    def get_tools_description(self) -> str:
        """生成人类可读的工具描述（用于 System Prompt）"""
        descs = []
        for name, info in self._tools.items():
            descs.append(f"- {name}: {info['description']}")
        return "\n".join(descs)

    def get_openai_tools(self) -> list:
        """
        生成 OpenAI Function Calling 所需的 tools 列表。
        每个工具包含 type, function(name, description, parameters)。
        """
        tools = []
        for name, info in self._tools.items():
            tools.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": info["description"],
                    "parameters": info["parameters"]
                }
            })
        return tools

    def execute(self, name: str, **kwargs) -> Any:
        tool = self._tools.get(name)
        if not tool:
            raise ValueError(f"未注册的工具: {name}")
        return tool["func"](**kwargs)