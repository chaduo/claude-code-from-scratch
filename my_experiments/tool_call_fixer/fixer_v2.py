"""Tool Call 修复器 - 增强版 v2"""
import re
import json
import ast
from typing import Optional, Tuple, Dict

# 已知工具列表
KNOWN_TOOLS = [
    "read_file", "write_file", "edit_file", "list_files",
    "run_shell", "grep_search", "search_code", "web_fetch",
    "agent", "skill", "tool_search", "enter_plan_mode", "exit_plan_mode"
]

def clean_json_string(json_str: str) -> str:
    """修复常见 JSON 语法错误"""
    # 修复尾逗号
    json_str = re.sub(r',\s*([\]}])', r'\1', json_str)
    return json_str

def extract_first_valid_json(text: str) -> Optional[str]:
    """从包含多个 JSON 的文本中提取第一个有效的"""
    # 使用更精确的正则匹配嵌套 JSON
    depth = 0
    start = -1

    for i, char in enumerate(text):
        if char == '{':
            if depth == 0:
                start = i
            depth += 1
        elif char == '}':
            depth -= 1
            if depth == 0 and start != -1:
                candidate = text[start:i+1]
                # 尝试解析
                try:
                    parsed = json.loads(candidate, strict=False)
                    if isinstance(parsed, dict):
                        # 检查是否包含工具调用的关键字段
                        if any(k in parsed for k in ['name', 'tool_name', 'tool']):
                            return candidate
                except:
                    pass
                start = -1

    return None

def extract_intent_from_text(text: str) -> Optional[Tuple[str, Dict]]:
    """从纯文本描述中提取工具调用意图"""
    # 模式1: "调用 XXX 工具/skill"
    match = re.search(r'调用.*?[\'"]?(\w+)[\'"]?\s*(?:工具|skill|tool)', text, re.IGNORECASE)
    if match:
        tool_name = match.group(1)
        if tool_name in KNOWN_TOOLS:
            return (tool_name, {})

    # 模式2: "使用 XXX"
    match = re.search(r'使用\s+(\w+)', text)
    if match:
        tool_name = match.group(1)
        if tool_name in KNOWN_TOOLS:
            return (tool_name, {})

    # 模式3: 直接提到工具名（按优先级）
    for tool in KNOWN_TOOLS:
        if re.search(rf'\b{tool}\b', text, re.IGNORECASE):
            return (tool, {})

    return None

def robust_parse_tool_call(text: str) -> Optional[Tuple[str, Dict]]:
    """增强版 Tool Call 解析器"""
    if not text or not text.strip():
        return None

    # ====== 1. 处理多个 JSON 的情况 ======
    first_json = extract_first_valid_json(text)
    if first_json:
        text = first_json

    # ====== 2. 强力截取逻辑 ======
    # 尝试匹配 Markdown
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if not match:
        # 兼容自创 XML 标签
        match = re.search(r"<tool_response>\s*([\s\S]*?)</tool_response>", text, re.IGNORECASE)

    candidate = match.group(1).strip() if match else text.strip()

    # 暴力截取最外层的 { 和 }
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = candidate[start:end + 1]
    else:
        # 如果找不到 JSON，尝试从文本提取意图
        return extract_intent_from_text(text)

    # ====== 3. 预清洗 ======
    candidate = clean_json_string(candidate)

    # ====== 4. 多级降级解析引擎 ======
    parsed = None

    # [Level 1] 原生宽容解析
    try:
        parsed = json.loads(candidate, strict=False)
    except Exception:
        pass

    # [Level 2] 降级为 Python AST 解析
    if parsed is None:
        try:
            pythonic_str = candidate.replace("true", "True").replace("false", "False").replace("null", "None")
            parsed = ast.literal_eval(pythonic_str)
        except Exception:
            pass

    # [Level 3] 最后的降级 - 从原始文本提取意图
    if parsed is None:
        return extract_intent_from_text(text)

    if not isinstance(parsed, dict):
        return None

    # ====== 5. 字段规范化提取 ======
    name = parsed.get("name") or parsed.get("tool_name") or parsed.get("tool")
    if not isinstance(name, str) or not name.strip():
        return None

    inp = parsed.get("input") or parsed.get("arguments") or parsed.get("tool_input") or parsed.get("args") or {}

    # 针对参数本身被错误地写成 JSON 字符串的修复
    if isinstance(inp, str):
        inp = clean_json_string(inp)
        try:
            inp = json.loads(inp, strict=False)
        except Exception:
            try:
                inp = ast.literal_eval(inp.replace("true", "True").replace("false", "False").replace("null", "None"))
            except Exception:
                return None

    if not isinstance(inp, dict):
        return None

    return name, inp


# ====== 测试代码 ======
if __name__ == "__main__":
    test_cases = [
        # 多个 JSON 混在一起
        '{"name": "run_shell", "input": {}}{"name": "read_file", "input": {}}',
        # 纯文本描述
        '对不起，我没有找到名为 code_review 的 skill。',
        # 空输出
        '',
        # 正常的 Markdown 包裹
        '```json\n{"name": "read_file", "input": {"file_path": "test.py"}}\n```',
    ]

    for i, case in enumerate(test_cases, 1):
        result = robust_parse_tool_call(case)
        print(f"[{i}] Input: {case[:60]}...")
        print(f"    Output: {result}\n")
