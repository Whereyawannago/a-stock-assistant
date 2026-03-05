# A 股实时查询技能

查询 A 股（沪深）股票实时行情数据。

---

## 📡 数据源

使用 **新浪财经免费 API**，无需 API key：
- 上交所：`http://hq.sinajs.cn/list=sh{代码}`
- 深交所：`http://hq.sinajs.cn/list=sz{代码}`

---

## 🎯 使用方法

### 查询单只股票

**用户**: `查询 600519` 或 `贵州茅台股价`

**步骤**:
1. 识别股票代码（6 位数字）或股票名称
2. 判断交易所（6 开头=sh，0/3 开头=sz）
3. 调用 API 获取数据
4. 解析并格式化返回

**示例命令**:
```bash
curl -s "http://hq.sinajs.cn/list=sh600519" | iconv -f gb2312 -t utf8
```

### 查询多只股票

**用户**: `查询 600519,000858,300750`

批量查询，每只股票一行展示。

---

## 📊 API 返回格式

```javascript
var hq_str_sh600519="贵州茅台，2150.00,2140.00,2165.50,2180.00,2145.00,2165.50,2164.00,2165.50,2165.50,1234567,2654321000,..."
```

**字段解析**（逗号分隔）:
| 索引 | 字段 | 说明 |
|------|------|------|
| 0 | 股票名称 | 如"贵州茅台" |
| 1 | 今日开盘价 | |
| 2 | 昨日收盘价 | |
| 3 | 当前价格 | **核心数据** |
| 4 | 今日最高价 | |
| 5 | 今日最低价 | |
| 6 | 买入价 | |
| 7 | 卖出价 | |
| 8 | 成交量（股） | |
| 9 | 成交额（元） | |

---

## 💬 回复格式模板

```
📈 {股票名称} ({股票代码})

💰 当前价：{当前价} 元
📊 涨跌：{涨跌幅}% ({涨跌额} 元)
📉 今开：{开盘价} | 昨收：{收盘价}
📈 最高：{最高价} | 最低：{最低价}
📅 时间：{数据时间}

{涨跌颜色：🟢涨 🔴跌 ➖平}
```

---

## 🔧 实现脚本

创建 `~/.openclaw/workspace/skills/stock-cn/stock.sh`:

```bash
#!/bin/bash

# A 股实时查询脚本
# 用法：./stock.sh 600519 或 ./stock.sh sh600519

STOCK_CODE=$1

# 自动判断交易所前缀
if [[ $STOCK_CODE =~ ^sh ]]; then
    FULL_CODE=$STOCK_CODE
elif [[ $STOCK_CODE =~ ^sz ]]; then
    FULL_CODE=$STOCK_CODE
elif [[ $STOCK_CODE =~ ^6 ]]; then
    FULL_CODE="sh$STOCK_CODE"
elif [[ $STOCK_CODE =~ ^[03] ]]; then
    FULL_CODE="sz$STOCK_CODE"
else
    echo "❌ 无法识别股票代码格式"
    exit 1
fi

# 获取数据（新浪财经 API 返回 GB2312 编码）
RESPONSE=$(curl -s "http://hq.sinajs.cn/list=$FULL_CODE" | iconv -f gb2312 -t utf8)

# 解析数据
if [[ $RESPONSE =~ \"(.+)\" ]]; then
    DATA=${BASH_REMATCH[1]}
    IFS=',' read -ra FIELDS <<< "$DATA"
    
    NAME="${FIELDS[0]}"
    OPEN="${FIELDS[1]}"
    CLOSE_YESTERDAY="${FIELDS[2]}"
    CURRENT="${FIELDS[3]}"
    HIGH="${FIELDS[4]}"
    LOW="${FIELDS[5]}"
    
    # 计算涨跌
    CHANGE=$(echo "$CURRENT - $CLOSE_YESTERDAY" | bc)
    CHANGE_PCT=$(echo "scale=2; ($CHANGE / $CLOSE_YESTERDAY) * 100" | bc)
    
    # 涨跌符号
    if (( $(echo "$CHANGE > 0" | bc -l) )); then
        SYMBOL="🟢"
        SIGN="+"
    elif (( $(echo "$CHANGE < 0" | bc -l) )); then
        SYMBOL="🔴"
        SIGN=""
    else
        SYMBOL="➖"
        SIGN=""
    fi
    
    # 输出结果
    echo "📈 $NAME ($FULL_CODE)"
    echo ""
    echo "💰 当前价：$CURRENT 元"
    echo "$SYMBOL 涨跌：$SIGN$CHANGE_PCT% ($SIGN$CHANGE 元)"
    echo "📊 今开：$OPEN | 昨收：$CLOSE_YESTERDAY"
    echo "📈 最高：$HIGH | 最低：$LOW"
    echo "📅 数据时间：$(date '+%Y-%m-%d %H:%M:%S')"
else
    echo "❌ 查询失败，请检查股票代码是否正确"
    exit 1
fi
```

---

## 🚀 在 OpenClaw 中使用

### 方式一：直接执行脚本

用户说"查询 600519"时：
```bash
~/.openclaw/workspace/skills/stock-cn/stock.sh 600519
```

### 方式二：集成到 AI 回复

AI 识别用户意图后，调用 exec 工具获取数据，然后格式化回复。

---

## 📝 常见股票代码

| 代码 | 名称 | 交易所 |
|------|------|--------|
| 600519 | 贵州茅台 | 上交所 |
| 000858 | 五粮液 | 深交所 |
| 300750 | 宁德时代 | 深交所 |
| 601318 | 中国平安 | 上交所 |
| 000001 | 平安银行 | 深交所 |
| 600036 | 招商银行 | 上交所 |

---

## ⚠️ 注意事项

1. **交易时间**：仅在交易日 9:30-11:30、13:00-15:00 有实时数据
2. **非交易时间**：返回最后收盘价
3. **编码问题**：新浪 API 返回 GB2312，需要转换
4. **限流**：免费 API，避免高频请求（建议间隔>1 秒）

---

## 🔮 扩展功能

- [ ] 支持股票名称模糊搜索
- [ ] 支持自选股列表
- [ ] 支持 K 线数据查询
- [ ] 支持涨跌幅排行榜
- [ ] 支持板块/概念查询
