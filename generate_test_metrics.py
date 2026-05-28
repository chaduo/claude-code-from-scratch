"""生成测试用的埋点数据，用于验证 analyze_metrics.py"""

import json
import time
import random
from pathlib import Path

LOG_FILE = Path("agent_metrics.jsonl")

# 模拟一些常见的工具调用
TOOLS = ["read_file", "write_file", "search_code", "run_command", "edit_file", "list_files"]

def generate_test_data(num_records: int = 20):
    """生成 num_records 条测试埋点数据"""

    session_id = f"test_session_{int(time.time())}"

    records = []
    for i in range(num_records):
        # 随机选择 0-3 个工具调用
        num_tools = random.randint(0, 3)
        tools_called = random.choices(TOOLS, k=num_tools)

        # 10% 的概率触发 AST 拦截
        ast_intercepted = random.random() < 0.1

        # 20% 的概率发生上下文压缩
        if random.random() < 0.2:
            context_before = random.randint(50000, 100000)
            context_after = random.randint(30000, context_before)
        else:
            context_before = random.randint(10000, 50000)
            context_after = context_before

        record = {
            "timestamp": time.time() + i,
            "session_id": session_id,
            "prompt_length": random.randint(100, 2000),
            "tools_called": tools_called,
            "tokens_used": random.randint(500, 5000),
            "ast_intercepted": ast_intercepted,
            "context_compression_ratio": (context_before - context_after) / context_before if context_before > 0 else 0,
        }
        records.append(record)

    # 写入文件
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"[OK] 已生成 {num_records} 条测试数据到 {LOG_FILE}")

if __name__ == "__main__":
    generate_test_data(20)
