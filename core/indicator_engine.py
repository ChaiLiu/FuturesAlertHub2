# -*- coding: utf-8 -*-
"""
指标计算引擎模块
包含所有技术指标的计算逻辑
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from config.settings import Settings


class IndicatorEngine:
    """指标计算引擎"""

    @staticmethod
    def calculate_ma(prices: pd.Series, period: int) -> pd.Series:
        """
        计算移动平均线

        Args:
            prices: 价格序列
            period: 周期

        Returns:
            MA序列
        """
        return prices.rolling(window=period).mean()

    @staticmethod
    def calculate_ema(prices: pd.Series, period: int) -> pd.Series:
        """
        计算指数移动平均线

        Args:
            prices: 价格序列
            period: 周期

        Returns:
            EMA序列
        """
        return prices.ewm(span=period, adjust=False).mean()

    @staticmethod
    def calculate_macd(prices: pd.Series, 
                       fast: int = Settings.MACD_FAST, 
                       slow: int = Settings.MACD_SLOW, 
                       signal: int = Settings.MACD_SIGNAL) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        计算MACD指标

        Args:
            prices: 价格序列
            fast: 快线周期
            slow: 慢线周期
            signal:信号线周期

        Returns:
            (DIF, DEA, MACD柱)
        """
        ema_fast = IndicatorEngine.calculate_ema(prices, fast)
        ema_slow = IndicatorEngine.calculate_ema(prices, slow)
        dif = ema_fast - ema_slow
        dea = IndicatorEngine.calculate_ema(dif, signal)
        macd_bar = (dif - dea) * 2
        return dif, dea, macd_bar

    @staticmethod
    def calculate_rsi(prices: pd.Series, period: int = Settings.RSI_PERIOD) -> pd.Series:
        """
        计算RSI指标

        Args:
            prices: 价格序列
            period: 周期

        Returns:
            RSI序列
        """
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    @staticmethod
    def calculate_kdj(high: pd.Series, low: pd.Series, close: pd.Series, 
                      period: int = Settings.KDJ_PERIOD) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        计算KDJ指标

        Args:
            high: 最高价序列
            low: 最低价序列
            close: 收盘价序列
            period: 周期

        Returns:
            (K, D, J)
        """
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()

        rsv = (close - lowest_low) / (highest_high - lowest_low) * 100
        rsv = rsv.fillna(50)

        k = rsv.ewm(com=2, adjust=False).mean()
        d = k.ewm(com=2, adjust=False).mean()
        j = 3 * k - 2 * d

        return k, d, j

    @staticmethod
    def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, 
                      period: int = Settings.ATR_PERIOD) -> pd.Series:
        """
        计算ATR指标

        Args:
            high: 最高价序列
            low: 最低价序列
            close: 收盘价序列
            period: 周期

        Returns:
            ATR序列
        """
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr

    @staticmethod
    def calculate_bias(prices: pd.Series, period: int = Settings.BIAS_PERIOD) -> pd.Series:
        """
        计算乖离率

        Args:
            prices: 价格序列
            period: 周期

        Returns:
            BIAS序列（百分比）
        """
        ma = IndicatorEngine.calculate_ma(prices, period)
        bias = (prices - ma) / ma * 100
        return bias

    @staticmethod
    def calculate_cci(high: pd.Series, low: pd.Series, close: pd.Series, 
                      period: int = Settings.CCI_PERIOD) -> pd.Series:
        """
        计算CCI指标

        Args:
            high: 最高价序列
            low: 最低价序列
            close: 收盘价序列
            period: 周期

        Returns:
            CCI序列
        """
        tp = (high + low + close) / 3
        ma_tp = tp.rolling(window=period).mean()
        md = tp.rolling(window=period).apply(lambda x: np.mean(np.abs(x - np.mean(x))))
        cci = (tp - ma_tp) / (0.015 * md)
        return cci

    @staticmethod
    def calculate_wr(high: pd.Series, low: pd.Series, close: pd.Series, 
                     period: int = Settings.WR_PERIOD) -> pd.Series:
        """
        计算威廉指标

        Args:
            high: 最高价序列
            low: 最低价序列
            close: 收盘价序列
            period: 周期

        Returns:
            WR序列
        """
        highest_high = high.rolling(window=period).max()
        lowest_low = low.rolling(window=period).min()
        wr = (highest_high - close) / (highest_high - lowest_low) * -100
        return wr

    @staticmethod
    def calculate_bollinger(prices: pd.Series, period: int = 20, 
                           std_dev: float = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        计算布林带

        Args:
            prices: 价格序列
            period: 周期
            std_dev: 标准差倍数

        Returns:
            (上轨, 中轨, 下轨)
        """
        middle = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper = middle + std_dev * std
        lower = middle - std_dev * std
        return upper, middle, lower

    @staticmethod
    def calculate_change_rate(current_price: float, prev_price: float) -> float:
        """
        计算涨跌幅

        Args:
            current_price: 当前价格
            prev_price: 前一价格

        Returns:
            涨跌幅（百分比）
        """
        if prev_price == 0:
            return 0
        return (current_price - prev_price) / prev_price * 100

    @staticmethod
    def calculate_capital_flow(high: float, low: float, close: float, 
                              volume: float, prev_capital: float = 0) -> float:
        """
        计算资金流向

        Args:
            high: 最高价
            low: 最低价
            close: 收盘价
            volume: 成交量
            prev_capital: 前一日资金

        Returns:
            资金流向
        """
        typical_price = (high + low + close) / 3
        current_capital = typical_price * volume
        return current_capital - prev_capital

    @staticmethod
    def calculate_roi(price_change: float, close_price: float, 
                     volume_multiple: int, margin_rate: float, 
                     commission_rate: float) -> float:
        """
        计算ROI（投资回报率）

        Args:
            price_change: 价格变动
            close_price: 收盘价
            volume_multiple: 合约乘数
            margin_rate: 保证金比例
            commission_rate: 手续费比例

        Returns:
            ROI（百分比）
        """
        # 日盈亏（每手）
        daily_pnl = price_change * volume_multiple
        # 保证金（每手）
        margin = close_price * volume_multiple * margin_rate
        # 手续费（每手）
        commission = margin * commission_rate
        # ROI
        if margin + commission == 0:
            return 0
        roi = daily_pnl / (margin + commission) * 100
        return roi

    @staticmethod
    def calculate_support_resistance(high: pd.Series, low: pd.Series, 
                                     close: pd.Series, ma30: pd.Series) -> Dict:
        """
        计算压力位和支撑位

        Args:
            high: 最高价序列
            low: 最低价序列
            close: 收盘价序列
            ma30: 30日均线序列

        Returns:
            {resistance1, resistance2, support1, support2}
        """
        recent_high = high.tail(20).max()
        recent_low = low.tail(20).min()
        current_ma30 = ma30.iloc[-1] if len(ma30) > 0 else close.iloc[-1]

        return {
            "resistance1": recent_high,
            "resistance2": current_ma30 if current_ma30 > close.iloc[-1] else recent_high * 1.02,
            "support1": recent_low,
            "support2": current_ma30 if current_ma30 < close.iloc[-1] else recent_low * 0.98
        }

    @staticmethod
    def calculate_basis_rate(spot_price: float, futures_price: float) -> Tuple[float, float]:
        """
        计算基差和基差率

        Args:
            spot_price: 现货价格
            futures_price: 期货价格

        Returns:
            (基差, 基差率)
        """
        if futures_price == 0:
            return 0, 0
        basis = spot_price - futures_price
        basis_rate = basis / futures_price * 100
        return basis, basis_rate

    @staticmethod
    def calculate_volatility(close: pd.Series, period: int = 20) -> float:
        """
        计算波动率

        Args:
            close: 收盘价序列
            period: 周期

        Returns:
            波动率（百分比）
        """
        returns = close.pct_change().dropna()
        if len(returns) < period:
            return 0
        volatility = returns.tail(period).std() * np.sqrt(252) * 100
        return volatility

    @staticmethod
    def is_macd_golden_cross(dif: pd.Series, dea: pd.Series) -> bool:
        """
        判断MACD金叉

        Args:
            dif: DIF序列
            dea: DEA序列

        Returns:
            是否金叉
        """
        if len(dif) < 2:
            return False
        # 双节点验证：上一周期DIF<DEA，当前周期DIF>DEA
        return dif.iloc[-2] < dea.iloc[-2] and dif.iloc[-1] > dea.iloc[-1]

    @staticmethod
    def is_macd_death_cross(dif: pd.Series, dea: pd.Series) -> bool:
        """
        判断MACD死叉

        Args:
            dif: DIF序列
            dea: DEA序列

        Returns:
            是否死叉
        """
        if len(dif) < 2:
            return False
        # 双节点验证：上一周期DIF>DEA，当前周期DIF<DEA
        return dif.iloc[-2] > dea.iloc[-2] and dif.iloc[-1] < dea.iloc[-1]

    @staticmethod
    def is_kdj_golden_cross(k: pd.Series, d: pd.Series) -> bool:
        """
        判断KDJ金叉

        Args:
            k: K值序列
            d: D值序列

        Returns:
            是否金叉
        """
        if len(k) < 2:
            return False
        return k.iloc[-2] < d.iloc[-2] and k.iloc[-1] > d.iloc[-1]

    @staticmethod
    def is_kdj_death_cross(k: pd.Series, d: pd.Series) -> bool:
        """
        判断KDJ死叉

        Args:
            k: K值序列
            d: D值序列

        Returns:
            是否死叉
        """
        if len(k) < 2:
            return False
        return k.iloc[-2] > d.iloc[-2] and k.iloc[-1] < d.iloc[-1]

    @staticmethod
    def is_price_break_up(close: pd.Series, threshold: float) -> bool:
        """
        判断价格上破

        Args:
            close: 收盘价序列
            threshold: 阈值

        Returns:
            是否上破
        """
        if len(close) < 2:
            return False
        # 双节点验证：前一根收盘价<=阈值，当前收盘价>阈值
        return close.iloc[-2] <= threshold and close.iloc[-1] > threshold

    @staticmethod
    def is_price_break_down(close: pd.Series, threshold: float) -> bool:
        """
        判断价格下破

        Args:
            close: 收盘价序列
            threshold: 阈值

        Returns:
            是否下破
        """
        if len(close) < 2:
            return False
        # 双节点验证：前一根收盘价>=阈值，当前收盘价<阈值
        return close.iloc[-2] >= threshold and close.iloc[-1] < threshold

    @staticmethod
    def is_volume_surge(volume: pd.Series, multiple: float = Settings.VOLUME_MULTIPLE) -> bool:
        """
        判断是否放量

        Args:
            volume: 成交量序列
            multiple: 倍数阈值

        Returns:
            是否放量
        """
        if len(volume) < 6:
            return False
        avg_volume_5 = volume.tail(6).iloc[:-1].mean()
        current_volume = volume.iloc[-1]
        return current_volume >= avg_volume_5 * multiple

    @staticmethod
    def is_position_increase(open_interest: pd.Series, 
                            threshold: float = Settings.POSITION_CHANGE_THRESHOLD) -> bool:
        """
        判断是否持仓大增

        Args:
            open_interest: 持仓量序列
            threshold: 变动阈值（比例）

        Returns:
            是否大增
        """
        if len(open_interest) < 2:
            return False
        prev = open_interest.iloc[-2]
        current = open_interest.iloc[-1]
        if prev == 0:
            return False
        change_rate = (current - prev) / prev
        return change_rate >= threshold

    @staticmethod
    def is_position_decrease(open_interest: pd.Series, 
                            threshold: float = Settings.POSITION_CHANGE_THRESHOLD) -> bool:
        """
        判断是否持仓大减

        Args:
            open_interest: 持仓量序列
            threshold: 变动阈值（比例）

        Returns:
            是否大减
        """
        if len(open_interest) < 2:
            return False
        prev = open_interest.iloc[-2]
        current = open_interest.iloc[-1]
        if prev == 0:
            return False
        change_rate = (current - prev) / prev
        return change_rate <= -threshold

    @staticmethod
    def calculate_all_indicators(klines: pd.DataFrame) -> Dict:
        """
        计算所有指标

        Args:
            klines: K线DataFrame，需包含 open, high, low, close, volume, open_interest 列

        Returns:
            所有指标的字典
        """
        if klines is None or len(klines) < 30:
            return {}

        close = klines['close']
        high = klines['high']
        low = klines['low']
        volume = klines['volume']
        open_interest = klines.get('open_interest', pd.Series([0] * len(klines)))

        # 计算各指标
        indicators = {}

        # 均线
        for period in Settings.MA_PERIODS:
            indicators[f'ma{period}'] = IndicatorEngine.calculate_ma(close, period)

        # MACD
        dif, dea, macd_bar = IndicatorEngine.calculate_macd(close)
        indicators['dif'] = dif
        indicators['dea'] = dea
        indicators['macd_bar'] = macd_bar

        # RSI
        indicators['rsi'] = IndicatorEngine.calculate_rsi(close)

        # KDJ
        k, d, j = IndicatorEngine.calculate_kdj(high, low, close)
        indicators['k'] = k
        indicators['d'] = d
        indicators['j'] = j

        # ATR
        indicators['atr'] = IndicatorEngine.calculate_atr(high, low, close)

        # BIAS
        indicators['bias'] = IndicatorEngine.calculate_bias(close)

        # CCI
        indicators['cci'] = IndicatorEngine.calculate_cci(high, low, close)

        # WR
        indicators['wr'] = IndicatorEngine.calculate_wr(high, low, close)

        # 布林带
        upper, middle, lower = IndicatorEngine.calculate_bollinger(close)
        indicators['boll_upper'] = upper
        indicators['boll_middle'] = middle
        indicators['boll_lower'] = lower

        # 压力支撑位
        sr = IndicatorEngine.calculate_support_resistance(high, low, close, indicators['ma30'])
        indicators.update(sr)

        # 波动率
        indicators['volatility'] = IndicatorEngine.calculate_volatility(close)

        # 20日高低点
        indicators['high_20'] = high.tail(20).max()
        indicators['low_20'] = low.tail(20).min()

        return indicators