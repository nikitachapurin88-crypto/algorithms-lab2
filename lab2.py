from bisect import bisect_right

def rectangles_generate(n):
    rectangles = []
    for i in range(n):
        x1 = 1 + 2 * i
        y1 = 1 + 2 * i
        x2 = 10 ** 9 - 2 * i
        y2 = 10 ** 9 - 2 * i
        rectangles.append(((x1, y1), (x2, y2)))
    return rectangles

def points_generate(n):
    points = []
    for i in range(n):
        x = pow((523 * i), 31, (20 * n))
        y = pow((541 * i), 31, (20 * n))
        points.append((x, y))
    return points

def brute_force(points, rectangles):
    result = []
    for (x, y) in points:
        count = 0
        for (x1, y1), (x2, y2) in rectangles:
            if x1 <= x < x2 and y1 <= y < y2:
                count += 1
        result.append(count)
    return result

def build_map(rectangles):
    xs, ys = [], []

    for (x1, y1), (x2, y2) in rectangles:
        xs.append(x1)
        xs.append(x2)
        ys.append(y1)
        ys.append(y2)
    
    xs = sorted(set(xs))
    ys = sorted(set(ys))

    h = len(ys) - 1
    w = len(xs) - 1

    map = [[0] * h for _ in range(w)]

    x_id = {x: i for i, x in enumerate(xs)}
    y_id = {y: i for i, y in enumerate(ys)}

    for (x1, y1), (x2, y2) in rectangles:
        ix1 = x_id[x1]
        ix2 = x_id[x2]
        iy1 = y_id[y1]
        iy2 = y_id[y2]

        for i in range(ix1, ix2):
            row = map[i]
            for j in range(iy1, iy2):
                row[j] += 1

    return xs, ys, map

def map_query(x, y, xs, ys, map):

    ix = bisect_right(xs, x) - 1
    iy = bisect_right(ys, y) - 1

    if ix < 0 or iy < 0:
        return 0
    if ix >= len(xs) - 1 or iy >= len(ys) - 1:
        return 0

    return map[ix][iy]


def map_algorithm(points, rectangles):
    xs, ys, map = build_map(rectangles)

    result = []
    for x, y in points:
        result.append(map_query(x, y, xs, ys, map))
    return result


left = []
right = []
add = []


def new_node(l=0, r=0, val=0):
    left.append(l)
    right.append(r)
    add.append(val)
    return len(add) - 1


def clone(v):
    return new_node(left[v], right[v], add[v])


def clear_tree():
    global left, right, add
    left = []
    right = []
    add = []
    new_node()  # 0-й узел = пустой


def update(v, tl, tr, l, r, delta):
    if r <= tl or tr <= l:
        return v

    nv = clone(v)

    if l <= tl and tr <= r:
        add[nv] += delta
        return nv

    tm = (tl + tr) // 2

    left[nv] = update(left[nv], tl, tm, l, r, delta)
    right[nv] = update(right[nv], tm, tr, l, r, delta)

    return nv


def query(v, tl, tr, pos):
    if v == 0:
        return 0

    if tr - tl == 1:
        return add[v]

    tm = (tl + tr) // 2

    if pos < tm:
        return add[v] + query(left[v], tl, tm, pos)
    else:
        return add[v] + query(right[v], tm, tr, pos)


def build_persistent_tree(rectangles):
    clear_tree()

    xs = []
    ys = []

    for (x1, y1), (x2, y2) in rectangles:
        xs.append(x1)
        xs.append(x2)
        ys.append(y1)
        ys.append(y2)

    xs = sorted(set(xs))
    ys = sorted(set(ys))

    x_id = {x: i for i, x in enumerate(xs)}
    y_id = {y: i for i, y in enumerate(ys)}

    events = [[] for _ in range(len(xs))]

    for (x1, y1), (x2, y2) in rectangles:
        ix1 = x_id[x1]
        ix2 = x_id[x2]
        iy1 = y_id[y1]
        iy2 = y_id[y2]

        events[ix1].append((iy1, iy2, 1))
        events[ix2].append((iy1, iy2, -1))

    roots = [0] * len(xs)

    m = len(ys) - 1
    root = 0

    for i in range(len(xs)):
        cur = root
        for l, r, delta in events[i]:
            cur = update(cur, 0, m, l, r, delta)
        roots[i] = cur
        root = cur

    return xs, ys, roots


def tree_query(x, y, xs, ys, roots):
    ix = bisect_right(xs, x) - 1
    iy = bisect_right(ys, y) - 1

    if ix < 0 or ix >= len(roots):
        return 0

    if iy < 0 or iy >= len(ys) - 1:
        return 0

    return query(roots[ix], 0, len(ys) - 1, iy)


