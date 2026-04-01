# -*- coding: utf-8 -*-
"""
自定义监控模块
负责用户自定义监控任务的处理
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from config.commodities import CommodityConfig
from config.contracts import ContractConfig
from monitor.task_manager import TaskManager


class CustomMonitor:
    """自定义监控处理器"""

    INDICATOR_ALIASES = {
        '价格': 'price',
        '均线': 'ma',
        'ma': 'ma',
        'MA': 'ma',
        'macd': 'macd',
        'MACD': 'macd',
        'rsi': 'rsi',
        'RSI': 'rsi',
        'kdj': 'kdj',
        'KDJ': 'kdj',
        '成交量': 'volume',
        '波动率': 'volatility',
        '乖离率': 'bias',
    }

    DIRECTION_ALIASES = {
        '上破': 'up',
        '突破': 'up',
        '上涨': 'up',
        '大于': 'up',
        '超过': 'up',
        '上穿': 'up',
        '下破': 'down',
        '跌破': 'down',
        '下跌': 'down',
        '小于': 'down',
        '低于': 'down',
        '下穿': 'down',
        '金叉': 'cross_up',
        '死叉': 'cross_down',
    }

    def __init__(self, task_manager: TaskManager):
        self.task_manager = task_manager

    def parse_command(self, command: str) -> Tuple[Optional[Dict], Optional[str]]:
        """解析用户指令"""
        command = command.strip()

        if command in ['帮助', '使用说明', 'help', '?']:
            return {'action': 'help'}, None

        if command in ['当前任务', '任务列表', '查看任务', '我的任务']:
            return {'action': 'list_tasks'}, None

        if command in ['清空所有任务', '全部取消', '清空任务']:
            return {'action': 'clear_all'}, None

        if '取消' in command:
            return self._parse_cancel_command(command)

        return self._parse_monitor_command(command)

    def _parse_cancel_command(self, command: str) -> Tuple[Optional[Dict], Optional[str]]:
        """解析取消指令"""
        import re
        id_match = re.search(r'[#＃]?([a-zA-Z0-9]{8})', command)
        if id_match:
            task_id = id_match.group(1)
            return {'action': 'cancel', 'task_id': task_id}, None

        for name, code in CommodityConfig.NAME_TO_CODE.items():
            if name in command:
                return {'action': 'cancel', 'contract': code}, None

        return None, "无法识别要取消的任务，请指定任务ID或合约名称"

    def _parse_monitor_command(self, command: str) -> Tuple[Optional[Dict], Optional[str]]:
        """解析监控指令"""
        import re

        result = {
            'action': 'monitor',
            'commodity': None,
            'contract': None,
            'indicator': None,
            'direction': None,
            'threshold': None,
            'period': '1分钟',
            'ma_period': 20,
        }

        for name in sorted(CommodityConfig.NAME_TO_CODE.keys(), key=len, reverse=True):
            if name in command:
                code = CommodityConfig.NAME_TO_CODE[name]
                result['commodity'] = code
                result['contract_name'] = CommodityConfig.get_name(code)
                tqsdk_code = CommodityConfig.get_tqsdk_code(code)
                if tqsdk_code:
                    result['contract'] = tqsdk_code
                break

        contract_match = re.search(r'([a-zA-Z]{1,2}\d{4})', command)
        if contract_match and not result['contract']:
            contract_str = contract_match.group(1)
            symbol = re.sub(r'\d+', '', contract_str)
            exchange = CommodityConfig.get_exchange(symbol.lower()) or CommodityConfig.get_exchange(symbol.upper())
            if exchange:
                result['contract'] = f"{exchange}.{contract_str}"
                result['commodity'] = symbol
                result['contract_name'] = CommodityConfig.get_name(symbol)

        for alias, indicator in self.INDICATOR_ALIASES.items():
            if alias in command:
                result['indicator'] = indicator
                break

        ma_match = re.search(r'(\d+)日均线|MA(\d+)|ma(\d+)', command)
        if ma_match:
            period = ma_match.group(1) or ma_match.group(2) or ma_match.group(3)
            result['ma_period'] = int(period)
            result['indicator'] = 'ma'

        if 'MACD' in command.upper() and not result['indicator']:
            result['indicator'] = 'macd'
        if 'KDJ' in command.upper() and not result['indicator']:
            result['indicator'] = 'kdj'
        if 'RSI' in command.upper() and not result['indicator']:
            result['indicator'] = 'rsi'

        for alias, direction in self.DIRECTION_ALIASES.items():
            if alias in command:
                result['direction'] = direction
                break

        threshold_match = re.search(r'(\d+(?:\.\d+)?)', command)
        if threshold_match:
            threshold = float(threshold_match.group(1))
            if result['ma_period'] and threshold == result['ma_period']:
                all_numbers = re.findall(r'(\d+(?:\.\d+)?)', command)
                for num in all_numbers:
                    if float(num) != result['ma_period']:
                        result['threshold'] = float(num)
                        break
            else:
                result['threshold'] = threshold

        period_match = re.search(r'(\d+)分钟|(\d+)小时|日线', command)
        if period_match:
            if '小时' in command:
                result['period'] = f"{period_match.group(2)}小时"
            elif '日线' in command:
                result['period'] = '日线'
            else:
                result['period'] = f"{period_match.group(1)}分钟"

        if not result['indicator']:
            result['indicator'] = 'price'

        if not result['direction']:
            if result['indicator'] in ['macd', 'kdj']:
                result['direction'] = 'cross_up'
            else:
                result['direction'] = 'up'

        return result, None

    def create_task(self, params: Dict) -> Tuple[Optional[Dict], Optional[str]]:
        """创建监控任务"""
        if not params.get('contract'):
            return None, "请指定要监控的品种"

        if params.get('indicator') == 'price' and params.get('threshold') is None:
            return None, "价格监控需要指定阈值"

        task = self.task_manager.add_task(
            contract=params['contract'],
            indicator=params['indicator'],
            direction=params['direction'],
            threshold=params.get('threshold'),
            period=params.get('period', '1分钟'),
            contract_name=params.get('contract_name', ''),
            ma_period=params.get('ma_period', 20),
        )

        if task is None:
            return None, f"任务数量已达上限（{self.task_manager.get_task_count()}/10）"

        return task, None

    def cancel_task(self, params: Dict) -> Tuple[Optional[Dict], Optional[str]]:
        """取消任务"""
        if 'task_id' in params:
            task = self.task_manager.cancel_task(params['task_id'])
            if task:
                return task, None
            return None, f"未找到任务ID: {params['task_id']}"

        if 'contract' in params:
            tasks = self.task_manager.find_task_by_contract(params['contract'])
            if tasks:
                for t in tasks:
                    self.task_manager.cancel_task(t['task_id'])
                return {'count': len(tasks)}, None
            return None, f"未找到该品种的监控任务"

        return None, "请指定要取消的任务"