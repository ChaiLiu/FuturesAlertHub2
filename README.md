# FuturesAlertHub2

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/TqSdk-3.0+-00C853?style=for-the-badge" alt="TqSdk"/>
  <img src="https://img.shields.io/badge/Platform-Windows%20|%20Linux-0078D4?style=for-the-badge" alt="Platform"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License"/>
  <br/>
  **🚀 基于 TqSdk + OpenClaw + 飞书 的期货智能提醒系统**
  [功能特性](#-功能特性) • [快速开始](#-快速开始) • [使用文档](#-使用文档) • [指标计算](#-指标计算) • [常见问题](#-常见问题) • [更新日志](#-更新日志)
  <br/>
  ![Demo](https://via.placeholder.com/800x400/1a1a2e/16213e?text=FuturesAlertHub2+Demo)
</div>

## 📖 项目简介

FuturesAlertHub2 是一款专为期货交易者打造的全自动智能提醒系统。通过 TqSdk 获取实时行情，自动计算多维度技术指标，检测共振交易信号，并通过飞书即时推送提醒，帮助交易者把握市场机会。

## 🎯 设计理念

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   飞书用户   │ ←──→ │ OpenClaw中枢 │ ←──→ │  核心程序    │
│  接收/指令   │      │  消息中转    │      │  计算/监控   │
└─────────────┘      └─────────────┘      └─────────────┘
```

- ✅ 主链路优先 - 确保消息推送稳定可靠
- ✅ 本地闭环 - 数据本地处理，保护隐私
- ✅ 轻量高效 - 文件存储，无需数据库
- ✅ 口语化交互 - 自然语言指令，零学习成本

## ✨ 功能特性

### 📊 定时报告

| 类型 | 时间 | 内容 |
|------|------|------|
| 🌅 早盘提醒 | 每日 08:30 | 涨跌排行、资金流向、ROI排名、压力支撑位 |
| 🌆 收盘复盘 | 每日 15:05 | 当日总结、热点分析、持仓变动 |
| 📅 周度报告 | 周一 08:30 | 超买超卖、高乖离率、基差异常 |

### ⚡ 实时监控

| 功能 | 说明 |
|------|------|
| 🔔 共振信号 | 9种指标同向计分，≥3分自动触发 |
| 🎯 自定义监控 | 价格/均线/MACD/RSI/KDJ等 |
| 🛡️ 双节点验证 | 过滤假突破，提高准确率 |
| 🔄 智能去重 | 同一信号当日仅提醒一次 |

### 💬 飞书交互

```bash
# 新增监控
螺纹钢跌破3500提醒我
白糖MACD金叉通知我

# 取消监控
取消螺纹钢监控
清空所有任务

# 查询
当前任务
帮助
```

## 🏗️ 系统架构

```
FuturesAlertHub2/
│
├── 📂 config/                  # ⚙️ 配置模块
│   ├── settings.py            # 系统配置
│   ├── commodities.py         # 品种配置
│   └── contracts.py           # 合约规则
│
├── 📂 core/                    # 🧠 核心模块
│   ├── tqsdk_client.py        # TqSdk连接
│   ├── indicator_engine.py    # 指标计算
│   ├── signal_detector.py     # 信号检测
│   ├── resonance_engine.py    # 共振引擎
│   └── scheduler.py           # 定时调度
│
├── 📂 monitor/                 # 👁️ 监控模块
│   ├── realtime_monitor.py    # 实时监控
│   ├── custom_monitor.py      # 自定义监控
│   └── task_manager.py        # 任务管理
│
├── 📂 message/                 # 💬 消息模块
│   ├── message_pusher.py      # 消息推送
│   ├── message_templates.py   # 消息模板
│   └── command_parser.py      # 指令解析
│
├── 📂 reports/                 # 📊 报告模块
│   ├── daily_report.py        # 日度报告
│   └── weekly_report.py       # 周度报告
│
├── 📂 crawler/                 # 🕷️ 爬虫模块
│   └── spot_crawler.py        # 现货爬虫
│
├── 📂 storage/                 # 💾 存储模块
│   ├── log_manager.py         # 日志管理
│   ├── file_manager.py        # 文件管理
│   └── config_manager.py      # 配置管理
│
├── 📂 utils/                   # 🔧 工具模块
│   ├── helpers.py             # 辅助函数
│   └── validators.py          # 验证器
│
├── 📂 data/                    # 📁 数据目录
│   ├── logs/                  # 日志文件
│   ├── cache/                 # 缓存文件
│   └── config/                # 配置文件
│
├── main.py                     # 🚀 主程序入口
├── requirements.txt            # 📦 依赖清单
└── README.md                   # 📖 说明文档
```

## 🚀 快速开始

### 环境要求

| 项目 | 要求 |
|------|------|
| Python | 3.8+ |
| 系统 | Windows 10/11 或 Linux |
| 内存 | ≥ 4GB |
| 网络 | 稳定互联网连接 |

### 安装步骤

**1️⃣ 克隆项目**

```bash
git clone https://github.com/ChaiLiu/FuturesAlertHub2.git
cd FuturesAlertHub2
```

**2️⃣ 安装依赖**

```bash
pip install -r requirements.txt
```

**3️⃣ 配置账号**

编辑 `config/settings.py`：

```python
class Settings:
    # TqSdk配置【必须修改】
    TQSDK_USER = "你的手机号"
    TQSDK_PASSWORD = "你的密码"

    # OpenClaw配置【必须修改】
    OPENCLAW_DIR = r"D:\Code\OpenCLAW\openclaw"
    OPENCLAW_TARGET_ID = "ou_你的飞书open_id"
```

**4️⃣ 启动系统**

```bash
python main.py
```

**5️⃣ 验证成功**

启动后你会在飞书收到：

```
✅ 期货智能提醒系统启动成功

⏰ 启动时间: 2025-01-15 09:00:00
📊 监控品种: 10个
📋 活跃任务: 0个

🎯 系统已就绪，祝您交易顺利！
```

## 📱 使用文档

### 飞书指令大全

**🔔 新增监控**

```bash
# 价格监控
螺纹钢跌破3500提醒我
白糖价格大于5600通知我
rb2505突破3600告诉我

# 均线监控
白糖突破30日均线提醒我
螺纹钢下穿20日均线通知
PTA上破MA60提醒

# MACD监控
螺纹钢MACD金叉提醒
白糖MACD死叉通知我

# KDJ监控
螺纹钢KDJ金叉提醒
白糖KDJ死叉通知

# RSI监控
铁矿石RSI超过70提醒
螺纹钢RSI低于30通知我

# 其他指标
白糖乖离率超过6%通知
螺纹钢波动率超过20%提醒
```

**❌ 取消监控**

```bash
取消螺纹钢监控
取消任务#abc123
取消ID为abc123的任务
清空所有任务
全部取消
```

**📋 查询指令**

```bash
当前任务
任务列表
我的任务
帮助
使用说明
```

### 支持的品种（83个）

| 交易所 | 品种数 | 主要品种 |
|--------|--------|----------|
| SHFE | 20 | 螺纹钢(rb)、热卷(hc)、沪铜(cu)、沪铝(al)、沪锌(zn)、沪镍(ni)、黄金(au)、白银(ag)、橡胶(ru)、沥青(bu)、不锈钢(ss) |
| DCE | 21 | 铁矿石(i)、焦炭(j)、焦煤(jm)、豆粕(m)、豆油(y)、棕榈油(p)、玉米(c)、鸡蛋(jd)、生猪(lh)、塑料(l)、PP(pp)、PVC(v) |
| CZCE | 24 | 白糖(SR)、棉花(CF)、PTA(TA)、甲醇(MA)、玻璃(FG)、纯碱(SA)、苹果(AP)、菜油(OI)、菜粕(RM)、尿素(UR) |
| INE | 5 | 原油(sc)、20号胶(nr)、低硫燃油(lu)、国际铜(bc)、集运指数(ec) |
| GFEX | 5 | 工业硅(si)、碳酸锂(lc)、多晶硅(ps)、铂(pt)、钯(pd) |
| CFFEX | 8 | 沪深300(IF)、上证50(IH)、中证500(IC)、中证1000(IM)、国债期货 |

## 📈 指标计算

### 技术指标一览

| 指标 | 公式 | 默认参数 | 用途 |
|------|------|----------|------|
| MA | Σ(Close)/N | 5,10,20,30,60 | 趋势判断 |
| EMA | α×C + (1-α)×EMA | 12,26 | 趋势判断 |
| MACD | EMA12 - EMA26 | 12,26,9 | 趋势/交叉 |
| RSI | 100 - 100/(1+RS) | 14 | 超买超卖 |
| KDJ | RSV平滑 | 9 | 短线买卖 |
| BOLL | MA ± 2σ | 20,2 | 压力支撑 |
| ATR | TR的N日均值 | 14 | 波动/止损 |
| BIAS | (C-MA)/MA×100% | 20 | 乖离程度 |
| CCI | (TP-MA)/(0.015×MD) | 14 | 超买超卖 |
| WR | (Hn-C)/(Hn-Ln)×(-100) | 14 | 超买超卖 |

### 共振信号计分

**多头信号（每项+1分）：**

| # | 信号项 | 判断条件 |
|---|--------|----------|
| 1 | 价格上破20日高点 | Close > High20 |
| 2 | 价格上穿MA20 | Close穿越MA20 |
| 3 | 价格上穿MA30 | Close穿越MA30 |
| 4 | MACD金叉 | DIF上穿DEA |
| 5 | KDJ金叉 | K上穿D |
| 6 | 放量上涨 | Vol ≥ 5日均量×2 |
| 7 | 持仓大增 | OI变动 ≥ 5% |
| 8 | 买盘强势 | Bid ≥ Ask×2 |
| 9 | RSI超卖拐头 | RSI<30后回升 |

**触发条件：** 同向得分 ≥ 3分

### 双节点验证

```python
# 价格突破验证
def is_break_up(close, threshold):
    # 前一K线 ≤ 阈值 且 当前K线 > 阈值
    return close[-2] <= threshold and close[-1] > threshold

# MACD金叉验证
def is_golden_cross(dif, dea):
    # 前一周期 DIF < DEA 且 当前周期 DIF > DEA
    return dif[-2] < dea[-2] and dif[-1] > dea[-1]
```

## ⚙️ 配置说明

### 核心配置

```python
# config/settings.py

class Settings:
    # ========== 账号配置 ==========
    TQSDK_USER = "手机号"
    TQSDK_PASSWORD = "密码"

    # ========== OpenClaw配置 ==========
    OPENCLAW_DIR = r"D:\Code\OpenCLAW\openclaw"
    OPENCLAW_TARGET_ID = "ou_xxx"
    OPENCLAW_CHANNEL = "feishu"

    # ========== 定时任务 ==========
    MORNING_REPORT_TIME = "08:30"
    CLOSING_REPORT_TIME = "15:05"

    # ========== 指标参数 ==========
    MA_PERIODS = [5, 10, 20, 30, 60]
    RSI_PERIOD = 14
    MACD_PARAMS = (12, 26, 9)

    # ========== 共振参数 ==========
    RESONANCE_TRIGGER_SCORE = 3   # 触发阈值
    VOLUME_MULTIPLE = 2           # 放量倍数

    # ========== 系统参数 ==========
    MAX_CUSTOM_TASKS = 10         # 最大任务数
    LOG_RETENTION_DAYS = 90       # 日志保留天数
```

## ❓ 常见问题

**Q: TqSdk连接失败？**

解决方案：
1. 检查账号密码是否正确
2. 确认网络连接正常
3. 检查是否在交易时段
4. 验证TqSdk账号是否有效

```python
# 手动测试连接
from tqsdk import TqApi, TqAuth
api = TqApi(auth=TqAuth("账号", "密码"))
print("连接成功")
api.close()
```

**Q: 消息推送失败？**

解决方案：
1. 检查OpenClaw是否正确安装
2. 确认飞书open_id是否正确
3. 手动测试推送：

```bash
cd D:\Code\OpenCLAW\openclaw
npx openclaw message send --channel feishu --target ou_xxx --message "测试"
```

**Q: 监控不触发？**

可能原因：
1. 未在交易时段
2. 任务未创建成功（发送"当前任务"确认）
3. 双节点验证未通过（瞬时突破会被过滤）
4. 阈值设置不合理

**Q: 如何修改监控品种？**

编辑 main.py：

```python
# 修改默认监控品种
default_codes = ['rb', 'i', 'j', 'SR', 'MA', 'FG']
```

## 📋 更新日志

### v2.0.0 (2025-01-15)

🎉 全新版本发布
- ✨ 全新架构设计，模块化开发
- ✨ 支持83个期货品种
- ✨ 9种共振信号计分项
- ✨ 双节点信号验证机制
- ✨ 口语化飞书指令交互
- ✨ 自动日志清理（90天）
- 🔧 OpenClaw CLI推送方式
- 🔧 完善异常处理和重试机制
- 📖 完整的使用文档

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

## 📄 许可证

本项目采用 [MIT](LICENSE) 许可证

## 🙏 致谢

- [TqSdk](https://www.shinnytech.com/tianqin/) - 期货行情接口
- [飞书](https://www.feishu.cn/) - 即时通讯平台
- 所有贡献者和使用者

---

<div align="center">
  **⭐ 如果这个项目对你有帮助，请给一个 Star！⭐**
  <br/>
  ![GitHub stars](https://img.shields.io/github/stars/ChaiLiu/FuturesAlertHub2?style=social)
  ![GitHub forks](https://img.shields.io/github/forks/ChaiLiu/FuturesAlertHub2?style=social)
  <br/>
  Made with ❤️ for Futures Traders
</div>