def tree_algorithm(points, rectangles):
    xs, ys, roots = build_persistent_tree(rectangles)

    result = []
    for x, y in points:
        result.append(tree_query(x, y, xs, ys, roots))
    return result

def benchmark_with_plots(n_values=(10, 20, 50, 100, 200, 500, 1000), repeats=3):
    import time
    import matplotlib.pyplot as plt

    def best_time(func, *args):
        best = float("inf")
        result = None
        for _ in range(repeats):
            start = time.perf_counter()
            result = func(*args)
            elapsed = time.perf_counter() - start
            if elapsed < best:
                best = elapsed
        return best, result

    # brute
    def brute_build(rectangles):
        return rectangles

    def brute_query_all(points, prepared):
        return brute_force(points, prepared)

    # map
    def map_build(rectangles):
        return build_map(rectangles)

    def map_query_all(points, prepared):
        xs, ys, grid = prepared
        return [map_query(x, y, xs, ys, grid) for x, y in points]

    # tree
    def tree_build(rectangles):
        return build_persistent_tree(rectangles)

    def tree_query_all(points, prepared):
        xs, ys, roots = prepared
        return [tree_query(x, y, xs, ys, roots) for x, y in points]

    ns = []

    brute_build_times, brute_query_times, brute_total_times = [], [], []
    map_build_times, map_query_times, map_total_times = [], [], []
    tree_build_times, tree_query_times, tree_total_times = [], [], []

    for n in n_values:
        rectangles = rectangles_generate(n)
        points = points_generate(n)

        # brute
        t_build_b, prepared_b = best_time(brute_build, rectangles)
        t_query_b, ans_b = best_time(brute_query_all, points, prepared_b)

        # map
        t_build_m, prepared_m = best_time(map_build, rectangles)
        t_query_m, ans_m = best_time(map_query_all, points, prepared_m)

        # tree
        t_build_t, prepared_t = best_time(tree_build, rectangles)
        t_query_t, ans_t = best_time(tree_query_all, points, prepared_t)

        if not (ans_b == ans_m == ans_t):
            raise ValueError(f"Несовпадение ответов при n={n}")

        ns.append(n)

        brute_build_times.append(t_build_b)
        brute_query_times.append(t_query_b)
        brute_total_times.append(t_build_b + t_query_b)

        map_build_times.append(t_build_m)
        map_query_times.append(t_query_m)
        map_total_times.append(t_build_m + t_query_m)

        tree_build_times.append(t_build_t)
        tree_query_times.append(t_query_t)
        tree_total_times.append(t_build_t + t_query_t)

        print(f"n = {n}")
        print(f"  brute: build = {t_build_b:.6f}s, query = {t_query_b:.6f}s, total = {t_build_b + t_query_b:.6f}s")
        print(f"  map:   build = {t_build_m:.6f}s, query = {t_query_m:.6f}s, total = {t_build_m + t_query_m:.6f}s")
        print(f"  tree:  build = {t_build_t:.6f}s, query = {t_query_t:.6f}s, total = {t_build_t + t_query_t:.6f}s")
        print("-" * 70)

    plt.figure(figsize=(10, 6))
    plt.plot(ns, brute_build_times, marker='o', label='brute build')
    plt.plot(ns, map_build_times, marker='o', label='map build')
    plt.plot(ns, tree_build_times, marker='o', label='tree build')
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('n')
    plt.ylabel('time (s)')
    plt.title('Build time')
    plt.grid(True, which='both', linestyle='--', alpha=0.5)
    plt.legend()
    plt.tight_layout()

    plt.figure(figsize=(10, 6))
    plt.plot(ns, brute_query_times, marker='o', label='brute query')
    plt.plot(ns, map_query_times, marker='o', label='map query')
    plt.plot(ns, tree_query_times, marker='o', label='tree query')
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('n')
    plt.ylabel('time (s)')
    plt.title('Query time')
    plt.grid(True, which='both', linestyle='--', alpha=0.5)
    plt.legend()
    plt.tight_layout()

    plt.figure(figsize=(10, 6))
    plt.plot(ns, brute_total_times, marker='o', label='brute total')
    plt.plot(ns, map_total_times, marker='o', label='map total')
    plt.plot(ns, tree_total_times, marker='o', label='tree total')
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('n')
    plt.ylabel('time (s)')
    plt.title('Total time')
    plt.grid(True, which='both', linestyle='--', alpha=0.5)
    plt.legend()
    plt.tight_layout()

    plt.show()

benchmark_with_plots(
    n_values=[10, 20, 50, 100, 200, 500, 1000],
    repeats=3
)