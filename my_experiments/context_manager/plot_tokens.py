import matplotlib.pyplot as plt


def main() -> None:
    strategies = [
        "No compression",
        "Budget only",
        "Budget + stale snip",
    ]

    tokens = [
        48355,
        18550,
        1963,
    ]

    colors = [
        "#8c8c8c",
        "#3b82f6",
        "#10b981",
    ]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(strategies, tokens, color=colors)

    plt.title("Context Compression Token Usage")
    plt.ylabel("Estimated tokens")
    plt.xlabel("Strategy")

    for bar, value in zip(bars, tokens):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value,
            str(value),
            ha="center",
            va="bottom",
        )

    plt.tight_layout()
    plt.savefig("token_curve.png", dpi=200)
    print("saved token_curve.png")


if __name__ == "__main__":
    main()