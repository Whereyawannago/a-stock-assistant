# 选股助手可靠性保障方案

**版本**: v1.0  
**更新时间**: 2026-03-11  
**目标**: 确保每天都能获取到当日数据并推送

---

## 📋 问题回顾

### 历史故障
| 日期 | 状态 | 原因 |
|------|------|------|
| 2026-03-06 (周五) | ✅ 成功 | 最后正常的一天 |
| 2026-03-07~08 (周末) | - | 休市 |
| 2026-03-09 (周一) | ❌ 失败 | `agent-browser` 工具路径错误 |
| 2026-03-10 (周二) | ❌ 失败 | `agent-browser` 工具路径错误 |
| 2026-03-11 (周三) | ✅ 成功 | 已修复 |

### 根本原因
1. **工具依赖问题**: `agent-browser` 未正确配置到系统 PATH
2. **缺乏监控**: 故障后没有及时告警
3. **无重试机制**: 单次失败后无备选方案

---

## ✅ 已实施的改进措施

### 1. 工具路径修复
```bash
# 已创建软链接
ln -sf /root/.local/share/pnpm/agent-browser/bin/agent-browser.js /usr/local/bin/agent-browser
```

### 2. 健康检查脚本
**文件**: `scripts/health_check.py`

**功能**:
- ✅ 检查 `agent-browser` 工具可用性
- ✅ 检查最新数据文件是否存在
- ✅ 检查主程序完整性
- ✅ 检查 crontab 配置
- ✅ 失败时自动发送飞书告警

**运行时间**: 每个交易日 8:00 (开盘前)

### 3. 重试机制脚本
**文件**: `scripts/retry_fetch.py`

**功能**:
- 当主程序失败时，尝试多个备选 URL
- 使用不同的数据源
- 保存原始数据供后续分析

### 4. 增强日志记录
- 主程序日志：`logs/daily_push_1600.log`
- 健康检查日志：`logs/health_check.log`
- 数据文件带时间戳，便于追溯

---

## 📅 Crontab 配置

```bash
# 选股主程序 - 每个交易日 15:30
30 15 * * 1-5 cd /root/.openclaw/workspace/projects/a-stock-assistant && python3 main.py

# 每日推送 - 每个交易日 16:00
0 16 * * 1-5 cd /root/.openclaw/workspace/projects/a-stock-assistant && bash scripts/daily_push_1600.sh

# 健康检查 - 每个交易日 8:00 (新增)
0 8 * * 1-5 cd /root/.openclaw/workspace/projects/a-stock-assistant && python3 scripts/health_check.py

# OpenClaw 消息检查 - 每分钟
*/1 * * * * /usr/bin/python3 /root/.openclaw/workspace/scripts/check_and_send_message.py
```

---

## 🔔 告警机制

### 告警触发条件
1. `agent-browser` 工具不可用
2. 当日数据文件缺失（16:30 后检查）
3. 主程序连续失败 2 次
4. crontab 配置丢失

### 告警方式
- 飞书消息通知
- 告警文件：`tasks/health_alert_pending.json`
- OpenClaw 主会话自动检查并发送

---

## 🛡️ 数据备份策略

### 本地缓存
- 板块数据：`data/blocks/blocks_YYYYMMDD.json`
- 历史报告：`data/history/report_YYYY-MM-DD.json`
- 成分股缓存：`data/stocks/`

### 回退机制
当实时数据获取失败时：
1. 使用最近一天的有效数据
2. 在报告中标注数据日期
3. 发送告警通知

---

## 📊 监控指标

| 指标 | 目标 | 检查频率 |
|------|------|----------|
| 工具可用性 | 100% | 每日 8:00 |
| 数据获取成功率 | ≥95% | 每日 16:30 |
| 推送成功率 | 100% | 每日 16:30 |
| 故障响应时间 | <30 分钟 | 实时 |

---

## 🔧 故障排查流程

### 1. 检查工具状态
```bash
agent-browser --version
which agent-browser
```

### 2. 检查日志
```bash
tail -100 /root/.openclaw/workspace/projects/a-stock-assistant/logs/daily_push_1600.log
tail -50 /root/.openclaw/workspace/projects/a-stock-assistant/logs/health_check.log
```

### 3. 手动运行
```bash
cd /root/.openclaw/workspace/projects/a-stock-assistant
python3 main.py
```

### 4. 检查数据文件
```bash
ls -lt /root/.openclaw/workspace/projects/a-stock-assistant/data/blocks/
cat /root/.openclaw/workspace/projects/a-stock-assistant/data/blocks/blocks_*.json | head -20
```

---

## 📝 维护计划

### 每日自动检查
- 8:00 健康检查
- 15:30 数据获取
- 16:00 推送发送
- 16:30 结果验证

### 每周人工审查
- 检查日志文件大小
- 清理过期数据（保留 30 天）
- 验证 crontab 配置

### 每月系统更新
- 更新 `agent-browser` 工具
- 检查腾讯财经页面结构
- 优化数据解析逻辑

---

## 📞 紧急联系

当出现连续故障时：
1. 检查飞书告警消息
2. 查看健康检查报告
3. 手动运行主程序测试
4. 必要时联系技术支持

---

## 🎯 成功标准

- ✅ 每个交易日 16:30 前完成数据推送
- ✅ 数据准确率 ≥95%
- ✅ 故障发现时间 <30 分钟
- ✅ 故障恢复时间 <2 小时

---

**最后更新**: 2026-03-11 09:52  
**下次审查**: 2026-03-18
