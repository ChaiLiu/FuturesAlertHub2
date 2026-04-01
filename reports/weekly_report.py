# -*- coding: utf-8 -*-
"""
周度报告生成模块
"""
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd

from config.commodities import CommodityConfig
from config.settings import Settings
from core.tqsdk_client import TqSdkClient
from core.indicator_engine import IndicatorEngine
from storage.file_manager import FileManager


class WeeklyReportGenerator:
    """周度报告生成器"""

    def __init__(self, tq_client: TqSdkClient):
        self.tq_client = tq_client
        self.file_manager = FileManager()

    def generate_weekly_report(self) -> Dict:
        """
        生成周度报告数据

        Returns:
            报告数据字典
        """
        report_data = {
            'overbought': [],    # 超买品种
            'oversold': [],      # 超卖品种
            'high_bias': [],     # 高乖离率品种
            'high_basis': [],    # 高基差品种（期货贴水）
            'low_basis': [],     # 低基差品种（期货升水）
        }

        # 加载现货价格数据
        spot_prices = self.file_manager.load_spot_prices()

        # 遍历所有品种
        for code in CommodityConfig.get_all_codes():
            try:
                tqsdk_code = CommodityConfig.get_tqsdk_code(code)
                if not tqsdk_code:
                    continue

                # 获取周K线数据
                klines = self.tq_client.get_klines(tqsdk_code, duration=86400*7, count=30)
                if klines is None or len(klines) < 10:
                    # 尝试用日K线替代
                    klines = self.tq_client.get_klines(tqsdk_code, duration=86400, count=60)
                    if klines is None or len(klines) < 20:
                        continue

                # 计算指标
                close = klines['close']
                high = klines['high']
                low = klines['low']

                # RSI
                rsi = IndicatorEngine.calculate_rsi(close)
                current_rsi = rsi.iloc[-1] if len(rsi) > 0 else 50

                # CCI
                cci = IndicatorEngine.calculate_cci(high, low, close)
                current_cci = cci.iloc[-1] if len(cci) > 0 else 0

                # WR
                wr = IndicatorEngine.calculate_wr(high, low, close)
                current_wr = wr.iloc[-1] if len(wr) > 0 else -50

                # BIAS
                bias = IndicatorEngine.calculate_bias(close)
                current_bias = bias.iloc[-1] if len(bias) > 0 else 0

                commodity_data = {
                    'code': code,
                    'name': CommodityConfig.get_name(code),
                    'rsi': current_rsi,
                    'cci': current_cci,
                    'wr': current_wr,
                    'bias': current_bias,
                }

                # 超买判断: RSI>70 或 CCI>100 或 WR>-20
                if current_rsi > 70 or current_cci > 100 or current_wr > -20:
                    report_data['overbought'].append(commodity_data)

                # 超卖判断: RSI<30 或 CCI<-100 或 WR<-80
                if current_rsi < 30 or current_cci < -100 or current_wr < -80:
                    report_data['oversold'].append(commodity_data)

                # 高乖离率判断: |BIAS|>6%
                if abs(current_bias) > Settings.BIAS_THRESHOLD:
                    report_data['high_bias'].append(commodity_data)

                # 基差率计算
                spot_price = spot_prices.get(code)
                if spot_price:
                    futures_price = close.iloc[-1]
                    basis, basis_rate = IndicatorEngine.calculate_basis_rate(spot_price, futures_price)

                    basis_data = {
                        **commodity_data,
                        'spot_price': spot_price,
                        'futures_price': futures_price,
                        'basis': basis,
                        'basis_rate': basis_rate,
                    }

                    # 基差率>3%：期货贴水
                    if basis_rate > Settings.BASIS_RATE_THRESHOLD:
                        report_data['high_basis'].append(basis_data)
                    # 基差率<-3%：期货升水
                    elif basis_rate < -Settings.BASIS_RATE_THRESHOLD:
                        report_data['low_basis'].append(basis_data)

            except Exception as e:
                print(f"处理品种 {code} 周度数据失败: {e}")
                continue

        # 排序
        report_data['overbought'] = sorted(
            report_data['overbought'], 
            key=lambda x: x['rsi'], 
            reverse=True
        )[:10]

        report_data['oversold'] = sorted(
            report_data['oversold'], 
            key=lambda x: x['rsi']
        )[:10]

        report_data['high_bias'] = sorted(
            report_data['high_bias'], 
            key=lambda x: abs(x['bias']), 
            reverse=True
        )[:10]

        report_data['high_basis'] = sorted(
            report_data['high_basis'], 
            key=lambda x: x['basis_rate'], 
            reverse=True
        )[:5]

        report_data['low_basis'] = sorted(
            report_data['low_basis'], 
            key=lambda x: x['basis_rate']
        )[:5]

        return report_data