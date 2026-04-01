# -*- coding: utf-8 -*-
"""
生成说明文档 Word 文件
"""
import os
from docx import Document
from docx.shared import Pt, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

# 完整的使用说明内容
content_data = {
    "title": "期货智能提醒系统 - 详细使用说明",

    "toc": """目录
1. 系统概述
2. 环境准备
3. 安装部署
4. 配置说明
5. 启动运行
6. 功能使用
7. 飞书指令大全
8. 日志与数据
9. 常见问题
10. 维护指南
附录一 支持的品种完整列表
附录二 品种分类汇总
附录三 品种别名对照表
附录四 主力合约换月规则速查""",

    "section1": """1. 系统概述

1.1 系统架构
┌─────────────────────────────────────────────────────────────┐
│ 飞书用户 │
│ 接收提醒、下发口语化监控指令 │
└───────────────────────────┬─────────────────────────────────┘
 │
┌───────────────────────────┼─────────────────────────────────┐
│ OpenClaw中枢 │
│ 消息中转、指令解析、接口对接 │
└───────────────────────────┬─────────────────────────────────┘
 │
┌───────────────────────────┼─────────────────────────────────┐
│ FuturesAlertHub2 │
│ TqSdk数据获取 → 指标计算 → 信号检测 → 消息推送 │
└─────────────────────────────────────────────────────────────┘

1.2 核心功能
功能模块 | 说明
---|---
日度报告 | 每日早盘(08:30)、收盘(15:05)自动推送市场分析
周度报告 | 每周一(08:30)推送超买超卖、乖离率、基差率分析
共振信号 | 实时检测多指标共振，≥3分自动触发提醒
自定义监控 | 支持价格、均线、MACD、RSI等多种指标监控
任务管理 | 创建、取消、查询监控任务

1.3 目录结构
D:\\Code\\MyPython\\FuturesAlertHub2\\
├── main.py                 # 主程序入口
├── requirements.txt        # Python依赖
├── README.md              # 说明文档
│
├── config/                # 配置模块
│   ├── settings.py        # 系统配置（账号、时间、参数）
│   ├── commodities.py     # 品种配置（代码、名称、交易所）
│   └── contracts.py       # 合约规则（主力合约计算）
│
├── core/                  # 核心模块
│   ├── tqsdk_client.py    # TqSdk连接管理
│   ├── indicator_engine.py # 指标计算引擎
│   ├── signal_detector.py # 信号检测器
│   ├── resonance_engine.py # 共振打分引擎
│   └── scheduler.py      # 定时调度器
│
├── monitor/               # 监控模块
│   ├── realtime_monitor.py # 实时监控
│   ├── custom_monitor.py  # 自定义监控
│   └── task_manager.py   # 任务管理
│
├── message/               # 消息模块
│   ├── message_pusher.py  # 消息推送（OpenClaw CLI）
│   ├── message_templates.py # 消息模板
│   └── command_parser.py # 指令解析
│
├── reports/               # 报告模块
│   ├── daily_report.py    # 日度报告生成
│   └── weekly_report.py  # 周度报告生成
│
├── crawler/               # 爬虫模块
│   └── spot_crawler.py   # 现货价格爬虫
│
├── storage/              # 存储模块
│   ├── log_manager.py    # 日志管理
│   ├── file_manager.py   # 文件管理
│   └── config_manager.py # 配置管理
│
├── utils/                # 工具模块
│   ├── helpers.py        # 辅助函数
│   └── validators.py    # 验证器
│
└── data/                 # 数据目录（自动创建）
    ├── logs/             # 日志文件
    ├── cache/           # 缓存文件
    └── config/           # 配置文件""",

    "section2": """2. 环境准备

2.1 系统要求
项目 | 要求
---|---
操作系统 | Windows 10/11（推荐）或 Linux
Python | 3.8 或更高版本
内存 | 4GB 以上
网络 | 稳定的互联网连接
存储 | 1GB 可用空间

2.2 前置条件

2.2.1 TqSdk 账号
1. 访问天勤量化官网 https://www.shinnytech.com/tianqin/
2. 注册账号并开通行情权限
3. 记录账号和密码

2.2.2 OpenClaw 环境
确保 OpenClaw 已正确安装并配置：
# 检查 OpenClaw 是否可用
cd D:\\Code\\OpenCLAW\\openclaw
npx openclaw --version

# 测试消息发送
npx openclaw message send --channel feishu --target ou_xxx --message "测试消息"

2.2.3 飞书配置
1. 确保已有飞书账号
2. 获取你的飞书 open_id（格式：ou_xxxxxxx）
3. 确保 OpenClaw 已正确配置飞书通道

2.3 检查 Python 环境
# 检查 Python 版本
python --version

# 确保 pip 可用
pip --version

# 推荐创建虚拟环境（可选）
python -m venv venv
.\\venv\\Scripts\\activate  # Windows""",

    "section3": """3. 安装部署

3.1 获取代码
将代码文件按照目录结构放置到 D:\\Code\\MyPython\\FuturesAlertHub2\\ 目录下。

3.2 安装依赖
cd D:\\Code\\MyPython\\FuturesAlertHub2
pip install -r requirements.txt

requirements.txt 内容：
tqsdk>=3.0.0
pandas>=1.5.0
numpy>=1.23.0
schedule>=1.2.0
requests>=2.28.0
beautifulsoup4>=4.11.0
watchdog>=3.0.0
python-dateutil>=2.8.0

3.3 验证安装
# 验证 TqSdk 安装
python -c "from tqsdk import TqApi; print('TqSdk OK')"

# 验证 pandas 安装
python -c "import pandas; print('Pandas OK')"

# 验证项目导入
python -c "from config.settings import Settings; print('Project OK')"

3.4 目录初始化
首次运行会自动创建数据目录，也可以手动创建：
mkdir data
mkdir data\\logs
mkdir data\\cache
mkdir data\\config""",

    "section4": """4. 配置说明

4.1 核心配置文件
编辑 config/settings.py：
class Settings:
    # ==================== 基础路径配置 ====================
    BASE_DIR = Path(r"D:\\Code\\MyPython\\FuturesAlertHub2")

    # ==================== TqSdk配置【必须修改】====================
    TQSDK_USER = "你的手机号"
    TQSDK_PASSWORD = "你的密码"

    # ==================== OpenClaw配置【必须修改】====================
    OPENCLAW_DIR = r"D:\\Code\\OpenCLAW\\openclaw"
    OPENCLAW_TARGET_ID = "ou_你的飞书open_id"
    OPENCLAW_CHANNEL = "feishu"

    # ==================== 定时任务配置（可选修改）====================
    MORNING_REPORT_TIME = "08:30"
    CLOSING_REPORT_TIME = "15:05"
    WEEKLY_CRAWLER_TIME = "08:25"

    # ==================== 共振信号配置（可选修改）====================
    RESONANCE_TRIGGER_SCORE = 3

    # ==================== 任务管理配置（可选修改）====================
    MAX_CUSTOM_TASKS = 10

4.2 配置项详解

4.2.1 TqSdk 配置
配置项 | 说明 | 示例
---|---|---
TQSDK_USER | TqSdk登录手机号 | "18812345678"
TQSDK_PASSWORD | TqSdk登录密码 | "your_password"
TQSDK_MAX_RETRY | 重连最大尝试次数 | 3
TQSDK_RETRY_INTERVAL | 重连间隔（秒）| 2

4.2.2 OpenClaw 配置
配置项 | 说明 | 示例
---|---|---
OPENCLAW_DIR | OpenClaw安装目录 | r"D:\\Code\\OpenCLAW\\openclaw"
OPENCLAW_TARGET_ID | 飞书接收人open_id | "ou_400825531267c95c..."
OPENCLAW_CHANNEL | 消息通道 | "feishu"
OPENCLAW_TIMEOUT | 请求超时时间（秒）| 30
OPENCLAW_MAX_RETRY | 推送重试次数 | 3

4.2.3 交易时段配置
配置项 | 说明 | 默认值
---|---|---
DAY_SESSION_START_1 | 日盘上午开始 | "09:00"
DAY_SESSION_END_1 | 日盘上午结束 | "11:30"
DAY_SESSION_START_2 | 日盘下午开始 | "13:30"
DAY_SESSION_END_2 | 日盘下午结束 | "15:00"
NIGHT_SESSION_START | 夜盘开始 | "21:00"
NIGHT_SESSION_END | 夜盘结束 | "23:00"

4.2.4 指标计算参数
配置项 | 说明 | 默认值
---|---|---
MA_PERIODS | 均线周期列表 | [5, 10, 20, 30, 60]
RSI_PERIOD | RSI计算周期 | 14
MACD_FAST | MACD快线周期 | 12
MACD_SLOW | MACD慢线周期 | 26
MACD_SIGNAL | MACD信号线周期 | 9
KDJ_PERIOD | KDJ计算周期 | 9
BIAS_THRESHOLD | 乖离率阈值（%）| 6
BASIS_RATE_THRESHOLD | 基差率阈值（%）| 3

4.3 监控品种配置
默认监控的品种在 main.py 中设置：
default_codes = ['rb', 'i', 'j', 'SR', 'MA', 'FG', 'm', 'y', 'cu', 'au']""",

    "section5": """5. 启动运行

5.1 首次启动
cd D:\\Code\\MyPython\\FuturesAlertHub2
python main.py

5.2 启动流程
============================================================
  期货智能提醒系统 FuturesAlertHub2
  主链路: 飞书用户 ↔ OpenClaw中枢 ↔ 核心监控程序
============================================================

[2025-01-15 09:00:00] 正在初始化系统组件...
 - 初始化配置管理器...
 - 初始化日志管理器...
 - 初始化任务管理器...
 - 初始化消息推送器...
 - 初始化TqSdk客户端...
 - 初始化报告生成器...
 - 初始化现货爬虫...
 - 初始化实时监控器...
 - 初始化定时调度器...

[2025-01-15 09:00:01] 系统组件初始化完成

[2025-01-15 09:00:01] 正在启动系统...
 - 连接TqSdk...
 - 启动消息推送器...
 - 启动定时调度器...
 - 启动实时监控...

[2025-01-15 09:00:02] ✅ 系统启动成功！
============================================================
 主链路已就绪
 - 定时任务: 早盘08:30 / 收盘15:05 / 周报周一
 - 实时监控: 交易时段自动启动
 - 消息推送: OpenClaw → 飞书
============================================================

5.3 启动成功标志
系统启动成功后，你会在飞书收到一条启动通知消息：
✅ 期货智能提醒系统启动成功

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏰ 启动时间: 2025-01-15 09:00:02
📊 监控品种: 10个
📋 活跃任务: 0个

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
🎯 系统已就绪，祝您交易顺利！

5.4 停止系统
- 方式1：在命令行窗口按 Ctrl+C
- 方式2：关闭命令行窗口

5.5 后台运行（可选）
Windows 后台运行
创建 start.bat：
@echo off
cd /d D:\\Code\\MyPython\\FuturesAlertHub2
python main.py
pause

创建 start_background.vbs（隐藏窗口运行）：
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c D:\\Code\\MyPython\\FuturesAlertHub2\\start.bat", 0
Set WshShell = Nothing

开机自启（可选）
1. 按 Win+R，输入 shell:startup
2. 将 start_background.vbs 的快捷方式放入启动文件夹""",

    "section6": """6. 功能使用

6.1 定时报告

6.1.1 早盘提醒（每日 08:30）
自动推送内容：
- 📈 市场总览（涨跌家数、市场情绪）
- 🔴 涨幅Top5
- 🟢 跌幅Top5
- 💰 资金流入Top5
- 💸 资金流出Top5
- 📊 ROI排行Top5
- 🔴 偏多品种
- 🟢 偏空品种
- 🎯 今日压力/支撑位

6.1.2 收盘复盘（每日 15:05）
与早盘提醒格式相同，数据为当日收盘数据。

6.1.3 周度报告（每周一 08:30）
自动推送内容：
- 🔴 超买品种（RSI>70/CCI>100/WR>-20）
- 🟢 超卖品种（RSI<30/CCI<-100/WR<-80）
- 📊 高乖离率品种（|BIAS|>6%）
- 💹 基差率异常品种（|基差率|>3%）

6.2 共振信号（自动检测）
系统实时监控以下多头/空头信号：

多头信号项（每项+1分）：
- 价格上破20日高点
- 价格上穿20日均线
- 价格上穿30日均线
- MACD金叉
- KDJ金叉
- 放量上涨（≥5日均量2倍）
- 持仓大增（≥5%）
- 买盘强势（≥卖盘2倍）
- RSI从超卖区拐头

空头信号项（每项+1分）：
- 价格下破20日低点
- 价格下穿20日均线
- 价格下穿30日均线
- MACD死叉
- KDJ死叉
- 放量下跌
- 持仓大减
- 卖盘强势
- RSI超买拐头

触发规则：
- 同向得分≥3分触发提醒
- 同一合约同一信号当日仅触发一次
- 采用双节点验证，过滤假信号

6.3 自定义监控
通过飞书发送指令创建监控任务。

支持的指标类型
指标 | 说明 | 示例指令
---|---|---
价格 | 监控价格突破 | 螺纹钢跌破3500提醒我
均线 | 监控均线穿越 | 白糖突破30日均线通知我
MACD | 监控金叉/死叉 | PTA MACD金叉提醒
KDJ | 监控金叉/死叉 | 铁矿石KDJ死叉通知
RSI | 监控超买/超卖 | 螺纹RSI超过70提醒我
乖离率 | 监控偏离均线 | 白糖乖离率超过6%通知
波动率 | 监控波动率 | 螺纹波动率超过20%提醒

支持的周期
- 1分钟（默认）
- 5分钟
- 15分钟
- 30分钟
- 1小时
- 日线""",

    "section7": """7. 飞书指令大全

7.1 新增监控指令
价格监控：
螺纹钢跌破3500提醒我
白糖价格大于5600通知我
rb2505突破3600告诉我
铁矿石价格低于800提醒
PTA跌破4500通知我

均线监控：
白糖突破30日均线提醒我
螺纹钢下穿20日均线通知
PTA上破MA60提醒
铁矿石突破60日均线告诉我
豆粕下穿5日均线提醒

MACD监控：
螺纹钢MACD金叉提醒
白糖MACD死叉通知我
铁矿石MACD金叉提醒
PTA MACD死叉告诉我

KDJ监控：
螺纹钢KDJ金叉提醒
白糖KDJ死叉通知
铁矿石KDJ金叉告诉我

RSI监控：
铁矿石RSI超过70提醒
螺纹钢RSI低于30通知我
白糖RSI大于80提醒

其他指标：
白糖乖离率超过6%通知
螺纹钢波动率超过20%提醒
铁矿石乖离率超过5%告诉我

7.2 取消监控指令
取消螺纹钢监控
取消任务#abc123
取消ID为abc123的任务
清空所有任务
全部取消

7.3 查询指令
当前任务
任务列表
查看任务
我的任务
帮助
使用说明

7.4 指令识别规则
系统支持口语化指令，会自动识别：
关键词 | 识别为
---|---
螺纹钢/螺纹/rb | 螺纹钢(rb)
跌破/下破/低于/小于 | 向下突破
突破/上破/大于/超过 | 向上突破
金叉 | MACD/KDJ金叉
死叉 | MACD/KDJ死叉
提醒我/通知我/告诉我 | 触发推送
30日均线/MA30 | 30日均线

7.5 指令示例汇总
# ========== 新增监控 ==========
螺纹钢跌破3500提醒我
白糖价格大于5600通知我
PTA突破30日均线提醒
铁矿石MACD金叉通知我
螺纹钢KDJ死叉提醒
豆粕RSI超过70告诉我
玻璃乖离率超过6%提醒

# ========== 取消监控 ==========
取消螺纹钢监控
取消任务#abc123
清空所有任务

# ========== 查询 ==========
当前任务
帮助""",

    "section8": """8. 日志与数据

8.1 日志文件位置
D:\\Code\\MyPython\\FuturesAlertHub2\\data\\logs\\
├── daily_log_2025-01-15.log    # 日度提醒日志
├── weekly_log_2025-01-13.log    # 周度报告日志
├── real_time_log_2025-01-15.log # 实时信号日志
└── system_log_2025-01-15.log    # 系统运行日志

8.2 日志格式
时间戳|消息类型|合约代码|触发指标|推送状态|详情

示例：
2025-01-15 09:30:00|resonance_bull|KQ.m@SHFE.rb|价格上破20日高点,MACD金叉,放量上涨|success|得分: 3
2025-01-15 10:15:00|custom_price|CZCE.SR509|price|success|任务ID: abc12345

8.3 缓存文件
D:\\Code\\MyPython\\FuturesAlertHub2\\data\\cache\\
├── klines_xxx.cache    # K线数据缓存
└── quotes_xxx.cache    # 行情数据缓存

8.4 配置文件
D:\\Code\\MyPython\\FuturesAlertHub2\\data\\config\\
├── monitor_config.ini   # 监控任务配置
├── system_config.json   # 系统配置
└── spot_prices.json    # 现货价格数据

8.5 日志清理
系统自动保留最近90天的日志，可在 config/settings.py 中修改：
LOG_RETENTION_DAYS = 90""",

    "section9": """9. 常见问题

9.1 TqSdk 相关
Q: TqSdk连接失败怎么办？
A: 检查以下几点：
1. 账号密码是否正确
2. 网络是否正常
3. 是否在交易时段（行情接口有时段限制）
4. TqSdk账号是否过期

# 手动测试连接
from tqsdk import TqApi, TqAuth
api = TqApi(auth=TqAuth("你的账号", "你的密码"))
print("连接成功")
api.close()

Q: 提示"TqSdk未安装"？
A: 重新安装 TqSdk：
pip uninstall tqsdk
pip install tqsdk

Q: 行情数据延迟或不更新？
A:
1. 检查是否在交易时段
2. 检查网络连接
3. 系统会自动降级到5秒/次轮询
4. 等待自动重连或重启程序

9.2 OpenClaw 相关
Q: 消息推送失败怎么办？
A: 检查以下几点：
1. OpenClaw 是否正确安装
2. 飞书 open_id 是否正确
3. OpenClaw 目录路径是否正确

# 手动测试推送
cd D:\\Code\\OpenCLAW\\openclaw
npx openclaw message send --channel feishu --target ou_xxx --message "测试"

Q: 如何获取飞书 open_id？
A:
1. 在飞书中打开与机器人的对话
2. 查看 OpenClaw 配置或日志获取
3. 联系 OpenClaw 管理员获取

9.3 监控相关
Q: 自定义监控不触发？
A: 检查以下几点：
1. 确认任务已创建成功（发送"当前任务"查看）
2. 确认是在交易时段
3. 确认价格/指标确实达到了阈值
4. 系统采用双节点验证，瞬时突破可能不触发

Q: 共振信号为什么没有提醒？
A:
1. 需要同时满足≥3项同向信号
2. 同一信号当日只触发一次
3. 检查是否在监控列表中

Q: 如何修改监控品种？
A: 在 main.py 中修改：
default_codes = ['rb', 'i', 'j', 'SR', 'MA', 'FG', 'm', 'y', 'cu', 'au']

9.4 系统相关
Q: 程序异常退出后任务会丢失吗？
A: 不会。自定义任务保存在 monitor_config.ini 文件中，重启后自动加载。

Q: 非交易时段程序会做什么？
A:
- 停止实时监控轮询
- 定时任务正常执行
- 每分钟检查是否进入交易时段

Q: 如何查看系统运行状态？
A:
1. 查看命令行输出
2. 查看 data/logs/system_log_日期.log
3. 发送"当前任务"确认系统响应""",

    "section10": """10. 维护指南

10.1 日常维护
项目 | 频率 | 操作
---|------
检查系统运行 | 每日 | 确认收到早盘/收盘提醒
清理无效任务 | 每周 | 发送"当前任务"检查
查看日志 | 每周 | 检查错误日志
更新TqSdk | 每月 | pip install --upgrade tqsdk

10.2 定期维护脚本
创建 maintenance.py：
import os
import sys
sys.path.insert(0, r'D:\\Code\\MyPython\\FuturesAlertHub2')

from storage.log_manager import LogManager
from storage.file_manager import FileManager

# 清理过期日志
log_manager = LogManager()
log_manager.cleanup_old_logs()
print("日志清理完成")

# 清理过期缓存
file_manager = FileManager()
file_manager.clear_expired_cache()
print("缓存清理完成")

10.3 备份建议
定期备份以下文件：
data/config/monitor_config.ini    # 监控任务
data/config/system_config.json    # 系统配置
config/settings.py                # 账号配置

10.4 更新升级
# 1. 停止系统
# 2. 备份配置
copy config\\settings.py config\\settings.py.bak
copy data\\config\\*.* backup\\

# 3. 更新代码
# 4. 恢复配置
# 5. 重启系统
python main.py

10.5 故障排查流程
1. 系统无响应
 ├─ 检查命令行窗口是否有错误
 ├─ 检查 system_log 日志
 └─ 重启程序

2. 消息不推送
 ├─ 检查 OpenClaw 配置
 ├─ 手动测试 OpenClaw 推送
 └─ 检查 message_pusher 日志

3. 行情无数据
 ├─ 检查 TqSdk 账号
 ├─ 检查网络连接
 └─ 检查是否在交易时段

4. 监控不触发
 ├─ 确认任务已创建
 ├─ 确认在交易时段
 └─ 检查阈值设置"""
}


