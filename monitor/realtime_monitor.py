# -*- coding: utf-8 -*-
"""
实时监控模块
负责共振信号和自定义信号的实时监控
"""
import time
import threading
from datetime import datetime
from typing import Dict, List, Optional, Callable
import pandas as pd

from config.settings import Settings
from config.commodities import CommodityConfig
from config.contracts import ContractConfig
from core.tqsdk_client import TqSdkClient
from core.indicator_engine import IndicatorEngine
from core.resonance_engine import ResonanceEngine
from core.signal_detector import SignalDetector
from monitor.task_manager import TaskManager


class RealtimeMonitor:
    """实时监控器"""

    def __init__(self, tq_client: TqSdkClient, task_manager: TaskManager):
        self.tq_client = tq_client
        self.task_manager = task_manager
        self.resonance_engine = ResonanceEngine()
        self.signal_detector = SignalDetector()

        self.running = False
        self.thread: Optional[threading.Thread] = None

        # 回调函数
        self.on_resonance_signal: Optional[Callable] = None
        self.on_custom_signal: Optional[Callable] = None

        # 监控的合约列表
        self.watch_contracts: List[str] = []

        # 缓存
        self.klines_cache: Dict[str, pd.DataFrame] = {}
        self.indicators_cache: Dict[str, Dict] = {}

    def set_watch_contracts(self, contracts: List[str]):
        """设置监控的合约列表"""
        self.watch_contracts = contracts

    def start(self):
        """启动实时监控"""
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        print(f"[{datetime.now()}] 实时监控已启动")

    def stop(self):
        """停止实时监控"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        print(f"[{datetime.now()}] 实时监控已停止")

    def _run(self):
        """监控主循环"""
        while self.running:
            try:
                # 检查是否在交易时段
                if not Settings.is_trading_time():
                    time.sleep(60)
                    continue

                # 获取轮询间隔
                interval = self.tq_client.get_polling_interval()

                # 等待数据更新
                if not self.tq_client.wait_update():
                    time.sleep(interval)
                    continue

                # 检测共振信号
                self._check_resonance_signals()

                # 检测自定义信号
                self._check_custom_signals()

                time.sleep(interval)

            except Exception as e:
                print(f"[{datetime.now()}] 实时监控异常: {e}")
                time.sleep(5)

    def _check_resonance_signals(self):
        """检测共振信号"""
        if not self.watch_contracts:
            return

        self.resonance_engine.clear_old_signals()

        for contract_code in self.watch_contracts:
            try:
                klines = self.tq_client.get_klines(contract_code, duration=300, count=200)
                if klines is None or len(klines) < 30:
                    continue

                quote_data = self.tq_client.get_quote_data(contract_code)
                indicators = IndicatorEngine.calculate_all_indicators(klines)

                signal_type, score, signals = self.resonance_engine.check_resonance(
                    contract_code, klines, quote_data, indicators
                )

                if signal_type and self.on_resonance_signal:
                    contract_info = ContractConfig.parse_contract_code(contract_code)
                    symbol = contract_info['symbol']
                    contract_name = CommodityConfig.get_name(symbol) if symbol else contract_code

                    signal_data = {
                        'contract': contract_code,
                        'contract_name': contract_name,
                        'signal_type': signal_type,
                        'score': score,
                        'signals': signals,
                        'price': quote_data.get('last_price', 0) if quote_data else 0,
                        'time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }

                    self.on_resonance_signal(signal_data)

            except Exception as e:
                print(f"检测共振信号异常 {contract_code}: {e}")

    def _check_custom_signals(self):
        """检测自定义信号"""
        active_tasks = self.task_manager.get_active_tasks()

        for task in active_tasks:
            try:
                contract_code = task['contract']

                period = task.get('period', '1分钟')
                duration = self._period_to_seconds(period)

                klines = self.tq_client.get_klines(contract_code, duration=duration, count=200)
                if klines is None or len(klines) < 30:
                    continue

                quote_data = self.tq_client.get_quote_data(contract_code)
                indicators = IndicatorEngine.calculate_all_indicators(klines)

                triggered, signal_info = self.signal_detector.check_signal(
                    task, klines, quote_data, indicators
                )

                if triggered and self.on_custom_signal:
                    signal_info['contract'] = contract_code
                    signal_info['contract_name'] = task.get('contract_name', contract_code)
                    signal_info['task_id'] = task['task_id']

                    self.task_manager.complete_task(task['task_id'])

                    self.on_custom_signal(signal_info)

            except Exception as e:
                print(f"检测自定义信号异常 {task.get('contract')}: {e}")

    def _period_to_seconds(self, period: str) -> int:
        """将周期字符串转换为秒数"""
        period_map = {
            '1分钟': 60,
            '5分钟': 300,
            '15分钟': 900,
            '30分钟': 1800,
            '1小时': 3600,
            '日线': 86400,
        }
        return period_map.get(period, 60)

    def force_check(self, contract_code: str) -> Optional[Dict]:
        """强制检查指定合约"""
        try:
            klines = self.tq_client.get_klines(contract_code, duration=300, count=200)
            if klines is None:
                return None

            quote_data = self.tq_client.get_quote_data(contract_code)
            indicators = IndicatorEngine.calculate_all_indicators(klines)

            signal_type, score, signals = self.resonance_engine.check_resonance(
                contract_code, klines, quote_data, indicators
            )

            if signal_type:
                return {
                    'contract': contract_code,
                    'signal_type': signal_type,
                    'score': score,
                    'signals': signals,
                    'price': quote_data.get('last_price', 0) if quote_data else 0,
                }

            return None

        except Exception as e:
            print(f"强制检查异常: {e}")
            return None