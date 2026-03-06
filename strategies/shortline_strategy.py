#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股短线交易策略
基于连板、弱转强、凹字板等经典模式
"""

from datetime import datetime
from pathlib import Path
import json


class ShortLineStrategy:
    """短线交易策略类"""
    
    def __init__(self):
        # 策略配置
        self.config = {
            # 1. 首板不看，二板留意
            'ignore_first_board': True,  # 忽略首板
            'watch_second_board': True,  # 留意二板
            
            # 2. 主做 2-3 连板，3-4 连板，以及更高风向标
            'target_board_range': (2, 4),  # 目标连板区间
            'watch_high_board': True,  # 关注高位风向标（5 板以上）
            
            # 3. 一字板不做，重点做爆量后的弱转强
            'avoid_yizi_board': True,  # 避免一字板
            'focus_weak_to_strong': True,  # 重点关注弱转强
            
            # 4. 精通市场凹字板，弱转强的把握
            'focus_aizi_board': True,  # 关注凹字板（N 型反包）
            
            # 5. 只做模式内交易
            'strict_mode': True,  # 严格模式，只选符合所有条件的
        }
        
        # 量比阈值
        self.volume_threshold = {
            'explosive_volume': 2.0,  # 爆量：量比>2
            'weak_turn_strong': 1.5,  # 弱转强：量比>1.5
            'aizi_pattern': 1.3,  # 凹字板：量比>1.3
        }
    
    def select_stocks(self, stocks, yesterday_stocks=None):
        """
        根据策略筛选股票
        
        参数:
            stocks: 今日股票列表
            yesterday_stocks: 昨日股票列表（用于判断连板）
        
        返回:
            selected: 筛选后的股票列表
        """
        selected = []
        
        for stock in stocks:
            # 检查是否符合策略
            if self.check_stock(stock, yesterday_stocks):
                selected.append(stock)
        
        # 按优先级排序
        selected.sort(key=lambda x: self.calculate_score(x), reverse=True)
        
        return selected
    
    def check_stock(self, stock, yesterday_stocks=None):
        """
        检查单只股票是否符合策略
        
        参数:
            stock: 股票数据
            yesterday_stocks: 昨日股票数据
        
        返回:
            bool: 是否符合策略
        """
        # 基础数据
        change_pct = stock.get('change_pct', 0)
        volume_ratio = stock.get('volume_ratio', 1)
        turnover = stock.get('turnover', 0)
        
        # 获取连板数
        board_count = self.get_board_count(stock, yesterday_stocks)
        
        # 检查是否一字板
        is_yizi = self.check_yizi_board(stock)
        
        # 检查是否弱转强
        is_weak_to_strong = self.check_weak_to_strong(stock, yesterday_stocks)
        
        # 检查是否凹字板
        is_aizi = self.check_aizi_pattern(stock, yesterday_stocks)
        
        # ========== 策略 1: 首板不看，二板留意 ==========
        if self.config['ignore_first_board'] and board_count == 1:
            return False
        
        # ========== 策略 2: 主做 2-3、3-4 连板，关注高位风向标 ==========
        min_board, max_board = self.config['target_board_range']
        if board_count >= min_board and board_count <= max_board:
            pass  # 符合目标区间
        elif self.config['watch_high_board'] and board_count >= 5:
            pass  # 高位风向标
        elif board_count == 2 and self.config['watch_second_board']:
            pass  # 二板留意
        else:
            return False
        
        # ========== 策略 3: 一字板不做 ==========
        if self.config['avoid_yizi_board'] and is_yizi:
            return False
        
        # ========== 策略 3: 重点做爆量后的弱转强 ==========
        if self.config['focus_weak_to_strong']:
            if is_weak_to_strong and volume_ratio >= self.volume_threshold['weak_turn_strong']:
                pass  # 符合弱转强 + 爆量
            elif not is_weak_to_strong and board_count < 3:
                # 非弱转强的低连板需要爆量
                if volume_ratio < self.volume_threshold['explosive_volume']:
                    return False
        
        # ========== 策略 4: 凹字板 ==========
        if self.config['focus_aizi_board'] and is_aizi:
            # 凹字板是加分项，不是必须项
            pass
        
        # ========== 基础筛选 ==========
        # 涨停股（涨幅>9.5%）
        if change_pct < 9.5:
            return False
        
        # 成交额要求
        if turnover < 50000000:  # 至少 5000 万
            return False
        
        return True
    
    def get_board_count(self, stock, yesterday_stocks):
        """
        获取股票连板数
        
        参数:
            stock: 今日股票数据
            yesterday_stocks: 昨日股票数据
        
        返回:
            int: 连板数
        """
        if not yesterday_stocks:
            return 1
        
        # 查找昨日是否有这只股票
        stock_code = stock.get('code')
        for ys in yesterday_stocks:
            if ys.get('code') == stock_code:
                # 昨日也涨停，连板数 +1
                if ys.get('change_pct', 0) >= 9.5:
                    return ys.get('board_count', 1) + 1
                else:
                    return 1
        
        return 1
    
    def check_yizi_board(self, stock):
        """
        检查是否一字板
        
        一字板特征：
        - 开盘即涨停
        - 成交量极小
        - 换手率低
        """
        volume_ratio = stock.get('volume_ratio', 1)
        turnover_rate = stock.get('turnover_rate', 0)
        
        # 量比<0.5 且 换手率<1% 视为一字板
        if volume_ratio < 0.5 and turnover_rate < 1:
            return True
        
        return False
    
    def check_weak_to_strong(self, stock, yesterday_stocks):
        """
        检查是否弱转强
        
        弱转强特征：
        - 昨日烂板或尾盘勉强涨停
        - 今日高开或快速涨停
        - 成交量放大
        """
        if not yesterday_stocks:
            return False
        
        stock_code = stock.get('code')
        for ys in yesterday_stocks:
            if ys.get('code') == stock_code:
                yesterday_change = ys.get('change_pct', 0)
                yesterday_volume = ys.get('volume_ratio', 1)
                
                # 昨日涨停但量很大（烂板）
                if yesterday_change >= 9.5 and yesterday_volume > 2.0:
                    # 今日继续涨停
                    if stock.get('change_pct', 0) >= 9.5:
                        return True
                
                # 昨日大涨但未涨停（7-9%）
                if 7 <= yesterday_change < 9.5:
                    # 今日涨停
                    if stock.get('change_pct', 0) >= 9.5:
                        return True
        
        return False
    
    def check_aizi_pattern(self, stock, yesterday_stocks):
        """
        检查是否凹字板（N 型反包）
        
        凹字板特征：
        - 前日涨停
        - 昨日调整（下跌或小幅上涨）
        - 今日反包涨停
        """
        if not yesterday_stocks:
            return False
        
        stock_code = stock.get('code')
        
        # 需要前日数据，这里简化判断
        # 实际应用中需要更多历史数据
        for ys in yesterday_stocks:
            if ys.get('code') == stock_code:
                yesterday_change = ys.get('change_pct', 0)
                
                # 昨日调整（-3% 到 3%）
                if -3 <= yesterday_change <= 3:
                    # 今日涨停反包
                    if stock.get('change_pct', 0) >= 9.5:
                        return True
        
        return False
    
    def calculate_score(self, stock):
        """
        计算股票综合得分
        
        评分维度:
        - 连板数 (30%)
        - 弱转强 (25%)
        - 爆量程度 (20%)
        - 成交额 (15%)
        - 凹字板 (10%)
        """
        board_count = stock.get('board_count', 1)
        volume_ratio = stock.get('volume_ratio', 1)
        turnover = stock.get('turnover', 0)
        
        # 连板得分
        if 2 <= board_count <= 4:
            board_score = 100
        elif board_count >= 5:
            board_score = 90  # 高位股稍低
        elif board_count == 2:
            board_score = 80
        else:
            board_score = 50
        
        # 弱转强得分
        weak_strong = stock.get('is_weak_to_strong', False)
        weak_score = 100 if weak_strong else 60
        
        # 爆量得分
        if volume_ratio >= 2.0:
            volume_score = 100
        elif volume_ratio >= 1.5:
            volume_score = 80
        elif volume_ratio >= 1.0:
            volume_score = 60
        else:
            volume_score = 40
        
        # 成交额得分
        if turnover >= 500000000:  # 5 亿
            turnover_score = 100
        elif turnover >= 200000000:  # 2 亿
            turnover_score = 80
        elif turnover >= 100000000:  # 1 亿
            turnover_score = 60
        else:
            turnover_score = 40
        
        # 凹字板得分
        aizi = stock.get('is_aizi_pattern', False)
        aizi_score = 100 if aizi else 60
        
        # 综合得分
        total_score = (
            board_score * 0.30 +
            weak_score * 0.25 +
            volume_score * 0.20 +
            turnover_score * 0.15 +
            aizi_score * 0.10
        )
        
        return round(total_score, 2)


def load_yesterday_data():
    """加载昨日股票数据"""
    data_dir = Path("data/stocks")
    
    # 查找昨天的文件
    from datetime import timedelta
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
    
    # 尝试多个可能的文件名
    for pattern in [f"stocks_{yesterday}.json", f"stocks_{yesterday.replace('-', '')}.json"]:
        filepath = data_dir / pattern
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    return None


if __name__ == "__main__":
    print("=" * 60)
    print("A 股短线交易策略测试")
    print("=" * 60)
    
    # 创建策略实例
    strategy = ShortLineStrategy()
    
    print("\n📋 策略配置:")
    print(f"  1. 首板不看，二板留意：{strategy.config['ignore_first_board']}")
    print(f"  2. 主做连板区间：{strategy.config['target_board_range']}")
    print(f"  3. 避免一字板：{strategy.config['avoid_yizi_board']}")
    print(f"  4. 关注弱转强：{strategy.config['focus_weak_to_strong']}")
    print(f"  5. 关注凹字板：{strategy.config['focus_aizi_board']}")
    
    print("\n✅ 策略模块加载成功！")