def create_docx(output_path):
    """创建 Word 文档"""
    doc = Document()

    # 设置默认字体
    style = doc.styles['Normal']
    style.font.name = '宋体'
    style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    style.font.size = Pt(10.5)

    # ==================== 标题 ====================
    title = doc.add_heading(content_data["title"], 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # ==================== 目录 ====================
    doc.add_heading('目录', level=1)
    toc_para = doc.add_paragraph(content_data["toc"])
    toc_para.paragraph_format.line_spacing = 1.5

    # ==================== 正文部分 ====================
    sections = [
        ("1. 系统概述", content_data["section1"]),
        ("2. 环境准备", content_data["section2"]),
        ("3. 安装部署", content_data["section3"]),
        ("4. 配置说明", content_data["section4"]),
        ("5. 启动运行", content_data["section5"]),
        ("6. 功能使用", content_data["section6"]),
        ("7. 飞书指令大全", content_data["section7"]),
        ("8. 日志与数据", content_data["section8"]),
        ("9. 常见问题", content_data["section9"]),
        ("10. 维护指南", content_data["section10"]),
    ]

    for title_text, content in sections:
        # 章节标题
        doc.add_heading(title_text, level=1)

        # 内容段落
        for line in content.split('\n'):
            if line.strip():
                p = doc.add_paragraph(line)
                p.paragraph_format.line_spacing = 1.25

    # ==================== 附录 ====================
    doc.add_heading('附录一 支持的品种完整列表', level=1)

    # 创建品种表格
    # 上海期货交易所
    doc.add_heading('一、上海期货交易所（SHFE）- 20个品种', level=2)

    # DCE
    doc.add_heading('二、大连商品交易所（DCE）- 21个品种', level=2)

    # CZCE
    doc.add_heading('三、郑州商品交易所（CZCE）- 24个品种', level=2)

    # INE
    doc.add_heading('四、上海国际能源交易中心（INE）- 5个品种', level=2)

    # GFEX
    doc.add_heading('五、广州期货交易所（GFEX）- 5个品种', level=2)

    # CFFEX
    doc.add_heading('六、中国金融期货交易所（CFFEX）- 8个品种', level=2)

# 附录二
    doc.add_heading('附录二 品种分类汇总', level=1)

    # 创建分类汇总表格
    table2 = doc.add_table(rows=10, cols=3)
    table2.style = 'Table Grid'
    headers2 = ['分类', '品种数量', '主要品种']
    for i, header in enumerate(headers2):
        table2.rows[0].cells[i].text = header

    classifications = [
        ['黑色系', '5', '螺纹钢、热卷、线材、铁矿石、焦炭、焦煤'],
        ['有色金属', '15', '沪铜、沪铝、沪锌、沪镍、沪锡、沪铅、不锈钢、氧化铝、国际铜、工业硅、碳酸锂、锰硅、硅铁'],
        ['贵金属', '4', '黄金、白银、铂、钯'],
        ['能源类', '6', '原油、燃油、低硫燃油、沥青、LPG'],
        ['化工类', '22', 'PTA、甲醇、玻璃、纯碱、塑料、PP、PVC、乙二醇、苯乙烯、橡胶、20号胶、尿素、短纤、烧碱等'],
        ['农产品', '16', '玉米、豆粕、白糖、棉花、苹果、红枣、鸡蛋、生猪、粳米、玉米淀粉等'],
        ['油脂油料', '7', '豆油、棕榈油、菜油、菜粕、花生、豆一、豆二'],
        ['金融期货', '8', '沪深300、上证50、中证500、中证1000、2/5/10/30年国债'],
        ['特殊指数', '1', '集运指数(欧线)'],
    ]
    for row_idx, row_data in enumerate(classifications, 1):
        for col_idx, cell_data in enumerate(row_data):
            table2.rows[row_idx].cells[col_idx].text = cell_data

    # 附录三
    doc.add_heading('附录三 品种别名对照表', level=1)

    # 创建别名对照表格 (24行数据 + 1行表头)
    table3 = doc.add_table(rows=25, cols=2)
    table3.style = 'Table Grid'
    headers3 = ['标准名称', '支持的别名']
    for i, header in enumerate(headers3):
        table3.rows[0].cells[i].text = header

    aliases = [
        ['螺纹钢', '螺纹、螺纹钢、rb、RB'],
        ['铁矿石', '铁矿、铁矿石、i、I'],
        ['焦炭', '焦炭、焦碳、j、J'],
        ['焦煤', '焦煤、jm、JM'],
        ['热卷', '热卷、热轧卷板、hc、HC'],
        ['豆粕', '豆粕、m、M'],
        ['豆油', '豆油、y、Y'],
        ['棕榈油', '棕榈、棕榈油、p、P'],
        ['玉米', '玉米、c、C'],
        ['鸡蛋', '鸡蛋、jd、JD'],
        ['生猪', '生猪、lh、LH'],
        ['白糖', '白糖、SR、sr'],
        ['棉花', '棉花、CF、cf'],
        ['PTA', 'PTA、pta、Ta、ta'],
        ['甲醇', '甲醇、MA、ma'],
        ['玻璃', '玻璃、FG、fg'],
        ['纯碱', '纯碱、SA、sa'],
        ['原油', '原油、sc、SC'],
        ['黄金', '黄金、沪金、au、AU'],
        ['白银', '白银、沪银、ag、AG'],
        ['沪铜', '沪铜、铜、cu、CU'],
        ['沪铝', '沪铝、铝、al、AL'],
        ['沪锌', '沪锌、锌、zn、ZN'],
        ['沪镍', '沪镍、镍、ni、NI'],
    ]
    for row_idx, row_data in enumerate(aliases, 1):
        for col_idx, cell_data in enumerate(row_data):
            table3.rows[row_idx].cells[col_idx].text = cell_data

    # 附录四
    doc.add_heading('附录四 主力合约换月规则速查', level=1)

    # 创建换月规则表格 (5行数据 + 1行表头)
    table4 = doc.add_table(rows=6, cols=2)
    table4.style = 'Table Grid'
    headers4 = ['换月周期', '品种']
    for i, header in enumerate(headers4):
        table4.rows[0].cells[i].text = header

    rules = [
        ['逐月轮换(当月+1)', '沪铜、沪铝、沪锌、沪铅、沪镍、沪锡、燃油、不锈钢、氧化铝原油、低硫燃油、20号胶、国际铜、LPG、工业硅、碳酸锂'],
        ['1-5-9周期', '橡胶、沥青、苯乙烯、乙二醇、豆一、豆二、豆粕、豆油、棕榈油、玉米、玉米淀粉、焦炭、焦煤、铁矿石、塑料、PVC、PP、鸡蛋、棉花、白糖、PTA、甲醇、玻璃、纯碱、菜粕、菜油、红枣、硅铁、锰硅、短纤'],
        ['1-5-10周期', '螺纹钢、热卷、苹果'],
        ['6-12双月周期', '黄金、白银'],
        ['金融期货(当月/季月)', 'IF、IH、IC、IM、T、TF、TS、TL'],
    ]
    for row_idx, row_data in enumerate(rules, 1):
        for col_idx, cell_data in enumerate(row_data):
            table4.rows[row_idx].cells[col_idx].text = cell_data

    # ==================== 保存 ====================
    doc.save(output_path)
    print(f"文档已保存到: {output_path}")


if __name__ == "__main__":
    output_path = r"C:\Users\刘茝\Desktop\期货监控智能提醒\FuturesAlertHub2说明文档.docx"
    create_docx(output_path)