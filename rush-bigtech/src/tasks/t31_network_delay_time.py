from figs import *


def network_delay_bellman_ford(times, n, k):
    inf = float("inf")
    dist = [inf] * (n + 1)
    dist[k] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in times:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    ans = max(dist[1:])
    return -1 if ans == inf else ans


def heap_push(heap, item):
    heap.append(item)
    i = len(heap) - 1
    while i > 0 and heap[(i - 1) // 2] > heap[i]:
        parent = (i - 1) // 2
        heap[parent], heap[i] = heap[i], heap[parent]
        i = parent


def heap_pop(heap):
    top = heap[0]
    last = heap.pop()
    if heap:
        heap[0] = last
        i = 0
        while True:
            small = i
            for c in (2 * i + 1, 2 * i + 2):
                if c < len(heap) and heap[c] < heap[small]:
                    small = c
            if small == i:
                break
            heap[i], heap[small] = heap[small], heap[i]
            i = small
    return top


def network_delay_time(times, n, k):
    graph = {u: [] for u in range(1, n + 1)}
    for u, v, w in times:
        graph[u].append((v, w))
    dist = {}
    heap = [(0, k)]
    while heap:
        d, u = heap_pop(heap)
        if u in dist:
            continue
        dist[u] = d
        for v, w in graph[u]:
            if v not in dist:
                heap_push(heap, (d + w, v))
    return max(dist.values()) if len(dist) == n else -1


def _bf31(times, n, k):
    d = {i: float("inf") for i in range(1, n + 1)}
    d[k] = 0
    for _ in range(n):
        for u, v, w in times:
            d[v] = min(d[v], d[u] + w)
    return d


def _wgraph31(times, n, k, nodes, up, size, r=17):
    d = _bf31(times, n, k)
    assert network_delay_time(times, n, k) == max(d.values())
    s = graph(nodes, [(u, v, w) for u, v, w in times], directed=True, marks={k: "g"}, r=r, size=size)
    extra = "".join(text(x, y + (-r - 9 if v in up else r + 10), "t=%s" % d[v], 11, bold=True)
                    for v, (x, y) in nodes.items())
    return s.replace("</svg>", extra + "</svg>")


def _fig31():
    return _wgraph31([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2,
                     {2: (30, 80), 1: (120, 40), 3: (120, 120), 4: (210, 120)}, up={1}, size=(245, 165))


def _fig31b():
    return _wgraph31([(1, 2, 4), (1, 3, 1), (3, 2, 2), (2, 4, 1), (3, 4, 5), (4, 5, 3)], 5, 1,
                     {1: (30, 85), 2: (160, 45), 3: (110, 135), 4: (250, 85), 5: (350, 85)},
                     up={2}, size=(375, 185))


TASK = dict(
    level="Medium",
    topics=["Graphs", "Dijkstra", "Heap"],
    title=("Network Delay Time", "Время распространения сигнала в сети"),
    statement=(
        "A network has `n` machines numbered `1..n`. The list `times` holds one-way links `(u, v, w)`: a signal "
        "sent from `u` arrives at `v` after `w` time units. At time 0 machine `k` emits a signal, and every "
        "machine that receives it instantly forwards it along all its outgoing links.\n\n"
        "Return the time at which the LAST machine gets the signal, or `-1` if some machine never gets it.",
        "В сети `n` машин с номерами `1..n`. Список `times` - это односторонние линии связи `(u, v, w)`: "
        "сигнал, отправленный из `u`, приходит в `v` через `w` единиц времени. В момент 0 машина `k` посылает "
        "сигнал, а каждая машина, получив его, тут же пересылает дальше по всем своим исходящим линиям.\n\n"
        "Верните момент, когда сигнал дойдёт до ПОСЛЕДНЕЙ машины, или `-1`, если до какой-то он не дойдёт никогда.",
    ),
    examples="""\
times = [(2,1,1), (2,3,1), (3,4,1)],  n = 4, k = 2   -> 2
    (2 -> 1 at t=1, 2 -> 3 at t=1, 3 -> 4 at t=2; the last one hears at t=2)
times = [(1,2,1)],  n = 2, k = 1   -> 1
times = [(1,2,1)],  n = 2, k = 2   -> -1     (machine 1 is unreachable)
times = [],         n = 1, k = 1   -> 0""",
    figures=[
        dict(svg=_fig31(),
             caption=("The first example: the signal starts at machine 2 (grey). Next to every node is the time at which "
                      "it hears the signal; the answer is the largest one, `2`.",
                      "Первый пример: сигнал стартует в машине 2 (серая). Рядом с каждым узлом - время, когда он получает "
                      "сигнал; ответ - наибольшее из них, `2`."),
             after="question"),
        dict(svg=_fig31b(),
             caption=("A bigger network, source `1`. The cheapest route to `2` is `1 -> 3 -> 2` (cost 3), not the direct "
                      "link of cost 4; the answer is `7`, at machine `5`.",
                      "Сеть побольше, источник `1`. До `2` выгоднее идти `1 -> 3 -> 2` (стоимость 3), а не по прямой "
                      "линии за 4; ответ `7`, он достигается в машине `5`."),
             after=2),
    ],
    clarify=[
        ("Can `w` be negative? No, weights are non-negative integers. This is what makes Dijkstra legal.",
         "Вес `w` может быть отрицательным? Нет, веса - неотрицательные целые. Именно поэтому можно применять Дейкстру."),
        ("Can there be several links between the same pair? Yes, only the cheapest matters.",
         "Между одной парой машин может быть несколько линий? Да, важна только самая быстрая."),
        ("Are links one-way? Yes: `(u, v, w)` does not give a link from `v` to `u`.",
         "Линии односторонние? Да, `(u, v, w)` не создаёт линию из `v` в `u`."),
        ("What if `n = 1`? The only machine is `k` itself, the answer is 0.",
         "А если `n = 1`? Единственная машина - сама `k`, ответ 0."),
    ],
    solutions=[
        dict(name=("Bellman-Ford: relax every edge again and again", "Беллман-Форд: гоняем релаксацию по всем рёбрам"),
             text=("`dist[v]` is the best known arrival time at `v` (infinity at first, 0 for `k`). Look at every "
                   "link `(u, v, w)`: if we reach `u` at `dist[u]`, then `v` is reachable at `dist[u] + w`; if that "
                   "beats `dist[v]`, update it. After round `r` all paths of up to `r` links are correct. A "
                   "shortest path never needs more than `n - 1` links, so `n - 1` rounds are enough (stop early "
                   "when a round changes nothing).\n\n"
                   "The answer is the largest `dist` - the machine that hears last; if any is still infinity, `-1`.",
                   "`dist[v]` - лучшее известное время прихода сигнала в `v` (сначала бесконечность, для `k` - 0). "
                   "Смотрим на каждую линию `(u, v, w)`: если в `u` мы попадаем за `dist[u]`, то в `v` можно попасть "
                   "за `dist[u] + w`; если это лучше текущего `dist[v]`, обновляем. После `r`-го прохода верны все "
                   "пути длиной до `r` линий. Кратчайшему пути никогда не нужно больше `n - 1` линий, так что "
                   "хватит `n - 1` проходов (если проход ничего не изменил - можно остановиться раньше).\n\n"
                   "Ответ - максимальное `dist`, то есть машина, услышавшая сигнал последней; если где-то осталась "
                   "бесконечность, то `-1`."),
             time="O(V * E)", space="O(V)", code=[network_delay_bellman_ford]),
        dict(name=("Dijkstra with a hand-written binary heap", "Дейкстра со своей двоичной кучей"),
             text=("Better idea: always finalise the machine that the signal reaches NEXT. Keep a heap of "
                   "`(time, machine)` pairs. Pop the smallest; if the machine is already final, skip the stale "
                   "entry. Otherwise its time is final - all weights are non-negative, so no later route can "
                   "be faster - then push its neighbours with `d + w`. The answer is the largest final time, "
                   "or `-1` if fewer than `n` machines were finalised.\n\n"
                   "The heap is a list where the children of `i` are `2i + 1` and `2i + 2`. Push: add at the end "
                   "and swap upwards while smaller than the parent. Pop: move the last item to the root and "
                   "swap downwards with the smaller child. Both take O(log n).",
                   "Идея получше: всегда фиксируем ту машину, до которой сигнал дойдёт СЛЕДУЮЩЕЙ. Храним кучу пар "
                   "`(время, машина)`. Достаём самую раннюю; если машина уже зафиксирована - это устаревшая "
                   "запись, пропускаем. Иначе её время окончательное: веса неотрицательны, так что более быстрого "
                   "маршрута позже не появится. Затем кладём в кучу соседей со временем `d + w`. Ответ - "
                   "наибольшее из зафиксированных времён, а `-1`, если зафиксировано меньше `n` машин.\n\n"
                   "Куча - это список, где дети элемента `i` лежат в `2i + 1` и `2i + 2`. Добавление: кладём в "
                   "конец и меняем с родителем, пока он больше. Извлечение: последний элемент ставим в корень и "
                   "спускаем вниз, меняя с меньшим из детей. И то и другое - O(log n)."),
             time="O(E log V)", space="O(V + E)", code=[heap_push, heap_pop, network_delay_time]),
    ],
    hints=[
        ("Which machine's arrival time can you be sure about right away? Which one next?",
         "Про какую машину вы сразу точно знаете время прихода? А про какую - следующую?"),
        ("This is single-source shortest paths. Do the weights allow a greedy choice of the closest unfinished node?",
         "Это кратчайшие пути из одной вершины. Позволяют ли такие веса жадно брать ближайшую ещё не готовую вершину?"),
        ("How do you quickly get the closest unfinished node? Which structure gives min in O(log n)?",
         "Как быстро достать ближайшую не готовую вершину? Какая структура отдаёт минимум за O(log n)?"),
        ("The same machine can sit in the heap several times. Is that a problem?",
         "Одна и та же машина может лежать в куче несколько раз. Это проблема?"),
    ],
    edge=[
        ("`n = 1`, no links: answer 0, not -1.",
         "`n = 1` и нет линий: ответ 0, а не -1."),
        ("A machine that cannot be reached: some `dist` stays infinity, return -1 (do not return `max` blindly).",
         "Недостижимая машина: какое-то `dist` остаётся бесконечностью - возвращаем -1 (а не слепо `max`)."),
        ("Weight 0 links are fine for Dijkstra; negative weights are not (that is when Bellman-Ford is needed).",
         "Линии с весом 0 для Дейкстры не страшны, отрицательные - да (тогда нужен Беллман-Форд)."),
    ],
)


def test():
    import random

    def reference(times, n, k):
        inf = float("inf")
        d = [[inf] * (n + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            d[i][i] = 0
        for u, v, w in times:
            d[u][v] = min(d[u][v], w)
        for m in range(1, n + 1):
            for i in range(1, n + 1):
                for j in range(1, n + 1):
                    d[i][j] = min(d[i][j], d[i][m] + d[m][j])
        ans = max(d[k][1:])
        return -1 if ans == inf else ans

    for fn in (network_delay_bellman_ford, network_delay_time):
        assert fn([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2) == 2
        assert fn([(1, 2, 1)], 2, 1) == 1
        assert fn([(1, 2, 1)], 2, 2) == -1
        assert fn([], 1, 1) == 0
        assert fn([(1, 2, 5), (1, 2, 2), (2, 3, 0)], 3, 1) == 2

    rnd = random.Random(31)
    for _ in range(2000):
        n = rnd.randint(1, 8)
        times = [(rnd.randint(1, n), rnd.randint(1, n), rnd.randint(0, 9)) for _ in range(rnd.randint(0, 3 * n))]
        k = rnd.randint(1, n)
        want = reference(times, n, k)
        assert network_delay_bellman_ford(times, n, k) == want, (times, n, k)
        assert network_delay_time(times, n, k) == want, (times, n, k)

    for _ in range(200):
        items = [(rnd.randint(0, 20), rnd.randint(0, 5)) for _ in range(rnd.randint(1, 40))]
        heap = []
        for it in items:
            heap_push(heap, it)
        assert [heap_pop(heap) for _ in items] == sorted(items)
