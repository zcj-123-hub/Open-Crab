import os
import shutil
import zipfile
import fnmatch
from pathlib import Path

class ExtendedFileSkill:
    ALIASES = {
        "桌面": "~/Desktop",
        "文档": "~/Documents",
        "下载": "~/Downloads",
    }

    def _resolve_path(self, path: str) -> str:
        if not path:
            return path
        for alias, target in self.ALIASES.items():
            if path == alias:
                path = target
                break
            if path.startswith(alias + os.sep) or path.startswith(alias + "/"):
                path = target + path[len(alias):]
                break
        return os.path.abspath(os.path.expanduser(path))

    def search_files(self, directory: str, pattern: str = "*", recursive: bool = True) -> str:
        directory = self._resolve_path(directory)
        if not os.path.isdir(directory):
            return f"错误：目录 '{directory}' 不存在。"
        matches = []
        if recursive:
            for root, _, files in os.walk(directory):
                for file in files:
                    if fnmatch.fnmatch(file, pattern):
                        matches.append(os.path.join(root, file))
        else:
            for file in os.listdir(directory):
                if os.path.isfile(os.path.join(directory, file)) and fnmatch.fnmatch(file, pattern):
                    matches.append(os.path.join(directory, file))
        if matches:
            return "\n".join(matches)
        else:
            return f"在 '{directory}' 中没有找到匹配 '{pattern}' 的文件。"

    def read_text_file(self, filepath: str) -> str:
        filepath = self._resolve_path(filepath)
        if not os.path.isfile(filepath):
            return f"错误：文件 '{filepath}' 不存在。"
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            return content
        except Exception as e:
            return f"读取文件失败：{str(e)}"

    def append_text_file(self, filepath: str, text: str) -> str:
        filepath = self._resolve_path(filepath)
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, "a", encoding="utf-8") as f:
                f.write(text)
            return f"已追加内容到 '{filepath}'。"
        except Exception as e:
            return f"追加文件失败：{str(e)}"

    def batch_rename(self, directory: str, old_pattern: str, new_pattern: str) -> str:
        directory = self._resolve_path(directory)
        if not os.path.isdir(directory):
            return f"错误：目录 '{directory}' 不存在。"
        count = 0
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isfile(item_path):
                new_name = item.replace(old_pattern, new_pattern)
                if new_name != item:
                    new_path = os.path.join(directory, new_name)
                    try:
                        os.rename(item_path, new_path)
                        count += 1
                    except Exception as e:
                        return f"重命名文件 '{item}' 时出错：{str(e)}"
        if count == 0:
            return f"没有找到文件名中包含 '{old_pattern}' 的文件。"
        return f"已成功重命名 {count} 个文件。"

    def create_zip(self, source_path: str, zip_path: str) -> str:
        source_path = self._resolve_path(source_path)
        zip_path = self._resolve_path(zip_path)
        if not os.path.exists(source_path):
            return f"错误：源路径 '{source_path}' 不存在。"
        try:
            if os.path.isfile(source_path):
                with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                    zf.write(source_path, os.path.basename(source_path))
            else:
                shutil.make_archive(zip_path.replace(".zip", ""), 'zip', source_path)
            return f"已创建 ZIP 文件：{zip_path}"
        except Exception as e:
            return f"压缩失败：{str(e)}"

    def extract_zip(self, zip_path: str, extract_to: str) -> str:
        zip_path = self._resolve_path(zip_path)
        extract_to = self._resolve_path(extract_to)
        if not os.path.isfile(zip_path):
            return f"错误：ZIP 文件 '{zip_path}' 不存在。"
        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                zf.extractall(extract_to)
            return f"已解压到 '{extract_to}'。"
        except Exception as e:
            return f"解压失败：{str(e)}"