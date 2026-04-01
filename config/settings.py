# -*- coding: utf-8 -*-
"""
系统配置模块
包含所有系统级配置参数
"""
import os
from datetime import datetime
from pathlib import Path


class Settings:
    """系统配置类"""

    # ==================== 基础路径配置 ====================
    BASE_DIR = Path(r"D:\Code\MyPython\FuturesAlertHub2")
    DATA_DIR = BASE_DIR / "data"
    LOG_DIR = DATA_DIR / "logs"
    CACHE_DIR = DATA_DIR / "cache"
    CONFIG_DIR = DATA_DIR / "config"

    # ==================== TqSdk配置 ====================
    TQSDK_USER = "18203661881"
    TQSDK_PASSWORD = "jb24125"

    # 重连配置
    TQSDK_MAX_RETRY = 3
    TQSDK_RETRY_INTERVAL = 2  # 秒

    # ==================== OpenClaw配置 ====================
    OPENCLAW_DIR = r"D:\Code\OpenCLAW\openclaw"
    OPENCLAW_TARGET_ID = "ou_400825531267c95c1d9801735c3df168"
    OPENCLAW_CHANNEL = "feishu"
    OPENCLAW_TIMEOUT = 30
    OPENCLAW_MAX_RETRY = 3

    # ==================== 轮询配置 ====================
    POLLING_INTERVAL_HIGH = 1  # 高频轮询间隔（秒）
    POLLING_INTERVAL_LOW = 5   # 低频降级轮询间隔（秒）
    POLLING_FAIL_THRESHOLD = 3  # 降级触发阈值
    POLLING_RECOVER_THRESHOLD = 5  # 恢复阈值
    POLLING_DISCONNECT_THRESHOLD = 10  # 断开阈值

    # ==================== 交易时段配置 ====================
    # 日盘时段
    DAY_SESSION_START_1 = "09:00"
    DAY_SESSION_END_1 = "11:30"
    DAY_SESSION_START_2 = "13:30"
    DAY_SESSION_END_2 = "15:00"

    # 夜盘时段
    NIGHT_SESSION_START = "21:00"
    NIGHT_SESSION_END = "23:00"

    # ==================== 定时任务配置 ====================
    MORNING_REPORT_TIME = "08:30"
    CLOSING_REPORT_TIME = "15:05"
    WEEKLY_CRAWLER_TIME = "08:25"

    # ==================== 共振信号配置 ====================
    RESONANCE_TRIGGER_SCORE = 3  # 触发阈值分数
    RESONANCE_MAX_SCORE = 8      # 最大分数

    # ==================== 任务管理配置 ====================
    MAX_CUSTOM_TASKS = 10  # 最大自定义任务数

    # ==================== 日志配置 ====================
    LOG_RETENTION_DAYS = 90  # 日志保留天数

    # ==================== 指标计算参数 ====================
    MA_PERIODS = [5, 10, 20, 30, 60]
    RSI_PERIOD = 14
    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9
    KDJ_PERIOD = 9
    ATR_PERIOD = 14
    BIAS_PERIOD = 20
    CCI_PERIOD = 14
    WR_PERIOD = 14

    # 放量倍数
    VOLUME_MULTIPLE = 2
    # 持仓变动阈值
    POSITION_CHANGE_THRESHOLD = 0.05
    # 乖离率阈值
    BIAS_THRESHOLD = 6
    # 基差率阈值
    BASIS_RATE_THRESHOLD = 3

    @classmethod
    def init_dirs(cls):
        """初始化目录结构"""
        for dir_path in [cls.DATA_DIR, cls.LOG_DIR, cls.CACHE_DIR, cls.CONFIG_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)

    @classmethod
    def is_trading_time(cls) -> bool:
        """判断当前是否为交易时段"""
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        weekday = now.weekday()

        # 周六周日不交易
        if weekday >= 5:
            return False

        # 日盘时段
        if (cls.DAY_SESSION_START_1 <= current_time <= cls.DAY_SESSION_END_1 or
            cls.DAY_SESSION_START_2 <= current_time <= cls.DAY_SESSION_END_2):
            return True

        # 夜盘时段（周一至周四）
        if weekday < 4 and cls.NIGHT_SESSION_START <= current_time <= cls.NIGHT_SESSION_END:
            return True

        return False

    @classmethod
    def is_day_session(cls) -> bool:
        """判断是否为日盘时段"""
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        weekday = now.weekday()

        if weekday >= 5:
            return False

        return (cls.DAY_SESSION_START_1 <= current_time <= cls.DAY_SESSION_END_1 or
                cls.DAY_SESSION_START_2 <= current_time <= cls.DAY_SESSION_END_2)

    @classmethod
    def is_night_session(cls) -> bool:
        """判断是否为夜盘时段"""
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        weekday = now.weekday()

        if weekday >= 4:  # 周五及之后无夜盘
            return False

        return cls.NIGHT_SESSION_START <= current_time <= cls.NIGHT_SESSION_END