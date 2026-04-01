# -*- coding: utf-8 -*-
"""
合约规则配置模块
包含主力合约计算逻辑
"""
from datetime import datetime


class ContractConfig:
    """合约配置类"""

    # 逐月轮换品种（当月+1）
    MONTH_PLUS_1 = {
        "cu", "al", "zn", "pb", "ni", "sn", "fu", "ss", "ao", "ad", "sp", "pt", "pd",
        "sc", "lu", "nr", "bc", "pg", "si", "lc", "ps"
    }

    # 1-5-9周期品种
    CYCLE_159 = {
        "wr", "ru", "bu", "eb", "eg", "a", "b", "m", "y", "p", "c", "cs", "j", "jm",
        "i", "l", "v", "pp", "jd", "rr", "CF", "SR", "TA", "MA", "FG",
        "SA", "RM", "OI", "CJ", "SF", "SM", "SH", "PF", "PX"
    }

    # 1-5-10周期品种
    CYCLE_1510 = {"rb", "hc", "AP"}

    # 6/12双月周期品种
    CYCLE_612 = {"au", "ag"}

    # 金融期货（当月/下月/季月）
    FINANCIAL = {"IF", "IC", "IH", "IM", "T", "TF", "TS", "TL"}

    @classmethod
    def get_main_contract(cls, symbol: str) -> str:
        """
        根据品种代码计算主力合约

        Args:
            symbol: 品种代码（如 cu、rb、SR）

        Returns:
            主力合约代码（如 cu2604、rb2605）
        """
        now = datetime.now()
        current_year = now.year
        current_month = now.month

        symbol_lower = symbol.lower()
        symbol_upper = symbol.upper()

        # 规则1：当月+1（逐月轮换）
        if symbol_lower in cls.MONTH_PLUS_1:
            main_month = current_month + 1
            main_year = current_year
            if main_month > 12:
                main_month = 1
                main_year += 1

        # 规则2：1-5-9固定周期
        elif symbol_lower in cls.CYCLE_159 or symbol_upper in cls.CYCLE_159:
            if current_month < 4:
                main_month = 5
                main_year = current_year
            elif current_month < 9:
                main_month = 9
                main_year = current_year
            else:
                main_month = 1
                main_year = current_year + 1

        # 规则3：1-5-10固定周期
        elif symbol_lower in cls.CYCLE_1510 or symbol_upper in cls.CYCLE_1510:
            if current_month < 4:
                main_month = 5
                main_year = current_year
            elif current_month < 9:
                main_month = 10
                main_year = current_year
            else:
                main_month = 1
                main_year = current_year + 1

        # 规则4：6/12双月周期
        elif symbol_lower in cls.CYCLE_612:
            if current_month < 11:
                main_month = 6
            else:
                main_month = 12
            main_year = current_year

        # 规则5：金融期货（当月合约）
        elif symbol_upper in cls.FINANCIAL:
            main_month = current_month
            main_year = current_year

        # 默认：当月
        else:
            main_month = current_month
            main_year = current_year

        # 拼接合约代码
        year_suffix = str(main_year)[-2:]
        month_suffix = f"{main_month:02d}"

        # 保持原始大小写
        if symbol.isupper():
            return f"{symbol}{year_suffix}{month_suffix}"
        else:
            return f"{symbol}{year_suffix}{month_suffix}"

    @classmethod
    def get_specific_contract(cls, symbol: str, exchange: str) -> str:
        """
        获取具体合约的完整TqSdk代码

        Args:
            symbol: 品种代码
            exchange:交易所代码

        Returns:
            完整合约代码（如 SHFE.rb2605）
        """
        main_contract = cls.get_main_contract(symbol)
        return f"{exchange}.{main_contract}"

    @classmethod
    def parse_contract_code(cls, contract_code: str) -> dict:
        """
        解析合约代码

        Args:
            contract_code: 合约代码（如 SHFE.rb2605 或 KQ.m@SHFE.rb）

        Returns:
            解析结果字典
        """
        result = {
            "is_main": False,
            "exchange": None,
            "symbol": None,
            "month": None,
            "full_code": contract_code
        }

        if contract_code.startswith("KQ.m@"):
            # 主力合约格式
            result["is_main"] = True
            parts = contract_code.replace("KQ.m@", "").split(".")
            if len(parts) == 2:
                result["exchange"] = parts[0]
                result["symbol"] = parts[1]
        else:
            # 具体合约格式
            parts = contract_code.split(".")
            if len(parts) == 2:
                result["exchange"] = parts[0]
                # 提取品种代码和月份
                contract = parts[1]
                # 查找数字开始的位置
                for i, char in enumerate(contract):
                    if char.isdigit():
                        result["symbol"] = contract[:i]
                        result["month"] = contract[i:]
                        break

        return result