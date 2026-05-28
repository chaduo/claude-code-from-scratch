from manager import (
    budget_truncate_messages,
    stale_snip_messages,
    compress_messages,
    count_messages_tokens,
)
def build_fake_conversation(rounds: int = 50) -> list[dict]:
    messages = [
        {"role": "system", "content": "You are a coding agent."}
    ]

    files = ["agent.py", "memory.py", "tools.py", "session.py"]

    for i in range(rounds):
        file_path = files[i % len(files)]

        messages.append({
            "role": "user",
            "content": f"第 {i + 1} 轮：请查看 {file_path} 并分析相关逻辑。",
        })

        messages.append({
            "role": "tool",
            "tool_name": "read_file",
            "file_path": file_path,
            "content": (
                f"FILE: {file_path}\n"
                + f"ROUND: {i + 1}\n"
                + "important context line\n"
                + ("code line\n" * 300)
                + f"END OF {file_path}\n"
            ),
        })

        messages.append({
            "role": "assistant",
            "content": f"我已经分析了 {file_path}。",
        })

        if i % 5 == 0:
            messages.append({
                "role": "tool",
                "tool_name": "run_shell",
                "content": "pytest output line\n" * 200,
            })

    return messages
def run_benchmark() -> None:
    messages = build_fake_conversation(rounds=50)

    baseline_tokens = count_messages_tokens(messages)

    budget_only = budget_truncate_messages(
        messages,
        max_chars_per_tool=1200,
    )
    budget_tokens = count_messages_tokens(budget_only)

    full_compressed, stats = compress_messages(
        messages,
        max_chars_per_tool=1200,
        keep_recent_results=3,
    )
    full_tokens = count_messages_tokens(full_compressed)
    key_facts = [
        "agent.py",
        "memory.py",
        "tools.py",
        "session.py",
        "pytest output line",
    ]

    base_kept, base_total, base_ratio = key_fact_retention(messages, key_facts)
    budget_kept, _, budget_ratio = key_fact_retention(budget_only, key_facts)
    full_kept, _, full_ratio = key_fact_retention(full_compressed, key_facts)

    print("strategy,before_tokens,after_tokens,saved_tokens,save_ratio,key_fact_retention")
    print(
        f"no_compression,{baseline_tokens},{baseline_tokens},0,0,"
        f"{base_kept}/{base_total} ({base_ratio}%)"
    )
    print(
        f"budget_only,{baseline_tokens},{budget_tokens},"
        f"{baseline_tokens - budget_tokens},"
        f"{round((baseline_tokens - budget_tokens) / baseline_tokens * 100, 2)},"
        f"{budget_kept}/{base_total} ({budget_ratio}%)"
    )
    print(
        f"budget_plus_stale_snip,{baseline_tokens},{full_tokens},"
        f"{baseline_tokens - full_tokens},"
        f"{round((baseline_tokens - full_tokens) / baseline_tokens * 100, 2)},"
        f"{full_kept}/{base_total} ({full_ratio}%)"
    )
def flatten_messages(messages: list[dict]) -> str:
    parts = []

    for message in messages:
        for key in ("role", "tool_name", "file_path", "content"):
            value = message.get(key)
            if value:
                parts.append(str(value))

    return "\n".join(parts)


def key_fact_retention(messages: list[dict], key_facts: list[str]) -> tuple[int, int, float]:
    text = flatten_messages(messages)

    kept = 0
    for fact in key_facts:
        if fact in text:
            kept += 1

    total = len(key_facts)
    ratio = round(kept / total * 100, 2) if total > 0 else 0
    return kept, total, ratio
if __name__ == "__main__":
    run_benchmark()