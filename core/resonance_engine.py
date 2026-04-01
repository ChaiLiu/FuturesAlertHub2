# -*- coding: utf-8 -*-
"""
共振信号引擎模块
负责多指标共振信号的检测和评分
"""
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import pandas as pd
from config.settings import Settings
from core.indicator_engine import IndicatorEngine


class ResonanceEngine:
    """共振信号引擎"""

    # 多头信号项
    BULL_SIGNALS = [
        "price_break_high_20",      # 价格上破20日高点
        "price_cross_ma20",         # 价格上穿20日均线
        "price_cross_ma30",         # 价格上穿30日均线
        "macd_golden_cross",        # MACD金叉
        "kdj_golden_cross",         # KDJ金叉
        "volume_surge_up",          # 放量上涨
        "position_increase",        # 持仓大增
        "bid_strong",               # 买盘强于卖盘2倍
        "rsi_turn_up",              # RSI从超卖区拐头
    ]

    # 空头信号项
    BEAR_SIGNALS = [
        "price_break_low_20",       # 价格下破20日低点
        "price_cross_down_ma20",    # 价格下穿20日均线
        "price_cross_down_ma30",    # 价格下穿30日均线
        "macd_death_cross",         # MACD死叉
        "kdj_death_cross",          # KDJ死叉
        "volume_surge_down",        # 放量下跌
        "position_decrease",        # 持仓大减
        "ask_strong",               # 卖盘强于买盘2倍
        "rsi_overbought",           # RSI超买
    ]

    def __init__(self):
        # 信号触发记录（用于去重）
        # 格式: {contract_code: {date: {signal_type: True}}}
        self.triggered_signals: Dict = {}

    def check_resonance(self, contract_code: str, klines: pd.DataFrame, 
                        quote_data: Dict, indicators: Dict) -> Tuple[Optional[str], int, List[str]]:
        """
        检查共振信号

        Args:
            contract_code: 合约代码
            klines: K线数据
            quote_data: 行情数据
            indicators: 指标数据

        Returns:
            (信号类型'bull'/'bear'/None, 得分, 触发的信号项列表)
        """
        if klines is None or len(klines) < 30:
            return None, 0, []

        close = klines['close']
        high = klines['high']
        low = klines['low']
        volume = klines['volume']

        # 检查多头信号
        bull_score, bull_signals = self._check_bull_signals(
            close, high, low, volume, quote_data, indicators
        )

        # 检查空头信号
        bear_score, bear_signals = self._check_bear_signals(
            close, high, low, volume, quote_data, indicators
        )

        # 判断是否触发
        if bull_score >= Settings.RESONANCE_TRIGGER_SCORE:
            # 检查去重
            if not self._is_signal_triggered(contract_code, 'bull', bull_signals):
                self._mark_signal_triggered(contract_code, 'bull', bull_signals)
                return 'bull', bull_score, bull_signals

        if bear_score >= Settings.RESONANCE_TRIGGER_SCORE:
            # 检查去重
            if not self._is_signal_triggered(contract_code, 'bear', bear_signals):
                self._mark_signal_triggered(contract_code, 'bear', bear_signals)
                return 'bear', bear_score, bear_signals

        return None, 0, []

    def _check_bull_signals(self, close: pd.Series, high: pd.Series, 
                           low: pd.Series, volume: pd.Series,
                           quote_data: Dict, indicators: Dict) -> Tuple[int, List[str]]:
        """检查多头信号"""
        score = 0
        signals = []

        # 1. 价格上破20日高点
        if 'high_20' in indicators:
            if IndicatorEngine.is_price_break_up(close, indicators['high_20']):
                score += 1
                signals.append("价格上破20日高点")

        # 2. 价格上穿20日均线
        if 'ma20' in indicators:
            ma20 = indicators['ma20']
            if len(ma20) >= 2 and close.iloc[-2] <= ma20.iloc[-2] and close.iloc[-1] > ma20.iloc[-1]:
                score += 1
                signals.append("价格上穿20日均线")

        # 3. 价格上穿30日均线
        if 'ma30' in indicators:
            ma30 = indicators['ma30']
            if len(ma30) >= 2 and close.iloc[-2] <= ma30.iloc[-2] and close.iloc[-1] > ma30.iloc[-1]:
                score += 1
                signals.append("价格上穿30日均线")

        # 4. MACD金叉
        if 'dif' in indicators and 'dea' in indicators:
            if IndicatorEngine.is_macd_golden_cross(indicators['dif'], indicators['dea']):
                score += 1
                signals.append("MACD金叉")

        # 5. KDJ金叉
        if 'k' in indicators and 'd' in indicators:
            if IndicatorEngine.is_kdj_golden_cross(indicators['k'], indicators['d']):
                score += 1
                signals.append("KDJ金叉")

        # 6. 放量上涨
        if IndicatorEngine.is_volume_surge(volume):
            if len(close) >= 2 and close.iloc[-1] > close.iloc[-2]:
                score += 1
                signals.append("放量上涨")

        # 7. 买盘强于卖盘2倍
        if quote_data:
            bid_vol = quote_data.get('bid_volume1', 0)
            ask_vol = quote_data.get('ask_volume1', 0)
            if ask_vol > 0 and bid_vol >= ask_vol * 2:
                score += 1
                signals.append("买盘强势")

        # 8. RSI从超卖区拐头
        if 'rsi' in indicators:
            rsi = indicators['rsi']
            if len(rsi) >= 2:
                if rsi.iloc[-2] < 30 and rsi.iloc[-1] > rsi.iloc[-2]:
                    score += 1
                    signals.append("RSI超卖拐头")

        return score, signals

    def _check_bear_signals(self, close: pd.Series, high: pd.Series, 
                           low: pd.Series, volume: pd.Series,
                           quote_data: Dict, indicators: Dict) -> Tuple[int, List[str]]:
        """检查空头信号"""
        score = 0
        signals = []

        # 1. 价格下破20日低点
        if 'low_20' in indicators:
            if IndicatorEngine.is_price_break_down(close, indicators['low_20']):
                score += 1
                signals.append("价格下破20日低点")

        # 2. 价格下穿20日均线
        if 'ma20' in indicators:
            ma20 = indicators['ma20']
            if len(ma20) >= 2 and close.iloc[-2] >= ma20.iloc[-2] and close.iloc[-1] < ma20.iloc[-1]:
                score += 1
                signals.append("价格下穿20日均线")

        # 3. 价格下穿30日均线
        if 'ma30' in indicators:
            ma30 = indicators['ma30']
            if len(ma30) >= 2 and close.iloc[-2] >= ma30.iloc[-2] and close.iloc[-1] < ma30.iloc[-1]:
                score += 1
                signals.append("价格下穿30日均线")

        # 4. MACD死叉
        if 'dif' in indicators and 'dea' in indicators:
            if IndicatorEngine.is_macd_death_cross(indicators['dif'], indicators['dea']):
                score += 1
                signals.append("MACD死叉")

        # 5. KDJ死叉
        if 'k' in indicators and 'd' in indicators:
            if IndicatorEngine.is_kdj_death_cross(indicators['k'], indicators['d']):
                score += 1
                signals.append("KDJ死叉")

        # 6. 放量下跌
        if IndicatorEngine.is_volume_surge(volume):
            if len(close) >= 2 and close.iloc[-1] < close.iloc[-2]:
                score += 1
                signals.append("放量下跌")

        # 7. 卖盘强于买盘2倍
        if quote_data:
            bid_vol = quote_data.get('bid_volume1', 0)
            ask_vol = quote_data.get('ask_volume1', 0)
            if bid_vol > 0 and ask_vol >= bid_vol * 2:
                score += 1
                signals.append("卖盘强势")

        # 8. RSI超买
        if 'rsi' in indicators:
            rsi = indicators['rsi']
            if len(rsi) >= 2:
                if rsi.iloc[-2] > 70 and rsi.iloc[-1] < rsi.iloc[-2]:
                    score += 1
                    signals.append("RSI超买拐头")

        return score, signals

    def _is_signal_triggered(self, contract_code: str, signal_type: str, signals: List[str]) -> bool:
        """检查信号是否已触发过"""
        today = datetime.now().strftime("%Y-%m-%d")
        signal_key = f"{signal_type}_{','.join(sorted(signals))}"

        if contract_code not in self.triggered_signals:
            return False
        if today not in self.triggered_signals[contract_code]:
            return False
        return signal_key in self.triggered_signals[contract_code][today]

    def _mark_signal_triggered(self, contract_code: str, signal_type: str, signals: List[str]):
        """标记信号已触发"""
        today = datetime.now().strftime("%Y-%m-%d")
        signal_key = f"{signal_type}_{','.join(sorted(signals))}"

        if contract_code not in self.triggered_signals:
            self.triggered_signals[contract_code] = {}
        if today not in self.triggered_signals[contract_code]:
            self.triggered_signals[contract_code][today] = {}

        self.triggered_signals[contract_code][today][signal_key] = True

    def clear_old_signals(self):
        """清理旧的信号记录（保留今天的）"""
        today = datetime.now().strftime("%Y-%m-%d")
        for contract_code in list(self.triggered_signals.keys()):
            old_dates = [d for d in self.triggered_signals[contract_code].keys() if d != today]
            for old_date in old_dates:
                del self.triggered_signals[contract_code][old_date]