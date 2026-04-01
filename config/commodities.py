# -*- coding: utf-8 -*-
"""
期货品种配置模块
包含所有期货品种的基础信息和TqSdk代码映射
"""

class CommodityConfig:
    """期货品种配置类"""

    # 品种信息字典: {品种代码: (中文名, 交易所, TqSdk代码前缀, 分类)}
    COMMODITIES = {
        # ==================== 上海期货交易所 SHFE ====================
        "rb": ("螺纹钢", "SHFE", "KQ.m@SHFE.rb", "黑色系"),
        "hc": ("热卷", "SHFE", "KQ.m@SHFE.hc", "黑色系"),
        "wr": ("线材", "SHFE", "KQ.m@SHFE.wr", "黑色系"),
        "cu": ("沪铜", "SHFE", "KQ.m@SHFE.cu", "有色金属"),
        "al": ("沪铝", "SHFE", "KQ.m@SHFE.al", "有色金属"),
        "zn": ("沪锌", "SHFE", "KQ.m@SHFE.zn", "有色金属"),
        "pb": ("沪铅", "SHFE", "KQ.m@SHFE.pb", "有色金属"),
        "ni": ("沪镍", "SHFE", "KQ.m@SHFE.ni", "有色金属"),
        "sn": ("沪锡", "SHFE", "KQ.m@SHFE.sn", "有色金属"),
        "ss": ("不锈钢", "SHFE", "KQ.m@SHFE.ss", "有色金属"),
        "ao": ("氧化铝", "SHFE", "KQ.m@SHFE.ao", "有色金属"),
        "au": ("黄金", "SHFE", "KQ.m@SHFE.au", "贵金属"),
        "ag": ("白银", "SHFE", "KQ.m@SHFE.ag", "贵金属"),
        "ru": ("天然橡胶", "SHFE", "KQ.m@SHFE.ru", "化工类"),
        "bu": ("沥青", "SHFE", "KQ.m@SHFE.bu", "能源类"),
        "fu": ("燃油", "SHFE", "KQ.m@SHFE.fu", "能源类"),
        "sp": ("纸浆", "SHFE", "KQ.m@SHFE.sp", "化工类"),
        "br": ("丁二烯橡胶", "SHFE", "KQ.m@SHFE.br", "化工类"),

        # ==================== 大连商品交易所 DCE ====================
        "i": ("铁矿石", "DCE", "KQ.m@DCE.i", "黑色系"),
        "j": ("焦炭", "DCE", "KQ.m@DCE.j", "黑色系"),
        "jm": ("焦煤", "DCE", "KQ.m@DCE.jm", "黑色系"),
        "m": ("豆粕", "DCE", "KQ.m@DCE.m", "油脂油料"),
        "y": ("豆油", "DCE", "KQ.m@DCE.y", "油脂油料"),
        "p": ("棕榈油", "DCE", "KQ.m@DCE.p", "油脂油料"),
        "c": ("玉米", "DCE", "KQ.m@DCE.c", "农产品"),
        "cs": ("玉米淀粉", "DCE", "KQ.m@DCE.cs", "农产品"),
        "a": ("豆一", "DCE", "KQ.m@DCE.a", "农产品"),
        "b": ("豆二", "DCE", "KQ.m@DCE.b", "农产品"),
        "jd": ("鸡蛋", "DCE", "KQ.m@DCE.jd", "农产品"),
        "lh": ("生猪", "DCE", "KQ.m@DCE.lh", "农产品"),
        "rr": ("粳米", "DCE", "KQ.m@DCE.rr", "农产品"),
        "l": ("塑料", "DCE", "KQ.m@DCE.l", "化工类"),
        "v": ("PVC", "DCE", "KQ.m@DCE.v", "化工类"),
        "pp": ("聚丙烯", "DCE", "KQ.m@DCE.pp", "化工类"),
        "eg": ("乙二醇", "DCE", "KQ.m@DCE.eg", "化工类"),
        "eb": ("苯乙烯", "DCE", "KQ.m@DCE.eb", "化工类"),
        "pg": ("LPG", "DCE", "KQ.m@DCE.pg", "能源类"),

        # ==================== 郑州商品交易所 CZCE ====================
        "SR": ("白糖", "CZCE", "KQ.m@CZCE.SR", "农产品"),
        "CF": ("棉花", "CZCE", "KQ.m@CZCE.CF", "农产品"),
        "TA": ("PTA", "CZCE", "KQ.m@CZCE.TA", "化工类"),
        "MA": ("甲醇", "CZCE", "KQ.m@CZCE.MA", "化工类"),
        "FG": ("玻璃", "CZCE", "KQ.m@CZCE.FG", "化工类"),
        "SA": ("纯碱", "CZCE", "KQ.m@CZCE.SA", "化工类"),
        "UR": ("尿素", "CZCE", "KQ.m@CZCE.UR", "化工类"),
        "AP": ("苹果", "CZCE", "KQ.m@CZCE.AP", "农产品"),
        "CJ": ("红枣", "CZCE", "KQ.m@CZCE.CJ", "农产品"),
        "PK": ("花生", "CZCE", "KQ.m@CZCE.PK", "油脂油料"),
        "OI": ("菜籽油", "CZCE", "KQ.m@CZCE.OI", "油脂油料"),
        "RM": ("菜粕", "CZCE", "KQ.m@CZCE.RM", "油脂油料"),
        "SM": ("锰硅", "CZCE", "KQ.m@CZCE.SM", "有色金属"),
        "SF": ("硅铁", "CZCE", "KQ.m@CZCE.SF", "有色金属"),
        "PF": ("短纤", "CZCE", "KQ.m@CZCE.PF", "化工类"),
        "SH": ("烧碱", "CZCE", "KQ.m@CZCE.SH", "化工类"),
        "PX": ("对二甲苯", "CZCE", "KQ.m@CZCE.PX", "化工类"),

        # ==================== 上海国际能源交易中心 INE ====================
        "sc": ("原油", "INE", "KQ.m@INE.sc", "能源类"),
        "nr": ("20号胶", "INE", "KQ.m@INE.nr", "化工类"),
        "lu": ("低硫燃油", "INE", "KQ.m@INE.lu", "能源类"),
        "bc": ("国际铜", "INE", "KQ.m@INE.bc", "有色金属"),
        "ec": ("集运指数", "INE", "KQ.m@INE.ec", "特殊指数"),

        # ==================== 广州期货交易所 GFEX ====================
        "si": ("工业硅", "GFEX", "KQ.m@GFEX.si", "有色金属"),
        "lc": ("碳酸锂", "GFEX", "KQ.m@GFEX.lc", "有色金属"),

        # ==================== 中国金融期货交易所 CFFEX ====================
        "IF": ("沪深300", "CFFEX", "KQ.m@CFFEX.IF", "金融期货"),
        "IC": ("中证500", "CFFEX", "KQ.m@CFFEX.IC", "金融期货"),
        "IH": ("上证50", "CFFEX", "KQ.m@CFFEX.IH", "金融期货"),
        "IM": ("中证1000", "CFFEX", "KQ.m@CFFEX.IM", "金融期货"),
        "T": ("10年国债", "CFFEX", "KQ.m@CFFEX.T", "金融期货"),
        "TF": ("5年国债", "CFFEX", "KQ.m@CFFEX.TF", "金融期货"),
        "TS": ("2年国债", "CFFEX", "KQ.m@CFFEX.TS", "金融期货"),
        "TL": ("30年国债", "CFFEX", "KQ.m@CFFEX.TL", "金融期货"),
    }

    # 品种名称到代码的反向映射
    NAME_TO_CODE = {}

    # 品种分类映射
    CATEGORIES = {
        "黑色系": [],
        "有色金属": [],
        "贵金属": [],
        "能源类": [],
        "化工类": [],
        "农产品": [],
        "油脂油料": [],
        "金融期货": [],
        "特殊指数": [],
    }

    @classmethod
    def init(cls):
        """初始化品种配置"""
        for code, (name, exchange, tqsdk_code, category) in cls.COMMODITIES.items():
            cls.NAME_TO_CODE[name] = code
            cls.NAME_TO_CODE[name.lower()] = code
            if category in cls.CATEGORIES:
                cls.CATEGORIES[category].append(code)

        # 添加常用别名
        cls.NAME_TO_CODE["螺纹"] = "rb"
        cls.NAME_TO_CODE["铁矿"] = "i"
        cls.NAME_TO_CODE["焦碳"] = "j"
        cls.NAME_TO_CODE["PTA"] = "TA"
        cls.NAME_TO_CODE["pta"] = "TA"
        cls.NAME_TO_CODE["甲醇"] = "MA"
        cls.NAME_TO_CODE["纯碱"] = "SA"
        cls.NAME_TO_CODE["玻璃"] = "FG"
        cls.NAME_TO_CODE["白糖"] = "SR"
        cls.NAME_TO_CODE["棉花"] = "CF"
        cls.NAME_TO_CODE["豆粕"] = "m"
        cls.NAME_TO_CODE["豆油"] = "y"
        cls.NAME_TO_CODE["棕榈"] = "p"
        cls.NAME_TO_CODE["棕榈油"] = "p"
        cls.NAME_TO_CODE["玉米"] = "c"
        cls.NAME_TO_CODE["鸡蛋"] = "jd"
        cls.NAME_TO_CODE["生猪"] = "lh"
        cls.NAME_TO_CODE["原油"] = "sc"

    @classmethod
    def get_code(cls, name_or_code: str) -> str:
        """根据名称或代码获取标准品种代码"""
        if name_or_code in cls.COMMODITIES:
            return name_or_code
        return cls.NAME_TO_CODE.get(name_or_code, None)

    @classmethod
    def get_name(cls, code: str) -> str:
        """根据代码获取品种名称"""
        if code in cls.COMMODITIES:
            return cls.COMMODITIES[code][0]
        return code

    @classmethod
    def get_exchange(cls, code: str) -> str:
        """根据代码获取交易所"""
        if code in cls.COMMODITIES:
            return cls.COMMODITIES[code][1]
        return None

    @classmethod
    def get_tqsdk_code(cls, code: str) -> str:
        """根据代码获取TqSdk主力合约代码"""
        if code in cls.COMMODITIES:
            return cls.COMMODITIES[code][2]
        return None

    @classmethod
    def get_category(cls, code: str) -> str:
        """根据代码获取品种分类"""
        if code in cls.COMMODITIES:
            return cls.COMMODITIES[code][3]
        return None

    @classmethod
    def get_all_codes(cls) -> list:
        """获取所有品种代码"""
        return list(cls.COMMODITIES.keys())

    @classmethod
    def get_codes_by_category(cls, category: str) -> list:
        """获取指定分类的所有品种代码"""
        return cls.CATEGORIES.get(category, [])


# 初始化
CommodityConfig.init()