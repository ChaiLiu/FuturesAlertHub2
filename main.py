# -*- coding: utf-8 -*-
"""
期货智能提醒系统 - 主程序入口
FuturesAlertHub2

系统以 飞书用户 ↔ OpenClaw中枢 ↔ 核心监控程序 为唯一主交互链路
"""
import sys
import time
import signal
import threading
from datetime import datetime
from typing import Optional

# 配置模块
from config.settings import Settings
from config.commodities import CommodityConfig

# 核心模块
from core.tqsdk_client import TqSdkClient
from core.scheduler import TaskScheduler

# 监控模块
from monitor.realtime_monitor import RealtimeMonitor
from monitor.task_manager import TaskManager

# 消息模块
from message.message_pusher import MessagePusher
from message.message_templates import MessageTemplates

# 报告模块
from reports.daily_report import DailyReportGenerator
from reports.weekly_report import WeeklyReportGenerator

# 爬虫模块
from crawler.spot_crawler import SpotCrawler

# 存储模块
from storage.log_manager import LogManager
from storage.config_manager import ConfigManager


class FuturesAlertHub:
    """期货智能提醒系统主类"""

    def __init__(self):
        print("=" * 60)
        print("  期货智能提醒系统 FuturesAlertHub2")
        print("  主链路: 飞书用户 ↔ OpenClaw中枢 ↔ 核心监控程序")
        print("=" * 60)

        # 初始化目录
        Settings.init_dirs()

        # 初始化组件
        self.tq_client: Optional[TqSdkClient] = None
        self.task_manager: Optional[TaskManager] = None
        self.message_pusher: Optional[MessagePusher] = None
        self.realtime_monitor: Optional[RealtimeMonitor] = None
        self.scheduler: Optional[TaskScheduler] = None
        self.log_manager: Optional[LogManager] = None
        self.config_manager: Optional[ConfigManager] = None
        self.daily_report: Optional[DailyReportGenerator] = None
        self.weekly_report: Optional[WeeklyReportGenerator] = None
        self.spot_crawler: Optional[SpotCrawler] = None

        self.running = False
        self.disconnect_time: Optional[datetime] = None

    def initialize(self) -> bool:
        """
        初始化系统组件

        Returns:
            是否初始化成功
        """
        try:
            print(f"\n[{datetime.now()}] 正在初始化系统组件...")

            # 1. 初始化配置管理器
            print("  - 初始化配置管理器...")
            self.config_manager = ConfigManager()

            # 2. 初始化日志管理器
            print("  - 初始化日志管理器...")
            self.log_manager = LogManager()

            # 3. 初始化任务管理器
            print("  - 初始化任务管理器...")
            self.task_manager = TaskManager()

            # 4. 初始化消息推送器
            print("  - 初始化消息推送器...")
            self.message_pusher = MessagePusher()

            # 5. 初始化TqSdk客户端
            print("  - 初始化TqSdk客户端...")
            self.tq_client = TqSdkClient()
            self.tq_client.on_disconnect = self._on_tqsdk_disconnect
            self.tq_client.on_reconnect = self._on_tqsdk_reconnect

            # 6. 初始化报告生成器
            print("  - 初始化报告生成器...")
            self.daily_report = DailyReportGenerator(self.tq_client)
            self.weekly_report = WeeklyReportGenerator(self.tq_client)

            # 7. 初始化爬虫
            print("  - 初始化现货爬虫...")
            self.spot_crawler = SpotCrawler()

            # 8. 初始化实时监控器
            print("  - 初始化实时监控器...")
            self.realtime_monitor = RealtimeMonitor(self.tq_client, self.task_manager)
            self.realtime_monitor.on_resonance_signal = self._on_resonance_signal
            self.realtime_monitor.on_custom_signal = self._on_custom_signal

            # 设置默认监控合约
            watch_contracts = self.config_manager.get_watch_contracts()
            if not watch_contracts:
                # 默认监控主要品种
                default_codes = ['rb', 'i', 'j', 'SR', 'MA', 'FG', 'm', 'y', 'cu', 'au']
                watch_contracts = [CommodityConfig.get_tqsdk_code(c) for c in default_codes if CommodityConfig.get_tqsdk_code(c)]
                self.config_manager.set_watch_contracts(watch_contracts)
            self.realtime_monitor.set_watch_contracts(watch_contracts)

            # 9. 初始化定时调度器
            print("  - 初始化定时调度器...")
            self.scheduler = TaskScheduler()
            self.scheduler.setup_default_tasks(
                morning_report_func=self._send_morning_report,
                closing_report_func=self._send_closing_report,
                weekly_report_func=self._send_weekly_report,
                crawler_func=self._execute_crawler
            )

            print(f"\n[{datetime.now()}] 系统组件初始化完成")
            return True

        except Exception as e:
            print(f"\n[{datetime.now()}] 初始化失败: {e}")
            return False

    def start(self):
        """启动系统"""
        if self.running:
            print("系统已在运行中")
            return

        print(f"\n[{datetime.now()}] 正在启动系统...")

        # 连接TqSdk
        print("  - 连接TqSdk...")
        if not self.tq_client.connect():
            print("  ! TqSdk连接失败，将以离线模式运行")

        # 启动消息推送器
        print("  - 启动消息推送器...")
        self.message_pusher.start()

        # 启动定时调度器
        print("  - 启动定时调度器...")
        self.scheduler.start()

        # 启动实时监控（交易时段）
        if Settings.is_trading_time():
            print("  - 启动实时监控...")
            self.realtime_monitor.start()
        else:
            print("  - 当前非交易时段，实时监控待命")

        self.running = True

        print(f"\n[{datetime.now()}] ✅ 系统启动成功！")
        print("=" * 60)
        print("  主链路已就绪")
        print("  - 定时任务: 早盘08:30 / 收盘15:05 / 周报周一")
        print("  - 实时监控: 交易时段自动启动")
        print("  - 消息推送: OpenClaw → 飞书")
        print("=" * 60)

        # 发送启动通知
        self._send_startup_notification()

        # 进入主循环
        self._main_loop()

    def stop(self):
        """停止系统"""
        if not self.running:
            return

        print(f"\n[{datetime.now()}] 正在停止系统...")

        self.running = False

        # 停止实时监控
        if self.realtime_monitor:
            self.realtime_monitor.stop()

        # 停止定时调度
        if self.scheduler:
            self.scheduler.stop()

        # 停止消息推送
        if self.message_pusher:
            self.message_pusher.stop()

        # 关闭TqSdk连接
        if self.tq_client:
            self.tq_client.close()

        # 清理日志
        if self.log_manager:
            self.log_manager.cleanup_old_logs()

        print(f"[{datetime.now()}] 系统已停止")

    def _main_loop(self):
        """主循环"""
        try:
            while self.running:
                # 检查交易时段
                is_trading = Settings.is_trading_time()

                # 交易时段启动监控
                if is_trading and not self.realtime_monitor.running:
                    print(f"[{datetime.now()}] 进入交易时段，启动实时监控")
                    self.realtime_monitor.start()

                # 非交易时段停止监控
                if not is_trading and self.realtime_monitor.running:
                    print(f"[{datetime.now()}] 离开交易时段，停止实时监控")
                    self.realtime_monitor.stop()

                time.sleep(60)  # 每分钟检查一次

        except KeyboardInterrupt:
            print("\n收到退出信号...")
        finally:
            self.stop()

    # ==================== 回调函数 ====================

    def _on_tqsdk_disconnect(self, error_msg: str):
        """TqSdk断开回调"""
        self.disconnect_time = datetime.now()

        # 发送断开通知
        message = MessageTemplates.tqsdk_disconnected(
            error_msg,
            self.disconnect_time.strftime("%Y-%m-%d %H:%M:%S")
        )
        self.message_pusher.push(message)

        # 记录日志
        self.log_manager.write_log('system', {
            'msg_type': 'tqsdk_disconnected',
            'status': 'warning',
            'detail': error_msg
        })

        # 尝试重连
        if self.tq_client.reconnect():
            return

        print(f"[{datetime.now()}] TqSdk重连失败，系统将继续在降级模式下运行")

    def _on_tqsdk_reconnect(self):
        """TqSdk重连成功回调"""
        duration = ""
        if self.disconnect_time:
            from utils.helpers import calculate_duration
            duration = calculate_duration(self.disconnect_time, datetime.now())

        # 发送恢复通知
        message = MessageTemplates.tqsdk_reconnected(
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            duration
        )
        self.message_pusher.push(message)

        # 记录日志
        self.log_manager.write_log('system', {
            'msg_type': 'tqsdk_reconnected',
            'status': 'success',
            'detail': f'断开时长: {duration}'
        })

        self.disconnect_time = None

    def _on_resonance_signal(self, signal: dict):
        """共振信号回调"""
        signal_type = signal.get('signal_type', 'bull')

        if signal_type == 'bull':
            message = MessageTemplates.resonance_bull_signal(signal)
        else:
            message = MessageTemplates.resonance_bear_signal(signal)

        # 推送消息
        self.message_pusher.push(message)

        # 记录日志
        self.log_manager.write_log('realtime', {
            'msg_type': f'resonance_{signal_type}',
            'contract_code': signal.get('contract', ''),
            'signal_item': ','.join(signal.get('signals', [])),
            'status': 'success',
            'detail': f"得分: {signal.get('score', 0)}"
        })

    def _on_custom_signal(self, signal: dict):
        """自定义信号回调"""
        indicator = signal.get('indicator', 'price')

        if indicator == 'price':
            message = MessageTemplates.custom_alert_price(signal)
        elif indicator == 'ma':
            message = MessageTemplates.custom_alert_ma(signal)
        elif indicator == 'macd':
            message = MessageTemplates.custom_alert_macd(signal)
        else:
            message = MessageTemplates.custom_alert_price(signal)

        # 推送消息
        self.message_pusher.push(message)

        # 记录日志
        self.log_manager.write_log('realtime', {
            'msg_type': f'custom_{indicator}',
            'contract_code': signal.get('contract', ''),
            'signal_item': indicator,
            'status': 'success',
            'detail': f"任务ID: {signal.get('task_id', '')}"
        })

    # ==================== 定时任务 ====================

    def _send_morning_report(self):
        """发送早盘报告"""
        try:
            print(f"[{datetime.now()}] 开始生成早盘报告...")

            # 生成报告数据
            data = self.daily_report.generate_morning_report()

            # 生成消息
            message = MessageTemplates.morning_report(data)

            # 推送
            self.message_pusher.push(message)

            # 记录日志
            self.log_manager.write_log('daily', {
                'msg_type': 'morning_report',
                'status': 'success',
                'detail': f"涨:{data.get('up_count', 0)} 跌:{data.get('down_count', 0)}"
            })

            print(f"[{datetime.now()}] 早盘报告发送完成")

        except Exception as e:
            print(f"[{datetime.now()}] 早盘报告生成失败: {e}")
            self.log_manager.write_log('daily', {
                'msg_type': 'morning_report',
                'status': 'failed',
                'detail': str(e)
            })

    def _send_closing_report(self):
        """发送收盘报告"""
        try:
            print(f"[{datetime.now()}] 开始生成收盘报告...")

            data = self.daily_report.generate_closing_report()
            message = MessageTemplates.morning_report(data)  # 使用相同模板
            message['msg_title'] = message['msg_title'].replace('早盘', '收盘')

            self.message_pusher.push(message)

            self.log_manager.write_log('daily', {
                'msg_type': 'closing_report',
                'status': 'success'
            })

            print(f"[{datetime.now()}] 收盘报告发送完成")

        except Exception as e:
            print(f"[{datetime.now()}] 收盘报告生成失败: {e}")

    def _send_weekly_report(self):
        """发送周度报告"""
        try:
            print(f"[{datetime.now()}] 开始生成周度报告...")

            data = self.weekly_report.generate_weekly_report()
            message = MessageTemplates.weekly_report(data)

            self.message_pusher.push(message)

            self.log_manager.write_log('weekly', {
                'msg_type': 'weekly_report',
                'status': 'success',
                'detail': f"超买:{len(data.get('overbought', []))} 超卖:{len(data.get('oversold', []))}"
            })

            print(f"[{datetime.now()}] 周度报告发送完成")

        except Exception as e:
            print(f"[{datetime.now()}] 周度报告生成失败: {e}")

    def _execute_crawler(self):
        """执行现货爬虫"""
        try:
            print(f"[{datetime.now()}] 开始执行现货爬虫...")

            prices = self.spot_crawler.execute()

            if prices:
                print(f"[{datetime.now()}] 现货爬虫执行成功，获取 {len(prices)} 个品种")
                self.log_manager.write_log('system', {
                    'msg_type': 'crawler_success',
                    'status': 'success',
                    'detail': f"获取 {len(prices)} 个品种"
                })
            else:
                print(f"[{datetime.now()}] 现货爬虫未获取到数据")

        except Exception as e:
            print(f"[{datetime.now()}] 现货爬虫执行失败: {e}")

    def _send_startup_notification(self):
        """发送启动通知"""
        content = f"""✅ 期货智能提醒系统启动成功

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏰ 启动时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
📊 监控品种: {len(self.realtime_monitor.watch_contracts)}个
📋 活跃任务: {self.task_manager.get_task_count()}个

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📅 定时任务:
• 早盘提醒: 每日 08:30
• 收盘复盘: 每日 15:05
• 周度报告: 周一 08:30
• 现货爬虫: 周一 08:25

🔔 实时监控:
• 共振信号: 自动检测 (≥3分触发)
• 自定义任务: 实时监控中

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 系统已就绪，祝您交易顺利！"""

        message = {
            'msg_type': 'system_startup',
            'msg_title': '✅ 系统启动成功',
            'msg_content': content,
            'remind_level': 'normal'
        }

        self.message_pusher.push(message)


def main():
    """主函数"""
    # 创建系统实例
    app = FuturesAlertHub()

    # 初始化
    if not app.initialize():
        print("系统初始化失败，退出")
        sys.exit(1)

    # 注册信号处理
    def signal_handler(sig, frame):
        print("\n收到退出信号...")
        app.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # 启动系统
    app.start()


if __name__ == "__main__":
    main()