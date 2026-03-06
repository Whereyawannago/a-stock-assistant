#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股交易辅助系统 - 配置文件模板
复制此文件为 config.py 并修改相应配置
"""

# ============= 数据配置 =============
DATA_SOURCE = "tencent"
DATA_DIR = "data"

# ============= 策略配置 =============
AGGRESSIVE_BLOCK_TOP = 5
CONSERVATIVE_BLOCK_TOP = 5
STOCK_COUNT = 5

# ============= 筛选条件 =============
MIN_VOLUME = 10000  # 最小成交量（手）
MIN_TURNOVER = 100000000  # 最小成交额（元）
MIN_CHANGE_PCT = 2.0  # 最小涨幅
MAX_CHANGE_PCT = 10.0  # 最大涨幅

# ============= 基础筛选条件（新增） =============
MIN_PE = 0  # 排除亏损股
MAX_PE = 100  # 排除过高估值
MIN_MARKET_CAP = 80  # 最小市值（亿）
MAX_MARKET_CAP = 200  # 最大市值（亿）
MIN_VOLUME_RATIO = 1.5  # 成交量放大要求
REQUIRE_MA_UPTREND = True  # 要求均线多头

# ============= 技术指标 =============
USE_TECHNICAL_INDICATORS = True
MA_PERIODS = [5, 10, 20, 60]

# ============= 飞书推送 =============
ENABLE_FEISHU_PUSH = True
PUSH_TIME = "15:30"
PUSH_TIME_CALL_AUCTION = "09:25"  # 集合竞价推送时间

# ============= 飞书 Webhook（重要！） =============
# 如何获取飞书 Webhook:
# 1. 在飞书群中添加「自定义机器人」
# 2. 复制机器人的 Webhook 地址
# 3. 粘贴到下方
# 
# 示例：FEISHU_WEBHOOK = "https://open.feishu.cn/open-apis/bot/v2/hook/xxxxx"
FEISHU_WEBHOOK = ""  # ⚠️ 请在此处填写你的飞书 Webhook 地址

# ============= 回测配置 =============
BACKTEST_START = "2025-01-01"
BACKTEST_END = "2026-03-01"
INITIAL_CAPITAL = 100000
MAX_POSITION = 20

# ============= 日志配置 =============
LOG_LEVEL = "INFO"
LOG_FILE = "logs/stock_assistant.log"
