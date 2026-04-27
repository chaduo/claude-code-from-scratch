def sum_even_numbers(limit: int = 10000) -> int:
    """计算 0 到 limit 之间所有偶数的和。"""
    total_sum = 0
    for number in range(0, limit + 1, 2):
        total_sum += number
    return total_sum


if __name__ == "__main__":
    result = sum_even_numbers()
    print(f"10000 以内偶数和为: {result}")
