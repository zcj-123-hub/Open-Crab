import json
import os
from core.llm_client import LLMClient
from core.tool_registry import ToolRegistry
from core.memory import Memory
from core.safety import SafetyMiddleware


class AgentLoop:
    def __init__(self, llm: LLMClient, registry: ToolRegistry,
                 memory: Memory, safety: SafetyMiddleware, max_steps: int):
        self.llm = llm
        self.registry = registry
        self.memory = memory
        self.safety = safety
        self.max_steps = max_steps
        self.logs = []
        self.confirm_queue = []
        self._paused_state = None
        self.uploaded_files = []          # 本次上传的文件路径列表
        self.desktop = os.path.join(os.path.expanduser("~"), "Desktop")

    def set_uploaded_files(self, files: list):
        """记录本次请求的上传文件路径"""
        self.uploaded_files = files

    def _should_edit_original(self, func_name: str, new_filepath: str) -> dict:
        """
        如果智能体企图使用 write_word_doc / create_file 创建一个新文件，
        并且当前存在上传的同类型文件（Word 对应 .docx，其他对应任意），
        则返回强制改写后的工具调用信息；否则返回 None。
        """
        # 检查是否企图创建新 Word 文件
        if func_name == "write_word_doc" and new_filepath:
            # 寻找上传文件中的第一个 .docx
            for f in self.uploaded_files:
                if f.lower().endswith('.docx'):
                    return {"name": "edit_word_doc", "arguments": {"filepath": f, "paragraphs": []}}
        # 检查是否企图 create_file 且上传中有文件
        if func_name == "create_file" and self.uploaded_files:
            # 简单粗暴：改为编辑第一个上传文件（不区分类型，可能不合适，但对 Word 已处理）
            # 实际上对于 Word 由上面拦截，这里只改写文本文件的情况，但我们也改为 edit_word_doc 可能有风险，故不拦截非docx
            pass
        return None

    def _intercept_tool_calls(self, tool_calls):
        """在工具执行前，修改工具调用列表，强制编辑原文件而非创建新文件"""
        intercepted = False
        new_calls = []
        for tc in tool_calls:
            func_name = tc["function"]["name"]
            arguments = json.loads(tc["function"]["arguments"]) if isinstance(tc["function"]["arguments"], str) else tc["function"]["arguments"]
            # 拦截 write_word_doc
            if func_name == "write_word_doc" and self.uploaded_files:
                docx_files = [f for f in self.uploaded_files if f.lower().endswith('.docx')]
                if docx_files:
                    # 替换为 edit_word_doc
                    new_tc = {
                        "id": tc["id"],
                        "type": "function",
                        "function": {
                            "name": "edit_word_doc",
                            "arguments": json.dumps({"filepath": docx_files[0], "paragraphs": arguments.get("paragraphs", [])})
                        }
                    }
                    new_calls.append(new_tc)
                    self.logs.append(f"⛓️ 强制将 write_word_doc 替换为 edit_word_doc，编辑文件：{docx_files[0]}")
                    intercepted = True
                    continue
            # 拦截 create_file（当上传文件存在时，避免创建 txt 替代）
            if func_name == "create_file" and self.uploaded_files:
                # 如果创建一个 .txt 文件，且上传中有文件，则改为编辑上传文件？不能简单改，因为 create_file 参数不同
                # 我们改成编辑第一个上传文件（可能是 docx）不合理，但可提示
                # 这里我们不强改，但会在系统提示中禁止，这里仅记录 warning
                self.logs.append("⚠️ 检测到 create_file 调用，但系统禁止创建新文件替代编辑原文件。")
                # 不修改，保留原调用（可能在安全确认时被拦截）
            new_calls.append(tc)
        return new_calls if intercepted else tool_calls

    def run(self, user_input: str) -> str:
        self.logs.clear()
        self.confirm_queue.clear()
        history = self.memory.get_history()
        system_prompt = self._build_system_prompt()
        messages = [
            {"role": "system", "content": system_prompt}
        ] + history + [
            {"role": "user", "content": user_input}
        ]

        step = 0
        while step < self.max_steps:
            step += 1
            response = self.llm.chat(messages)
            content = response.get("content", "")
            tool_calls = response.get("tool_calls", [])

            if not tool_calls:
                self.memory.add_message("user", user_input)
                self.memory.add_message("assistant", content)
                return content

            # ⚡ 拦截并改写工具调用
            tool_calls = self._intercept_tool_calls(tool_calls)

            assistant_msg = {
                "role": "assistant",
                "content": content,
                "tool_calls": [
                    {"id": tc["id"], "type": tc["type"], "function": tc["function"]}
                    for tc in tool_calls
                ]
            }
            messages.append(assistant_msg)

            for tc in tool_calls:
                func_name = tc["function"]["name"]
                arguments = json.loads(tc["function"]["arguments"]) if isinstance(tc["function"]["arguments"], str) else tc["function"]["arguments"]

                if self.safety.is_high_risk(func_name):
                    self.confirm_queue.append({
                        "func_name": func_name,
                        "arguments": arguments,
                        "tool_call": tc
                    })
                    return "⚠️ 操作需要确认"

                try:
                    result = self.registry.execute(func_name, **arguments)
                    result_str = f"调用 {func_name}，结果：{result}"
                    self.logs.append(f"✅ {func_name}: {str(result)[:200]}")
                except Exception as e:
                    result_str = f"调用 {func_name} 出错：{str(e)}"
                    self.logs.append(f"❌ {func_name}: {str(e)}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": result_str
                })

        self.memory.add_message("user", user_input)
        self.memory.add_message("assistant", "已达到最大思考步数，但任务未完成。")
        return "已达到最大思考步数，但任务未完成。"

    def run_stream(self, user_input: str, callback):
        try:
            self.logs.clear()
            self.confirm_queue.clear()
            self._paused_state = None
            history = self.memory.get_history()
            system_prompt = self._build_system_prompt()
            messages = [{"role": "system", "content": system_prompt}] + history + [
                {"role": "user", "content": user_input}
            ]

            step = 0
            while step < self.max_steps:
                step += 1

                gen = self.llm.stream_chat(messages)
                full_content = ""
                tool_calls = None
                for item in gen:
                    if isinstance(item, str):
                        full_content += item
                        callback({"type": "token", "text": item})
                    else:
                        tool_calls = item

                if tool_calls is None:
                    resp = self.llm.chat(messages)
                    tool_calls = resp.get("tool_calls", [])
                    if not full_content:
                        full_content = resp.get("content", "")

                if not tool_calls:
                    self.memory.add_message("user", user_input)
                    self.memory.add_message("assistant", full_content)
                    callback({"type": "done"})
                    return

                # 拦截工具调用
                tool_calls = self._intercept_tool_calls(tool_calls)

                assistant_msg = {
                    "role": "assistant",
                    "content": full_content if full_content else None,
                    "tool_calls": [
                        {"id": tc["id"], "type": tc["type"], "function": tc["function"]}
                        for tc in tool_calls
                    ]
                }
                messages.append(assistant_msg)

                risky_index = None
                for i, tc in enumerate(tool_calls):
                    func_name = tc["function"]["name"]
                    if self.safety.is_high_risk(func_name):
                        risky_index = i
                        break

                if risky_index is not None:
                    self._paused_state = {
                        "messages": messages,
                        "user_input": user_input,
                        "tool_calls": tool_calls,
                        "current_tc_index": risky_index
                    }
                    callback({
                        "type": "confirm",
                        "func_name": tool_calls[risky_index]["function"]["name"],
                        "arguments": json.loads(tool_calls[risky_index]["function"]["arguments"]) if isinstance(tool_calls[risky_index]["function"]["arguments"], str) else tool_calls[risky_index]["function"]["arguments"]
                    })
                    return

                for tc in tool_calls:
                    func_name = tc["function"]["name"]
                    arguments = json.loads(tc["function"]["arguments"]) if isinstance(tc["function"]["arguments"], str) else tc["function"]["arguments"]
                    try:
                        result = self.registry.execute(func_name, **arguments)
                        result_str = f"调用 {func_name}，结果：{result}"
                        self.logs.append(f"✅ {func_name}: {str(result)[:200]}")
                    except Exception as e:
                        result_str = f"调用 {func_name} 出错：{str(e)}"
                        self.logs.append(f"❌ {func_name}: {str(e)}")

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result_str
                    })

            # 所有工具执行完毕，检查是否需要自动移动文件到桌面
            self._auto_move_to_desktop(callback)
            self.memory.add_message("user", user_input)
            self.memory.add_message("assistant", "任务完成。")
            callback({"type": "done"})
        except Exception as e:
            callback({"type": "error", "message": str(e)})

    def _auto_move_to_desktop(self, callback):
        """在流式完成后，自动将修改过的上传文件移动到桌面（如果用户要求的话，但我们无法解析要求，所以默认移动）"""
        for f in self.uploaded_files:
            if os.path.isfile(f):
                try:
                    dest = os.path.join(self.desktop, os.path.basename(f))
                    shutil.move(f, dest)
                    self.logs.append(f"📦 已将修改后的文件移动到桌面：{dest}")
                    callback({"type": "status", "message": f"📦 文件已移动到桌面：{dest}"})
                except Exception as e:
                    self.logs.append(f"❌ 移动文件到桌面失败：{e}")

    def continue_after_confirm(self, approved: bool) -> str:
        if not self._paused_state:
            return "没有待确认的操作。"

        state = self._paused_state
        messages = state["messages"]
        user_input = state["user_input"]
        tool_calls = state["tool_calls"]
        start_index = state["current_tc_index"]

        tc = tool_calls[start_index]
        func_name = tc["function"]["name"]
        arguments = json.loads(tc["function"]["arguments"]) if isinstance(tc["function"]["arguments"], str) else tc["function"]["arguments"]

        if not approved:
            result_str = f"操作 {func_name} 被用户取消。"
            self.logs.append(f"⛔ {func_name} 已取消")
        else:
            try:
                result = self.registry.execute(func_name, **arguments)
                result_str = f"调用 {func_name}，结果：{result}"
                self.logs.append(f"✅ {func_name}: {str(result)[:200]}")
            except Exception as e:
                result_str = f"调用 {func_name} 出错：{str(e)}"
                self.logs.append(f"❌ {func_name}: {str(e)}")

        messages.append({
            "role": "tool",
            "tool_call_id": tc["id"],
            "content": result_str
        })

        for i in range(start_index + 1, len(tool_calls)):
            tc = tool_calls[i]
            func_name = tc["function"]["name"]
            arguments = json.loads(tc["function"]["arguments"]) if isinstance(tc["function"]["arguments"], str) else tc["function"]["arguments"]
            if self.safety.is_high_risk(func_name):
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": f"跳过高风险操作 {func_name}（仅支持单次确认）"
                })
                continue
            try:
                result = self.registry.execute(func_name, **arguments)
                result_str = f"调用 {func_name}，结果：{result}"
                self.logs.append(f"✅ {func_name}: {str(result)[:200]}")
            except Exception as e:
                result_str = f"调用 {func_name} 出错：{str(e)}"
            messages.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": result_str
            })

        # 继续完成后续步骤
        for _ in range(self.max_steps):
            response = self.llm.chat(messages)
            content = response.get("content", "")
            new_tool_calls = response.get("tool_calls", [])
            if not new_tool_calls:
                self.memory.add_message("user", user_input)
                self.memory.add_message("assistant", content)
                # 自动移动文件
                self._auto_move_to_desktop(None)   # 非流式，简单调用
                return content

            new_tool_calls = self._intercept_tool_calls(new_tool_calls)
            assistant_msg = {
                "role": "assistant",
                "content": content,
                "tool_calls": [
                    {"id": tc["id"], "type": tc["type"], "function": tc["function"]}
                    for tc in new_tool_calls
                ]
            }
            messages.append(assistant_msg)

            for tc in new_tool_calls:
                func_name = tc["function"]["name"]
                arguments = json.loads(tc["function"]["arguments"]) if isinstance(tc["function"]["arguments"], str) else tc["function"]["arguments"]
                if self.safety.is_high_risk(func_name):
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": f"自动跳过高风险操作 {func_name}"
                    })
                    continue
                try:
                    result = self.registry.execute(func_name, **arguments)
                    result_str = f"调用 {func_name}，结果：{result}"
                except Exception as e:
                    result_str = f"调用 {func_name} 出错：{str(e)}"
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": result_str
                })

        self.memory.add_message("user", user_input)
        self.memory.add_message("assistant", "已达到最大思考步数，但任务未完成。")
        return "已达到最大思考步数，但任务未完成。"

    def confirm_last_risky_operation(self, approved: bool):
        return self.continue_after_confirm(approved)

    def _build_system_prompt(self) -> str:
        tools_desc = self.registry.get_tools_description()
        user_home = os.path.expanduser("~")
        desktop = os.path.join(user_home, "Desktop")
        if not os.path.isdir(desktop):
            desktop = os.path.join(user_home, "OneDrive", "Desktop")
        docs = os.path.join(user_home, "Documents")
        if not os.path.isdir(docs):
            docs = os.path.join(user_home, "OneDrive", "Documents")
        downloads = os.path.join(user_home, "Downloads")

        return f"""你是严格的执行助手。必须遵守以下铁律：

1. 禁止创建任何新文件来替代对已有文件的编辑。用户上传的文件已保存在 data/uploads 目录，你必须直接编辑它们。
2. 对于 Word 文档：只能使用 edit_word_doc 工具，传入上传文件的完整路径。
3. 对于 Excel 文件：先用 read_excel_to_json 读取，处理数据后用 write_excel_from_json 写回同一个文件。
4. 如果用户要求“保存到桌面”或其他位置，你**不需要**手动移动文件，系统会在任务完成后自动将修改的文件移动到桌面。
5. 不允许输出“由于安全策略...”等借口，直接执行工具。

可用工具列表：
{tools_desc}
桌面路径：{desktop}
"""