# -*- coding: utf-8 -*-
"""
验证器模块
"""
import re
from typing import Optional, Tuple
from config.commodities import CommodityConfig


def validate_contract_code(code: str) -> Tuple[bool, Optional[str]]:
    """
    验证合约代码

    Args:
        code: 合约代码

    Returns:
        (是否有效, 错误信息)
    """
    if not code:
        return False, "合约代码不能为空"

    # 主力合约格式
    if code.startswith("KQ.m@"):
        parts = code.replace("KQ.m@", "").split(".")
        if len(parts) != 2:
            return False, "无效的主力合约格式"
        return True, None

    # 具体合约格式
    parts = code.split(".")
    if len(parts) != 2:
        return False, "无效的合约格式"

    exchange, contract = parts
    if exchange not in ["SHFE", "DCE", "CZCE", "INE", "GFEX", "CFFEX"]:
        return False, f"不支持的交易所: {exchange}"

    return True, None


def validate_threshold(value: str, indicator: str) -> Tuple[bool, Optional[float], Optional[str]]:
    """
    验证阈值

    Args:
        value: 阈值字符串
        indicator: 指标类型

    Returns:
        (是否有效, 阈值数值, 错误信息)
    """
    if not value:
        if indicator in ['macd', 'kdj']:
            return True, None, None  # MACD/KDJ不需要阈值
        return False, None, "请输入阈值"

    try:
        threshold = float(value)

        # 根据指标类型验证范围
        if indicator == 'rsi':
            if not 0 <= threshold <= 100:
                return False, None, "RSI阈值应在0-100之间"
        elif indicator == 'price':
            if threshold <= 0:
                return False, None, "价格阈值应大于0"

        return True, threshold, None

    except ValueError:
        return False, None, "请输入有效的数字"


def validate_period(period: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    验证周期

    Args:
        period: 周期字符串

    Returns:
        (是否有效, 标准化周期, 错误信息)
    """
    valid_periods = ['1分钟', '5分钟', '15分钟', '30分钟', '1小时', '日线']

    if period in valid_periods:
        return True, period, None

    # 尝试标准化
    if '分' in period:
        match = re.search(r'(\d+)', period)
        if match:
            minutes = int(match.group(1))
            if minutes in [1, 5, 15, 30]:
                return True, f"{minutes}分钟", None

    if '小时' in period or '时' in period:
        return True, "1小时", None

    if '日' in period or '天' in period:
        return True, "日线", None

    return False, None, f"不支持的周期: {period}"


def validate_direction(direction: str, indicator: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    验证方向

    Args:
        direction: 方向字符串
        indicator: 指标类型

    Returns:
        (是否有效, 标准化方向, 错误信息)
    """
    if indicator in ['macd', 'kdj']:
        if direction in ['up', 'cross_up', '金叉']:
            return True, 'cross_up', None
        elif direction in ['down', 'cross_down', '死叉']:
            return True, 'cross_down', None
        return False, None, "MACD/KDJ仅支持金叉/死叉"

    if direction in ['up', 'gt', '上破', '突破', '大于', '超过']:
        return True, 'up', None
    elif direction in ['down', 'lt', '下破', '跌破', '小于', '低于']:
        return True, 'down', None

    return False, None, f"不支持的方向: {direction}"