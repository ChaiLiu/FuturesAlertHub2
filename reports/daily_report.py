# -*- coding: utf-8 -*-
"""
日度报告生成模块
"""
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd

from config.commodities import CommodityConfig
from config.contracts import ContractConfig
from core.tqsdk_client import TqSdkClient
from core.indicator_engine import IndicatorEngine


class DailyReportGenerator:
    """日度报告生成器"""

    def __init__(self, tq_client: TqSdkClient):
        self.tq_client = tq_client

    def generate_morning_report(self) -> Dict:
        """
        生成早盘报告数据

        Returns:
            报告数据字典
        """
        report_data = {
            'up_count': 0,
            'down_count': 0,
            'flat_count': 0,
            'top_gainers': [],
            'top_losers': [],
            'capital_inflow': [],
            'capital_outflow': [],
            'roi_top': [],
            'bull_candidates': [],
            'bear_candidates': [],
            'focus_list': [],
        }

        all_data = []

        # 遍历所有品种
        for code in CommodityConfig.get_all_codes():
            try:
                tqsdk_code = CommodityConfig.get_tqsdk_code(code)
                if not tqsdk_code:
                    continue

                # 获取行情数据
                quote_data = self.tq_client.get_quote_data(tqsdk_code)
                if not quote_data:
                    continue

                # 获取K线数据
                klines = self.tq_client.get_klines(tqsdk_code, duration=86400, count=30)
                if klines is None or len(klines) < 5:
                    continue

                # 计算指标
                indicators = IndicatorEngine.calculate_all_indicators(klines)

                # 计算涨跌幅
                close = klines['close'].iloc[-1]
                pre_close = quote_data.get('pre_close', close)
                change_rate = IndicatorEngine.calculate_change_rate(close, pre_close)

                # 计算资金流向
                capital_flow = IndicatorEngine.calculate_capital_flow(
                    klines['high'].iloc[-1],
                    klines['low'].iloc[-1],
                    close,
                    klines['volume'].iloc[-1],
                    klines['volume'].iloc[-2] * (klines['high'].iloc[-2] + klines['low'].iloc[-2] + klines['close'].iloc[-2]) / 3
                )

                # 计算ROI（需要具体合约的保证金数据）
                exchange = CommodityConfig.get_exchange(code)
                specific_contract = ContractConfig.get_specific_contract(code, exchange)
                margin_info = self.tq_client.get_margin_info(specific_contract)

                roi = 0
                if margin_info:
                    price_change = close - pre_close
                    roi = IndicatorEngine.calculate_roi(
                        price_change,
                        close,
                        margin_info.get('volume_multiple', 10),
                        margin_info.get('margin', 0.1),
                        margin_info.get('commission', 0.0001)
                    )

                # 计算多空得分
                bull_score, bear_score = self._calculate_bull_bear_score(
                    klines, quote_data, indicators
                )

                commodity_data = {
                    'code': code,
                    'name': CommodityConfig.get_name(code),
                    'commodity': code,
                    'price': close,
                    'change_rate': change_rate,
                    'capital_flow': capital_flow,
                    'roi': roi,
                    'bull_score': bull_score,
                    'bear_score': bear_score,
                    **indicators,
                }

                all_data.append(commodity_data)

                # 统计涨跌家数
                if change_rate > 0.01:
                    report_data['up_count'] += 1
                elif change_rate < -0.01:
                    report_data['down_count'] += 1
                else:
                    report_data['flat_count'] += 1

            except Exception as e:
                print(f"处理品种 {code} 失败: {e}")
                continue

        if not all_data:
            return report_data

        # 排序生成各榜单
        # 涨幅Top5
        report_data['top_gainers'] = sorted(
            all_data, key=lambda x: x['change_rate'], reverse=True
        )[:5]

        # 跌幅Top5
        report_data['top_losers'] = sorted(
            all_data, key=lambda x: x['change_rate']
        )[:5]

        # 资金流入Top5
        report_data['capital_inflow'] = sorted(
            [d for d in all_data if d['capital_flow'] > 0],
            key=lambda x: x['capital_flow'], reverse=True
        )[:5]

        # 资金流出Top5
        report_data['capital_outflow'] = sorted(
            [d for d in all_data if d['capital_flow'] < 0],
            key=lambda x: x['capital_flow']
        )[:5]

        # ROI Top5
        report_data['roi_top'] = sorted(
            all_data, key=lambda x: abs(x['roi']), reverse=True
        )[:5]

        # 偏多品种（得分>=3）
        report_data['bull_candidates'] = [
            d for d in all_data if d['bull_score'] >= 3
        ][:8]

        # 偏空品种（得分>=3）
        report_data['bear_candidates'] = [
            d for d in all_data if d['bear_score'] >= 3
        ][:8]

        # 重点关注品种（得分最高的）
        report_data['focus_list'] = sorted(
            all_data, 
            key=lambda x: max(x['bull_score'], x['bear_score']), 
            reverse=True
        )[:5]

        return report_data

    def _calculate_bull_bear_score(self, klines: pd.DataFrame, 
                                   quote_data: Dict, 
                                   indicators: Dict) -> tuple:
        """计算多空得分"""
        bull_score = 0
        bear_score = 0

        close = klines['close']
        volume = klines['volume']

        # 1. 价格与均线关系
        if 'ma20' in indicators and len(indicators['ma20']) > 0:
            ma20 = indicators['ma20'].iloc[-1]
            if close.iloc[-1] > ma20:
                bull_score += 1
            else:
                bear_score += 1

        # 2. MACD
        if 'dif' in indicators and 'dea' in indicators:
            dif = indicators['dif']
            dea = indicators['dea']
            if len(dif) > 0 and len(dea) > 0:
                if dif.iloc[-1] > dea.iloc[-1]:
                    bull_score += 1
                else:
                    bear_score += 1

        # 3. 放量判断
        if IndicatorEngine.is_volume_surge(volume):
            if close.iloc[-1] > close.iloc[-2]:
                bull_score += 1
            else:
                bear_score += 1

        # 4. RSI
        if 'rsi' in indicators and len(indicators['rsi']) > 0:
            rsi = indicators['rsi'].iloc[-1]
            if rsi < 50:
                bull_score += 1
            else:
                bear_score += 1

        # 5. 盘口
        if quote_data:
            bid_vol = quote_data.get('bid_volume1', 0)
            ask_vol = quote_data.get('ask_volume1', 0)
            if bid_vol > ask_vol:
                bull_score += 1
            elif ask_vol > bid_vol:
                bear_score += 1

        return bull_score, bear_score

    def generate_closing_report(self) -> Dict:
        """生成收盘报告（与早盘类似）"""
        return self.generate_morning_report()