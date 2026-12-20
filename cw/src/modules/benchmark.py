import random
import time
import tracemalloc
import matplotlib.pyplot as plt
from modules.avl import AVLTree


def bench_operations(sizes, batch=1000, repeats=5):
    put_rand, put_sort, get_t, lower_t, del_t = [], [], [], [], []

    for n in sizes:
        keys = [f"tariff_{i:07d}" for i in range(n)]
        shuffled = keys.copy()
        random.shuffle(shuffled)

        t_pr = t_ps = t_get = t_low = t_del = 0.0

        for _ in range(repeats):
            # 1. PUT на случайных данных
            tree = AVLTree()
            for k in shuffled[:-batch]:
                tree.put(k, 100)

            t0 = time.perf_counter()
            for k in shuffled[-batch:]:
                tree.put(k, 100)
            t_pr += time.perf_counter() - t0

            # 2. PUT на отсортированных данных (худший случай)
            tree_sorted = AVLTree()
            for k in keys[:-batch]:
                tree_sorted.put(k, 100)

            t0 = time.perf_counter()
            for k in keys[-batch:]:
                tree_sorted.put(k, 100)
            t_ps += time.perf_counter() - t0

            # 3. GET, LOWER и DEL
            sample = random.sample(shuffled, batch)

            t0 = time.perf_counter()
            for k in sample:
                tree.get(k)
            t_get += time.perf_counter() - t0

            t0 = time.perf_counter()
            for k in sample:
                tree.lower(k)
            t_low += time.perf_counter() - t0

            t0 = time.perf_counter()
            for k in sample:
                tree.delete(k)
            t_del += time.perf_counter() - t0

        scale = 1e6 / (batch * repeats)
        put_rand.append(t_pr * scale)
        put_sort.append(t_ps * scale)
        get_t.append(t_get * scale)
        lower_t.append(t_low * scale)
        del_t.append(t_del * scale)

    return put_rand, put_sort, get_t, lower_t, del_t


def bench_range(n=50000):
    keys = [f"tariff_{i:07d}" for i in range(n)]
    shuffled = keys.copy()
    random.shuffle(shuffled)

    tree = AVLTree()
    for k in shuffled:
        tree.put(k, 100)

    k_list = [10, 100, 500, 1000, 2500, 5000, 10000]
    times = []

    for k in k_list:
        lo, hi = keys[0], keys[k - 1]
        t0 = time.perf_counter()
        for _ in range(100):
            tree.count_range(lo, hi)
            list(tree.range(lo, hi))
        times.append((time.perf_counter() - t0) / 100 * 1e3)

    return k_list, times


def bench_memory(sizes):
    mem_mb = []

    for n in sizes:
        keys = [f"tariff_{i:07d}" for i in range(n)]
        random.shuffle(keys)

        tracemalloc.start()
        tree = AVLTree()
        for k in keys:
            tree.put(k, 100)
        current, _ = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        mem_mb.append(current / (1024 * 1024))  # перевод в мегабайты

    return mem_mb


def main():
    sizes = [2000, 5000, 10000, 25000, 50000, 100000]
    put_r, put_s, get_t, lower_t, del_t = bench_operations(sizes)
    k_list, range_t = bench_range()
    mem_mb = bench_memory(sizes)

    # Окно 1: Время операций от n
    plt.figure("Операции O(log n)", figsize=(8, 5))
    plt.plot(sizes, put_r, marker="o", label="PUT (random)")
    plt.plot(sizes, put_s, marker="o", linestyle="--", label="PUT (sorted)")
    plt.plot(sizes, get_t, marker="o", label="GET")
    plt.plot(sizes, lower_t, marker="o", label="LOWER")
    plt.plot(sizes, del_t, marker="o", label="DEL")
    plt.title("Время одной операции от n")
    plt.xlabel("Количество элементов (n)")
    plt.ylabel("Время (мкс)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("benchmark_ops.png", dpi=150)

    # Окно 2: Время RANGE от k
    plt.figure("Диапазонный запрос RANGE", figsize=(8, 5))
    plt.plot(k_list, range_t, marker="o", color="purple", label="RANGE")
    plt.title("Время RANGE от размера выборки k (n = 50 000)")
    plt.xlabel("Элементов в диапазоне (k)")
    plt.ylabel("Время (мс)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("benchmark_range.png", dpi=150)

    # Окно 3: Память от n
    plt.figure("Потребление памяти O(nL)", figsize=(8, 5))
    plt.plot(sizes, mem_mb, marker="o", color="green", label="Память дерева")
    plt.title("Потребление памяти от количества элементов n")
    plt.xlabel("Количество элементов (n)")
    plt.ylabel("Память (МБ)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("benchmark_memory.png", dpi=150)

    plt.show()


if __name__ == "__main__":
    main()
