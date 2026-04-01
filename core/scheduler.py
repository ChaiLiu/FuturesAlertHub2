# -*- coding: utf-8 -*-
"""
定时调度模块
负责定时任务的调度和执行
"""
import schedule
import time
import threading
from datetime import datetime
from typing import Callable, Dict, List, Optional
from config.settings import Settings


class TaskScheduler:
    """任务调度器"""

    def __init__(self):
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.tasks: Dict[str, Callable] = {}

    def add_daily_task(self, time_str: str, task_name: str, task_func: Callable):
        """
        添加每日定时任务

        Args:
            time_str: 执行时间（格式：HH:MM）
            task_name: 任务名称
            task_func: 任务函数
        """
        schedule.every().day.at(time_str).do(task_func).tag(task_name)
        self.tasks[task_name] = task_func
        print(f"已添加每日任务: {task_name} @ {time_str}")

    def add_weekly_task(self, weekday: int, time_str: str, task_name: str, task_func: Callable):
        """
        添加每周定时任务

        Args:
            weekday: 星期几（0=周一, 6=周日）
            time_str: 执行时间（格式：HH:MM）
            task_name: 任务名称
            task_func: 任务函数
        """
        weekday_map = {
            0: schedule.every().monday,
            1: schedule.every().tuesday,
            2: schedule.every().wednesday,
            3: schedule.every().thursday,
            4: schedule.every().friday,
            5: schedule.every().saturday,
            6: schedule.every().sunday,
        }

        if weekday in weekday_map:
            weekday_map[weekday].at(time_str).do(task_func).tag(task_name)
            self.tasks[task_name] = task_func
            print(f"已添加每周任务: {task_name} @ 周{weekday+1} {time_str}")

    def add_interval_task(self, interval_seconds: int, task_name: str, task_func: Callable):
        """
        添加间隔执行任务

        Args:
            interval_seconds: 间隔秒数
            task_name: 任务名称
            task_func: 任务函数
        """
        schedule.every(interval_seconds).seconds.do(task_func).tag(task_name)
        self.tasks[task_name] = task_func
        print(f"已添加间隔任务: {task_name} @ 每{interval_seconds}秒")

    def remove_task(self, task_name: str):
        """移除任务"""
        schedule.clear(task_name)
        if task_name in self.tasks:
            del self.tasks[task_name]
        print(f"已移除任务: {task_name}")

    def start(self):
        """启动调度器"""
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        print(f"[{datetime.now()}] 任务调度器已启动")

    def stop(self):
        """停止调度器"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        print(f"[{datetime.now()}] 任务调度器已停止")

    def _run(self):
        """运行调度循环"""
        while self.running:
            schedule.run_pending()
            time.sleep(1)

    def run_task_now(self, task_name: str):
        """立即执行指定任务"""
        if task_name in self.tasks:
            try:
                self.tasks[task_name]()
            except Exception as e:
                print(f"执行任务 {task_name} 失败: {e}")

    def get_next_run_time(self, task_name: str) -> Optional[datetime]:
        """获取任务下次执行时间"""
        jobs = schedule.get_jobs(task_name)
        if jobs:
            return jobs[0].next_run
        return None

    def setup_default_tasks(self, 
                           morning_report_func: Callable,
                           closing_report_func: Callable,
                           weekly_report_func: Callable,
                           crawler_func: Callable):
        """
        设置默认定时任务

        Args:
            morning_report_func: 早盘报告函数
            closing_report_func: 收盘报告函数
            weekly_report_func: 周度报告函数
            crawler_func: 爬虫函数
        """
        # 早盘提醒 - 工作日 08:30
        for weekday in range(5):  # 周一到周五
            weekday_map = {
                0: schedule.every().monday,
                1: schedule.every().tuesday,
                2: schedule.every().wednesday,
                3: schedule.every().thursday,
                4: schedule.every().friday,
            }
            weekday_map[weekday].at(Settings.MORNING_REPORT_TIME).do(
                morning_report_func
            ).tag(f"morning_report_{weekday}")

        # 收盘复盘 - 工作日 15:05
        for weekday in range(5):
            weekday_map = {
                0: schedule.every().monday,
                1: schedule.every().tuesday,
                2: schedule.every().wednesday,
                3: schedule.every().thursday,
                4: schedule.every().friday,
            }
            weekday_map[weekday].at(Settings.CLOSING_REPORT_TIME).do(
                closing_report_func
            ).tag(f"closing_report_{weekday}")

        # 周度报告 - 周一 08:30（与早盘合并）
        schedule.every().monday.at(Settings.MORNING_REPORT_TIME).do(
            weekly_report_func
        ).tag("weekly_report")

        # 现货爬虫 - 周一 08:25
        schedule.every().monday.at(Settings.WEEKLY_CRAWLER_TIME).do(
            crawler_func
        ).tag("spot_crawler")

        print("已设置默认定时任务:")
        print(f"  - 早盘提醒: 周一至周五 {Settings.MORNING_REPORT_TIME}")
        print(f"  - 收盘复盘: 周一至周五 {Settings.CLOSING_REPORT_TIME}")
        print(f"  - 周度报告: 周一 {Settings.MORNING_REPORT_TIME}")
        print(f"  - 现货爬虫: 周一 {Settings.WEEKLY_CRAWLER_TIME}")