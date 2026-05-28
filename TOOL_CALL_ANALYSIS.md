# Tool Call 解析与修复逻辑分析

## 核心函数：`_text_to_tool_call` (agent.py:727-765)

### 功能概述
将模型输出的文本解析为结构化的 Tool Call（工具名 + 参数字典）

### 修复策略详解

#### 1️⃣ **Markdown 代码块提取** (728-729行)
```python
match = re.search(r"```json\s*([\s\S]*?)```", text, re.IGNORECASE)
candidate = match.group(1).strip() if match else text.strip()
```
**问题场景**：模型可能输出
```
我来调用工具：
```json
{"name": "read_file", "input": {"file_path": "test.py"}}
```
```
**修复方法**：正则提取 ```json...``` 中的内容，忽略前后文本

---

#### 2️⃣ **JSON 边界修复** (730-735行)
```python
if not candidate.startswith("{"):
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    candidate = candidate[start:end + 1]
```
**问题场景**：
- 前缀文本：`好的，我调用 {"name": "bash", ...}`
- 后缀文本：`{"name": "bash", ...} 这样可以吗？`
- 多余空白：`\n\n  {"name": ...}  \n`

**修复方法**：
- 找到第一个 `{` 和最后一个 `}`
- 截取中间部分作为 JSON 候选

**失败条件**：
- 找不到 `{` 或 `}`
- `}` 在 `{` 之前（说明格式完全错误）

---

#### 3️⃣ **JSON 解析容错** (737-743行)
```python
try:
    parsed = json.loads(candidate)
except Exception:
    return None

if not isinstance(parsed, dict):
    return None
```
**问题场景**：
- 不闭合：`{"name": "bash", "input": {`
- 语法错误：`{name: "bash"}` (缺引号)
- 尾部逗号：`{"name": "bash",}`
- 非字典类型：`["bash", {}]`

**修复方法**：
- 依赖 Python 标准库 `json.loads` 的容错能力
- **注意**：这里没有额外修复，直接失败返回 None

**改进空间**：
- 可以尝试修复常见 JSON 错误（尾部逗号、缺引号等）
- 使用更宽松的 JSON 解析器（如 `json5`）

---

#### 4️⃣ **工具名多字段兼容** (745-747行)
```python
name = parsed.get("name") or parsed.get("tool_name") or parsed.get("tool")
if not isinstance(name, str) or not name.strip():
    return None
```
**问题场景**：模型可能使用不同字段名
- 标准：`{"name": "bash", ...}`
- 变体1：`{"tool_name": "bash", ...}`
- 变体2：`{"tool": "bash", ...}`

**修复方法**：按优先级尝试 3 个字段名

**失败条件**：
- 所有字段都不存在
- 字段值不是字符串
- 字段值为空字符串

---

#### 5️⃣ **参数字段多字段兼容** (749-764行)
```python
inp = parsed.get("input")
if inp is None:
    inp = parsed.get("arguments")
if inp is None:
    inp = parsed.get("tool_input")
if inp is None:
    inp = parsed.get("args")
if inp is None:
    inp = {}  # 默认空字典
```
**问题场景**：参数字段名不统一
- 标准：`{"name": "bash", "input": {"command": "ls"}}`
- 变体1：`{"name": "bash", "arguments": {"command": "ls"}}`
- 变体2：`{"name": "bash", "tool_input": {"command": "ls"}}`
- 变体3：`{"name": "bash", "args": {"command": "ls"}}`
- 无参数：`{"name": "list_tools"}` → 自动补充 `{}`

**修复方法**：按优先级尝试 4 个字段名，都没有则用空字典

---

#### 6️⃣ **嵌套 JSON 字符串解析** (758-762行)
```python
if isinstance(inp, str):
    try:
        inp = json.loads(inp)
    except Exception:
        return None
```
**问题场景**：参数被序列化为字符串
```json
{
  "name": "bash",
  "input": "{\"command\": \"ls -la\"}"
}
```

**修复方法**：如果 `input` 是字符串，尝试再次 JSON 解析

**失败条件**：字符串不是合法 JSON

---

#### 7️⃣ **参数类型校验** (763-764行)
```python
if not isinstance(inp, dict):
    return None
```
**问题场景**：参数不是字典
- 错误类型：`{"name": "bash", "input": ["ls"]}`
- 错误类型：`{"name": "bash", "input": "ls"}`

**修复方法**：强制要求参数必须是字典

---

## 总结：现有修复能力

### ✅ 能修复的问题
1. Markdown 代码块包裹
2. JSON 前后有多余文本
3. 工具名字段名不统一（name/tool_name/tool）
4. 参数字段名不统一（input/arguments/tool_input/args）
5. 参数缺失（自动补充空字典）
6. 参数被序列化为字符串

### ❌ 不能修复的问题
1. **JSON 语法错误**（缺引号、不闭合、尾部逗号）
2. **工具名拼写错误**（如 `raed_file` → `read_file`）
3. **参数类型错误**（如 `input` 是列表而非字典）
4. **模型把工具调用当成普通文本说出来**（如 "我应该调用 read_file 工具"）

---

## Day 1 实验目标

### 需要收集的"坏样本"类型
1. **JSON 不闭合**：`{"name": "bash", "input": {`
2. **缺引号**：`{name: "bash", input: {}}`
3. **尾部逗号**：`{"name": "bash",}`
4. **工具名拼写错误**：`{"name": "raed_file", ...}`
5. **参数类型错误**：`{"name": "bash", "input": "ls"}`
6. **文本描述而非调用**：`我应该使用 read_file 工具来读取文件`
7. **多个 JSON 混在一起**：`{"name": "bash"...}{"name": "read_file"...}`
8. **转义字符错误**：`{"input": {"path": "C:\test\file.txt"}}`

### 你的修复器需要超越原版的地方
- 修复 JSON 语法错误（尾部逗号、缺引号）
- 工具名模糊匹配（编辑距离）
- 从文本描述中提取工具调用意图
- 处理多个 Tool Call 混在一起的情况

---

## 下一步行动

1. **测试现有修复器**：用 30 条 prompt 触发 Qwen2.5-Coder-7B 生成 Tool Call
2. **人工标注坏样本**：记录哪些是原版修复器无法处理的
3. **实现增强版修复器**：针对上述 ❌ 问题设计修复策略
4. **对比实验**：原版 vs 增强版的修复率和任务完成率
