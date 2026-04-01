# -*- coding: utf-8 -*-
"""
消息模板模块
包含所有消息的格式化模板
"""
from datetime import datetime
from typing import Dict, List, Any, Optional


class MessageTemplates:
    """消息模板类"""

    # ==================== 日度报告 ====================

    @staticmethod
    def morning_report(data: Dict[str, Any]) -> Dict[str, str]:
        """早盘提醒模板"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][datetime.now().weekday()]

        total = data.get('up_count', 0) + data.get('down_count', 0) + data.get('flat_count', 0)
        if total == 0:
            total = 1
        up_ratio = data.get('up_count', 0) / total * 100

        if up_ratio > 60:
            sentiment = "偏多 📈"
        elif up_ratio < 40:
            sentiment = "偏空 📉"
        else:
            sentiment = "震荡 ⚖️"

        content = f"""╔══════════════════════════════════════╗
║       📊 期货早盘提醒                  ║
║       {date_str} {weekday}             ║
╚══════════════════════════════════════╝

📈 市场总览
━━━━━━━━━━━━━━━━━━━━
上涨: {data.get('up_count', 0)}家 ({up_ratio:.1f}%)
下跌: {data.get('down_count', 0)}家 ({data.get('down_count', 0)/total*100:.1f}%)
平盘: {data.get('flat_count', 0)}家 ({data.get('flat_count', 0)/total*100:.1f}%)
市场情绪: {sentiment}

🔴 涨幅Top5
━━━━━━━━━━━━━━━━━━━━"""

        for i, item in enumerate(data.get('top_gainers', [])[:5], 1):
            sign = "+" if item.get('change_rate', 0) > 0 else ""
            content += f"\n  {i}. {item.get('name', '')}: {sign}{item.get('change_rate', 0):.2f}%  现价:{item.get('price', 0):.2f}"

        content += """

🟢 跌幅Top5
━━━━━━━━━━━━━━━━━━━━"""

        for i, item in enumerate(data.get('top_losers', [])[:5], 1):
            sign = "+" if item.get('change_rate', 0) > 0 else ""
            content += f"\n  {i}. {item.get('name', '')}: {sign}{item.get('change_rate', 0):.2f}%  现价:{item.get('price', 0):.2f}"

        content += """

💰 资金流入Top5
━━━━━━━━━━━━━━━━━━━━"""

        for i, item in enumerate(data.get('capital_inflow', [])[:5], 1):
            flow = item.get('capital_flow', 0)
            if abs(flow) >= 100000000:
                flow_str = f"{flow/100000000:.2f}亿"
            else:
                flow_str = f"{flow/10000:.2f}万"
            content += f"\n  {i}. {item.get('name', '')}: +{flow_str}"

        content += """

💸 资金流出Top5
━━━━━━━━━━━━━━━━━━━━"""

        for i, item in enumerate(data.get('capital_outflow', [])[:5], 1):
            flow = abs(item.get('capital_flow', 0))
            if flow >= 100000000:
                flow_str = f"{flow/100000000:.2f}亿"
            else:
                flow_str = f"{flow/10000:.2f}万"
            content += f"\n  {i}. {item.get('name', '')}: -{flow_str}"

        content += """

📊 ROI排行Top5（按绝对值）
━━━━━━━━━━━━━━━━━━━━"""

        for i, item in enumerate(data.get('roi_top', [])[:5], 1):
            sign = "🔴 +" if item.get('roi', 0) > 0 else "🟢 "
            content += f"\n  {i}. {sign}{item.get('name', '')}: {item.get('roi', 0):.2f}%"

        content += """

🔴 偏多品种
━━━━━━━━━━━━━━━━━━━━"""

        bull_names = [item.get('name', '') for item in data.get('bull_candidates', [])[:8]]
        content += f"\n  {', '.join(bull_names)}" if bull_names else "\n  暂无"

        content += """

🟢 偏空品种
━━━━━━━━━━━━━━━━━━━━"""

        bear_names = [item.get('name', '') for item in data.get('bear_candidates', [])[:8]]
        content += f"\n  {', '.join(bear_names)}" if bear_names else "\n  暂无"

        content += """

