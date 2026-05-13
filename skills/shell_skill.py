import subprocess

class ShellSkill:
    def run_shell(self, command: str, timeout: int = 30) -> str:
        """
        执行系统命令，返回标准输出和标准错误（截断至2000字符）。
        注意：此操作为高风险，需用户确认。
        """
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True,
                timeout=timeout, encoding='utf-8', errors='ignore'
            )
            stdout = result.stdout.strip()
            stderr = result.stderr.strip()
            if result.returncode == 0:
                output = stdout if stdout else "命令执行成功，无输出。"
            else:
                output = f"命令执行失败 (返回码 {result.returncode})\n错误：{stderr or stdout}"
            # 截断过长的输出
            if len(output) > 2000:
                output = output[:2000] + "\n... (输出已截断)"
            return output
        except subprocess.TimeoutExpired:
            return f"命令执行超时（{timeout}秒）"
        except Exception as e:
            return f"命令执行异常：{str(e)}"