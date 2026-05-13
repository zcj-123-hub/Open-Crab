import pytest
from core.tool_registry import ToolRegistry

def test_register_and_execute():
    registry = ToolRegistry()
    registry.register("add", "加法运算", lambda a, b: a + b)
    assert registry.execute("add", a=1, b=2) == 3

def test_execute_unregistered():
    registry = ToolRegistry()
    with pytest.raises(ValueError):
        registry.execute("nonexistent")

def test_get_openai_tools_format():
    registry = ToolRegistry()
    registry.register("test_func", "test desc", lambda x: x,
                      parameters={"type": "object", "properties": {"x": {"type": "string"}}})
    tools = registry.get_openai_tools()
    assert len(tools) == 1
    assert tools[0]["type"] == "function"
    assert tools[0]["function"]["name"] == "test_func"