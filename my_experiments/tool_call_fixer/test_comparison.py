import json
from fixer import robust_parse_tool_call as fixer_v1
from fixer_v2 import robust_parse_tool_call as fixer_v2

def test_both_versions():
    with open("samples_raw.jsonl", "r", encoding="utf-8") as f:
        samples = [json.loads(line.strip()) for line in f if line.strip()]
    
    # 【改动 1：全自动过滤】不再依赖手工标注，只要 raw_output 有字，就拿来测试！
    bad_samples = [s for s in samples if s.get("raw_output") and s["raw_output"].strip()]
    
    print(f"📊 参与测试的实际样本数: {len(bad_samples)}\n")
    
    # 测试 v1
    v1_fixed = 0
    for s in bad_samples:
        if fixer_v1(s["raw_output"]):
            v1_fixed += 1
    
    # 测试 v2
    v2_fixed = 0
    v2_details = []
    for s in bad_samples:
        result = fixer_v2(s["raw_output"])
        if result:
            v2_fixed += 1
            v2_details.append({
                "id": s["id"],
                "prompt": s["prompt"][:40],
                "result": result
            })
            
    # 【改动 2：正确的缩进】把所有计算都放进 if 里面，彻底消灭除以 0 报错
    if len(bad_samples) > 0:
        print(f"🔴 V1 (基础版) 解析成功: {v1_fixed}/{len(bad_samples)} = {v1_fixed/len(bad_samples)*100:.1f}%")
        print(f"🟢 V2 (增强版) 解析成功: {v2_fixed}/{len(bad_samples)} = {v2_fixed/len(bad_samples)*100:.1f}%")
        print(f"🚀 V2 相比 V1 绝对提升: +{(v2_fixed - v1_fixed)/len(bad_samples)*100:.1f}%\n")
        
        if v2_fixed > v1_fixed:
            print("✨ V2 新修复的极限样本 (V1 救不回来的):")
            for detail in v2_details[-3:]:  # 显示最后 3 个
                print(f"  - ID {detail['id']}: {detail['prompt']}... → 提取到工具: {detail['result'][0]}")
    else:
        print("⚠️ 警告：没有找到任何可以测试的样本！请检查 samples_raw.jsonl 是否有数据。")

if __name__ == "__main__":
    test_both_versions()