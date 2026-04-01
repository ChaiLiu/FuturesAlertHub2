# -*- coding: utf-8 -*-
"""
TqSdk连接管理模块（完整版）
文件位置: D:\Code\MyPython\FuturesAlertHub2\core\tqsdk_client.py

负责：
1. TqSdk连接管理（连接、重连、断开）
2. 行情数据订阅和获取
3. K线数据获取
4. 保证金等合约信息获取
5. 异常处理和降级模式
6. 交易时段判断
"""

import time
import threading
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any, Tuple
import pandas as pd

# TqSdk导入
try:
    from tqsdk import TqApi, TqAuth
    TQSDK_AVAILABLE = True
except ImportError:
    print("警告: TqSdk未安装，将使用模拟模式")
    TqApi = None
    TqAuth = None
    TQSDK_AVAILABLE = False

# 项目内部导入
from config.settings import Settings
from config.commodities import CommodityConfig
from config.contracts import ContractConfig


class TqSdkClient:
    """
    TqSdk客户端类（完整版）
    
    基于实际成功案例优化：
    1. 使用 deadline 参数的 wait_update
    2. 完善的数据有效性检查（NaN、无穷大、None）
    3. 使用 getattr 安全访问属性
    4. 优雅的退出处理
    5. 降级和恢复机制
    """
    
    def __init__(self):
        """初始化TqSdk客户端"""
        # ==================== API实例 ====================
        self.api: Optional[TqApi] = None
        
        # ==================== 连接状态 ====================
        self.connected = False
        self.is_connecting = False
        
        # ==================== 订阅缓存 ====================
        self.quotes: Dict[str, Any] = {}           # 行情订阅缓存 {合约代码: quote对象}
        self.klines: Dict[str, Any] = {}           # K线订阅缓存 {缓存key: kline对象}
        
        # ==================== 线程锁 ====================
        self.lock = threading.RLock()
        
        # ==================== 计数器 ====================
        self.retry_count = 0                       # 重连次数
        self.fail_count = 0                        # 连续失败次数
        self.consecutive_success = 0               # 连续成功次数
        
        # ==================== 状态标志 ====================
        self.is_degraded = False                   # 是否处于降级模式
        
        # ==================== 时间记录 ====================
        self.disconnect_time: Optional[datetime] = None    # 断开时间
        self.last_update_time: Optional[datetime] = None   # 最后更新时间
        self.connect_time: Optional[datetime] = None       # 连接时间
        
        # ==================== 回调函数 ====================
        self.on_disconnect: Optional[Callable[[str], None]] = None   # 断开回调
        self.on_reconnect: Optional[Callable[[], None]] = None       # 重连回调
        self.on_data_update: Optional[Callable[[str, Dict], None]] = None  # 数据更新回调
    
    # ==================== 数据有效性检查方法 ====================
    
    @staticmethod
    def is_valid_value(val) -> bool:
        """
        检查值是否有效（非None、非NaN、非无穷大）
        
        参考成功案例的检查方式：
        - val is not None
        - str(val) != 'nan'
        - val != float('inf')
        
        Args:
            val: 要检查的值
            
        Returns:
            bool: 是否有效
        """
        if val is None:
            return False
        # 检查NaN（参考成功案例）
        if str(val) == 'nan':
            return False
        # 检查无穷大
        if val == float('inf') or val == float('-inf'):
            return False
        return True
    
    @staticmethod
    def is_valid_price(val) -> bool:
        """
        检查价格是否有效（有效值且大于0）
        
        参考成功案例：
        q.last_price is not None and 
        q.last_price > 0 and 
        q.last_price != float('inf') and 
        str(q.last_price) != 'nan'
        
        Args:
            val: 价格值
            
        Returns:
            bool: 是否有效
        """
        if not TqSdkClient.is_valid_value(val):
            return False
        try:
            return float(val) > 0
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def safe_float(val, default: float = 0.0) -> float:
        """
        安全转换为float
        
        Args:
            val: 要转换的值
            default: 默认值
            
        Returns:
            float: 转换后的值
        """
        if not TqSdkClient.is_valid_value(val):
            return default
        try:
            result = float(val)
            # 再次检查结果是否有效
            if result == float('inf') or result == float('-inf'):
                return default
            return result
        except (ValueError, TypeError):
            return default
    
    @staticmethod
    def safe_int(val, default: int = 0) -> int:
        """
        安全转换为int
        
        Args:
            val: 要转换的值
            default: 默认值
            
        Returns:
            int: 转换后的值
        """
        if not TqSdkClient.is_valid_value(val):
            return default
        try:
            return int(val)
        except (ValueError, TypeError):
            return default
    
    # ==================== 交易时段判断方法 ====================
    
    @staticmethod
    def is_trading_time() -> bool:
        """
        判断当前是否为期货交易时段
        
        交易时段：
        - 日盘：09:00 - 11:30, 13:30 - 15:00
        - 夜盘：21:00 - 02:30（次日）
        - 周六日不交易
        
        Returns:
            bool: 是否在交易时段
        """
        now = datetime.now()
        weekday = now.weekday()
        
        # 周六日不交易
        if weekday >= 5:
            return False
        
        current_time = now.hour * 60 + now.minute
        
        # 日盘上午：09:00 - 11:30
        morning_start = 9 * 60
        morning_end = 11 * 60 + 30
        
        # 日盘下午：13:30 - 15:00
        afternoon_start = 13 * 60 + 30
        afternoon_end = 15 * 60
        
        # 夜盘：21:00 - 02:30（次日）
        night_start = 21 * 60
        night_end = 2 * 60 + 30
        
        # 判断时段
        in_morning = morning_start <= current_time < morning_end
        in_afternoon = afternoon_start <= current_time < afternoon_end
        in_night = current_time >= night_start or current_time < night_end
        
        return in_morning or in_afternoon or in_night
    
    @staticmethod
    def get_session_info() -> Dict[str, Any]:
        """
        获取当前交易时段详细信息
        
        Returns:
            交易时段信息字典
        """
        now = datetime.now()
        weekday = now.weekday()
        current_time = now.hour * 60 + now.minute
        
        weekday_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        
        is_trading = TqSdkClient.is_trading_time()
        
        # 判断具体时段
        if weekday >= 5:
            session = "周末休市"
            next_open = "周一 09:00"
        elif 9 * 60 <= current_time < 11 * 60 + 30:
            session = "日盘上午"
            next_open = None
        elif 11 * 60 + 30 <= current_time < 13 * 60 + 30:
            session = "午间休市"
            next_open = "13:30"
        elif 13 * 60 + 30 <= current_time < 15 * 60:
            session = "日盘下午"
            next_open = None
        elif 15 * 60 <= current_time < 21 * 60:
            session = "盘后休市"
            next_open = "21:00"
        elif current_time >= 21 * 60 or current_time < 2 * 60 + 30:
            session = "夜盘"
            next_open = None
        elif 2 * 60 + 30 <= current_time < 9 * 60:
            session = "盘前休市"
            next_open = "09:00"
        else:
            session = "休市"
            next_open = "09:00"
        
        return {
            "is_trading": is_trading,
            "session": session,
            "weekday": weekday_names[weekday],
            "time": now.strftime("%H:%M:%S"),
            "datetime": now.strftime("%Y-%m-%d %H:%M:%S"),
            "next_open": next_open
        }
    
    # ==================== 连接管理方法 ====================
    
    def connect(self) -> bool:
        """
        连接TqSdk
        
        Returns:
            bool: 是否连接成功
        """
        if not TQSDK_AVAILABLE:
            print(f"[{datetime.now()}] ❌ TqSdk未安装，无法连接")
            return False
        
        if self.connected:
            print(f"[{datetime.now()}] ✅ TqSdk已连接")
            return True
        
        if self.is_connecting:
            print(f"[{datetime.now()}] ⏳ TqSdk正在连接中...")
            return False
        
        self.is_connecting = True
        
        try:
            print(f"[{datetime.now()}] 🔌 正在连接TqSdk...")
            print(f"[{datetime.now()}]    用户: {Settings.TQSDK_USER}")
            
            # 创建API实例（参考成功案例的简洁方式）
            self.api = TqApi(
                auth=TqAuth(Settings.TQSDK_USER, Settings.TQSDK_PASSWORD)
            )
            
            # 连接成功，重置所有状态
            self.connected = True
            self.is_connecting = False
            self.retry_count = 0
            self.fail_count = 0
            self.consecutive_success = 0
            self.is_degraded = False
            self.disconnect_time = None
            self.connect_time = datetime.now()
            self.last_update_time = datetime.now()
            
            print(f"[{datetime.now()}] ✅ TqSdk连接成功")
            return True
            
        except Exception as e:
            self.connected = False
            self.is_connecting = False
            error_msg = str(e)
            print(f"[{datetime.now()}] ❌ TqSdk连接失败: {error_msg}")
            return False
    
    def reconnect(self) -> bool:
        """
        重连TqSdk（带重试机制）
        
        Returns:
            bool: 是否重连成功
        """
        print(f"[{datetime.now()}] 🔄 开始TqSdk重连...")
        
        # 记录断开时间
        if self.disconnect_time is None:
            self.disconnect_time = datetime.now()
        
        # 先关闭现有连接
        self._close_api()
        
        # 清空缓存
        with self.lock:
            self.quotes.clear()
            self.klines.clear()
        
        # 尝试重连
        for i in range(Settings.TQSDK_MAX_RETRY):
            self.retry_count = i + 1
            print(f"[{datetime.now()}] 🔄 尝试重连 ({i+1}/{Settings.TQSDK_MAX_RETRY})")
            
            # 等待一段时间再重试
            time.sleep(Settings.TQSDK_RETRY_INTERVAL)
            
            if self.connect():
                # 计算断开时长
                duration = self.get_disconnect_duration()
                print(f"[{datetime.now()}] ✅ 重连成功，断开时长: {duration}")
                self.disconnect_time = None
                
                # 触发重连回调
                if self.on_reconnect:
                    try:
                        self.on_reconnect()
                    except Exception as e:
                        print(f"[{datetime.now()}] ⚠️ 重连回调执行失败: {e}")
                
                return True
        
        # 重连失败
        print(f"[{datetime.now()}] ❌ TqSdk重连失败，已达最大重试次数({Settings.TQSDK_MAX_RETRY})")
        
        # 触发断开回调
        if self.on_disconnect:
            try:
                self.on_disconnect(f"重连失败，已尝试{Settings.TQSDK_MAX_RETRY}次")
            except Exception as e:
                print(f"[{datetime.now()}] ⚠️ 断开回调执行失败: {e}")
        
        return False
    
    def close(self):
        """关闭连接并清理资源"""
        print(f"[{datetime.now()}] 🔌 关闭TqSdk连接...")
        self._close_api()
        with self.lock:
            self.quotes.clear()
            self.klines.clear()
        self.connected = False
        print(f"[{datetime.now()}] ✅ TqSdk连接已关闭")
    
    def _close_api(self):
        """内部方法：安全关闭API"""
        if self.api:
            try:
                self.api.close()
            except Exception as e:
                print(f"[{datetime.now()}] ⚠️ 关闭API时出现异常: {e}")
            finally:
                self.api = None
                self.connected = False
    
    # ==================== 数据订阅方法 ====================
    
    def subscribe_quote(self, contract_code: str) -> Optional[Any]:
        """
        订阅单个合约行情
        
        Args:
            contract_code: 合约代码（如 KQ.m@SHFE.rb 或 SHFE.rb2605）
            
        Returns:
            行情对象，失败返回None
        """
        if not self._check_connection():
            return None
        
        try:
            with self.lock:
                if contract_code not in self.quotes:
                    # 订阅新合约
                    quote = self.api.get_quote(contract_code)
                    self.quotes[contract_code] = quote
                    print(f"[{datetime.now()}] ✓ 已订阅: {contract_code}")
                
                return self.quotes[contract_code]
                
        except Exception as e:
            error_msg = str(e)
            if "graphql" in error_msg.lower():
                print(f"[{datetime.now()}] ✗ 订阅失败 {contract_code}: GraphQL错误（合约代码可能不正确）")
            else:
                print(f"[{datetime.now()}] ✗ 订阅失败 {contract_code}: {error_msg[:80]}...")
            self._handle_failure()
            return None
    
    def subscribe_multiple(self, contract_codes: List[str], 
                          delay: float = 0.05,
                          show_progress: bool = True) -> Dict[str, Any]:
        """
        批量订阅多个合约行情
        
        参考成功案例的批量订阅方式，带延迟避免请求过快
        
        Args:
            contract_codes: 合约代码列表
            delay: 每次订阅之间的延迟（秒）
            show_progress: 是否显示进度
            
        Returns:
            成功订阅的 {合约代码: quote对象}
        """
        result = {}
        total = len(contract_codes)
        success_count = 0
        fail_count = 0
        
        print(f"[{datetime.now()}] 📡 开始批量订阅 {total} 个合约...")
        
        for i, code in enumerate(contract_codes):
            quote = self.subscribe_quote(code)
            if quote:
                result[code] = quote
                success_count += 1
            else:
                fail_count += 1
            
            # 显示进度
            if show_progress and (i + 1) % 10 == 0:
                print(f"[{datetime.now()}]    进度: {i+1}/{total}")
            
            # 添加小延迟，避免请求过快
            if delay > 0 and i < total - 1:
                time.sleep(delay)
        
        print(f"[{datetime.now()}] ✅ 批量订阅完成: 成功 {success_count}, 失败 {fail_count}")
        return result
    
    def subscribe_kline(self, contract_code: str, duration: int = 60, 
                       count: int = 200) -> Optional[Any]:
        """
        订阅K线数据
        
        Args:
            contract_code: 合约代码
            duration: K线周期（秒）
            count: K线数量
            
        Returns:
            K线对象，失败返回None
        """
        if not self._check_connection():
            return None
        
        try:
            cache_key = f"{contract_code}_{duration}_{count}"
            
            with self.lock:
                if cache_key not in self.klines:
                    kline = self.api.get_kline_serial(contract_code, duration, count)
                    self.klines[cache_key] = kline
                    print(f"[{datetime.now()}] ✓ 已订阅K线: {contract_code} ({duration}秒/{count}根)")
                
                return self.klines[cache_key]
                
        except Exception as e:
            print(f"[{datetime.now()}] ✗ 订阅K线失败 {contract_code}: {e}")
            self._handle_failure()
            return None
    
    # ==================== 数据获取方法 ====================
    
    def get_quote_data(self, contract_code: str) -> Optional[Dict]:
        """
        获取行情数据（字典格式）
        
        严格按照TqSdk字段名提取数据：
        - last_price: 最新价
        - open: 开盘价
        - highest: 最高价（注意不是high）
        - lowest: 最低价（注意不是low）
        - close: 收盘价
        - volume: 成交量
        - amount: 成交额
        - open_interest: 持仓量
        - bid_price1~5: 买1-5价
        - ask_price1~5: 卖1-5价
        - margin: 保证金比例
        - commission: 手续费比例
        - volume_multiple: 合约乘数
        
        Args:
            contract_code: 合约代码
            
        Returns:
            行情数据字典，失败返回None
        """
        quote = self.subscribe_quote(contract_code)
        if quote is None:
            return None
        
        try:
            # 使用 getattr 安全获取属性（参考成功案例）
            last_price = getattr(quote, 'last_price', None)
            
            # 检查最新价是否有效（参考成功案例的多重检查）
            if not self.is_valid_price(last_price):
                return None
            
            # ==================== 提取完整行情数据 ====================
            data = {
                # ---------- 基础价格 ----------
                "last_price": self.safe_float(last_price),                              # 最新价
                "open": self.safe_float(getattr(quote, 'open', None)),                  # 开盘价
                "high": self.safe_float(getattr(quote, 'highest', None)),               # 最高价（TqSdk用highest）
                "low": self.safe_float(getattr(quote, 'lowest', None)),                 # 最低价（TqSdk用lowest）
                "close": self.safe_float(getattr(quote, 'close', None)),                # 收盘价
                "pre_close": self.safe_float(getattr(quote, 'pre_close', None)),        # 昨收盘价
                "pre_settlement": self.safe_float(getattr(quote, 'pre_settlement', None)),  # 昨结算价
                
                # ---------- 成交数据 ----------
                "volume": self.safe_int(getattr(quote, 'volume', None)),                # 成交量
                "amount": self.safe_float(getattr(quote, 'amount', None)),              # 成交额
                "open_interest": self.safe_int(getattr(quote, 'open_interest', None)),  # 持仓量
                
                # ---------- 盘口数据（1档）----------
                "bid_price1": self.safe_float(getattr(quote, 'bid_price1', None)),      # 买一价
                "bid_volume1": self.safe_int(getattr(quote, 'bid_volume1', None)),      # 买一量
                "ask_price1": self.safe_float(getattr(quote, 'ask_price1', None)),      # 卖一价
                "ask_volume1": self.safe_int(getattr(quote, 'ask_volume1', None)),      # 卖一量
                
                # ---------- 涨跌停 ----------
                "upper_limit": self.safe_float(getattr(quote, 'upper_limit', None)),    # 涨停价
                "lower_limit": self.safe_float(getattr(quote, 'lower_limit', None)),    # 跌停价
                
                # ---------- 合约信息 ----------
                "instrument_id": getattr(quote, 'instrument_id', contract_code),        # 合约代码
                "margin": self.safe_float(getattr(quote, 'margin', None), 0.1),         # 保证金比例
                "commission": self.safe_float(getattr(quote, 'commission', None), 0.0001),  # 手续费比例
                "volume_multiple": self.safe_int(getattr(quote, 'volume_multiple', None), 10),  # 合约乘数
                
                # ---------- 时间 ----------
                "datetime": getattr(quote, 'datetime', None),                           # 行情时间
                "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),            # 更新时间
            }
            
            # ---------- 计算涨跌幅（期货用昨结算价）----------
            pre_settlement = data["pre_settlement"]
            if pre_settlement > 0:
                data["change"] = data["last_price"] - pre_settlement                    # 涨跌额
                data["change_rate"] = data["change"] / pre_settlement                   # 涨跌幅
            else:
                data["change"] = 0
                data["change_rate"] = 0
            
            # ---------- 盘口数据（2-5档）----------
            for i in range(2, 6):
                data[f"bid_price{i}"] = self.safe_float(getattr(quote, f'bid_price{i}', None))
                data[f"bid_volume{i}"] = self.safe_int(getattr(quote, f'bid_volume{i}', None))
                data[f"ask_price{i}"] = self.safe_float(getattr(quote, f'ask_price{i}', None))
                data[f"ask_volume{i}"] = self.safe_int(getattr(quote, f'ask_volume{i}', None))
            
            # ---------- 计算盘口总量 ----------
            total_bid_volume = sum(data.get(f"bid_volume{i}", 0) for i in range(1, 6))
            total_ask_volume = sum(data.get(f"ask_volume{i}", 0) for i in range(1, 6))
            data["total_bid_volume"] = total_bid_volume
            data["total_ask_volume"] = total_ask_volume
            
            self._handle_success()
            return data
            
        except Exception as e:
            print(f"[{datetime.now()}] ⚠️ 解析行情数据失败 {contract_code}: {e}")
            self._handle_failure()
            return None
    
    def get_klines(self, contract_code: str, duration: int = 60, 
                   count: int = 200) -> Optional[pd.DataFrame]:
        """
        获取K线数据
        
        Args:
            contract_code: 合约代码
            duration: K线周期（秒）
                - 60: 1分钟
                - 300: 5分钟
                - 900: 15分钟
                - 1800: 30分钟
                - 3600: 1小时
                - 86400: 日K
            count: K线数量
            
        Returns:
            K线DataFrame，包含 datetime, open, high, low, close, volume, open_interest 等列
            失败返回None
        """
        kline = self.subscribe_kline(contract_code, duration, count)
        if kline is None:
            return None
        
        try:
            if kline is not None and len(kline) > 0:
                df = kline.copy()
                self._handle_success()
                return df
            return None
            
        except Exception as e:
            print(f"[{datetime.now()}] ⚠️ 获取K线失败 {contract_code}: {e}")
            self._handle_failure()
            return None
    
    def get_margin_info(self, specific_contract: str) -> Dict:
        """
        获取保证金信息
        
        注意：主力连续合约（如 KQ.m@SHFE.rb）可能没有保证金数据，
        需要使用具体合约（如 SHFE.rb2605）
        
        Args:
            specific_contract: 具体合约代码（如 SHFE.rb2605）
            
        Returns:
            保证金信息字典，包含 margin, commission, volume_multiple
        """
        default_info = {
            "margin": 0.1,           # 默认10%保证金
            "commission": 0.0001,    # 默认万分之一手续费
            "volume_multiple": 10,   # 默认合约乘数
        }
        
        quote = self.subscribe_quote(specific_contract)
        if quote is None:
            return default_info
        
        try:
            margin = getattr(quote, 'margin', None)
            commission = getattr(quote, 'commission', None)
            volume_multiple = getattr(quote, 'volume_multiple', None)
            
            return {
                "margin": self.safe_float(margin, 0.1),
                "commission": self.safe_float(commission, 0.0001),
                "volume_multiple": self.safe_int(volume_multiple, 10),
            }
            
        except Exception as e:
            print(f"[{datetime.now()}] ⚠️ 获取保证金信息失败 {specific_contract}: {e}")
            return default_info
    
    def get_specific_contract_for_margin(self, symbol: str) -> Optional[str]:
        """
        获取用于查询保证金的具体合约代码
        
        主力连续合约没有保证金数据，需要使用具体月份合约
        
        Args:
            symbol: 品种代码（如 rb, SR）
            
        Returns:
            具体合约代码（如 SHFE.rb2605），失败返回None
        """
        try:
            # 尝试获取交易所代码（支持大小写）
            exchange = CommodityConfig.get_exchange(symbol)
            if not exchange:
                exchange = CommodityConfig.get_exchange(symbol.lower())
            if not exchange:
                exchange = CommodityConfig.get_exchange(symbol.upper())
            
            if not exchange:
                print(f"[{datetime.now()}] ⚠️ 未找到品种 {symbol} 的交易所信息")
                return None
            
            # 计算主力合约月份
            main_contract = ContractConfig.get_main_contract(symbol)
            if not main_contract:
                main_contract = ContractConfig.get_main_contract(symbol.upper())
            
            if not main_contract:
                print(f"[{datetime.now()}] ⚠️ 无法计算品种 {symbol} 的主力合约")
                return None
            
            # 拼接完整合约代码
            full_contract = f"{exchange}.{main_contract}"
            
            return full_contract
            
        except Exception as e:
            print(f"[{datetime.now()}] ⚠️ 获取具体合约失败 {symbol}: {e}")
            return None
    
    # ==================== 数据更新方法 ====================
    
    def wait_update(self, timeout: float = 1.0) -> bool:
        """
        等待数据更新
        
        参考成功案例：使用 deadline 参数
        
        Args:
            timeout: 超时时间（秒）
            
        Returns:
            bool: 是否成功更新
        """
        if not self._check_connection():
            return False
        
        try:
            # 参考成功案例：使用 deadline 参数
            deadline = time.time() + timeout
            result = self.api.wait_update(deadline=deadline)
            
            if result:
                self.last_update_time = datetime.now()
                self._handle_success()
                return True
            return False
            
        except Exception as e:
            print(f"[{datetime.now()}] ⚠️ wait_update error: {e}")
            self._handle_failure()
            return False
    
    def wait_for_valid_data(self, contract_codes: List[str] = None, 
                           max_wait: float = 8.0) -> bool:
        """
        等待获取有效行情数据
        
        参考成功案例的等待逻辑：
        循环等待直到获取到有效数据或超时
        
        Args:
            contract_codes: 要检查的合约代码列表，None则检查所有已订阅合约
            max_wait: 最大等待时间（秒）
            
        Returns:
            bool: 是否获取到有效数据
        """
        if not self._check_connection():
            return False
        
        if contract_codes is None:
            contract_codes = list(self.quotes.keys())
        
        if not contract_codes:
            print(f"[{datetime.now()}] ⚠️ 没有需要检查的合约")
            return False
        
        start = time.time()
        got_valid = False
        
        print(f"[{datetime.now()}] ⏳ 等待有效数据（最多{max_wait}秒）...")
        
        while time.time() - start < max_wait and not got_valid:
            try:
                if self.wait_update(timeout=1.0):
                    # 检查是否有任何合约有有效数据
                    for code in contract_codes:
                        if code in self.quotes:
                            q = self.quotes[code]
                            last_price = getattr(q, 'last_price', None)
                            if self.is_valid_price(last_price):
                                got_valid = True
                                break
            except Exception as e:
                print(f"[{datetime.now()}] ⚠️ 等待数据时出错: {e}")
                break
        
        if got_valid:
            print(f"[{datetime.now()}] ✅ 获取到有效数据")
        else:
            print(f"[{datetime.now()}] ⚠️ 等待超时，未获取到有效数据")
        
        return got_valid
    
    # ==================== 批量数据获取方法 ====================
    
    def get_all_main_quotes(self, codes: List[str] = None) -> Dict[str, Dict]:
        """
        获取多个品种的主力合约行情
        
        Args:
            codes: 品种代码列表，None表示获取所有品种
            
        Returns:
            {品种代码: 行情数据字典}
        """
        if codes is None:
            codes = CommodityConfig.get_all_codes()
        
        result = {}
        
        for code in codes:
            try:
                tqsdk_code = CommodityConfig.get_tqsdk_code(code)
                if tqsdk_code:
                    quote_data = self.get_quote_data(tqsdk_code)
                    if quote_data:
                        result[code] = quote_data
            except Exception as e:
                print(f"[{datetime.now()}] ⚠️ 获取 {code} 行情失败: {e}")
                continue
        
        return result
    
    def get_quotes_by_category(self, category: str) -> Dict[str, Dict]:
        """
        按分类获取行情数据
        
        Args:
            category: 分类名称（如 '黑色系', '有色金属', '能源类'）
            
        Returns:
            {品种代码: 行情数据字典}
        """
        codes = CommodityConfig.get_codes_by_category(category)
        return self.get_all_main_quotes(codes)
    
    def get_multiple_klines(self, contract_codes: List[str], 
                           duration: int = 86400, 
                           count: int = 60) -> Dict[str, pd.DataFrame]:
        """
        批量获取多个合约的K线数据
        
        Args:
            contract_codes: 合约代码列表
            duration: K线周期（秒）
            count: K线数量
            
        Returns:
            {合约代码: K线DataFrame}
        """
        result = {}
        
        for code in contract_codes:
            try:
                klines = self.get_klines(code, duration, count)
                if klines is not None:
                    result[code] = klines
            except Exception as e:
                print(f"[{datetime.now()}] ⚠️ 获取 {code} K线失败: {e}")
                continue
        
        return result
    
    # ==================== 状态管理方法 ====================
    
    def _check_connection(self) -> bool:
        """检查连接状态"""
        if not TQSDK_AVAILABLE:
            return False
        
        if not self.connected or not self.api:
            return False
        
        return True
    
    def _handle_success(self):
        """处理成功请求"""
        self.fail_count = 0
        self.consecutive_success += 1
        
        # 降级恢复：连续成功多次后恢复正常模式
        if self.is_degraded and self.consecutive_success >= Settings.POLLING_RECOVER_THRESHOLD:
            self.is_degraded = False
            self.consecutive_success = 0
            print(f"[{datetime.now()}] ✅ 行情恢复正常，切换回高频模式（{Settings.POLLING_INTERVAL_HIGH}秒/次）")
            
            # 触发恢复回调
            if self.on_reconnect:
                try:
                    self.on_reconnect()
                except Exception as e:
                    print(f"[{datetime.now()}] ⚠️ 恢复回调失败: {e}")
    
    def _handle_failure(self):
        """处理失败请求"""
        self.fail_count += 1
        self.consecutive_success = 0
        
        # 切换降级模式
        if self.fail_count >= Settings.POLLING_FAIL_THRESHOLD and not self.is_degraded:
            self.is_degraded = True
            print(f"[{datetime.now()}] ⚠️ 连续{self.fail_count}次失败，切换为降级模式（{Settings.POLLING_INTERVAL_LOW}秒/次）")
        
        # 判定为连接断开
        if self.fail_count >= Settings.POLLING_DISCONNECT_THRESHOLD:
            print(f"[{datetime.now()}] ❌ 连续{self.fail_count}次失败，判定为连接断开")
            self.connected = False
            if self.disconnect_time is None:
                self.disconnect_time = datetime.now()
            
            # 触发断开回调
            if self.on_disconnect:
                try:
                    self.on_disconnect(f"连续{self.fail_count}次请求失败")
                except Exception as e:
                    print(f"[{datetime.now()}] ⚠️ 断开回调失败: {e}")
    
    def get_polling_interval(self) -> int:
        """
        获取当前轮询间隔
        
        Returns:
            轮询间隔（秒）
        """
        if self.is_degraded:
            return Settings.POLLING_INTERVAL_LOW
        return Settings.POLLING_INTERVAL_HIGH
    
    def is_connected(self) -> bool:
        """
        检查是否已连接
        
        Returns:
            bool: 是否已连接
        """
        return self.connected and self.api is not None
    
    def get_status(self) -> Dict:
        """
        获取客户端完整状态
        
        Returns:
            状态信息字典
        """
        session_info = self.get_session_info()
        
        return {
            # 连接状态
            "connected": self.connected,
            "is_degraded": self.is_degraded,
            
            # 计数器
            "fail_count": self.fail_count,
            "retry_count": self.retry_count,
            "consecutive_success": self.consecutive_success,
            
            # 轮询配置
            "polling_interval": self.get_polling_interval(),
            
            # 交易时段
            "is_trading_time": session_info["is_trading"],
            "session": session_info["session"],
            "weekday": session_info["weekday"],
            
            # 时间记录
            "current_time": session_info["datetime"],
            "connect_time": self.connect_time.strftime("%Y-%m-%d %H:%M:%S") if self.connect_time else None,
            "last_update_time": self.last_update_time.strftime("%Y-%m-%d %H:%M:%S") if self.last_update_time else None,
            "disconnect_time": self.disconnect_time.strftime("%Y-%m-%d %H:%M:%S") if self.disconnect_time else None,
            
            # 缓存统计
            "quotes_count": len(self.quotes),
            "klines_count": len(self.klines),
            "subscribed_contracts": list(self.quotes.keys())[:10],  # 只显示前10个
        }
    
    def get_disconnect_duration(self) -> Optional[str]:
        """
        获取断开时长
        
        Returns:
            断开时长字符串，未断开返回None
        """
        if self.disconnect_time is None:
            return None
        
        delta = datetime.now() - self.disconnect_time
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
    
    # ==================== 调试与测试方法 ====================
    
    def print_status(self):
        """打印当前状态（调试用）"""
        status = self.get_status()
        print("
" + "=" * 60)
        print("📊 TqSdk客户端状态")
        print("=" * 60)
        print(f"  连接状态: {'✅ 已连接' if status['connected'] else '❌ 未连接'}")
        print(f"  降级模式: {'⚠️ 是' if status['is_degraded'] else '✅ 否'}")
        print(f"  轮询间隔: {status['polling_interval']}秒")
        print("-" * 60)
        print(f"  交易时段: {status['session']}")
        print(f"  是否交易中: {'是' if status['is_trading_time'] else '否'}")
        print(f"  当前时间: {status['current_time']}")
        print("-" * 60)
        print(f"  连接时间: {status['connect_time'] or '-'}")
        print(f"  最后更新: {status['last_update_time'] or '-'}")
        print(f"  断开时间: {status['disconnect_time'] or '-'}")
        print("-" * 60)
        print(f"  订阅合约数: {status['quotes_count']}")
        print(f"  K线订阅数: {status['klines_count']}")
        if status['subscribed_contracts']:
            print(f"  已订阅合约: {', '.join(status['subscribed_contracts'][:5])}...")
        print("=" * 60 + "
")
    
    def test_connection(self) -> bool:
        """
        测试连接是否正常
        
        Returns:
            bool: 连接是否正常
        """
        try:
            if not self.is_connected():
                print("❌ 未连接")
                return False
            
            # 尝试获取一个合约的行情
            test_contract = "KQ.m@SHFE.rb"
            print(f"📡 测试获取 {test_contract} 行情...")
            
            quote = self.get_quote_data(test_contract)
            
            if quote and quote.get('last_price', 0) > 0:
                print(f"✅ 连接正常")
                print(f"   最新价: {quote['last_price']}")
                print(f"   涨跌幅: {quote['change_rate']:.2%}")
                print(f"   成交量: {quote['volume']:,}")
                print(f"   持仓量: {quote['open_interest']:,}")
                return True
            else:
                print(f"⚠️ 连接可能异常，无法获取有效行情")
                return False
                
        except Exception as e:
            print(f"❌ 测试连接失败: {e}")
            return False
    
    def print_quote(self, contract_code: str):
        """
        打印单个合约的行情信息（调试用）
        
        Args:
            contract_code: 合约代码
        """
        quote = self.get_quote_data(contract_code)
        if quote is None:
            print(f"❌ 无法获取 {contract_code} 的行情")
            return
        
        # 提取合约简称
        inst_id = quote.get('instrument_id', contract_code)
        short_id = inst_id.split('.')[-1] if '.' in inst_id else inst_id
        
        print(f"
📈 {short_id} 行情")
        print("-" * 40)
        print(f"  最新价: {quote['last_price']:.2f}")
        print(f"  涨跌额: {quote['change']:+.2f}")
        print(f"  涨跌幅: {quote['change_rate']:+.2%}")
        print(f"  开盘价: {quote['open']:.2f}")
        print(f"  最高价: {quote['high']:.2f}")
        print(f"  最低价: {quote['low']:.2f}")
        print(f"  成交量: {quote['volume']:,}")
        print(f"  持仓量: {quote['open_interest']:,}")
        print(f"  买一: {quote['bid_price1']:.2f} x {quote['bid_volume1']}")
        print(f"  卖一: {quote['ask_price1']:.2f} x {quote['ask_volume1']}")
        print("-" * 40)


# ==================== 工厂函数 ====================

def create_tqsdk_client() -> TqSdkClient:
    """
    创建TqSdk客户端实例
    
    Returns:
        TqSdkClient实例
    """
    return TqSdkClient()


def test_tqsdk_connection() -> bool:
    """
    快速测试TqSdk连接（独立函数）
    
    不使用TqSdkClient类，直接测试TqSdk连接
    
    Returns:
        bool: 是否可以正常连接
    """
    if not TQSDK_AVAILABLE:
        print("❌ TqSdk未安装")
        return False
    
    try:
        print("🔌 正在连接TqSdk...")
        api = TqApi(auth=TqAuth(Settings.TQSDK_USER, Settings.TQSDK_PASSWORD))
        print("✅ 连接成功")
        
        # 订阅测试合约
        print("📡 订阅测试合约...")
        quote = api.get_quote("KQ.m@SHFE.rb")
        
        # 等待数据（参考成功案例）
        print("⏳ 等待行情数据...")
        start = time.time()
        while time.time() - start < 5:
            if api.wait_update(deadline=time.time() + 1.0):
                last_price = getattr(quote, 'last_price', None)
                if TqSdkClient.is_valid_price(last_price):
                    print(f"✅ 获取到行情: 螺纹钢最新价 = {last_price}")
                    api.close()
                    return True
        
        api.close()
        print("⚠️ 连接成功但未获取到有效数据")
        return False
        
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False


# ==================== 测试代码 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 TqSdk客户端测试（完整版）")
    print("=" * 60)
    
    # 显示交易时段信息
    session = TqSdkClient.get_session_info()
    print(f"
📅 当前时间: {session['weekday']} {session['time']}")
    print(f"📊 交易时段: {session['session']}")
    print(f"🔔 是否交易中: {'是' if session['is_trading'] else '否'}")
    
    # 快速连接测试
    print("
" + "-" * 60)
    print("1️⃣ 快速连接测试")
    print("-" * 60)
    if test_tqsdk_connection():
        print("   ✅ 快速测试通过")
    else:
        print("   ❌ 快速测试失败")
        print("   程序退出")
        exit(1)
    
    # 测试客户端类
    print("
" + "-" * 60)
    print("2️⃣ 测试TqSdkClient类")
    print("-" * 60)
    client = create_tqsdk_client()
    
    if client.connect():
        # 打印状态
        client.print_status()
        
        # 测试批量订阅
        print("
" + "-" * 60)
        print("3️⃣ 测试批量订阅")
        print("-" * 60)
        test_codes = [
            "KQ.m@SHFE.rb",   # 螺纹钢
            "KQ.m@DCE.i",     # 铁矿石
            "KQ.m@CZCE.SR",   # 白糖
            "KQ.m@SHFE.au",   # 黄金
            "KQ.m@DCE.m",     # 豆粕
        ]
        client.subscribe_multiple(test_codes)
        
        # 等待有效数据
        print("
" + "-" * 60)
        print("4️⃣ 等待有效数据")
        print("-" * 60)
        client.wait_for_valid_data(test_codes, max_wait=8.0)
        
        # 获取行情
        print("
" + "-" * 60)
        print("5️⃣ 获取行情数据")
        print("-" * 60)
        for code in test_codes:
            quote = client.get_quote_data(code)
            if quote:
                inst_id = quote['instrument_id'].split('.')[-1]
                print(f"   {inst_id}: 价格={quote['last_price']:.2f}, "
                      f"涨跌={quote['change_rate']:+.2%}, "
                      f"持仓={quote['open_interest']:,}")
        
        # 获取K线
        print("
" + "-" * 60)
        print("6️⃣ 获取K线数据")
        print("-" * 60)
        klines = client.get_klines("KQ.m@SHFE.rb", duration=86400, count=5)
        if klines is not None:
            print(f"   获取到 {len(klines)} 根日K线")
            print(f"   最新收盘价: {klines['close'].iloc[-1]}")
            print(f"   最新成交量: {klines['volume'].iloc[-1]:,}")
        
        # 获取保证金信息
        print("
" + "-" * 60)
        print("7️⃣ 获取保证金信息")
        print("-" * 60)
        specific_contract = client.get_specific_contract_for_margin("rb")
        if specific_contract:
            print(f"   具体合约: {specific_contract}")
            margin_info = client.get_margin_info(specific_contract)
            print(f"   保证金比例: {margin_info['margin']:.2%}")
            print(f"   手续费比例: {margin_info['commission']:.4%}")
            print(f"   合约乘数: {margin_info['volume_multiple']}")
        
        # 测试打印单个合约
        print("
" + "-" * 60)
        print("8️⃣ 打印单个合约详情")
        print("-" * 60)
        client.print_quote("KQ.m@SHFE.rb")
        
        # 关闭连接
        print("
" + "-" * 60)
        print("9️⃣ 关闭连接")
        print("-" * 60)
        client.close()
        
        print("
" + "=" * 60)
        print("✅ 所有测试完成")
        print("=" * 60)
    else:
        print("   ❌ 客户端连接失败")
