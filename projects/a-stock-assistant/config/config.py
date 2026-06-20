#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股交易辅助系统 - 配置文件
"""

# ============= 数据配置 =============
DATA_SOURCE = "akshare"  # akshare / tencent / cache
DATA_DIR = "data"

# ============= AkShare 配置 =============
AKSHARE_RETRY_TIMES = 3  # 重试次数
AKSHARE_TIMEOUT = 30  # 请求超时（秒）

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
MIN_VOLUME_RATIO = 1.5  # 成交量放大要求
REQUIRE_MA_UPTREND = True  # 要求均线多头
REQUIRE_MAIN_BOARD = True  # 只选主板股票（排除创业板/科创板/北交所）
EXCLUDE_GEM = True  # 排除创业板 (300 开头)
EXCLUDE_STAR = True  # 排除科创板 (688 开头)

# ============= 分层筛选 - 流通市值（亿） =============
# 小盘股：50-200 亿
SMALL_CAP_MIN = 50
SMALL_CAP_MAX = 200
# 中盘股：200-1000 亿
MID_CAP_MIN = 200
MID_CAP_MAX = 1000
# 大盘股：1000-5000 亿
LARGE_CAP_MIN = 1000
LARGE_CAP_MAX = 5000
# 每层选股数量
CAP_LAYER_STOCK_COUNT = 5  # 每层选 5 只

# ============= 技术指标 =============
USE_TECHNICAL_INDICATORS = True
MA_PERIODS = [5, 10, 20, 60]

# ============= 飞书推送 =============
ENABLE_FEISHU_PUSH = True
PUSH_TIME = "15:30"
PUSH_TIME_CALL_AUCTION = "09:25"  # 集合竞价推送时间

# ============= 飞书 Webhook =============
# FEISHU_WEBHOOK = "https://open.feishu.cn/open-apis/bot/v2/hook/xxx"

# ============= 回测配置 =============
BACKTEST_START = "2025-01-01"
BACKTEST_END = "2026-03-01"
INITIAL_CAPITAL = 100000
MAX_POSITION = 20

# ============= 日志配置 =============
LOG_LEVEL = "INFO"
LOG_FILE = "logs/stock_assistant.log"
