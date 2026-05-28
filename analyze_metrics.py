"""Agent 埋点数据分析脚本

功能：
1. 读取 agent_metrics.jsonl
2. 统计每轮的工具调用数、AST 拦截率、上下文压缩效果
3. 输出可读的汇总报告
4. 可选导出 CSV 格式
"""

import json
import csv
from pathlib import Path
from collections import Counter
from typing import List, Dict


def load_metrics(log_file: Path = Path("agent_metrics.jsonl")) -> List[Dict]:
    """加载所有埋点记录"""
    if not log_file.exists():
        print(f"[ERROR] 日志文件不存在: {log_file}")
        return []

    records = []
    with open(log_file, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"[WARN] 第 {line_num} 行解析失败: {e}")

    return records


def analyze_tool_usage(records: List[Dict]) -> Dict:
    """分析工具调用情况"""
    all_tools = []
    for rec in records:
        all_tools.extend(rec.get("tools_called", []))

    tool_counter = Counter(all_tools)
    total_calls = len(all_tools)

    return {
        "total_calls": total_calls,
        "unique_tools": len(tool_counter),
        "top_5_tools": tool_counter.most_common(5),
        "avg_tools_per_turn": total_calls / len(records) if records else 0,
    }


def analyze_ast_interception(records: List[Dict]) -> Dict:
    """分析 AST 拦截情况"""
    total = len(records)
    intercepted = sum(1 for rec in records if rec.get("ast_intercepted", False))

    return {
        "total_turns": total,
        "intercepted_turns": intercepted,
        "interception_rate": intercepted / total if total > 0 else 0,
    }


def analyze_context_compression(records: List[Dict]) -> Dict:
    """分析上下文压缩效果"""
    ratios = [rec.get("context_compression_ratio", 0) for rec in records]
    valid_ratios = [r for r in ratios if r > 0]

    if not valid_ratios:
        return {
            "avg_compression_ratio": 0,
            "max_compression_ratio": 0,
            "compression_events": 0,
        }

    return {
        "avg_compression_ratio": sum(valid_ratios) / len(valid_ratios),
        "max_compression_ratio": max(valid_ratios),
        "compression_events": len(valid_ratios),
    }


def analyze_token_usage(records: List[Dict]) -> Dict:
    """分析 token 消耗"""
    tokens = [rec.get("tokens_used", 0) for rec in records]
    total_tokens = sum(tokens)

    return {
        "total_tokens": total_tokens,
        "avg_tokens_per_turn": total_tokens / len(records) if records else 0,
        "max_tokens_per_turn": max(tokens) if tokens else 0,
    }


def print_report(records: List[Dict]):
    """打印完整的分析报告"""
    if not records:
        print("[INFO] 没有找到任何埋点数据")
        return

    print("=" * 60)
    print(f"Agent 埋点数据分析报告")
    print(f"   数据来源: agent_metrics.jsonl")
    print(f"   记录总数: {len(records)}")
    print("=" * 60)

    # 1. 工具调用分析
    tool_stats = analyze_tool_usage(records)
    print("\n[工具调用统计]")
    print(f"   总调用次数: {tool_stats['total_calls']}")
    print(f"   使用的工具种类: {tool_stats['unique_tools']}")
    print(f"   平均每轮调用: {tool_stats['avg_tools_per_turn']:.2f} 个工具")
    print(f"   Top 5 工具:")
    for tool, count in tool_stats['top_5_tools']:
        print(f"      - {tool}: {count} 次")

    # 2. AST 拦截分析
    ast_stats = analyze_ast_interception(records)
    print(f"\n[AST 语法拦截]")
    print(f"   总轮次: {ast_stats['total_turns']}")
    print(f"   触发拦截: {ast_stats['intercepted_turns']} 次")
    print(f"   拦截率: {ast_stats['interception_rate'] * 100:.1f}%")

    # 3. 上下文压缩分析
    ctx_stats = analyze_context_compression(records)
    print(f"\n[上下文压缩]")
    print(f"   压缩事件: {ctx_stats['compression_events']} 次")
    print(f"   平均压缩率: {ctx_stats['avg_compression_ratio'] * 100:.1f}%")
    print(f"   最大压缩率: {ctx_stats['max_compression_ratio'] * 100:.1f}%")

    # 4. Token 消耗分析
    token_stats = analyze_token_usage(records)
    print(f"\n[Token 消耗]")
    print(f"   总消耗: {token_stats['total_tokens']:,} tokens")
    print(f"   平均每轮: {token_stats['avg_tokens_per_turn']:.0f} tokens")
    print(f"   单轮最大: {token_stats['max_tokens_per_turn']:,} tokens")

    print("\n" + "=" * 60)


def analyze_by_session(records: List[Dict]):
    """按会话分组分析"""
    from collections import defaultdict

    sessions = defaultdict(list)
    for rec in records:
        sessions[rec.get("session_id", "unknown")].append(rec)

    print("\n" + "=" * 60)
    print("[按会话分析]")
    print(f"   总会话数: {len(sessions)}")

    for session_id, session_records in sessions.items():
        print(f"\n   会话: {session_id}")
        print(f"      轮次: {len(session_records)}")
        total_tokens = sum(r.get("tokens_used", 0) for r in session_records)
        print(f"      总 tokens: {total_tokens:,}")
        ast_count = sum(1 for r in session_records if r.get("ast_intercepted"))
        print(f"      AST 拦截: {ast_count} 次")


def export_to_csv(records: List[Dict], output_file: Path = Path("agent_metrics.csv")):
    """导出为 CSV 格式，方便用 Excel 分析"""
    if not records:
        print("[WARN] 没有数据可导出")
        return

    with open(output_file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "timestamp",
                "session_id",
                "prompt_length",
                "tools_called",
                "tokens_used",
                "ast_intercepted",
                "context_compression_ratio",
            ],
        )
        writer.writeheader()

        for rec in records:
            # 把工具列表转成字符串
            rec_copy = rec.copy()
            rec_copy["tools_called"] = ",".join(rec.get("tools_called", []))
            writer.writerow(rec_copy)

    print(f"[OK] 已导出到 {output_file}")


def main():
    import sys

    records = load_metrics()
    print_report(records)

    # 如果有多个会话，显示按会话的分析
    session_ids = set(r.get("session_id") for r in records)
    if len(session_ids) > 1:
        analyze_by_session(records)

    # 如果命令行参数包含 --csv，导出 CSV
    if "--csv" in sys.argv:
        export_to_csv(records)


if __name__ == "__main__":
    main()
