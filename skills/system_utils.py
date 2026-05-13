import os
import shutil
import platform
import subprocess

class SystemUtilsSkill:
    def get_system_info(self) -> str:
        """获取系统基本信息（CPU、内存、磁盘、操作系统）"""
        info = f"操作系统: {platform.system()} {platform.release()}\n"
        info += f"处理器: {platform.processor()}\n"
        info += f"Python 版本: {platform.python_version()}\n"
        # 磁盘使用情况
        total, used, free = shutil.disk_usage("/")
        info += f"磁盘总容量: {self._bytes_to_gb(total)}, 已用: {self._bytes_to_gb(used)}, 可用: {self._bytes_to_gb(free)}\n"
        return info

    def get_clipboard(self) -> str:
        """读取剪贴板内容"""
        try:
            import pyperclip
            content = pyperclip.paste()
            return content if content else "剪贴板为空。"
        except ImportError:
            return "需要安装 pyperclip 库才能使用剪贴板功能（pip install pyperclip）。"
        except Exception as e:
            return f"读取剪贴板失败：{str(e)}"

    def set_clipboard(self, text: str) -> str:
        """设置剪贴板内容"""
        try:
            import pyperclip
            pyperclip.copy(text)
            return "剪贴板内容已更新。"
        except ImportError:
            return "需要安装 pyperclip 库才能使用剪贴板功能（pip install pyperclip）。"
        except Exception as e:
            return f"设置剪贴板失败：{str(e)}"

    def _bytes_to_gb(self, bytes_value):
        return f"{bytes_value / (1024**3):.2f} GB"