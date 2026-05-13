# utils/logger.py
import logging
import os

def setup_logger(log_file: str = "data/agent.log") -> logging.Logger:
    """配置并返回一个全局 Logger"""
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logger = logging.getLogger("local_ai_agent")
    logger.setLevel(logging.INFO)

    # 文件处理器
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.INFO)

    # 控制台处理器（可选）
    ch = logging.StreamHandler()
    ch.setLevel(logging.WARNING)  # 仅警告及以上输出到终端

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    # 防止重复添加处理器
    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)

    return logger