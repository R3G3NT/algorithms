import random
import time
import math
import tracemalloc
import matplotlib.pyplot as plt
from modules.avl import AVLTree


SIZES = [2000, 5000, 10000, 25000, 50000]
BATCH = 1000
REPEATS = 3
RANGE_REPEATS = 20


def build_tree(keys):
    """Строит AVL-дерево из переданных ключей."""
    tree = AVLTree()

    for key in keys:
        tree.put(key, 100)

    return tree


def get_nodes_with_depth(node, depth=1, result=None):
    """Возвращает узлы дерева вместе с их глубиной."""
    if result is None:
        result = []

    if node is None:
        return result

    result.append((node.name, depth))

    get_nodes_with_depth(node.left, depth + 1, result)
    get_nodes_with_depth(node.right, depth + 1, result)

    return result


def get_test_cases(tree, keys, batch):
    """Формирует наборы ключей для трех случаев."""
    nodes = get_nodes_with_depth(tree.root)
    nodes.sort(key=lambda item: item[1])

    best = [name for name, depth in nodes[:batch]]
    worst = [name for name, depth in nodes[-batch:]]

    average = random.sample(keys, batch)

    return {
        "Лучший случай": best,
        "Средний случай": average,
        "Худший случай": worst
    }


def measure_put(keys, test_keys):
    """Измеряет время вставки набора новых ключей."""
    total = 0.0

    for _ in range(REPEATS):
        tree = build_tree(keys)

        start = time.perf_counter()

        for key in test_keys:
            tree.put(key, 100)

        total += time.perf_counter() - start

    return total * 1e6 / (len(test_keys) * REPEATS)


def measure_get(tree, test_keys):
    """Измеряет время поиска ключей."""
    start = time.perf_counter()

    for key in test_keys:
        tree.get(key)

    return (time.perf_counter() - start) * 1e6 / len(test_keys)


def measure_lower(tree, test_keys):
    """Измеряет время выполнения LOWER."""
    start = time.perf_counter()

    for key in test_keys:
        tree.lower(key)

    return (time.perf_counter() - start) * 1e6 / len(test_keys)


def measure_delete(keys, test_keys):
    """Измеряет время удаления ключей."""
    total = 0.0

    for _ in range(REPEATS):
        tree = build_tree(keys)

        start = time.perf_counter()

        for key in test_keys:
            tree.delete(key)

        total += time.perf_counter() - start

    return total * 1e6 / (len(test_keys) * REPEATS)


def bench_operations(sizes):
    """Исследует PUT, GET, DEL и LOWER в трех случаях."""
    results = {
        operation: {
            case: [] for case in (
                "Лучший случай", "Средний случай", "Худший случай"
            )
        }
        for operation in ("PUT", "GET", "DEL", "LOWER")
    }

    for n in sizes:
        print(f"Исследование операций: n = {n}")

        keys = [f"tariff_{i:07d}" for i in range(n)]
        shuffled = keys.copy()
        random.shuffle(shuffled)

        tree = build_tree(shuffled)
        batch = min(BATCH, n)

        cases = get_test_cases(tree, keys, batch)

        # Ключи для PUT должны отсутствовать в дереве.
        candidates = [key + "x" for key in keys]
        candidate_depths = []

        for key in candidates:
            current = tree.root
            depth = 0

            while current is not None:
                depth += 1

                if key < current.name:
                    current = current.left
                else:
                    current = current.right

            candidate_depths.append((key, depth))

        candidate_depths.sort(key=lambda item: item[1])

        put_cases = {
            "Лучший случай": [
                key for key, depth in candidate_depths[:batch]
            ],
            "Средний случай": random.sample(candidates, batch),
            "Худший случай": [
                key for key, depth in candidate_depths[-batch:]
            ]
        }

        for case in cases:
            results["GET"][case].append(
                measure_get(tree, cases[case])
            )

            results["LOWER"][case].append(
                measure_lower(tree, cases[case])
            )

            results["DEL"][case].append(
                measure_delete(shuffled, cases[case])
            )

            results["PUT"][case].append(
                measure_put(shuffled, put_cases[case])
            )

    return results