🎯 今日压力/支撑位
━━━━━━━━━━━━━━━━━━━━"""

        focus_list = data.get('focus_list', [])[:5]
        if focus_list:
            for item in focus_list:
                direction = "看多📈" if item.get('bull_score', 0) > item.get('bear_score', 0) else "看空📉"
                content += f"\n{item.get('name', '')}({item.get('commodity', '')}) {direction}:"
                content += f"\n  压力位: {item.get('resistance1', '--')} / {item.get('resistance2', '--')}"
                content += f"\n  支撑位: {item.get('support1', '--')} / {item.get('support2', '--')}"
        else:
            content += "\n  暂无重点关注品种"

        content += """

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 数据说明:
• 以上数据基于前一交易日统计
• ROI基于具体合约保证金计算
• 偏多偏空基于多维度技术面评分
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 祝您交易顺利！"""

        return {
            'msg_type': 'morning_report',
            'msg_title': f'📊 期货早盘提醒 {date_str}',
            'msg_content': content,
            'remind_level': 'normal'
        }

    # ==================== 周度报告 ====================

    @staticmethod
    def weekly_report(data: Dict[str, Any]) -> Dict[str, str]:
        """周度报告模板"""
        date_str = datetime.now().strftime("%Y-%m-%d")

        content = f"""╔══════════════════════════════════════╗
║       📈 周度全景报告                  ║
║       {date_str} 周一                  ║
╚══════════════════════════════════════╝

🔴 超买品种（注意回调风险）
━━━━━━━━━━━━━━━━━━━━
判断标准: RSI>70 / CCI>100 / WR>-20"""

        overbought = data.get('overbought', [])
        if overbought:
            for item in overbought[:10]:
                content += f"\n  • {item.get('name', '')}: RSI={item.get('rsi', 0):.1f}, CCI={item.get('cci', 0):.1f}, WR={item.get('wr', 0):.1f}"
        else:
            content += "\n  暂无超买品种"

        content += """

🟢 超卖品种（关注反弹机会）
━━━━━━━━━━━━━━━━━━━━
判断标准: RSI<30 / CCI<-100 / WR<-80"""

        oversold = data.get('oversold', [])
        if oversold:
            for item in oversold[:10]:
                content += f"\n  • {item.get('name', '')}: RSI={item.get('rsi', 0):.1f}, CCI={item.get('cci', 0):.1f}, WR={item.get('wr', 0):.1f}"
        else:
            content += "\n  暂无超卖品种"

        content += """

📊 高乖离率品种（关注均值回归）
━━━━━━━━━━━━━━━━━━━━
判断标准: |BIAS(20)|>6%"""

        high_bias = data.get('high_bias', [])
        if high_bias:
            for item in high_bias[:10]:
                direction = "正乖离↑" if item.get('bias', 0) > 0 else "负乖离↓"
                content += f"\n  • {item.get('name', '')}: {direction} {item.get('bias', 0):.2f}% (偏离MA20)"
        else:
            content += "\n  暂无高乖离率品种"

        content += """

💹 基差率异常品种（关注期现收敛）
━━━━━━━━━━━━━━━━━━━━
判断标准: |基差率|>3%"""

        high_basis = data.get('high_basis', [])
        low_basis = data.get('low_basis', [])

        if high_basis:
            for item in high_basis[:5]:
                content += f"\n  • {item.get('name', '')}: +{item.get('basis_rate', 0):.2f}% (期货贴水，现货偏高)"

        if low_basis:
            for item in low_basis[:5]:
                content += f"\n  • {item.get('name', '')}: {item.get('basis_rate', 0):.2f}% (期货升水，现货偏低)"

        if not high_basis and not low_basis:
            content += "\n  暂无基差异常品种"

        content += """

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 投资建议:
• 超买品种: 谨慎追多，关注回调风险
• 超卖品种: 关注企稳信号，把握反弹机会
• 高乖离率: 关注均值回归，不宜追涨杀跌
• 基差异常: 关注期现收敛机会
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ 以上仅供参考，不构成投资建议
🎯 本周交易愉快！"""

        return {
            'msg_type': 'weekly_report',
            'msg_title': f'📈 周度全景报告 {date_str}',
            'msg_content': content,
            'remind_level': 'normal'
        }

    # ==================== 共振信号 ====================

    @staticmethod
    def resonance_bull_signal(signal: Dict[str, Any]) -> Dict[str, str]:
        """多头共振信号模板"""
        signals_text = "\n  • ".join(signal.get('signals', []))

        content = f"""🔴 【强烈看多信号】多头共振触发
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 合约: {signal.get('contract_name', '')}({signal.get('contract', '')})
💰 现价: {signal.get('price', 0):.2f}
📊 共振得分: {signal.get('score', 0)}分 (≥3分触发)

