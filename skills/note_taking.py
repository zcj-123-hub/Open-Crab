import os
from datetime import datetime

class NoteTakingSkill:
    def take_note(self, note: str, notebook: str = "notes.md") -> str:
        """添加一条笔记到 Markdown 文件（自动加时间戳）"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"\n## {timestamp}\n{note}\n"
        try:
            os.makedirs(os.path.dirname(notebook) if os.path.dirname(notebook) else '.', exist_ok=True)
            with open(notebook, "a", encoding="utf-8") as f:
                f.write(entry)
            return f"笔记已保存到 '{notebook}'。"
        except Exception as e:
            return f"保存笔记失败：{str(e)}"