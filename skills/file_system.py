import os
import shutil
from pathlib import Path

class FileSystemSkill:
    # 常用路径别名（Windows 与 Linux 兼容）
    ALIASES = {
        "桌面": "~/Desktop",
        "文档": "~/Documents",
        "下载": "~/Downloads",
        "桌面目录": "~/Desktop",
        "下载目录": "~/Downloads",
        "文档目录": "~/Documents",
        "我的文档": "~/Documents"
    }

    def _resolve_path(self, path: str) -> str:
        """展开别名、~，转为绝对路径"""
        if not path:
            return path
        # 先处理中文别名
        for alias, target in self.ALIASES.items():
            if path == alias:
                path = target
                break
            # 处理路径前部含别名的情况，如 "桌面/hello.txt"
            if path.startswith(alias + os.sep) or path.startswith(alias + "/"):
                path = target + path[len(alias):]
                break
        # 展开 ~
        expanded = os.path.expanduser(path)
        return os.path.abspath(expanded)

    def list_files(self, directory: str) -> str:
        directory = self._resolve_path(directory)
        if not os.path.exists(directory):
            return f"错误：目录 '{directory}' 不存在。"
        files = os.listdir(directory)
        return "\n".join(files) if files else "目录为空。"

    def create_file(self, path: str, content: str) -> str:
        path = self._resolve_path(path)
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"文件已创建：{path}"
        except Exception as e:
            return f"创建文件失败：{str(e)}"

    def organize_folder(self, directory: str) -> str:
        directory = self._resolve_path(directory)
        if not os.path.exists(directory):
            return f"错误：目录 '{directory}' 不存在。"
        organized = {}
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isfile(item_path):
                ext = Path(item).suffix.lower()
                if not ext:
                    ext = "无后缀"
                target_dir = os.path.join(directory, ext.lstrip("."))
                os.makedirs(target_dir, exist_ok=True)
                shutil.move(item_path, os.path.join(target_dir, item))
                organized[item] = ext
        if organized:
            return f"已整理 {len(organized)} 个文件到对应子文件夹。"
        else:
            return "目录中没有文件需要整理。"

    def move_files_to_folder(self, source_dir: str, target_folder_name: str, file_pattern: str = "*") -> str:
        source_dir = self._resolve_path(source_dir)
        if not os.path.exists(source_dir):
            return f"错误：源目录 '{source_dir}' 不存在。"
        target_dir = self._resolve_path(os.path.join(source_dir, target_folder_name))
        os.makedirs(target_dir, exist_ok=True)
        moved = []
        for item in os.listdir(source_dir):
            item_path = os.path.join(source_dir, item)
            if os.path.isfile(item_path):
                if file_pattern != "*":
                    if not Path(item).match(file_pattern):
                        continue
                try:
                    shutil.move(item_path, os.path.join(target_dir, item))
                    moved.append(item)
                except Exception as e:
                    return f"移动文件 {item} 时出错：{str(e)}"
        if moved:
            return f"已成功将 {len(moved)} 个文件移动到 '{target_dir}'。文件列表：{', '.join(moved)}"
        else:
            return f"在 '{source_dir}' 中没有找到匹配 '{file_pattern}' 的文件。"

    def move_file(self, source: str, destination: str) -> str:
        source = self._resolve_path(source)
        destination = self._resolve_path(destination)
        if not os.path.exists(source):
            return f"错误：源文件 '{source}' 不存在。"
        if os.path.isdir(destination):
            target_file = os.path.join(destination, os.path.basename(source))
        else:
            target_file = destination
        try:
            os.makedirs(os.path.dirname(target_file), exist_ok=True)
            shutil.move(source, target_file)
            return f"文件已从 '{source}' 移动到 '{target_file}'。"
        except Exception as e:
            return f"移动文件失败：{str(e)}"