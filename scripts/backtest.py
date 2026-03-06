#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股选股策略历史回测模块
支持对选股策略进行历史回测，计算收益率、胜率等指标
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
import sys

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
HISTORY_DIR = DATA_DIR / "history"
REPORTS_DIR = DATA_DIR / "reports"

class BacktestEngine:
    """回测引擎"""
    
    def __init__(self, initial_capital: float = 1000000.0):
        """
        初始化回测引擎
        
        Args:
            initial_capital: 初始资金 (默认 100 万)
        """
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.positions: Dict[str, Dict[str, Any]] = {}  # 持仓
        self.trades: List[Dict[str, Any]] = []  # 交易记录
        self.daily_values: List[Dict[str, Any]] = []  # 每日净值
        
    def reset(self):
        """重置回测状态"""
        self.capital = self.initial_capital
        self.positions = {}
        self.trades = []
        self.daily_values = []
        
    def buy(self, stock_code: str, stock_name: str, price: float, 
            volume: int, date: str) -> bool:
        """
        买入股票
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            price: 买入价格
            volume: 买入股数
            date: 交易日期
            
        Returns:
            是否成功买入
        """
        cost = price * volume
        if cost > self.capital:
            # 资金不足，按最大可买数量买入
            volume = int(self.capital // price / 100) * 100  # 100 股整数倍
            if volume <= 0:
                return False
            cost = price * volume
        
        self.capital -= cost
        
        if stock_code in self.positions:
            self.positions[stock_code]['volume'] += volume
            self.positions[stock_code]['avg_price'] = (
                (self.positions[stock_code]['avg_price'] * self.positions[stock_code]['volume'] + cost) 
                / (self.positions[stock_code]['volume'] + volume)
            )
        else:
            self.positions[stock_code] = {
                'code': stock_code,
                'name': stock_name,
                'volume': volume,
                'avg_price': price,
                'buy_date': date
            }
        
        self.trades.append({
            'type': 'buy',
            'code': stock_code,
            'name': stock_name,
            'price': price,
            'volume': volume,
            'cost': cost,
            'date': date
        })
        
        return True
    
    def sell(self, stock_code: str, price: float, date: str, 
             sell_ratio: float = 1.0) -> bool:
        """
        卖出股票
        
        Args:
            stock_code: 股票代码
            price: 卖出价格
            date: 交易日期
            sell_ratio: 卖出比例 (0-1，默认全部卖出)
            
        Returns:
            是否成功卖出
        """
        if stock_code not in self.positions:
            return False
        
        position = self.positions[stock_code]
        sell_volume = int(position['volume'] * sell_ratio)
        if sell_volume <= 0:
            return False
        
        revenue = price * sell_volume
        self.capital += revenue
        
        profit = revenue - (position['avg_price'] * sell_volume)
        
        self.trades.append({
            'type': 'sell',
            'code': stock_code,
            'name': position['name'],
            'price': price,
            'volume': sell_volume,
            'revenue': revenue,
            'profit': profit,
            'date': date
        })
        
        if sell_ratio >= 1.0:
            del self.positions[stock_code]
        else:
            position['volume'] -= sell_volume
        
        return True
    
    def calculate_daily_value(self, current_prices: Dict[str, float], date: str):
        """
        计算当日总资产
        
        Args:
            current_prices: 当前各股票价格
            date: 日期
        """
        stock_value = sum(
            pos['volume'] * current_prices.get(pos['code'], pos['avg_price'])
            for pos in self.positions.values()
        )
        total_value = self.capital + stock_value
        
        self.daily_values.append({
            'date': date,
            'capital': self.capital,
            'stock_value': stock_value,
            'total_value': total_value,
            'position_count': len(self.positions)
        })
        
        return total_value
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取回测统计信息"""
        if not self.daily_values:
            return {}
        
        final_value = self.daily_values[-1]['total_value']
        total_return = (final_value - self.initial_capital) / self.initial_capital * 100
        
        # 计算最大回撤
        max_value = 0
        max_drawdown = 0
        for dv in self.daily_values:
            if dv['total_value'] > max_value:
                max_value = dv['total_value']
            drawdown = (max_value - dv['total_value']) / max_value * 100
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        # 计算胜率
        buy_trades = [t for t in self.trades if t['type'] == 'buy']
        sell_trades = [t for t in self.trades if t['type'] == 'sell' and 'profit' in t]
        winning_trades = [t for t in sell_trades if t['profit'] > 0]
        win_rate = len(winning_trades) / len(sell_trades) * 100 if sell_trades else 0
        
        # 计算总收益
        total_profit = sum(t.get('profit', 0) for t in sell_trades)
        
        return {
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return': round(total_return, 2),
            'max_drawdown': round(max_drawdown, 2),
            'win_rate': round(win_rate, 2),
            'total_trades': len(self.trades),
            'buy_count': len(buy_trades),
            'sell_count': len(sell_trades),
            'total_profit': round(total_profit, 2),
            'final_positions': len(self.positions)
        }


def load_history_data(start_date: str, end_date: str) -> List[Dict[str, Any]]:
    """
    加载历史数据
    
    Args:
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        
    Returns:
        历史数据列表
    """
    history_data = []
    
    # 遍历日期
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    
    current = start
    while current <= end:
        date_str = current.strftime('%Y-%m-%d')
        report_file = REPORTS_DIR / f"report_{date_str}.json"
        
        if report_file.exists():
            with open(report_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                data['report_date'] = date_str
                history_data.append(data)
        
        current += timedelta(days=1)
    
    return history_data


def run_backtest(strategy: str = 'aggressive', 
                 start_date: str = None,
                 end_date: str = None,
                 initial_capital: float = 1000000.0,
                 hold_days: int = 5) -> Dict[str, Any]:
    """
    运行回测
    
    Args:
        strategy: 策略类型 ('aggressive' | 'conservative')
        start_date: 开始日期 (默认 30 天前)
        end_date: 结束日期 (默认今天)
        initial_capital: 初始资金
        hold_days: 持仓天数
        
    Returns:
        回测结果
    """
    # 设置默认日期
    if not end_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    
    # 加载历史数据
    history_data = load_history_data(start_date, end_date)
    
    if not history_data:
        return {
            'error': f'未找到 {start_date} 至 {end_date} 的历史数据',
            'history_dir': str(HISTORY_DIR)
        }
    
    # 初始化回测引擎
    engine = BacktestEngine(initial_capital)
    
    # 回测主循环
    for i, report in enumerate(history_data):
        date = report['report_date']
        
        # 获取当日推荐股票
        if strategy in report:
            stocks = report[strategy].get('stocks', [])[:5]  # 取前 5 只
            
            # 买入信号
            if i % hold_days == 0:  # 每 hold_days 天调仓一次
                for stock in stocks:
                    engine.buy(
                        stock_code=stock['code'],
                        stock_name=stock['name'],
                        price=stock['price'],
                        volume=1000,  # 每只买 1000 股
                        date=date
                    )
            
            # 卖出信号 (持仓到期)
            if i >= hold_days:
                for code in list(engine.positions.keys()):
                    # 找到买入时的价格
                    buy_trade = next(
                        (t for t in engine.trades 
                         if t['type'] == 'buy' and t['code'] == code), 
                        None
                    )
                    if buy_trade:
                        # 使用当日价格卖出
                        sell_price = stock['price'] if stock['code'] == code else buy_trade['price']
                        engine.sell(code, sell_price, date)
        
        # 计算当日净值 (简化处理)
        current_prices = {s['code']: s['price'] for s in stocks} if stocks else {}
        engine.calculate_daily_value(current_prices, date)
    
    # 获取统计结果
    stats = engine.get_statistics()
    
    return {
        'strategy': strategy,
        'start_date': start_date,
        'end_date': end_date,
        'hold_days': hold_days,
        'statistics': stats,
        'daily_values': engine.daily_values,
        'trades': engine.trades
    }


def format_backtest_report(result: Dict[str, Any]) -> str:
    """格式化回测报告"""
    if 'error' in result:
        return f"❌ 回测失败：{result['error']}"
    
    stats = result.get('statistics', {})
    
    report = []
    report.append("=" * 50)
    report.append("📊 A 股选股策略历史回测报告")
    report.append("=" * 50)
    report.append("")
    report.append(f"📈 策略类型：{'🔥 激进型' if result['strategy'] == 'aggressive' else '🛡️ 稳健型'}")
    report.append(f"📅 回测区间：{result['start_date']} 至 {result['end_date']}")
    report.append(f"⏱️  持仓周期：{result['hold_days']} 天")
    report.append("")
    report.append("💰 资金情况")
    report.append(f"   初始资金：¥{stats.get('initial_capital', 0):,.2f}")
    report.append(f"   最终市值：¥{stats.get('final_value', 0):,.2f}")
    report.append(f"   总收益率：{stats.get('total_return', 0):+.2f}%")
    report.append("")
    report.append("📉 风险指标")
    report.append(f"   最大回撤：{stats.get('max_drawdown', 0):.2f}%")
    report.append(f"   胜率：{stats.get('win_rate', 0):.2f}%")
    report.append("")
    report.append("📝 交易统计")
    report.append(f"   总交易次数：{stats.get('total_trades', 0)}")
    report.append(f"   买入次数：{stats.get('buy_count', 0)}")
    report.append(f"   卖出次数：{stats.get('sell_count', 0)}")
    report.append(f"   实现盈利：¥{stats.get('total_profit', 0):,.2f}")
    report.append(f"   期末持仓：{stats.get('final_positions', 0)} 只")
    report.append("")
    report.append("=" * 50)
    
    return "\n".join(report)


# 命令行入口
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='A 股选股策略历史回测')
    parser.add_argument('--strategy', '-s', type=str, default='aggressive',
                        choices=['aggressive', 'conservative'],
                        help='策略类型')
    parser.add_argument('--start', type=str, default=None,
                        help='开始日期 (YYYY-MM-DD)')
    parser.add_argument('--end', type=str, default=None,
                        help='结束日期 (YYYY-MM-DD)')
    parser.add_argument('--capital', '-c', type=float, default=1000000,
                        help='初始资金')
    parser.add_argument('--hold-days', '-d', type=int, default=5,
                        help='持仓天数')
    parser.add_argument('--output', '-o', type=str, default=None,
                        help='输出文件路径')
    
    args = parser.parse_args()
    
    result = run_backtest(
        strategy=args.strategy,
        start_date=args.start,
        end_date=args.end,
        initial_capital=args.capital,
        hold_days=args.hold_days
    )
    
    report = format_backtest_report(result)
    print(report)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n💾 详细数据已保存至：{args.output}")
