def is_prime(n):
    """判断一个数是否为质数"""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def sum_of_primes(limit=1000):
    """计算 limit 以内所有质数的和"""
    return sum(n for n in range(2, limit + 1) if is_prime(n))


if __name__ == "__main__":
    result = sum_of_primes(1000)
    print(f"1000以内质数之和为: {result}")
