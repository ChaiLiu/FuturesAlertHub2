# -*- coding: utf-8 -*-
"""
现货价格爬虫模块
仅周一8:25执行一次
"""
import time
import requests
from datetime import datetime
from typing import Dict, Optional
from bs4 import BeautifulSoup

from config.commodities import CommodityConfig
from storage.file_manager import FileManager


class SpotCrawler:
    """现货价格爬虫"""

    # 目标网站URL（预留配置）
    SPOT_WEBSITE_URL = "https://www.100ppi.com/sf/"  # 示例URL，需替换为实际网站

    # 请求头（伪装正常浏览器）
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    }

    # 请求延时（秒）
    REQUEST_DELAY = 3

    def __init__(self):
        self.file_manager = FileManager()
        self._executed_today = False

    def can_execute(self) -> bool:
        """检查是否可以执行爬虫"""
        now = datetime.now()

        # 仅周一可执行
        if now.weekday() != 0:
            return False

        # 每天只执行一次
        if self._executed_today:
            return False

        return True

    def execute(self) -> Dict[str, float]:
        """
        执行爬虫

        Returns:
            现货价格字典 {品种代码: 价格}
        """
        if not self.can_execute():
            print("当前不满足爬虫执行条件")
            return self.file_manager.load_spot_prices()

        print(f"[{datetime.now()}] 开始执行现货价格爬虫...")

        spot_prices = {}
        retry_count = 0
        max_retry = 3

        while retry_count < max_retry:
            try:
                # 发起请求
                response = requests.get(
                    self.SPOT_WEBSITE_URL,
                    headers=self.HEADERS,
                    timeout=30
                )
                response.raise_for_status()

                # 解析页面
                soup = BeautifulSoup(response.text, 'html.parser')

                # 提取价格数据（需要根据实际网站结构调整）
                spot_prices = self._parse_prices(soup)

                if spot_prices:
                    # 保存数据
                    self.file_manager.save_spot_prices(spot_prices)
                    self._executed_today = True
                    print(f"[{datetime.now()}] 爬虫执行成功，获取 {len(spot_prices)} 个品种价格")
                    return spot_prices

            except requests.exceptions.RequestException as e:
                print(f"[{datetime.now()}] 爬虫请求失败 ({retry_count+1}/{max_retry}): {e}")
                retry_count += 1
                time.sleep(self.REQUEST_DELAY)

            except Exception as e:
                print(f"[{datetime.now()}] 爬虫解析失败: {e}")
                break

        # 失败后使用历史数据
        print(f"[{datetime.now()}] 爬虫失败，使用历史数据")
        return self.file_manager.load_spot_prices()

    def _parse_prices(self, soup: BeautifulSoup) -> Dict[str, float]:
        """
        解析页面提取价格数据
        需要根据实际网站结构实现

        Args:
            soup: BeautifulSoup对象

        Returns:
            价格字典
        """
        prices = {}

        # 示例解析逻辑（需根据实际网站调整）
        try:
            # 查找价格表格
            table = soup.find('table', class_='spotprice')
            if not table:
                return prices

            rows = table.find_all('tr')
            for row in rows[1:]:  # 跳过表头
                cols = row.find_all('td')
                if len(cols) >= 2:
                    name = cols[0].get_text(strip=True)
                    price_text = cols[1].get_text(strip=True)

                    # 尝试匹配品种代码
                    code = CommodityConfig.get_code(name)
                    if code:
                        try:
                            price = float(price_text.replace(',', ''))
                            prices[code] = price
                        except ValueError:
                            continue

        except Exception as e:
            print(f"解析价格数据异常: {e}")

        return prices

    def get_last_update_time(self) -> Optional[str]:
        """获取上次更新时间"""
        return self.file_manager.get_spot_update_time()