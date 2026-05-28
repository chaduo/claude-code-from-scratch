import re
import json
import ast

def clean_json_string(json_str: str) -> str:
    """第一道防线：正则清洗常见的 LLM 格式幻觉"""
    # 修复尾逗号问题 (如 {"a": 1,})
    json_str = re.sub(r',\s*([\]}])', r'\1', json_str)
    return json_str

def robust_parse_tool_call(text: str) -> tuple[str, dict] | None:
    if not text or not text.strip():
        return None
        
    # ====== 1. 强力截取逻辑 ======
    # 尝试匹配 Markdown
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if not match:
        # 针对 ID 10 这种自创 XML 标签的幻觉进行兼容
        match = re.search(r"<tool_response>\s*([\s\S]*?)</tool_response>", text, re.IGNORECASE)
        
    candidate = match.group(1).strip() if match else text.strip()
    # 暴力截取最外层的 { 和 }
    # [修改这里]：去掉 startswith 判断，无脑找最外层的括号
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = candidate[start:end + 1]
    else:
        return None

    # ====== 2. 预清洗 ======
    candidate = clean_json_string(candidate)

    # ====== 3. 多级降级解析引擎 ======
    parsed = None
    
    # [Level 1] 原生宽容解析
    try:
        parsed = json.loads(candidate, strict=False)
    except Exception:
        pass

    # [Level 2] 降级为 Python AST 解析 (解决 True/False/单引号 问题)
    if parsed is None:
        try:
            pythonic_str = candidate.replace("true", "True").replace("false", "False").replace("null", "None")
            parsed = ast.literal_eval(pythonic_str)
        except Exception:
            pass

    if not isinstance(parsed, dict):
        return None

    # ====== 4. 字段规范化提取 ======
    name = parsed.get("name") or parsed.get("tool_name") or parsed.get("tool")
    if not isinstance(name, str) or not name.strip():
        return None

    inp = parsed.get("input") or parsed.get("arguments") or parsed.get("tool_input") or parsed.get("args") or {}
    
    # 针对参数本身被错误地写成 JSON 字符串的终极修复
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