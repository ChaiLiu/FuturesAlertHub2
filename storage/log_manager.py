# -*- coding: utf-8 -*-
"""
日志管理模块
负责系统日志的记录和管理
"""
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional, Dict
from config.settings import Settings


class LogManager:
    """日志管理器"""

    def __init__(self):
        Settings.init_dirs()
        self.log_dir = Settings.LOG_DIR

    def _get_log_file(self, log_type: str, date: Optional[datetime] = None) -> Path:
        """获取日志文件路径"""
        if date is None:
            date = datetime.now()

        date_str = date.strftime("%Y-%m-%d")

        if log_type == 'daily':
            return self.log_dir / f"daily_log_{date_str}.log"
        elif log_type == 'weekly':
            return self.log_dir / f"weekly_log_{date_str}.log"
        elif log_type == 'realtime':
            return self.log_dir / f"real_time_log_{date_str}.log"
        elif log_type == 'system':
            return self.log_dir / f"system_log_{date_str}.log"
        else:
            return self.log_dir / f"{log_type}_log_{date_str}.log"

    def write_log(self, log_type: str, content: Dict):
        """写入日志"""
        try:
            log_file = self._get_log_file(log_type)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_line = f"{timestamp}|{content.get('msg_type', 'unknown')}|"
            log_line += f"{content.get('contract_code', '')}|"
            log_line += f"{content.get('signal_item', '')}|"
            log_line += f"{content.get('status', 'success')}|"
            log_line += f"{content.get('detail', '')}\n"

            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_line)

        except Exception as e:
            print(f"写入日志失败: {e}")

    def read_logs(self, log_type: str, date: Optional[datetime] = None, 
                  contract: Optional[str] = None, limit: int = 100) -> List[Dict]:
        """读取日志"""
        try:
            log_file = self._get_log_file(log_type, date)

            if not log_file.exists():
                return []

            logs = []
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) >= 5:
                        log_entry = {
                            'timestamp': parts[0],
                            'msg_type': parts[1],
                            'contract_code': parts[2],
                            'signal_item': parts[3],
                            'status': parts[4],
                            'detail': parts[5] if len(parts) > 5 else '',
                        }

                        if contract and contract not in log_entry['contract_code']:
                            continue

                        logs.append(log_entry)

            return logs[-limit:]

        except Exception as e:
            print(f"读取日志失败: {e}")
            return []

    def read_logs_range(self, log_type: str, start_date: datetime, 
                       end_date: datetime, contract: Optional[str] = None) -> List[Dict]:
        """读取日期范围内的日志"""
        all_logs = []
        current_date = start_date

        while current_date <= end_date:
            logs = self.read_logs(log_type, current_date, contract)
            all_logs.extend(logs)
            current_date += timedelta(days=1)

        return all_logs

    def cleanup_old_logs(self):
        """清理过期日志（保留90天）"""
        try:
            cutoff_date = datetime.now() - timedelta(days=Settings.LOG_RETENTION_DAYS)

            for log_file in self.log_dir.glob("*.log"):
                try:
                    date_str = log_file.stem.split('_')[-1]
                    file_date = datetime.strptime(date_str, "%Y-%m-%d")

                    if file_date < cutoff_date:
                        log_file.unlink()
                        print(f"已删除过期日志: {log_file.name}")

                except (ValueError, IndexError):
                    continue

        except Exception as e:
            print(f"清理日志失败: {e}")

    def get_today_summary(self, log_type: str) -> Dict:
        """获取今日日志摘要"""
        logs = self.read_logs(log_type)

        summary = {
            'total': len(logs),
            'success': len([l for l in logs if l.get('status') == 'success']),
            'failed': len([l for l in logs if l.get('status') == 'failed']),
            'types': {},
        }

        for log in logs:
            msg_type = log.get('msg_type', 'unknown')
            summary['types'][msg_type] = summary['types'].get(msg_type, 0) + 1

        return summary