# -*- coding: utf-8 -*-
"""
任务管理模块
负责自定义监控任务的管理
"""
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
from config.settings import Settings


class TaskManager:
    """任务管理器"""

    def __init__(self):
        self.config_file = Settings.CONFIG_DIR / "monitor_config.ini"
        self.tasks: Dict[str, Dict] = {}
        self._ensure_config_file()
        self.load_tasks()

    def _ensure_config_file(self):
        """确保配置文件存在"""
        Settings.init_dirs()
        if not self.config_file.exists():
            self.config_file.write_text("# 监控任务配置文件\n", encoding='utf-8')

    def load_tasks(self):
        """从文件加载任务"""
        self.tasks = {}

        if not self.config_file.exists():
            return

        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue

                    parts = line.split('|')
                    if len(parts) >= 8:
                        task_id = parts[0]
                        self.tasks[task_id] = {
                            'task_id': task_id,
                            'contract': parts[1],
                            'indicator': parts[2],
                            'direction': parts[3],
                            'threshold': float(parts[4]) if parts[4] != '/' else None,
                            'period': parts[5],
                            'status': int(parts[6]),
                            'create_time': parts[7],
                        }
                        if len(parts) > 8:
                            extra = parts[8]
                            if 'ma_period=' in extra:
                                self.tasks[task_id]['ma_period'] = int(extra.split('=')[1])
        except Exception as e:
            print(f"加载任务配置失败: {e}")

    def save_tasks(self):
        """保存任务到文件"""
        try:
            lines = ["# 监控任务配置文件\n"]
            lines.append("# 格式：任务ID|合约代码|监控指标|判断方向|阈值|周期|任务状态|创建时间|额外参数\n")

            for task_id, task in self.tasks.items():
                threshold_str = str(task.get('threshold', '/')) if task.get('threshold') is not None else '/'
                extra = f"ma_period={task.get('ma_period', 20)}" if task.get('indicator') == 'ma' else ''

                line = f"{task['task_id']}|{task['contract']}|{task['indicator']}|{task['direction']}|{threshold_str}|{task['period']}|{task['status']}|{task['create_time']}|{extra}\n"
                lines.append(line)

            with open(self.config_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)

        except Exception as e:
            print(f"保存任务配置失败: {e}")

    def add_task(self, contract: str, indicator: str, direction: str, 
                 threshold: Optional[float] = None, period: str = "1分钟",
                 contract_name: str = "", **kwargs) -> Optional[Dict]:
        """
        添加监控任务

        Args:
            contract: 合约代码
            indicator: 监控指标
            direction: 判断方向
            threshold: 阈值
            period: 监控周期
            contract_name: 合约名称

        Returns:
            任务字典，或None（失败/超限）
        """
        active_tasks = [t for t in self.tasks.values() if t['status'] == 0]
        if len(active_tasks) >= Settings.MAX_CUSTOM_TASKS:
            return None

        task_id = str(uuid.uuid4())[:8]

        task = {
            'task_id': task_id,
            'contract': contract,
            'contract_name': contract_name,
            'indicator': indicator,
            'direction': direction,
            'threshold': threshold,
            'period': period,
            'status': 0,
            'create_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        task.update(kwargs)

        self.tasks[task_id] = task
        self.save_tasks()

        return task

    def cancel_task(self, task_id: str) -> Optional[Dict]:
        """取消任务"""
        if task_id in self.tasks:
            self.tasks[task_id]['status'] = 2
            self.save_tasks()
            return self.tasks[task_id]
        return None

    def complete_task(self, task_id: str) -> Optional[Dict]:
        """完成任务（触发后）"""
        if task_id in self.tasks:
            self.tasks[task_id]['status'] = 1
            self.save_tasks()
            return self.tasks[task_id]
        return None

    def get_active_tasks(self) -> List[Dict]:
        """获取所有活跃任务"""
        return [t for t in self.tasks.values() if t['status'] == 0]

    def get_all_tasks(self) -> List[Dict]:
        """获取所有任务"""
        return list(self.tasks.values())

    def get_task(self, task_id: str) -> Optional[Dict]:
        """获取指定任务"""
        return self.tasks.get(task_id)

    def get_task_count(self) -> int:
        """获取活跃任务数量"""
        return len([t for t in self.tasks.values() if t['status'] == 0])

    def clear_all_tasks(self) -> int:
        """清空所有任务"""
        count = len([t for t in self.tasks.values() if t['status'] == 0])
        for task_id in self.tasks:
            if self.tasks[task_id]['status'] == 0:
                self.tasks[task_id]['status'] = 2
        self.save_tasks()
        return count

    def find_task_by_contract(self, contract: str) -> List[Dict]:
        """根据合约查找任务"""
        return [t for t in self.tasks.values() 
                if t['contract'] == contract and t['status'] == 0]