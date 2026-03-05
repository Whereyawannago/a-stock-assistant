#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AKShare 数据源适配器
用于获取 A 股历史数据和板块数据
"""

import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import json
import time


class AKShareAdapter:
    """AKShare 数据源适配器"""
    
    def __init__(self):
        self.source = "akshare"
        self.version = ak.__version__
        print(f"AKShare 版本：{self.version}")
    
    def fetch_stock_history(self, symbol, start_date, end_date=None):
        """
        获取个股历史行情
        
        Args:
            symbol: 股票代码 (如 "002594")
            start_date: 开始日期 (如 "20260201")
            end_date: 结束日期 (如 "20260305")
        
        Returns:
            DataFrame 或 None
        """
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date or datetime.now().strftime("%Y%m%d")
            )
            
            if df.empty:
                return None
            
            # 标准化列名
            df = df.rename(columns={
                '日期': 'date',
                '收盘': 'close',
                '开盘': 'open',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'turnover',
                '涨跌幅': 'change_pct',
                '换手率': 'turnover_rate'
            })
            
            df['source'] = self.source
            return df
            
        except Exception as e:
            print(f"AKShare 获取历史数据失败 [{symbol}]: {e}")
            return None
    
    def fetch_stocks_batch(self, symbols, start_date, end_date=None):
        """
        批量获取多只股票历史数据
        
        Args:
            symbols: 股票代码列表
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            dict {symbol: DataFrame}
        """
        results = {}
        for i, symbol in enumerate(symbols):
            print(f"[{i+1}/{len(symbols)}] 获取 {symbol}...")
            df = self.fetch_stock_history(symbol, start_date, end_date)
            if df is not None:
                results[symbol] = df
            
            # 避免请求过快
            time.sleep(0.3)
        
        return results
    
    def fetch_industry_blocks(self):
        """
        获取行业板块列表
        
        Returns:
            DataFrame 或 None
        """
        try:
            df = ak.stock_board_industry_name_em()
            if df.empty:
                return None
            
            df['source'] = self.source
            print(f"✅ AKShare 获取到 {len(df)} 个行业板块")
            return df
            
        except Exception as e:
            print(f"AKShare 获取行业板块失败：{e}")
            return None
    
    def fetch_block_stocks(self, block_name):
        """
        获取板块成分股
        
        Args:
            block_name: 板块名称 (如 "半导体")
        
        Returns:
            DataFrame 或 None
        """
        try:
            df = ak.stock_board_industry_cons_em(symbol=block_name)
            if df.empty:
                return None
            
            df['source'] = self.source
            print(f"✅ AKShare 获取到 {len(df)} 只成分股 [{block_name}]")
            return df
            
        except Exception as e:
            print(f"AKShare 获取成分股失败 [{block_name}]: {e}")
            return None
    
    def fetch_sector_fund_flow(self, indicator="当日"):
        """
        获取板块资金流向排名
        
        Args:
            indicator: 时间周期 ("当日", "3 日", "5 日", "10 日")
        
        Returns:
            DataFrame 或 None
        """
        try:
            df = ak.stock_sector_fund_flow_rank(indicator=indicator)
            if df.empty:
                return None
            
            df['source'] = self.source
            print(f"✅ AKShare 获取到 {len(df)} 个板块资金流向 [{indicator}]")
            return df
            
        except Exception as e:
            print(f"AKShare 获取资金流向失败：{e}")
            return None
    
    def fetch_realtime_quotes(self, symbols):
        """
        获取实时行情 (备用方案)
        
        Args:
            symbols: 股票代码列表
        
        Returns:
            DataFrame 或 None
        """
        try:
            df = ak.stock_zh_a_spot_em()
            if df.empty:
                return None
            
            # 筛选指定股票
            if symbols:
                df = df[df['代码'].isin(symbols)]
            
            df['source'] = self.source
            print(f"✅ AKShare 获取到 {len(df)} 只股票实时行情")
            return df
            
        except Exception as e:
            print(f"AKShare 获取实时行情失败：{e}")
            return None
    
    def save_to_csv(self, df, filepath):
        """保存数据到 CSV"""
        if df is not None and not df.empty:
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            print(f"✅ 数据已保存：{filepath}")
    
    def save_to_json(self, df, filepath):
        """保存数据到 JSON"""
        if df is not None and not df.empty:
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            df.to_json(filepath, force_ascii=False, orient='records', indent=2)
            print(f"✅ 数据已保存：{filepath}")


# ============== 便捷函数 ==============

def fetch_history(symbol, start_date, end_date=None):
    """便捷函数：获取历史数据"""
    adapter = AKShareAdapter()
    return adapter.fetch_stock_history(symbol, start_date, end_date)


def fetch_batch(symbols, start_date, end_date=None):
    """便捷函数：批量获取历史数据"""
    adapter = AKShareAdapter()
    return adapter.fetch_stocks_batch(symbols, start_date, end_date)


def fetch_blocks():
    """便捷函数：获取行业板块"""
    adapter = AKShareAdapter()
    return adapter.fetch_industry_blocks()


# ============== 测试 ==============

if __name__ == "__main__":
    print("=" * 60)
    print("AKShare 数据源适配器测试")
    print("=" * 60)
    
    adapter = AKShareAdapter()
    
    # 测试 1: 获取历史数据
    print("\n1️⃣  测试：获取比亚迪历史数据")
    print("-" * 40)
    df = adapter.fetch_stock_history("002594", "20260201")
    if df is not None:
        print(f"✅ 获取到 {len(df)} 条记录")
        print(df[['date', 'close', 'change_pct', 'volume']].tail())
    
    # 测试 2: 批量获取
    print("\n2️⃣  测试：批量获取股票数据")
    print("-" * 40)
    symbols = ["002594", "300750", "688981"]
    results = adapter.fetch_stocks_batch(symbols, "20260201")
    print(f"✅ 成功获取 {len(results)} 只股票数据")
    
    # 测试 3: 获取行业板块
    print("\n3️⃣  测试：获取行业板块")
    print("-" * 40)
    blocks = adapter.fetch_industry_blocks()
    if blocks is not None:
        print(f"板块数量：{len(blocks)}")
    
    # 测试 4: 获取板块成分股
    print("\n4️⃣  测试：获取半导体板块成分股")
    print("-" * 40)
    stocks = adapter.fetch_block_stocks("半导体")
    if stocks is not None:
        print(f"成分股数量：{len(stocks)}")
        print(stocks[['代码', '名称', '最新价', '涨跌幅']].head())
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
