# -*- coding: utf-8 -*-
"""
文件管理模块
负责缓存文件和数据文件的管理
"""
import json
import pickle
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
from config.settings import Settings


class FileManager:
    """文件管理器"""

    def __init__(self):
        Settings.init_dirs()
        self.cache_dir = Settings.CACHE_DIR
        self.config_dir = Settings.CONFIG_DIR

    def save_cache(self, key: str, data: Any, expires_hours: int = 24):
        """保存缓存数据"""
        try:
            cache_file = self.cache_dir / f"{key}.cache"

            cache_data = {
                'data': data,
                'created_at': datetime.now().isoformat(),
                'expires_at': (datetime.now().timestamp() + expires_hours * 3600),
            }

            with open(cache_file, 'wb') as f:
                pickle.dump(cache_data, f)

        except Exception as e:
            print(f"保存缓存失败 {key}: {e}")

    def load_cache(self, key: str) -> Optional[Any]:
        """加载缓存数据"""
        try:
            cache_file = self.cache_dir / f"{key}.cache"

            if not cache_file.exists():
                return None

            with open(cache_file, 'rb') as f:
                cache_data = pickle.load(f)

            if datetime.now().timestamp() > cache_data.get('expires_at', 0):
                cache_file.unlink()
                return None

            return cache_data.get('data')

        except Exception as e:
            print(f"加载缓存失败 {key}: {e}")
            return None

    def delete_cache(self, key: str):
        """删除缓存"""
        try:
            cache_file = self.cache_dir / f"{key}.cache"
            if cache_file.exists():
                cache_file.unlink()
        except Exception as e:
            print(f"删除缓存失败 {key}: {e}")

    def clear_expired_cache(self):
        """清理过期缓存"""
        try:
            for cache_file in self.cache_dir.glob("*.cache"):
                try:
                    with open(cache_file, 'rb') as f:
                        cache_data = pickle.load(f)

                    if datetime.now().timestamp() > cache_data.get('expires_at', 0):
                        cache_file.unlink()
                        print(f"已清理过期缓存: {cache_file.name}")

                except:
                    continue

        except Exception as e:
            print(f"清理缓存失败: {e}")

    def save_json(self, filename: str, data: Dict):
        """保存JSON文件"""
        try:
            file_path = self.config_dir / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存JSON失败 {filename}: {e}")

    def load_json(self, filename: str) -> Optional[Dict]:
        """加载JSON文件"""
        try:
            file_path = self.config_dir / filename
            if not file_path.exists():
                return None
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载JSON失败 {filename}: {e}")
            return None

    def save_spot_prices(self, prices: Dict[str, float]):
        """保存现货价格数据"""
        data = {
            'prices': prices,
            'update_time': datetime.now().isoformat(),
        }
        self.save_json('spot_prices.json', data)

    def load_spot_prices(self) -> Dict[str, float]:
        """加载现货价格数据"""
        data = self.load_json('spot_prices.json')
        if data:
            return data.get('prices', {})
        return {}

    def get_spot_update_time(self) -> Optional[str]:
        """获取现货数据更新时间"""
        data = self.load_json('spot_prices.json')
        if data:
            return data.get('update_time')
        return None