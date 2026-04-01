# -*- coding: utf-8 -*-
"""
配置管理模块
负责系统配置的管理
"""
import json
from pathlib import Path
from typing import Any, Dict, Optional
from config.settings import Settings


class ConfigManager:
    """配置管理器"""

    def __init__(self):
        Settings.init_dirs()
        self.config_file = Settings.CONFIG_DIR / "system_config.json"
        self._config: Dict = {}
        self.load()

    def load(self):
        """加载配置"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
            else:
                self._config = self._default_config()
                self.save()
        except Exception as e:
            print(f"加载配置失败: {e}")
            self._config = self._default_config()

    def save(self):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            'resonance_enabled': True,
            'custom_monitor_enabled': True,
            'daily_report_enabled': True,
            'weekly_report_enabled': True,
            'push_enabled': True,
            'watch_contracts': [],
            'last_run_time': None,
        }

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self._config.get(key, default)

    def set(self, key: str, value: Any):
        """设置配置项"""
        self._config[key] = value
        self.save()

    def get_watch_contracts(self) -> list:
        """获取监控合约列表"""
        return self._config.get('watch_contracts', [])

    def set_watch_contracts(self, contracts: list):
        """设置监控合约列表"""
        self._config['watch_contracts'] = contracts
        self.save()

    def is_resonance_enabled(self) -> bool:
        """是否启用共振信号检测"""
        return self._config.get('resonance_enabled', True)

    def is_push_enabled(self) -> bool:
        """是否启用消息推送"""
        return self._config.get('push_enabled', True)