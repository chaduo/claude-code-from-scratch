import json
import time
from pathlib import Path
from typing import List

LOG_FILE = Path("agent_metrics.jsonl")


def log_agent_turn(
    session_id: str,
    prompt: str,
    tool_calls: List[dict],
    tokens_used: int,
    ast_intercepted: bool,
    context_size_before: int,
    context_size_after: int,
):
    try:
        ratio = (
            (context_size_before - context_size_after) / context_size_before
            if context_size_before > 0
            else 0
        )
    except Exception:
        ratio = 0

    log_entry = {
        "timestamp": time.time(),
        "session_id": session_id,
        "prompt_length": len(prompt) if prompt is not None else 0,
        "tools_called": [t.get("name") for t in tool_calls] if tool_calls else [],
        "tokens_used": tokens_used,
        "ast_intercepted": bool(ast_intercepted),
        "context_compression_ratio": ratio,
    }

    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"[telemetry] 写入失败: {e}")
