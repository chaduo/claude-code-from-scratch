def count_tokens(text:str):
    if not text:
        return 0
    return max(1, len(text) // 4)  # 假设平均每4个字符算1个 token)
    