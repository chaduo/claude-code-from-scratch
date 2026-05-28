import json
import re

# 导入你的强大修复器
from fixer import robust_parse_tool_call

def original_parse(text: str) -> tuple[str, dict] | None:
    """这是原作者 agent/agent.py 里的解析逻辑（对照组）"""
    if not text: return None
    match = re.search(r"```json\s*([\s\S]*?)```", text, re.IGNORECASE)
    candidate = match.group(1).strip() if match else text.strip()
    if not candidate.startswith("{"):
        start = candidate.find("{")
        end = candidate.rfind("}")
        if start == -1 or end == -1 or end <= start: return None
        candidate = candidate[start:end + 1]
    try:
        parsed = json.loads(candidate)
    except Exception:
        return None
    if not isinstance(parsed, dict): return None
    name = parsed.get("name") or parsed.get("tool_name") or parsed.get("tool")
    if not isinstance(name, str) or not name.strip(): return None
    inp = parsed.get("input") or parsed.get("arguments") or parsed.get("args") or {}
    return name, inp

def run_experiment():
    total_valid_samples = 0
    original_success = 0
    robust_success = 0

    with open("samples_raw.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            # --- 加上这两行，把空行直接过滤掉 ---
            if not line.strip():
                continue
            # ----------------------------------
            data = json.loads(line.strip())
            raw_text = data.get("raw_output", "")
            
            # 过滤掉完全没返回内容的无效测试
            if not raw_text or not raw_text.strip():
                continue
                
            total_valid_samples += 1
            
            # 1. 跑原版解析
            orig_result = original_parse(raw_text)
            if orig_result:
                original_success += 1
                
            # 2. 跑你的修复解析
            robust_result = robust_parse_tool_call(raw_text)
            if robust_result:
                robust_success += 1
            else:
                print(f"❌ 连 Robust 解析都失败的极端 Case (ID: {data['id']}):\n{raw_text[:100]}...\n")

    print("="*40)
    print("📊 Tool Call 解析修复率实验报告")
    print("="*40)
    print(f"有效测试样本数: {total_valid_samples}")
    print(f"原版直接崩溃/失败数: {total_valid_samples - original_success}")
    print("-" * 40)
    print(f"🔴 原版解析成功率: {original_success}/{total_valid_samples} ({(original_success/total_valid_samples)*100:.1f}%)")
    print(f"🟢 修复管线成功率: {robust_success}/{total_valid_samples} ({(robust_success/total_valid_samples)*100:.1f}%)")
    if total_valid_samples > 0:
        print(f"🚀 绝对提升: {((robust_success - original_success)/total_valid_samples)*100:.1f}%")

if __name__ == "__main__":
    run_experiment()