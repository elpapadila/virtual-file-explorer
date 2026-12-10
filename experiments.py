import random
import time
from models import FSNode
from data_structures import CustomBST, CustomBTree


def get_btree_height(btree: CustomBTree) -> int:
    if len(btree.root.keys) == 0:
        return 0
    height = 1
    curr = btree.root
    while not curr.is_leaf:
        curr = curr.children[0]
        height += 1
    return height


def run_experiment_1_bst(n_files: int = 1000, n_queries: int = 200):
    print("=" * 65)
    print(f"EKSPERIMEN 1: DEGRADASI PERFORMA BST ({n_files} FILE)")
    print("=" * 65)

    random.seed(42)
    sorted_names = [f"file_{i:04d}.txt" for i in range(n_files)]
    random_names = sorted_names.copy()
    random.shuffle(random_names)

    scenarios = [
        ("1.000 Nama Terurut (Sorted)", sorted_names),
        ("1.000 Nama Acak (Random)", random_names),
    ]

    print(f"{'Skenario':<30} | {'Tinggi':<8} | {'Insert (ms)':<12} | {'Avg Visited':<12} | {'Search (ms)':<12}")
    print("-" * 82)

    for label, names in scenarios:
        bst = CustomBST()

        # Ukur waktu insert
        t0 = time.perf_counter()
        for name in names:
            bst.insert(FSNode(name, "file", size=100))
        insert_ms = (time.perf_counter() - t0) * 1000

        height = bst.get_height()

        # Ukur pencarian pada sampel acak
        sample_queries = random.sample(names, n_queries)
        total_visited = 0
        t1 = time.perf_counter()
        for q in sample_queries:
            bst.search(q)
            total_visited += bst.visited_count
        search_ms = (time.perf_counter() - t1) * 1000
        avg_visited = total_visited / n_queries

        print(f"{label:<30} | {height:<8} | {insert_ms:<12.3f} | {avg_visited:<12.2f} | {search_ms:<12.3f}")
    print()


def run_experiment_2_btree(n_files: int = 5000):
    print("=" * 65)
    print(f"EKSPERIMEN 2: PENGARUH ORDER B-TREE ({n_files} FILE)")
    print("=" * 65)

    random.seed(42)
    # Buat daftar file dengan ukuran acak antara 10 B sampai 100.000 B
    files = [
        FSNode(f"doc_{i:04d}.bin", "file", size=random.randint(10, 100000))
        for i in range(n_files)
    ]

    # Rentang pencarian ukuran file (misal 20.000 B s.d. 30.000 B -> ~10% populasi)
    min_q, max_q = 20000, 30000

    print(f"{'Order (t)':<12} | {'Tinggi':<8} | {'Insert (ms)':<12} | {'Visited Nodes':<14} | {'Hasil':<8} | {'Query (ms)':<10}")
    print("-" * 78)

    for order in [3, 16, 128]:
        bt = CustomBTree(order=order)

        t0 = time.perf_counter()
        for f in files:
            bt.insert(f)
        insert_ms = (time.perf_counter() - t0) * 1000

        height = get_btree_height(bt)

        t1 = time.perf_counter()
        results = bt.range_search(min_q, max_q)
        query_ms = (time.perf_counter() - t1) * 1000

        print(f"{order:<12} | {height:<8} | {insert_ms:<12.3f} | {bt.visited_nodes:<14} | {len(results):<8} | {query_ms:<10.3f}")
    print()


if __name__ == "__main__":
    run_experiment_1_bst(n_files=1000, n_queries=200)
    run_experiment_2_btree(n_files=5000)