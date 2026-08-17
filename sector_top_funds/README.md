# A 股板块资金净流入 Top 5 + 板块下个股 Top 20（手动执行版）

通过 AkShare 获取**当日 A 股资金净流入 Top 5 行业板块**，并列出每个板块下**资金净流入 Top 20 个股**，已涨停的个股标注首次封板时间。

> 手动执行。耗时约 5-30 秒（取决于网络与是否需要 fallback）。

---

## 1. 安装

```bash
pip install akshare pandas
```

需要 Python 3.8+。

---

## 2. 运行

```bash
python3 sector_top_funds.py
```

输出示例：

```
📡 执行时间：2026-08-17 12:05:56

【1/2】拉取板块资金净流入 Top 5 ...
      ✓ 数据源=THS  板块数=5

【2/2】拉取今日涨停池（含首次封板时间）...
      ✓ 今日涨停 78 只

================================================================
📊 A股板块资金净流入 TOP5
================================================================

▎板块 #1 : 半导体    板块净流入: 228.20亿   板块涨跌幅: +3.86%
   领涨股: 创达新材   涨幅 +23.87%   🔥涨停[创业板/科创板 20%]

▎板块 #2 : 光学光电子    板块净流入: 22.18亿  板块涨跌幅: +1.83%
   ...
```

---

## 3. 数据源说明

脚本按以下顺序**自动选可用通道**（机房 IP 不被封时优先用 EM，否则 fallback 到 THS）：

| 用途 | 主通道（EM/东财） | 备通道（THS/同花顺） | 备注 |
|---|---|---|---|
| 板块资金净流入排序 | `stock_board_industry_name_em()` | `stock_board_industry_summary_ths()` | THS 列名 `净流入`（亿元） |
| 行业资金流详情 | `stock_fund_flow_industry()` | — | EM `净额` 列（亿元） |
| 板块成份股 | `stock_board_industry_cons_em(symbol=...)` | ❌ **无公开 THS 替代** | 依赖 `push2.eastmoney.com` |
| 个股资金流排名 | `stock_individual_fund_flow_rank_em(...)` | ❌ **无公开 THS 替代** | 依赖 `push2.eastmoney.com` |
| 今日涨停池 + 首次封板时间 | `stock_zt_pool_em(date=YYYYMMDD)` | `stock_zt_pool_strong_em(...)` | EM/THS 列名可能略不同 |

**关键限制**：`push2.eastmoney.com` 整段 IP（包含云机房 Tencent Tokyo 段）会被 502 Bad Gateway 拦截。
如果你在**住宅宽带/公司网**下运行，EM 通道全可用；脚本会自动优先走 EM 并拿到完整数据。
如果只能拿到 THS 或部分 EM，脚本会优雅降级并在每行标注「⚠ 板块成份股接口在当前网络下不可用」。

---

## 4. 输出列

### 板块层
| 字段 | 来源 |
|---|---|
| 板块 #i | 排名 |
| 板块名 | 行业名称（如「半导体」） |
| 板块净流入 | 亿元 |
| 板块涨跌幅 | % |
| 领涨股 | 板块内单日涨幅最大个股（THS 提供） |
| 领涨股涨跌幅 | % |
| 🔥 涨停标注 | 自动判断（主板 ≥9.95% / 创板 ≥19.95%） |

### 个股层（依赖 EM 通道）
| 字段 | 来源 |
|---|---|
| 代码 | 6 位股票代码 |
| 名称 | 股票简称 |
| 最新价 | 元 |
| 涨跌幅 | % |
| 主力净流入 | 元 |
| 🔥 涨停[HH:MM] | 首次封板时间，HH:MM 格式 |

---

## 5. 自定义参数

修改脚本顶部常量：

```python
TOP_N_SECTORS = 5              # 取前几个板块
TOP_N_STOCKS_PER_SECTOR = 20   # 每个板块下取前几个个股
RETRY_TIMES = 2                # 单接口重试次数
RETRY_DELAY = 2                # 重试间隔秒数
```

---

## 6. 常见问题

### Q1: 报 `Connection aborted. Remote end closed connection without response`
机房 IP 被东财 CDN 加入黑名单。本地住宅网络不会有这个问题。

### Q2: 报 `Expecting value: line 1 column 1 (char 0)`
东财接口返回空 HTML（被 502）。脚本会自动 fallback 到 THS。

### Q3: 板块下 Top 20 个股显示 `⚠ 在本机被封`
当前网络无法访问 `push2.eastmoney.com`，无法拿到板块成份股 + 个股资金流排名。
- **本地住宅网络**：直接可跑（你提到"在本地调用东财接口"）
- **本云**：需要切代理或等 IP 出黑名单

### Q4: 涨停池为空
非交易日 / 节假日 / 涨停家数为 0。脚本会输出「✓ 今日涨停 0 只」，这是正常状态。

### Q5: 安装 akshare 失败
```bash
pip install --upgrade pip
pip install akshare pandas
```
如果还失败，可能是 Python 版本过低（要求 3.8+）。

---

## 7. 定时任务（可选）

如果你想每天自动跑：

```cron
# crontab -e
# 每个交易日 14:50 跑一次 (A股收盘后 15:00 整理数据)
50 14 * * 1-5 cd /path/to/repo && /usr/bin/python3 sector_top_funds.py >> logs/sector_funds.log 2>&1
```

非交易日不会报错（涨停池为空但其它数据仍正常）。

---

## License

MIT — 仅用于学习与个人研究，不构成任何投资建议。