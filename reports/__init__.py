# -*- coding: utf-8 -*-
"""
报告模块初始化
"""
from .daily_report import DailyReportGenerator
from .weekly_report import WeeklyReportGenerator

__all__ = ['DailyReportGenerator', 'WeeklyReportGenerator']