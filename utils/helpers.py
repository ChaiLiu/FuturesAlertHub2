# -*- coding: utf-8 -*-
"""
工具函数模块
"""
from datetime import datetime, timedelta
from typing import Optional


def format_price(price: float, decimals: int = 2) -> str:
    """格式化价格"""
    return f"{price:,.{decimals}f}"


def format_volume(volume: float) -> str:
    """格式化成交量"""
    if volume >= 100000000:
        return f"{volume/100000000:.2f}亿"
    elif volume >= 10000:
        return f"{volume/10000:.2f}万"
    else:
        return f"{volume:.0f}"


def format_percent(value: float, decimals: int = 2) -> str:
    """格式化百分比"""
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.{decimals}f}%"


def format_time(dt: Optional[datetime] = None, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """格式化时间"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime(fmt)


def get_weekday_name(weekday: int) -> str:
    """获取星期名称"""
    names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    return names[weekday] if 0 <= weekday <= 6 else ""


def get_prev_trading_day(date: Optional[datetime] = None) -> datetime:
    """获取前一交易日"""
    if date is None:
        date = datetime.now()

    prev_date = date - timedelta(days=1)

    # 跳过周末
    while prev_date.weekday() >= 5:
        prev_date -= timedelta(days=1)

    return prev_date


def is_trading_day(date: Optional[datetime] = None) -> bool:
    """判断是否为交易日"""
    if date is None:
        date = datetime.now()

    # 简单判断：非周末即为交易日（未考虑节假日）
    return date.weekday() < 5


def calculate_duration(start: datetime, end: datetime) -> str:
    """计算时间间隔"""
    delta = end - start

    total_seconds = int(delta.total_seconds())

    if total_seconds < 60:
        return f"{total_seconds}秒"
    elif total_seconds < 3600:
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes}分{seconds}秒"
    else:
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return f"{hours}小时{minutes}分"