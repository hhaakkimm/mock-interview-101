from figs import *


def redundant_dfs(edges):
    graph = {}
    for u, v in edges:
        if u in graph and v in graph:
            seen, stack = {u}, [u]
            while stack:
                x = stack.pop()
                for y in graph[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            if v in seen:
                return [u, v]
        graph.setdefault(u, []).append(v)
        graph.setdefault(v, []).append(u)


def find_redundant_connection(edges):
    parent = list(range(len(edges) + 1))
    size = [1] * (len(edges) + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            return [u, v]
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]


def _fig33():
    edges = [[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]
    assert find_redundant_connection(edges) == [1, 4]
    pos = {1: (110, 30), 2: (210, 30), 3: (210, 120), 4: (110, 120), 5: (30, 30)}
    lab = [(a, b, "e%d" % (i + 1)) for i, (a, b) in enumerate(edges)]
    return graph(pos, lab, marks={1: "g", 2: "g", 3: "g", 4: "g"}, bold={(1, 4)}, size=(240, 150))


TASK = dict(
    level="Medium",
    topics=["Graphs", "Union-Find / DSU"],
    title=("Redundant Connection", "Лишнее ребро"),
    statement=(
        "A tree with `n` nodes (labelled `1..n`) had one extra edge added between two nodes that were not "
        "directly connected. You get the resulting `n` edges as a list of pairs. The graph now has exactly "
        "one cycle.\n\n"
        "Return an edge that can be removed so the graph becomes a tree again. If several edges work, "
        "return the one that appears LAST in the list.",
        "К дереву из `n` вершин (номера `1..n`) добавили одно лишнее ребро между двумя вершинами, которые "
        "раньше не были соединены напрямую. Вам дают получившиеся `n` рёбер списком пар. Теперь в графе "
        "ровно один цикл.\n\n"
        "Верните ребро, которое можно удалить, чтобы граф снова стал деревом. Если подходит несколько, "
        "верните то, что стоит в списке ПОСЛЕДНИМ.",
    ),
    examples="""\
edges = [[1,2], [1,3], [2,3]]                     -> [2,3]
edges = [[1,2], [2,3], [3,4], [1,4], [1,5]]       -> [1,4]
    (cycle 1-2-3-4-1; any of its 4 edges could go, the last in the list is [1,4])""",
    figures=[
        dict(svg=_fig33(),
             caption=("The second example, edges numbered in input order. The grey nodes form the only cycle "
                      "`1-2-3-4`; the thick edge `e4 = [1, 4]` is the last of its edges in the list, "
                      "so it is the answer.",
                      "Второй пример, рёбра пронумерованы в порядке ввода. Серые вершины образуют единственный цикл "
                      "`1-2-3-4`; жирное ребро `e4 = [1, 4]` - последнее из рёбер цикла в списке, оно и есть ответ."),
             after="question"),
    ],
    clarify=[
        ("Is the graph connected, with exactly one cycle? Yes, so an answer always exists.",
         "Граф связный и в нём ровно один цикл? Да, поэтому ответ всегда есть."),
        ("Are there duplicate edges or self-loops? No.",
         "Бывают ли повторяющиеся рёбра или петли? Нет."),
        ("Do I return the edge in the same orientation as in the input? Yes, `[u, v]` exactly as given.",
         "Ребро возвращать в том же порядке вершин, что на входе? Да, `[u, v]` ровно как было."),
        ("Are labels exactly `1..n` where `n = len(edges)`? Yes.",
         "Номера вершин - ровно `1..n`, где `n = len(edges)`? Да."),
    ],
    solutions=[
        dict(name=("Before adding an edge, check by DFS", "Перед добавлением ребра проверяем обходом"),
             text=("Add edges one by one. Before adding `(u, v)`, ask: are `u` and `v` already connected by "
                   "the edges we have so far? Walk from `u` with DFS. If we can reach `v`, this edge would "
                   "close a cycle - and since the first such edge is the last edge of the cycle in the input, "
                   "that is the answer. Otherwise add the edge to the graph and go on.\n\n"
                   "Simple, but every edge may trigger a full DFS: O(n) per edge, O(n^2) overall.",
                   "Добавляем рёбра по одному. Перед добавлением `(u, v)` спрашиваем: а не соединены ли уже "
                   "`u` и `v` теми рёбрами, что у нас есть? Идём из `u` обходом в глубину. Если дошли до `v`, "
                   "это ребро замкнёт цикл - и раз это первое такое ребро, то оно последнее в списке среди "
                   "рёбер цикла. Это и есть ответ. Иначе добавляем ребро в граф и идём дальше.\n\n"
                   "Просто, но каждое ребро может запускать полный обход: O(n) на ребро и O(n^2) всего."),
             time="O(n^2)", space="O(n)", code=[redundant_dfs]),
        dict(name=("Union-Find (DSU)", "Система непересекающихся множеств (DSU)"),
             text=("DSU in plain words. Every group of connected nodes is a team with a captain. "
                   "`parent[x]` is the node `x` reports to; the captain reports to himself. `find(x)` walks up "
                   "to the captain. Two nodes are in the same team exactly when their captains are the same. "
                   "To merge two teams, the captain of the smaller team starts reporting to the captain of "
                   "the bigger one (union by size) - this keeps the chains short. While walking up in `find` "
                   "we also re-attach each node to its grandparent (path halving, a light form of path "
                   "compression), so the next walk is even shorter.\n\n"
                   "Now the task is one pass: for each edge, if both ends have the same captain, they are "
                   "already connected - this edge is the redundant one. Otherwise merge the teams.",
                   "DSU простыми словами. Каждая группа связных вершин - это команда с капитаном. `parent[x]` - "
                   "тот, кому подчиняется `x`; капитан подчиняется сам себе. `find(x)` поднимается по цепочке "
                   "до капитана. Две вершины в одной команде ровно тогда, когда у них один капитан. Чтобы "
                   "объединить команды, капитан меньшей команды начинает подчиняться капитану большей "
                   "(объединение по размеру) - так цепочки остаются короткими. А пока `find` идёт вверх, мы "
                   "переподчиняем каждую вершину её «дедушке» (это упрощённое сжатие пути), и следующий подъём "
                   "ещё короче.\n\n"
                   "Теперь задача решается за один проход: для каждого ребра, если у обоих концов один капитан, "
                   "они уже связаны - это и есть лишнее ребро. Иначе объединяем команды."),
             time="O(n * alpha(n)) ~ O(n)", space="O(n)", code=[find_redundant_connection]),
    ],
    hints=[
        ("A tree on n nodes has n - 1 edges. Which edge makes it n? What happens in the graph when you add it?",
         "У дерева из n вершин n - 1 ребро. Какое ребро делает их n? Что происходит в графе при его добавлении?"),
        ("Process edges in the given order. When does an edge create a cycle?",
         "Обрабатывайте рёбра в заданном порядке. Когда ребро создаёт цикл?"),
        ("You keep asking \"are u and v already connected?\" and merging groups. Which structure is made for this?",
         "Вы постоянно спрашиваете «связаны ли u и v?» и объединяете группы. Для чего придумана подходящая структура?"),
    ],
    edge=[
        ("The cycle can be the very first edges in the list, or the last edge can close it - both work.",
         "Цикл может образоваться на самых первых рёбрах, а может закрыться последним ребром - работает и так и так."),
        ("Minimal graph: 3 nodes, `[[1,2],[1,3],[2,3]]`.",
         "Минимальный граф: 3 вершины, `[[1,2],[1,3],[2,3]]`."),
        ("The answer must be the last edge of the CYCLE, not just any last edge of the list (the pendant edge "
         "`[1,5]` above is not on the cycle).",
         "Нужно ребро именно ЦИКЛА, а не просто последнее в списке (висячее ребро `[1,5]` в примере в цикле не лежит)."),
    ],
)


def test():
    import random

    def connected(n, edges):
        adj = {i: [] for i in range(1, n + 1)}
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        seen, stack = {1}, [1]
        while stack:
            for y in adj[stack.pop()]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        return len(seen) == n

    def reference(edges):
        n = len(edges)
        for i in range(n - 1, -1, -1):
            if connected(n, edges[:i] + edges[i + 1:]):
                return edges[i]

    fns = (redundant_dfs, find_redundant_connection)
    for fn in fns:
        assert fn([[1, 2], [1, 3], [2, 3]]) == [2, 3]
        assert fn([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]) == [1, 4]
        assert fn([[1, 4], [3, 4], [1, 3], [1, 2], [4, 5]]) == [1, 3]

    rnd = random.Random(33)
    for _ in range(2000):
        n = rnd.randint(3, 12)
        labels = list(range(1, n + 1))
        rnd.shuffle(labels)
        edges = [[labels[i], labels[rnd.randint(0, i - 1)]] for i in range(1, n)]
        have = {frozenset(e) for e in edges}
        while True:
            a, b = rnd.sample(labels, 2)
            if frozenset((a, b)) not in have:
                break
        edges.insert(rnd.randint(0, n - 1), [a, b])
        edges = [e if rnd.random() < 0.5 else e[::-1] for e in edges]
        want = reference(edges)
        for fn in fns:
            assert fn(edges) == want, (fn.__name__, edges)
