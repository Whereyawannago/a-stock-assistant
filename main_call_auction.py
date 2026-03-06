#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股集合竞价分析系统 - 主程序入口
每天早上 9:25 自动运行，分析集合竞价资金流向，推荐强势股票
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from scripts.fetch_call_auction import fetch_call_auction_blocks, fetch_call_auction_stocks
from scripts.analyze_call_auction import analyze_call_auction_blocks, select_call_auction_stocks, save_call_auction_analysis
from scripts.report_call_auction import generate_call_auction_report, send_feishu_push


def setup_logging():
    """配置日志"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("logs/call_auction.log"),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("CallAuctionAssistant")


def main():
    """主函数"""
    logger = setup_logging()
    logger.info("=" * 60)
    logger.info("A 股集合竞价分析系统 - 开始运行")
    logger.info(f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    try:
        # 步骤 1: 获取集合竞价板块数据
        logger.info("步骤 1: 获取集合竞价板块数据...")
        blocks_data = fetch_call_auction_blocks()
        if not blocks_data:
            logger.error("❌ 获取集合竞价板块数据失败")
            return False
        logger.info(f"✅ 获取到 {len(blocks_data)} 个板块数据")
        
        # 步骤 2: 分析板块，选出资金流入前 5
        logger.info("步骤 2: 分析板块，选出资金流入前 5...")
        top_blocks = analyze_call_auction_blocks(blocks_data)
        if len(top_blocks) < 5:
            logger.warning(f"⚠️ 有效板块数量不足 5 个：{len(top_blocks)}")
        logger.info(f"✅ 选中 {len(top_blocks)} 个板块")
        
        # 步骤 3: 获取选中板块的成分股
        logger.info("步骤 3: 获取板块成分股...")
        block_names = [b['name'] for b in top_blocks]
        stocks = fetch_call_auction_stocks(block_names)
        if not stocks:
            logger.error("❌ 获取成分股数据失败")
            return False
        logger.info(f"✅ 获取到 {len(stocks)} 只股票")
        
        # 步骤 4: 筛选资金买入意愿强烈的股票
        logger.info("步骤 4: 筛选股票 (5-10 只)...")
        selected_stocks = select_call_auction_stocks(stocks, top_n=10)
        if not selected_stocks:
            logger.warning("⚠️ 未筛选出符合条件的股票")
            selected_stocks = stocks[:5]  # 降级处理
        logger.info(f"✅ 筛选出 {len(selected_stocks)} 只股票")
        
        # 步骤 5: 保存分析结果
        logger.info("步骤 5: 保存分析结果...")
        analysis_path = save_call_auction_analysis(top_blocks, selected_stocks)
        if analysis_path:
            logger.info(f"✅ 分析结果已保存：{analysis_path}")
        else:
            logger.warning("⚠️ 分析结果保存失败")
        
        # 步骤 6: 生成报告
        logger.info("步骤 6: 生成报告...")
        report = generate_call_auction_report(top_blocks, selected_stocks)
        
        # 步骤 7: 发送飞书推送
        logger.info("步骤 7: 发送飞书推送...")
        if send_feishu_push(report):
            logger.info("✅ 推送成功")
        else:
            logger.warning("⚠️ 推送失败")
        
        logger.info("=" * 60)
        logger.info("A 股集合竞价分析系统 - 运行完成")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 运行失败：{e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
