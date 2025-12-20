"""agent.utils.logger

模块说明：
- 封装并配置 loguru 的 logger，提供统一的日志输出策略。
- 主要功能：在控制台输出彩色日志（INFO 级别），并按日写入日志文件（DEBUG 级别、两周保留、zip 压缩）。
- 依赖：请确保已安装第三方库 `loguru`（pip install loguru）。
"""

import os
import sys
from typing import Any

from loguru import logger


def setup_logger(log_dir: str = "debug/custom") -> Any:
    """配置并返回一个 loguru 的 logger 实例。

    参数:
        log_dir: 日志文件保存目录，默认 "debug/custom"（相对于项目根）

    说明:
        - 控制台输出使用彩色格式、INFO 级别，便于开发时实时查看
        - 日志按天切分文件，保留 2 周，使用 zip 压缩，文件记录 DEBUG 级别及以上
        - 使用 enqueue=True 以保证多线程/多进程写入安全（队列模式）
    """

    # 确保日志目录存在（不存在则创建）
    os.makedirs(log_dir, exist_ok=True)

    # 清除已有的 handler，避免重复输出（例如模块重复导入或交互式环境）
    logger.remove()

    # 添加控制台（stderr）输出，使用彩色化格式和 INFO 级别
    # - format: 使用 loguru 的格式化占位符，显示时间、日志等级、模块名与行号以及日志消息
    # - colorize=True: 控制台输出带颜色，便于区别不同级别
    # - level="INFO": 控制台只显示 INFO 及更高级别日志
    logger.add(
        sys.stderr,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        colorize=True,
        level="INFO",
    )

    # 添加按日切分的文件输出
    # - rotation="00:00": 每日零点轮换日志文件
    # - retention="2 weeks": 保存两周的日志文件，自动删除更早文件
    # - compression="zip": 将旧日志压缩为 zip，节省磁盘空间
    # - level="DEBUG": 文件中记录 DEBUG 及以上级别，便于排查问题
    # - enqueue=True: 使用队列以支持多线程/多进程安全写入（推荐开启）
    logger.add(
        f"{log_dir}/{{time:YYYY-MM-DD}}.log",
        rotation="00:00",  # 每日轮换
        retention="2 weeks",
        compression="zip",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} | {message}",
        encoding="utf-8",
        enqueue=True,
    )

    # 返回配置好的 logger 对象
    return logger


custom_logger = setup_logger()