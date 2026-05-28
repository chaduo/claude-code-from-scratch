# Agent 埋点与分析系统使用指南

## 📁 文件说明

- **telemetry.py**: 埋点核心模块，提供 `log_agent_turn()` 函数
- **analyze_metrics.py**: 数据分析脚本，生成统计报告
- **generate_test_metrics.py**: 测试数据生成器
- **agent_metrics.jsonl**: 埋点数据存储文件（自动生成）
- **agent_metrics.csv**: CSV 格式导出（可选）

---

## 🚀 快速开始

### 1. 运行 Agent 并自动记录埋点

```bash
# 方式 1: 直接运行 Agent
python -m mini_claude --model qwen2.5-coder:7b

# 方式 2: 运行评测脚本
python run_eval.py
```

埋点会自动记录到 `agent_metrics.jsonl`，每轮对话一条记录。

### 2. 查看统计报告

```bash
# 基础报告
python analyze_metrics.py

# 导出 CSV（可用 Excel 打开）
python analyze_metrics.py --csv
```

### 3. 生成测试数据（用于调试）

```bash
python generate_test_metrics.py
```

---

## 📊 埋点数据格式

每条记录包含以下字段：

```json
{
  "timestamp": 1714896000.123,           // Unix 时间戳
  "session_id": "session_abc123",        // 会话 ID
  "prompt_length": 1234,                 // 用户输入长度
  "tools_called": ["read_file", "edit_file"],  // 本轮调用的工具
  "tokens_used": 2500,                   // 本轮消耗的 token 数
  "ast_intercepted": false,              // 是否触发 AST 语法拦截
  "context_compression_ratio": 0.25      // 上下文压缩率（0-1）
}
```

---

## 📈 统计指标说明

### 1. 工具调用统计
- **总调用次数**: 所有轮次的工具调用总和
- **使用的工具种类**: 用过多少种不同的工具
- **平均每轮调用**: 平均每轮调用几个工具
- **Top 5 工具**: 最常用的 5 个工具及其调用次数

**意义**: 了解 Agent 的工具使用习惯，优化工具设计

### 2. AST 语法拦截
- **总轮次**: 总共运行了多少轮
- **触发拦截**: 有多少轮触发了语法错误拦截
- **拦截率**: 触发拦截的比例

**意义**: 拦截率越低，说明模型生成的代码质量越高

### 3. 上下文压缩
- **压缩事件**: 发生了多少次上下文压缩
- **平均压缩率**: 平均每次压缩掉多少内容（百分比）
- **最大压缩率**: 单次最大压缩比例

**意义**: 了解上下文管理效率，优化压缩策略

### 4. Token 消耗
- **总消耗**: 所有轮次的 token 总和
- **平均每轮**: 平均每轮消耗多少 token
- **单轮最大**: 单轮最大消耗

**意义**: 评估成本，优化 prompt 设计

---

## 🔧 高级用法

### 按会话分组分析

当有多个会话时，脚本会自动显示每个会话的独立统计：

```bash
python analyze_metrics.py
```

输出示例：
```
[按会话分析]
   总会话数: 3

   会话: session_abc123
      轮次: 15
      总 tokens: 42,500
      AST 拦截: 2 次
```

### 导出到 Excel

```bash
python analyze_metrics.py --csv
```

生成 `agent_metrics.csv`，可用 Excel 打开进行自定义分析。

### 清空历史数据

```bash
# Windows
del agent_metrics.jsonl

# Linux/Mac
rm agent_metrics.jsonl
```

---

## 🎯 实际应用场景

### 场景 1: 评估模型质量

运行评测任务后，查看 AST 拦截率：
- 拦截率 < 5%: 模型代码生成质量优秀
- 拦截率 5-15%: 正常水平
- 拦截率 > 15%: 需要优化 prompt 或换更好的模型

### 场景 2: 优化工具设计

查看工具调用统计，如果某个工具调用次数特别多：
- 考虑优化该工具的性能
- 或者拆分成多个更细粒度的工具

### 场景 3: 成本控制

查看 token 消耗统计：
- 如果平均每轮 > 5000 tokens，考虑优化 prompt
- 如果压缩率很高，说明上下文管理有效

### 场景 4: 对比不同模型

```bash
# 测试模型 A
export MINI_CLAUDE_MODEL=qwen2.5-coder:7b
python run_eval.py
cp agent_metrics.jsonl metrics_qwen.jsonl

# 测试模型 B
export MINI_CLAUDE_MODEL=deepseek-coder:6.7b
python run_eval.py
cp agent_metrics.jsonl metrics_deepseek.jsonl

# 分别分析
python analyze_metrics.py  # 分析 deepseek
mv agent_metrics.jsonl agent_metrics_backup.jsonl
mv metrics_qwen.jsonl agent_metrics.jsonl
python analyze_metrics.py  # 分析 qwen
```

---

## 🛠️ 自定义扩展

### 添加新的统计指标

编辑 `analyze_metrics.py`，添加新的分析函数：

```python
def analyze_custom_metric(records: List[Dict]) -> Dict:
    """你的自定义分析逻辑"""
    # 处理 records
    return {"your_metric": value}

# 在 print_report() 中调用
custom_stats = analyze_custom_metric(records)
print(f"\n[自定义指标]")
print(f"   你的指标: {custom_stats['your_metric']}")
```

### 添加新的埋点字段

编辑 `telemetry.py` 的 `log_agent_turn()` 函数，添加新字段：

```python
log_entry = {
    # ... 现有字段 ...
    "your_new_field": your_value,
}
```

然后在 `agent.py` 调用时传入新参数。

---

## 📝 注意事项

1. **编码问题**: Windows 控制台可能显示乱码，但数据本身是正确的
2. **性能影响**: 埋点对性能影响极小（< 1ms），可以放心使用
3. **数据隐私**: `agent_metrics.jsonl` 不包含敏感信息，只有统计数据
4. **文件大小**: 每条记录约 200 字节，10000 轮约 2MB

---

## 🤝 贡献

如果你添加了新的分析功能，欢迎更新这个文档！
