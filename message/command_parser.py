# -*- coding: utf-8 -*-
"""
指令解析模块
负责解析用户通过飞书发送的指令
"""
from typing import Dict, Tuple, Optional
from monitor.custom_monitor import CustomMonitor
from monitor.task_manager import TaskManager


class CommandParser:
    """指令解析器"""

    def __init__(self, task_manager: TaskManager):
        self.task_manager = task_manager
        self.custom_monitor = CustomMonitor(task_manager)

    def parse(self, command: str) -> Tuple[str, Dict, Optional[str]]:
        """解析用户指令"""
        if not command or not command.strip():
            return 'unknown', {}, None

        result, error = self.custom_monitor.parse_command(command)

        if error:
            return 'error', {'error': error}, error

        if result:
            action = result.get('action', 'unknown')
            return action, result, None

        return 'unknown', {}, None

    def execute(self, action: str, params: Dict) -> Tuple[bool, Dict, Optional[str]]:
        """执行指令"""
        if action == 'help':
            return True, {'action': 'help'}, None

        elif action == 'list_tasks':
            tasks = self.task_manager.get_active_tasks()
            return True, {'action': 'list_tasks', 'tasks': tasks}, None

        elif action == 'clear_all':
            count = self.task_manager.clear_all_tasks()
            return True, {'action': 'clear_all', 'count': count}, None

        elif action == 'cancel':
            if 'task_id' in params:
                task = self.task_manager.cancel_task(params['task_id'])
                if task:
                    remaining = self.task_manager.get_task_count()
                    return True, {'action': 'cancel', 'task': task, 'remaining': remaining}, None
                return False, {}, f"未找到任务ID: {params['task_id']}"

            elif 'contract' in params:
                tasks = self.task_manager.find_task_by_contract(params['contract'])
                if tasks:
                    for t in tasks:
                        self.task_manager.cancel_task(t['task_id'])
                    remaining = self.task_manager.get_task_count()
                    return True, {'action': 'cancel', 'tasks': tasks, 'remaining': remaining}, None
                return False, {}, "未找到该品种的监控任务"

        elif action == 'monitor':
            task, error = self.custom_monitor.create_task(params)
            if error:
                return False, {}, error
            task_count = self.task_manager.get_task_count()
            return True, {'action': 'create', 'task': task, 'task_count': task_count}, None

        return False, {}, "无法识别的指令"