🎯 触发指标:
  • {signals_text}

⏰ 触发时间: {signal.get('time', '')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 信号解读:
• 多项技术指标同时发出做多信号
• 得分越高，信号越强烈
• 建议关注回调介入机会

⚠️ 风险提示:
• 注意设置止损位
• 控制仓位，不要满仓操作
• 关注上方压力位

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 此为系统自动检测信号，仅供参考
📌 同一信号今日不再重复提醒"""

        return {
            'msg_type': 'resonance_bull',
            'msg_title': f"🔴 【多头共振】{signal.get('contract_name', '')} 强烈看多",
            'msg_content': content,
            'contract_code': signal.get('contract', ''),
            'signal_item': ','.join(signal.get('signals', [])),
            'remind_level': 'urgent'
        }

    @staticmethod
    def resonance_bear_signal(signal: Dict[str, Any]) -> Dict[str, str]:
        """空头共振信号模板"""
        signals_text = "\n  • ".join(signal.get('signals', []))

        content = f"""🟢 【强烈看空信号】空头共振触发
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 合约: {signal.get('contract_name', '')}({signal.get('contract', '')})
💰 现价: {signal.get('price', 0):.2f}
📊 共振得分: {signal.get('score', 0)}分 (≥3分触发)

🎯 触发指标:
  • {signals_text}

⏰ 触发时间: {signal.get('time', '')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📉 信号解读:
• 多项技术指标同时发出做空信号
• 得分越高，信号越强烈
• 建议关注反弹做空机会

⚠️ 风险提示:
• 注意设置止损位
• 关注下方支撑位
• 警惕超跌反弹

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 此为系统自动检测信号，仅供参考
📌 同一信号今日不再重复提醒"""

        return {
            'msg_type': 'resonance_bear',
            'msg_title': f"🟢 【空头共振】{signal.get('contract_name', '')} 强烈看空",
            'msg_content': content,
            'contract_code': signal.get('contract', ''),
            'signal_item': ','.join(signal.get('signals', [])),
            'remind_level': 'urgent'
        }

    # ==================== 自定义提醒 ====================

    @staticmethod
    def custom_alert_price(signal: Dict[str, Any]) -> Dict[str, str]:
        """自定义价格突破提醒"""
        direction = signal.get('direction', 'up')
        direction_text = "上破" if direction in ('up', 'gt') else "跌破"
        direction_emoji = "📈" if direction in ('up', 'gt') else "📉"

        deviation = ((signal.get('price', 0) - signal.get('threshold', 0)) / signal.get('threshold', 1) * 100)
        deviation_text = f"+{deviation:.2f}%" if deviation > 0 else f"{deviation:.2f}%"

        content = f"""⚡ 【自定义提醒】价格突破触发
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 合约: {signal.get('contract_name', '')}({signal.get('contract', '')})
📊 监控指标: 价格
{direction_emoji} 触发条件: {direction_text} {signal.get('threshold', '')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 当前价格: {signal.get('price', 0):.2f}
📍 设定阈值: {signal.get('threshold', '')}
📐 偏离幅度: {deviation_text}
⏰ 触发时间: {signal.get('time', '')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 当前技术指标参考:
• MA5: {signal.get('ma5', '--')}
• MA10: {signal.get('ma10', '--')}
• MA20: {signal.get('ma20', '--')}
• RSI(14): {signal.get('rsi', '--')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 该监控任务已自动完成
💡 如需继续监控，请重新创建任务"""

        return {
            'msg_type': 'custom_price',
            'msg_title': f"⚡ {signal.get('contract_name', '')} 价格{direction_text} {signal.get('threshold', '')}",
            'msg_content': content,
            'contract_code': signal.get('contract', ''),
            'signal_item': 'price',
            'remind_level': 'normal'
        }

    @staticmethod
    def custom_alert_ma(signal: Dict[str, Any]) -> Dict[str, str]:
        """自定义均线突破提醒"""
        ma_period = signal.get('ma_period', 20)
        direction = signal.get('direction', 'up')
        direction_text = "上穿" if direction in ('up', 'cross_up') else "下穿"
        direction_emoji = "📈" if direction in ('up', 'cross_up') else "📉"

        current_value = signal.get('current_value', 0)
        price = signal.get('price', 0)

        content = f"""⚡ 【自定义提醒】均线突破触发
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 合约: {signal.get('contract_name', '')}({signal.get('contract', '')})
📊 监控指标: {ma_period}日均线
{direction_emoji} 触发条件: 价格{direction_text}{ma_period}日均线

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 当前价格: {price:.2f}
📍 {ma_period}日均线: {current_value:.2f}
📐 偏离幅度: {((price-current_value)/current_value*100):.2f}%
⏰ 触发时间: {signal.get('time', '')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 均线系统参考:
• MA5: {signal.get('ma5', '--')}
• MA10: {signal.get('ma10', '--')}
• MA20: {signal.get('ma20', '--')}

💡 信号解读:
• 价格{direction_text}均线通常是趋势变化信号
• 建议结合成交量、MACD等指标确认

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 该监控任务已自动完成
💡 如需继续监控，请重新创建任务"""

        return {
            'msg_type': 'custom_ma',
            'msg_title': f"⚡ {signal.get('contract_name', '')} {direction_text}{ma_period}日均线",
            'msg_content': content,
            'contract_code': signal.get('contract', ''),
            'signal_item': f'ma{ma_period}',
            'remind_level': 'normal'
        }

    @staticmethod
    def custom_alert_macd(signal: Dict[str, Any]) -> Dict[str, str]:
        """自定义MACD金叉/死叉提醒"""
        direction = signal.get('direction', 'cross_up')
        is_golden = direction == 'cross_up'
        cross_text = "金叉" if is_golden else "死叉"
        cross_emoji = "🔴" if is_golden else "🟢"

        content = f"""⚡ 【自定义提醒】MACD{cross_text}触发
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 合约: {signal.get('contract_name', '')}({signal.get('contract', '')})
📊 监控指标: MACD
{cross_emoji} 触发条件: MACD{cross_text}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 当前价格: {signal.get('price', 0):.2f}
📊 DIF: {signal.get('dif', '--')}
📊 DEA: {signal.get('dea', '--')}
📊 MACD柱: {signal.get('macd_bar', '--')}
⏰ 触发时间: {signal.get('time', '')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 信号解读:
• MACD{cross_text}是经典的{"做多" if is_golden else "做空"}信号
• {cross_text}位置越低/高，信号越可靠
• 建议结合价格位置、成交量综合判断

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ 该监控任务已自动完成
💡 如需继续监控，请重新创建任务"""

        return {
            'msg_type': 'custom_macd',
            'msg_title': f"⚡ {signal.get('contract_name', '')} MACD{cross_text}",
            'msg_content': content,
            'contract_code': signal.get('contract', ''),
            'signal_item': 'macd',
            'remind_level': 'normal'
        }

    # ==================== 任务管理 ====================

    @staticmethod
    def task_created(task: Dict[str, Any], task_count: int) -> Dict[str, str]:
        """任务创建成功通知"""
        indicator_map = {
            'price': '价格',
            'ma': f"{task.get('ma_period', 20)}日均线",
            'macd': 'MACD',
            'rsi': 'RSI',
            'kdj': 'KDJ',
            'volume': '成交量',
            'volatility': '波动率',
            'bias': '乖离率'
        }

        direction_map = {
            'up': '上涨突破',
            'down': '下跌跌破',
            'cross_up': '金叉',
            'cross_down': '死叉'
        }

        indicator_text = indicator_map.get(task.get('indicator', ''), task.get('indicator', ''))
        direction_text = direction_map.get(task.get('direction', ''), task.get('direction', ''))
        threshold_text = f" {task.get('threshold', '')}" if task.get('threshold') else ""

        content = f"""✅ 监控任务创建成功！

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 任务详情
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🆔 任务ID: #{task.get('task_id', '')}
📌 合约: {task.get('contract_name', '')}({task.get('contract', '')})
📊 指标: {indicator_text}
📍 条件: {direction_text}{threshold_text}
⏱️ 周期: {task.get('period', '1分钟')}
📅 创建时间: {task.get('create_time', '')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 当前任务数: {task_count}/10

💡 说明:
• 条件触发时系统将立即推送提醒
• 触发后任务自动完成
• 发送"取消任务#{task.get('task_id', '')}"可取消

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 已开始监控，请耐心等待触发"""

        return {
            'msg_type': 'task_created',
            'msg_title': '✅ 监控任务创建成功',
            'msg_content': content,
            'contract_code': task.get('contract', ''),
            'remind_level': 'normal'
        }

    @staticmethod
    def task_cancelled(task: Dict[str, Any], remaining_count: int) -> Dict[str, str]:
        """任务取消成功通知"""
        indicator_map = {
            'price': '价格',
            'ma': '均线',
            'macd': 'MACD',
            'rsi': 'RSI',
            'kdj': 'KDJ',
        }

        direction_map = {
            'up': '上涨突破',
            'down': '下跌跌破',
            'cross_up': '金叉',
            'cross_down': '死叉'
        }

        indicator_text = indicator_map.get(task.get('indicator', ''), task.get('indicator', ''))
        direction_text = direction_map.get(task.get('direction', ''), task.get('direction', ''))
        threshold_text = f" {task.get('threshold', '')}" if task.get('threshold') else ""

        content = f"""❌ 任务取消成功

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 已取消的任务
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🆔 任务ID: #{task.get('task_id', '')}
📌 合约: {task.get('contract_name', '')}({task.get('contract', '')})
📊 条件: {indicator_text} {direction_text}{threshold_text}
❌ 状态: 已取消

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 剩余任务数: {remaining_count}/10

💡 如需重新监控，请发送新的监控指令"""

        return {
            'msg_type': 'task_cancelled',
            'msg_title': '❌ 任务取消成功',
            'msg_content': content,
            'contract_code': task.get('contract', ''),
            'remind_level': 'normal'
        }

    @staticmethod
    def task_list(tasks: List[Dict[str, Any]]) -> Dict[str, str]:
        """任务列表查询"""
        if not tasks:
            content = """📋 当前监控任务 (0/10)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
暂无监控任务

💡 发送监控指令创建任务，例如:
• 螺纹钢跌破3500提醒我
• 白糖突破30日均线通知我
• PTA MACD金叉提醒
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""
        else:
            indicator_map = {
                'price': '价格',
                'ma': '均线',
                'macd': 'MACD',
                'rsi': 'RSI',
                'kdj': 'KDJ',
            }

            direction_map = {
                'up': '上破',
                'down': '下破',
                'cross_up': '金叉',
                'cross_down': '死叉'
            }

            content = f"""📋 当前监控任务 ({len(tasks)}/10)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

            for i, task in enumerate(tasks, 1):
                indicator_text = indicator_map.get(task.get('indicator', ''), task.get('indicator', ''))
                direction_text = direction_map.get(task.get('direction', ''), task.get('direction', ''))
                threshold_text = f" {task.get('threshold', '')}" if task.get('threshold') else ""

                status_emoji = "🟢" if task.get('status', 0) == 0 else "⚪"
                status_text = "监控中" if task.get('status', 0) == 0 else "已完成"

                content += f"""

[{i}] {task.get('contract', '')} {indicator_text}{direction_text}{threshold_text}
    🆔 ID: #{task.get('task_id', '')}
    📅 创建: {task.get('create_time', '')}
    {status_emoji} 状态: {status_text}"""

            content += """

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 发送"取消任务#ID"可取消对应任务
💡 发送"清空所有任务"可一键清空"""

        return {
            'msg_type': 'task_list',
            'msg_title': f'📋 监控任务列表 ({len(tasks)}/10)',
            'msg_content': content,
            'remind_level': 'normal'
        }

    @staticmethod
    def task_clear_all(cleared_count: int) -> Dict[str, str]:
        """清空所有任务通知"""
        content = f"""🗑️ 任务清空完成

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ 已清空 {cleared_count} 个监控任务
📊 当前任务数: 0/10

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 如需创建新任务，请发送监控指令
例如: 螺纹钢跌破3500提醒我"""

        return {
            'msg_type': 'task_clear',
            'msg_title': f'🗑️ 已清空{cleared_count}个任务',
            'msg_content': content,
            'remind_level': 'normal'
        }

    # ==================== 系统状态 ====================

    @staticmethod
    def tqsdk_disconnected(error_msg: str, time_str: str) -> Dict[str, str]:
        """TqSdk断开通知"""
        content = f"""🚨 【行情告警】TqSdk连接断开

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏰ 断开时间: {time_str}
❌ 错误信息: {error_msg}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 可能原因:
• 网络不稳定
• TqSdk服务器维护
• 账户异常

💡 建议:
• 检查网络连接
• 等待自动重连
• 如持续断开请联系技术支持

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
系统将自动尝试重连"""

        return {
            'msg_type': 'tqsdk_disconnected',
            'msg_title': '🚨 行情连接断开',
            'msg_content': content,
            'remind_level': 'urgent'
        }

    @staticmethod
    def tqsdk_reconnected(time_str: str) -> Dict[str, str]:
        """TqSdk重连通知"""
        content = f"""✅ 【行情恢复】TqSdk已重新连接

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏰ 连接时间: {time_str}

📊 行情数据已恢复正常
✅ 监控继续进行中

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
祝您交易顺利！"""

        return {
            'msg_type': 'tqsdk_reconnected',
            'msg_title': '✅ 行情连接已恢复',
            'msg_content': content,
            'remind_level': 'normal'
        }

    @staticmethod
    def system_error(error_msg: str, time_str: str) -> Dict[str, str]:
        """系统错误通知"""
        content = f"""🚨 【系统告警】发生错误

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏰ 发生时间: {time_str}
❌ 错误信息: {error_msg}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 建议:
• 检查系统日志
• 重启系统服务
• 如问题持续请联系技术支持

━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

        return {
            'msg_type': 'system_error',
            'msg_title': '🚨 系统错误',
            'msg_content': content,
            'remind_level': 'urgent'
        }

    @staticmethod
    def help_message() -> Dict[str, str]:
        """帮助信息"""
        content = """📖 期货监控告警系统 - 使用帮助

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【功能介绍】
本系统提供以下监控功能：
• 共振信号监控 - 多指标共振信号检测
• 自定义监控 - 用户自定义条件提醒
• 定时报告 - 早盘/收盘/周度报告

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【监控指令示例】

📌 价格监控:
• "螺纹钢跌破3500提醒我"
• "白糖突破4000通知我"

📌 均线监控:
• "铁矿上穿20日均线"
• "焦煤下穿30日均线提醒"

📌 MACD监控:
• "PTA MACD金叉提醒"
• "原油 MACD死叉通知"

📌 RSI监控:
• "螺纹RSI超买提醒"
• "白糖RSI超卖通知"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【任务管理】

• "当前任务" - 查看所有监控任务
• "取消任务#ID" - 取消指定任务
• "清空所有任务" - 清空全部任务

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【定时报告】

• 工作日 08:30 - 早盘提醒
• 工作日 15:05 - 收盘复盘
• 周一 08:30 - 周度报告

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 小提示:
• 发送"帮助"可随时查看本说明
• 任务触发后会自动完成
• 同一信号同一天不重复提醒

🎯 如需帮助请联系技术支持"""

        return {
            'msg_type': 'help',
            'msg_title': '📖 使用帮助',
            'msg_content': content,
            'remind_level': 'normal'
        }