# A 股交易辅助系统 📈

> 基于板块资金流向分析的选股策略工具

**⚠️ 免责声明：** 本工具仅供学习参考，不构成投资建议。股市有风险，投资需谨慎！

---

## 📋 功能特性

### 🌅 集合竞价分析（新增）
- ⏰ **9:25 自动分析**：集合竞价结束后立即分析
- 💰 **资金流入板块**：选出资金流入前 5 的板块
- 🔥 **强势个股**：在强势板块中选出 5-10 只资金买入意愿强烈的股票
- 📤 **实时推送**：飞书实时推送分析报告

### 📈 收盘分析
- ✅ **板块分析**：每日收盘后分析板块资金流向
- ✅ **强势板块筛选**：基于涨幅 + 资金净流入评分
- ✅ **个股推荐**：
  - 🚀 激进型：3-5 只强势股
  - 🛡️ 稳健型：3-5 只潜力股
- ✅ **飞书推送**：每日选股报告自动推送
- ✅ **历史回测**：验证策略有效性

---

## 🚀 快速开始

### 1. 环境准备

```bash
# Python 3.9+
python3 --version

# 安装依赖
pip3 install -r requirements.txt

# 安装 agent-browser（用于数据获取）
npm install -g agent-browser
agent-browser install
```

### 2. 配置文件

```bash
# 复制配置模板
cp config/config.example.py config/config.py

# 编辑配置（飞书推送等）
vim config/config.py
```

### 3. 运行程序

#### 🌅 集合竞价分析（9:25）

```bash
# 一键运行集合竞价分析
python3 main_call_auction.py

# 或者分步运行
python3 scripts/fetch_call_auction.py
python3 scripts/analyze_call_auction.py
python3 scripts/report_call_auction.py
```

#### 📈 收盘分析（15:30）

```bash
# 获取当日数据
python3 scripts/fetch_blocks.py
python3 scripts/fetch_stocks.py

# 分析筛选
python3 scripts/analyze.py

# 生成报告
python3 scripts/report.py

# 或者一键运行
python3 main.py
```

---

## 📊 策略说明

### 激进型策略
- 选择当日涨幅前 5 的板块
- 板块内选择领涨股
- 成交量放大 > 50%
- 适合风险承受能力强的用户

### 稳健型策略
- 选择资金净流入前 5 的板块
- 板块内选择低位启动股
- 技术指标良好（MA 多头排列）
- 适合稳健投资者

---

## 📁 目录结构

```
a-stock-assistant/
├── README.md                    # 本文件
├── main.py                      # 收盘分析主程序
├── main_call_auction.py         # 集合竞价主程序（新增）
├── requirements.txt             # Python 依赖
├── config/
│   ├── config.py                # 配置文件
│   └── config.example.py        # 配置模板
├── scripts/
│   ├── fetch_blocks.py          # 获取板块数据
│   ├── fetch_stocks.py          # 获取个股数据
│   ├── analyze.py               # 分析筛选
│   ├── report.py                # 生成报告
│   ├── fetch_call_auction.py    # 获取集合竞价数据（新增）
│   ├── analyze_call_auction.py  # 分析集合竞价（新增）
│   ├── report_call_auction.py   # 集合竞价报告（新增）
│   └── setup_cron.sh            # 定时任务设置（新增）
├── strategies/
│   ├── block_score.py           # 板块评分
│   └── stock_score.py           # 个股评分
├── data/                        # 数据存储（自动创建）
│   ├── blocks/                 # 板块数据
│   ├── stocks/                 # 个股数据
│   └── backtest/               # 回测数据
└── docs/
    ├── strategy.md              # 收盘策略说明
    └── call_auction_strategy.md # 集合竞价策略（新增）
```

---

## ⏰ 定时任务

### 🌅 集合竞价任务（9:25）

```bash
# 方式 1: 使用设置脚本（推荐）
cd scripts
./setup_cron.sh

# 方式 2: 手动添加 crontab
25 9 * * 1-5 cd /root/.openclaw/workspace/projects/a-stock-assistant && python3 main_call_auction.py
```

### 📈 收盘分析任务（15:30）

```bash
# 每个交易日 15:30 运行（收盘后）
30 15 * * 1-5 cd /path/to/a-stock-assistant && python3 main.py
```

---

## 📈 回测功能

### 快速回测

```bash
# 进入脚本目录
cd scripts

# 激进型策略回测 (最近 30 天)
./backtest.sh -s aggressive

# 稳健型策略回测
./backtest.sh -s conservative
```

### 自定义回测

```bash
# 指定回测区间
./backtest.sh -s aggressive --start 2026-02-01 --end 2026-03-01

# 调整初始资金和持仓周期
./backtest.sh -s conservative -c 500000 -d 3

# 输出详细数据到 JSON 文件
./backtest.sh -s aggressive -o backtest_result.json
```

### 生成模拟数据 (测试用)

```bash
# 生成 60 天模拟历史数据
./backtest.sh --mock 60
```

### 查看历史报告

```bash
# 列出所有历史报告
./backtest.sh -l
```

### 回测指标说明

| 指标 | 说明 |
|------|------|
| 总收益率 | 回测期间总收益百分比 |
| 最大回撤 | 最大资产下跌幅度 |
| 胜率 | 盈利交易占比 |
| 总交易次数 | 买入 + 卖出总次数 |
| 实现盈利 | 已平仓交易的总盈利 |

### 回测报告示例

```
==================================================
📊 A 股选股策略历史回测报告
==================================================

📈 策略类型：🔥 激进型
📅 回测区间：2026-02-01 至 2026-03-01
⏱️  持仓周期：5 天

💰 资金情况
   初始资金：¥1,000,000.00
   最终市值：¥1,156,780.50
   总收益率：+15.68%

📉 风险指标
   最大回撤：-8.23%
   胜率：62.50%

📝 交易统计
   总交易次数：24
   买入次数：12
   卖出次数：12
   实现盈利：¥156,780.50
   期末持仓：3 只

==================================================
```

---

## 🔧 常见问题

### Q: 数据获取失败？
A: 检查网络连接，确保 agent-browser 已安装

### Q: 飞书推送失败？
A: 检查配置文件中的飞书 webhook 是否正确

### Q: 策略效果不好？
A: 可以调整策略参数，见 `config/config.py`

---

## 📝 更新日志

- 2026-03-02: 项目初始化，基础功能完成

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

MIT License

---

**作者:** 十七 & 快乐的大牛子
**创建时间:** 2026-03-02
