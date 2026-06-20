#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据获取重试脚本
当主程序失败时，尝试多种备选方案获取数据
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime
import subprocess
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("RetryFetch")

PROJECT_DIR = Path(__file__).parent.parent
DATA_DIR = PROJECT_DIR / "data" / "blocks"


def fetch_with_timeout(url, timeout=30):
    """使用 agent-browser 获取页面数据"""
    try:
        # 打开页面
        subprocess.run(
            ["agent-browser", "open", url],
            capture_output=True, timeout=15
        )
        time.sleep(2)
        
        # 获取内容
        result = subprocess.run(
            ["agent-browser", "eval", "document.body.innerText"],
            capture_output=True, text=True, timeout=15
        )
        
        return result.stdout.strip().strip('"')
    except Exception as e:
        logger.error(f"获取失败：{e}")
        return None


def save_data(blocks, source="retry"):
    """保存数据"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d')
    filepath = DATA_DIR / f"blocks_{timestamp}_{source}.json"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(blocks, f, ensure_ascii=False, indent=2)
    
    logger.info(f"✅ 数据已保存：{filepath}")
    return filepath


def retry_main():
    """重试获取数据"""
    logger.info("=" * 60)
    logger.info("数据获取重试 - 开始")
    logger.info("=" * 60)
    
    urls = [
        "https://stockapp.finance.qq.com/mstats/?id=stats_index",
        "https://stockapp.finance.qq.com/mstats/?id=hy_second",
    ]
    
    for i, url in enumerate(urls, 1):
        logger.info(f"尝试方案 {i}/{len(urls)}: {url}")
        
        text = fetch_with_timeout(url)
        if text:
            logger.info(f"✅ 方案 {i} 成功获取数据")
            # 这里可以添加数据解析逻辑
            # 简化版本：直接保存原始数据
            save_data({"raw_text": text[:10000], "source": url}, source=f"retry_{i}")
            return True
        else:
            logger.warning(f"❌ 方案 {i} 失败")
    
    logger.error("❌ 所有方案都失败了")
    return False


if __name__ == "__main__":
    success = retry_main()
    sys.exit(0 if success else 1)
