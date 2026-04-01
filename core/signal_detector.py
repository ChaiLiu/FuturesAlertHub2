# -*- coding: utf-8 -*-
"""
信号检测模块
负责自定义监控信号的检测
"""
from typing import Dict, Optional, Tuple
from datetime import datetime
import pandas as pd
from core.indicator_engine import IndicatorEngine
from config.settings import Settings


class SignalDetector:
    """信号检测器"""

    # 支持的指标类型
    SUPPORTED_INDICATORS = {
        'price': '价格',
        'ma': '均线',
        'macd': 'MACD',
        'rsi': 'RSI',
        'kdj': 'KDJ',
        'volume': '成交量',
        'volatility': '波动率',
        'bias': '乖离率',
    }

    # 支持的方向类型
    SUPPORTED_DIRECTIONS = {
        'up': '上破',
        'down': '下破',
        'cross_up': '金叉',
        'cross_down': '死叉',
        'gt': '大于',
        'lt': '小于',
    }

    def __init__(self):
        pass

    def check_signal(self, task: Dict, klines: pd.DataFrame, 
                     quote_data: Dict, indicators: Dict) -> Tuple[bool, Dict]:
        """
        检查自定义监控信号

        Args:
            task: 任务配置字典
            klines: K线数据
            quote_data: 行情数据
            indicators: 指标数据

        Returns:
            (是否触发, 信号详情字典)
        """
        indicator = task.get('indicator', 'price')
        direction = task.get('direction', 'up')
        threshold = task.get('threshold')
        ma_period = task.get('ma_period', 20)

        if klines is None or len(klines) < 30:
            return False, {}

        close = klines['close']
        current_price = close.iloc[-1] if len(close) > 0 else 0

        signal_info = {
            'price': current_price,
            'time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'indicator': indicator,
            'direction': direction,
            'threshold': threshold,
        }

        # 根据指标类型检测信号
        if indicator == 'price':
            triggered = self._check_price_signal(close, direction, threshold)

        elif indicator == 'ma':
            triggered, signal_info = self._check_ma_signal(
                close, indicators, direction, ma_period, signal_info
            )

        elif indicator == 'macd':
            triggered, signal_info = self._check_macd_signal(
                indicators, direction, signal_info
            )

        elif indicator == 'rsi':
            triggered, signal_info = self._check_rsi_signal(
                indicators, direction, threshold, signal_info
            )

        elif indicator == 'kdj':
            triggered, signal_info = self._check_kdj_signal(
                indicators, direction, signal_info
            )

        elif indicator == 'volatility':
            triggered, signal_info = self._check_volatility_signal(
                indicators, direction, threshold, signal_info
            )

        elif indicator == 'bias':
            triggered, signal_info = self._check_bias_signal(
                indicators, direction, threshold, signal_info
            )

        else:
            triggered = False

        # 添加辅助数据
        if triggered:
            signal_info.update({
                'ma5': indicators.get('ma5', pd.Series()).iloc[-1] if 'ma5' in indicators and len(indicators['ma5']) > 0 else '--',
                'ma10': indicators.get('ma10', pd.Series()).iloc[-1] if 'ma10' in indicators and len(indicators['ma10']) > 0 else '--',
                'ma20': indicators.get('ma20', pd.Series()).iloc[-1] if 'ma20' in indicators and len(indicators['ma20']) > 0 else '--',
                'rsi': indicators.get('rsi', pd.Series()).iloc[-1] if 'rsi' in indicators and len(indicators['rsi']) > 0 else '--',
            })

        return triggered, signal_info

    def _check_price_signal(self, close: pd.Series, direction: str, 
                           threshold: float) -> bool:
        """检查价格信号"""
        if threshold is None:
            return False

        if direction in ('up', 'gt'):
            return IndicatorEngine.is_price_break_up(close, threshold)
        elif direction in ('down', 'lt'):
            return IndicatorEngine.is_price_break_down(close, threshold)

        return False

    def _check_ma_signal(self, close: pd.Series, indicators: Dict, 
                        direction: str, ma_period: int, 
                        signal_info: Dict) -> Tuple[bool, Dict]:
        """检查均线信号"""
        ma_key = f'ma{ma_period}'
        if ma_key not in indicators:
            return False, signal_info

        ma = indicators[ma_key]
        if len(ma) < 2 or len(close) < 2:
            return False, signal_info

        signal_info['current_value'] = ma.iloc[-1]
        signal_info['ma_period'] = ma_period

        if direction in ('up', 'cross_up'):
            # 价格上穿均线
            triggered = close.iloc[-2] <= ma.iloc[-2] and close.iloc[-1] > ma.iloc[-1]
        elif direction in ('down', 'cross_down'):
            # 价格下穿均线
            triggered = close.iloc[-2] >= ma.iloc[-2] and close.iloc[-1] < ma.iloc[-1]
        else:
            triggered = False

        return triggered, signal_info

    def _check_macd_signal(self, indicators: Dict, direction: str, 
                          signal_info: Dict) -> Tuple[bool, Dict]:
        """检查MACD信号"""
        if 'dif' not in indicators or 'dea' not in indicators:
            return False, signal_info

        dif = indicators['dif']
        dea = indicators['dea']

        signal_info['dif'] = dif.iloc[-1] if len(dif) > 0 else '--'
        signal_info['dea'] = dea.iloc[-1] if len(dea) > 0 else '--'
        signal_info['macd_bar'] = indicators.get('macd_bar', pd.Series()).iloc[-1] if 'macd_bar' in indicators and len(indicators['macd_bar']) > 0 else '--'

        if direction == 'cross_up':
            triggered = IndicatorEngine.is_macd_golden_cross(dif, dea)
        elif direction == 'cross_down':
            triggered = IndicatorEngine.is_macd_death_cross(dif, dea)
        else:
            triggered = False

        return triggered, signal_info

    def _check_rsi_signal(self, indicators: Dict, direction: str, 
                         threshold: float, signal_info: Dict) -> Tuple[bool, Dict]:
        """检查RSI信号"""
        if 'rsi' not in indicators:
            return False, signal_info

        rsi = indicators['rsi']
        if len(rsi) < 2:
            return False, signal_info

        current_rsi = rsi.iloc[-1]
        signal_info['current_value'] = current_rsi

        if threshold is None:
            threshold = 70 if direction == 'up' else 30

        if direction in ('up', 'gt'):
            # RSI超过阈值
            triggered = rsi.iloc[-2] <= threshold and current_rsi > threshold
        elif direction in ('down', 'lt'):
            # RSI低于阈值
            triggered = rsi.iloc[-2] >= threshold and current_rsi < threshold
        else:
            triggered = False

        return triggered, signal_info

    def _check_kdj_signal(self, indicators: Dict, direction: str, 
                         signal_info: Dict) -> Tuple[bool, Dict]:
        """检查KDJ信号"""
        if 'k' not in indicators or 'd' not in indicators:
            return False, signal_info

        k = indicators['k']
        d = indicators['d']
        j = indicators.get('j', pd.Series())

        signal_info['k'] = k.iloc[-1] if len(k) > 0 else '--'
        signal_info['d'] = d.iloc[-1] if len(d) > 0 else '--'
        signal_info['j'] = j.iloc[-1] if len(j) > 0 else '--'

        if direction == 'cross_up':
            triggered = IndicatorEngine.is_kdj_golden_cross(k, d)
        elif direction == 'cross_down':
            triggered = IndicatorEngine.is_kdj_death_cross(k, d)
        else:
            triggered = False

        return triggered, signal_info

    def _check_volatility_signal(self, indicators: Dict, direction: str, 
                                threshold: float, signal_info: Dict) -> Tuple[bool, Dict]:
        """检查波动率信号"""
        volatility = indicators.get('volatility', 0)
        signal_info['current_value'] = volatility

        if threshold is None:
            threshold = 20

        if direction in ('up', 'gt'):
            triggered = volatility > threshold
        elif direction in ('down', 'lt'):
            triggered = volatility < threshold
        else:
            triggered = False

        return triggered, signal_info

    def _check_bias_signal(self, indicators: Dict, direction: str, 
                          threshold: float, signal_info: Dict) -> Tuple[bool, Dict]:
        """检查乖离率信号"""
        if 'bias' not in indicators:
            return False, signal_info

        bias = indicators['bias']
        if len(bias) < 1:
            return False, signal_info

        current_bias = bias.iloc[-1]
        signal_info['current_value'] = current_bias

        if threshold is None:
            threshold = Settings.BIAS_THRESHOLD

        # 乖离率超过阈值（绝对值）
        triggered = abs(current_bias) > threshold

        return triggered, signal_info