#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股交易辅助系统 - 主程序入口
每日收盘后自动运行，分析板块资金流向，推荐强势股票
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

# 使用 AkShare 数据源
from scripts.fetch_blocks_akshare import fetch_industry_blocks, save_blocks
from scripts.fetch_stocks_akshare import fetch_stocks_in_blocks
from scripts.analyze import analyze_blocks, select_stocks
from scripts.report import generate_report, send_feishu_push
from scripts.save_history import save_daily_report


def setup_logging():
    """配置日志"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("logs/stock_assistant.log"),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("AStockAssistant")


def main():
    """主函数"""
    logger = setup_logging()
    logger.info("=" * 60)
    logger.info("A 股交易辅助系统 - 开始运行")
    logger.info("=" * 60)
    
    try:
        # 步骤 1: 获取板块数据
        logger.info("步骤 1: 获取板块数据...")
        blocks_data = fetch_industry_blocks()
        if not blocks_data:
            logger.warning("AkShare 获取失败，尝试使用缓存数据...")
            # 降级：使用缓存数据
            from scripts.fetch_blocks_cache import load_cached_blocks
            blocks_data = load_cached_blocks()
            if not blocks_data:
                logger.error("获取板块数据失败（AkShare 和缓存都失败）")
                return False
            logger.info(f"使用缓存数据：{len(blocks_data)} 个板块")
        else:
            logger.info(f"获取到 {len(blocks_data)} 个板块数据")
        
        # 步骤 2: 分析板块
        logger.info("步骤 2: 分析板块...")
        aggressive_blocks, conservative_blocks = analyze_blocks(blocks_data)
        logger.info(f"激进型板块：{len(aggressive_blocks)} 个")
        logger.info(f"稳健型板块：{len(conservative_blocks)} 个")
        
        # 步骤 3: 获取个股数据
        logger.info("步骤 3: 获取板块成分股...")
        all_stocks = fetch_stocks_in_blocks(aggressive_blocks + conservative_blocks)
        logger.info(f"获取到 {len(all_stocks)} 只股票")
        
        # 步骤 4: 筛选股票
        logger.info("步骤 4: 筛选股票...")
        aggressive_stocks = select_stocks(all_stocks, strategy="aggressive", top_n=5)
        conservative_stocks = select_stocks(all_stocks, strategy="conservative", top_n=5)
        logger.info(f"激进型推荐：{len(aggressive_stocks)} 只")
        logger.info(f"稳健型推荐：{len(conservative_stocks)} 只")
        
        # 步骤 4.5: 短线策略选股（新增）
        try:
            logger.info("步骤 4.5: 短线策略选股...")
            from scripts.analyze import select_shortline_stocks
            shortline_stocks = select_shortline_stocks(all_stocks, top_n=10)
            logger.info(f"短线策略推荐：{len(shortline_stocks)} 只")
        except Exception as e:
            logger.warning(f"短线策略选股失败：{e}")
            shortline_stocks = []
        
        # 步骤 5: 生成报告
        logger.info("步骤 5: 生成报告...")
        report = generate_report(
            date=datetime.now().strftime("%Y-%m-%d"),
            aggressive_blocks=aggressive_blocks,
            conservative_blocks=conservative_blocks,
            aggressive_stocks=aggressive_stocks,
            conservative_stocks=conservative_stocks,
            shortline_stocks=shortline_stocks  # 新增短线策略
        )
        
        # 步骤 6: 发送飞书推送
        logger.info("步骤 6: 发送飞书推送...")
        if send_feishu_push(report):
            logger.info("✅ 推送成功")
        else:
            logger.warning("⚠️ 推送失败")
        
        # 步骤 7: 保存历史数据 (用于回测)
        logger.info("步骤 7: 保存历史数据...")
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            history_path = save_daily_report(today)
            if history_path:
                logger.info(f"✅ 历史数据已保存：{history_path}")
            else:
                logger.warning("⚠️ 历史数据保存失败")
        except Exception as e:
            logger.warning(f"保存历史数据异常：{e}")
        
        logger.info("=" * 60)
        logger.info("A 股交易辅助系统 - 运行完成")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"运行失败：{e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