def bench_range(sizes):
    """Исследует RANGE для трех случаев."""
    results = {
        "Лучший случай": [],
        "Средний случай": [],
        "Худший случай": []
    }

    for n in sizes:
        print(f"Исследование RANGE: n = {n}")

        keys = [f"tariff_{i:07d}" for i in range(n)]
        shuffled = keys.copy()
        random.shuffle(shuffled)

        tree = build_tree(shuffled)

        # Лучший случай: пустой диапазон.
        best_lo = keys[-1] + "x"
        best_hi = best_lo

        # Средний случай: примерно 1% элементов.
        average_k = max(1, n // 100)
        average_lo = keys[0]
        average_hi = keys[average_k - 1]

        # Худший случай: весь диапазон дерева.
        worst_lo = keys[0]
        worst_hi = keys[-1]

        ranges = {
            "Лучший случай": (best_lo, best_hi),
            "Средний случай": (average_lo, average_hi),
            "Худший случай": (worst_lo, worst_hi)
        }

        for case, (lo, hi) in ranges.items():
            start = time.perf_counter()

            for _ in range(RANGE_REPEATS):
                tree.count_range(lo, hi)
                list(tree.range(lo, hi))

            elapsed = time.perf_counter() - start

            results[case].append(
                elapsed * 1e3 / RANGE_REPEATS
            )

    return results


def bench_memory(sizes):
    """Измеряет память, занимаемую ключами и AVL-деревом."""
    memory = []

    for n in sizes:
        print(f"Исследование памяти: n = {n}")

        tracemalloc.start()

        keys = [f"tariff_{i:07d}" for i in range(n)]
        random.shuffle(keys)

        tree = build_tree(keys)

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        memory.append(current / (1024 * 1024))

        del tree
        del keys

    return memory


def add_log_theory(ax, sizes, values, label):
    """Добавляет нормированную теоретическую оценку O(log n)."""
    theory = [
        values[0] * math.log2(n + 2) /
        math.log2(sizes[0] + 2)
        for n in sizes
    ]

    line = ax.lines[-1]

    ax.plot(
        sizes,
        theory,
        linestyle="--",
        color=line.get_color(),
        alpha=0.8,
        label=f"{label}: O(log n)"
    )


def plot_operation(name, sizes, data):
    """Строит график одной операции для трех случаев."""
    fig, ax = plt.subplots(figsize=(9, 5))

    for case, values in data.items():
        ax.plot(
            sizes,
            values,
            marker="o",
            label=f"{case} (эксперимент)"
        )

        add_log_theory(ax, sizes, values, case)

    ax.set_title(f"Исследование операции {name}")
    ax.set_xlabel("Количество элементов (n)")
    ax.set_ylabel("Время одной операции (мкс)")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"benchmark_{name.lower()}.png", dpi=150)


def plot_range(sizes, data):
    """Строит график RANGE для трех случаев."""
    fig, ax = plt.subplots(figsize=(9, 5))

    for case, values in data.items():
        ax.plot(
            sizes,
            values,
            marker="o",
            label=f"{case} (эксперимент)"
        )

        # Для RANGE: O(log n + k).
        if case == "Лучший случай":
            k_values = [0] * len(sizes)
        elif case == "Средний случай":
            k_values = [max(1, n // 100) for n in sizes]
        else:
            k_values = sizes

        first_complexity = (
            math.log2(sizes[0] + 2) + k_values[0]
        )

        theory = [
            values[0] *
            (math.log2(n + 2) + k) /
            first_complexity
            for n, k in zip(sizes, k_values)
        ]

        line = ax.lines[-1]

        ax.plot(
            sizes,
            theory,
            linestyle="--",
            color=line.get_color(),
            alpha=0.8,
            label=f"{case}: O(log n + k)"
        )

    ax.set_title("Исследование операции RANGE")
    ax.set_xlabel("Количество элементов (n)")
    ax.set_ylabel("Время RANGE (мс)")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    fig.savefig("benchmark_range.png", dpi=150)


def plot_memory(sizes, memory):
    """Строит график практической и теоретической памяти."""
    fig, ax = plt.subplots(figsize=(9, 5))

    ax.plot(
        sizes,
        memory,
        marker="o",
        label="Экспериментальная память"
    )

    theory = [
        memory[0] * n / sizes[0]
        for n in sizes
    ]

    ax.plot(
        sizes,
        theory,
        linestyle="--",
        label="Теоретическая оценка O(nL)"
    )

    ax.set_title("Исследование потребления памяти")
    ax.set_xlabel("Количество элементов (n)")
    ax.set_ylabel("Память (МБ)")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    fig.savefig("benchmark_memory.png", dpi=150)


def main():
    random.seed(42)

    operation_results = bench_operations(SIZES)
    range_results = bench_range(SIZES)
    memory_results = bench_memory(SIZES)

    for operation, data in operation_results.items():
        plot_operation(operation, SIZES, data)

    plot_range(SIZES, range_results)
    plot_memory(SIZES, memory_results)

    plt.show()


if __name__ == "__main__":
    main()
