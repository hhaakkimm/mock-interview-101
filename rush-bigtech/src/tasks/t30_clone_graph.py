from figs import *


class Node:
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


def clone_graph_dfs(node):
    if node is None:
        return None
    copies = {}

    def dfs(old):
        if old in copies:
            return copies[old]
        new = copies[old] = Node(old.val)
        for nb in old.neighbors:
            new.neighbors.append(dfs(nb))
        return new

    return dfs(node)


def clone_graph(node):
    if node is None:
        return None
    copies = {node: Node(node.val)}
    queue, i = [node], 0
    while i < len(queue):
        old = queue[i]
        i += 1
        for nb in old.neighbors:
            if nb not in copies:
                copies[nb] = Node(nb.val)
                queue.append(nb)
            copies[old].neighbors.append(copies[nb])
    return copies[node]


def _fig30():
    adj = [[2, 4], [1, 3], [2, 4], [1, 3]]
    nodes = [Node(i + 1) for i in range(4)]
    for nd, row in zip(nodes, adj):
        nd.neighbors = [nodes[v - 1] for v in row]
    cp = clone_graph(nodes[0])
    assert cp is not nodes[0] and [x.val for x in cp.neighbors] == [2, 4]
    pos = {1: (40, 50), 2: (130, 50), 3: (130, 130), 4: (40, 130)}
    edges = [(1, 2), (2, 3), (3, 4), (4, 1)]
    out = [line(215, 8, 215, 172, dash=True),
           text(85, 14, "original", 12, italic=True), text(345, 14, "clone", 12, italic=True)]
    for dx, fill, suf in ((0, "w", ""), (260, "g", "'")):
        for a, b in edges:
            (x1, y1), (x2, y2) = pos[a], pos[b]
            out.append(line(x1 + dx, y1, x2 + dx, y2))
        for v, (x, y) in pos.items():
            out.append(circle(x + dx, y, 17, fill))
            out.append(text(x + dx, y, "%s%s" % (v, suf), 13))
    return svg(430, 175, *out)


TASK = dict(
    level="Medium",
    topics=["Graphs", "DFS / BFS", "Hash table"],
    title=("Clone Graph", "Копирование графа"),
    statement=(
        "You are given one node of a connected undirected graph. Every node has an integer `val` and a list "
        "`neighbors` with the nodes it is connected to. Return a deep copy of the whole graph: brand-new node "
        "objects with the same values and the same connections. Return the copy of the node you were given.\n\n"
        "Think of copying a folder full of shortcuts: in the copy, the shortcuts must point inside the copy, "
        "not back into the original.",
        "Вам дан один узел связного неориентированного графа. У каждого узла есть число `val` и список "
        "`neighbors` - соседи, с которыми он соединён. Нужно вернуть глубокую копию всего графа: новые объекты "
        "узлов с теми же значениями и теми же связями. Верните копию того узла, который вам дали.\n\n"
        "Представьте, что вы копируете папку, полную ярлыков: в копии ярлыки должны вести внутрь копии, "
        "а не обратно в оригинал.",
    ),
    examples="""\
Graph = adjacency lists, node i has val = i (neighbours in this order):
  [[2,4], [1,3], [2,4], [1,3]]        a square 1-2-3-4-1

clone_graph(node 1) -> node 1' of a NEW graph with the same lists
                       [[2,4], [1,3], [2,4], [1,3]], no node shared with the original
clone_graph(node 1) on [[]]  -> one new node without neighbours
clone_graph(None)            -> None""",
    figures=[
        dict(svg=_fig30(),
             caption=("The square graph from the example and its clone: the same shape, but every node (`1'`..`4'`) "
                      "is a new object and the two graphs share nothing.",
                      "Граф-квадрат из примера и его копия: та же форма, но каждый узел (`1'`..`4'`) - новый объект, "
                      "и общего у двух графов нет ничего."),
             after="question"),
    ],
    clarify=[
        ("Is the graph connected? Yes - so everything is reachable from the given node.",
         "Граф связный? Да, значит из переданного узла достижим весь граф."),
        ("Can there be cycles? Yes, and that is the whole difficulty of the task.",
         "Циклы бывают? Да, и именно в них вся сложность задачи."),
        ("Are `val`s unique? Yes, but a good solution does not need it - it identifies nodes by object, not by value.",
         "Значения `val` уникальны? Да, но хорошее решение на это не опирается: узлы различаются как объекты, а не по значению."),
        ("Can the input be empty? Yes: `None` in, `None` out.",
         "Вход может быть пустым? Да: на `None` отвечаем `None`."),
    ],
    setup=[Node],
    solutions=[
        dict(name=("DFS with an old -> new map", "Обход в глубину и таблица «оригинал -> копия»"),
             text=("The naive plan - copy the node, then recursively copy each neighbour - never ends: node 1 has "
                   "neighbour 2, node 2 has neighbour 1, and so on forever. Even without the loop, one node would "
                   "be copied many times.\n\n"
                   "So we need memory: a hash table `copies` from the original node to its copy (the key is the "
                   "node object itself, not `val`). On entering a node: if its copy exists, return it. Otherwise "
                   "create the copy, store it in the table FIRST, and only then walk the neighbours. Storing "
                   "before recursing is what breaks the cycles.\n\n"
                   "Recursion can go V levels deep, so for a very long chain prefer BFS in Python.",
                   "Наивный план - скопировать узел, а потом рекурсивно скопировать каждого соседа - никогда не "
                   "закончится: у узла 1 есть сосед 2, у узла 2 есть сосед 1, и так по кругу. Но даже без "
                   "зацикливания один и тот же узел копировался бы много раз.\n\n"
                   "Значит, нужна память: хеш-таблица `copies` «оригинал -> копия» (ключ - сам объект узла, а не "
                   "`val`). Заходим в узел: если копия уже есть - возвращаем её. Если нет - создаём копию, "
                   "СНАЧАЛА кладём её в таблицу и только потом идём по соседям. Именно «записать до рекурсии» "
                   "и разрывает циклы.\n\n"
                   "Рекурсия может уйти на глубину V, поэтому для очень длинной цепочки в Python лучше обход в "
                   "ширину."),
             time="O(V + E)", space="O(V)", code=[clone_graph_dfs]),
        dict(name=("BFS with an old -> new map", "Обход в ширину и та же таблица"),
             text=("Same idea without recursion. The map doubles as the \"visited\" set: the first time we meet a "
                   "node we create its copy and put the original in the queue (a plain list plus an index). "
                   "For every edge `old - nb` we append the copy of `nb` to the copy of `old`. Each node is "
                   "queued once, so each edge is handled twice (once per end), which gives the undirected "
                   "graph correctly.",
                   "Та же идея, но без рекурсии. Таблица заодно служит множеством «уже были»: впервые встретив "
                   "узел, создаём его копию и кладём оригинал в очередь (обычный список и индекс). Для каждого "
                   "ребра `old - nb` добавляем копию `nb` в соседи копии `old`. Каждый узел попадает в очередь "
                   "один раз, а каждое ребро обрабатывается дважды (с обоих концов) - как раз то, что нужно "
                   "для неориентированного графа."),
             time="O(V + E)", space="O(V)", code=[clone_graph]),
    ],
    hints=[
        ("What goes wrong if you copy a node and simply recurse into its neighbours?",
         "Что сломается, если скопировать узел и просто рекурсивно пойти по соседям?"),
        ("You must remember which nodes are already copied. What should the key of that memory be?",
         "Нужно помнить, какие узлы уже скопированы. Что взять в качестве ключа?"),
        ("When exactly do you store the copy - before or after visiting the neighbours? Try both on a 2-node graph.",
         "Когда сохранять копию - до или после обхода соседей? Проверьте оба варианта на графе из двух узлов."),
    ],
    edge=[
        ("`None` input and a single node without neighbours.",
         "Пустой вход `None` и один узел без соседей."),
        ("Two nodes pointing at each other - the smallest cycle; the naive recursion dies here.",
         "Два узла, смотрящие друг на друга, - самый маленький цикл; наивная рекурсия падает уже тут."),
        ("A self-loop (`node` in its own `neighbors`) works unchanged: the copy is already in the map.",
         "Петля (узел в собственном `neighbors`) работает без доработок: копия уже лежит в таблице."),
    ],
)


def test():
    import random

    def build(adj):
        nodes = [Node(i + 1) for i in range(len(adj))]
        for node, row in zip(nodes, adj):
            node.neighbors = [nodes[v - 1] for v in row]
        return nodes

    def reach(start):
        seen, stack = {id(start): start}, [start]
        while stack:
            x = stack.pop()
            for y in x.neighbors:
                if id(y) not in seen:
                    seen[id(y)] = y
                    stack.append(y)
        return seen

    def shape(nodes):
        return {n.val: [m.val for m in n.neighbors] for n in nodes.values()}

    def check(fn, start):
        before = reach(start)
        want = shape(before)
        clone = fn(start)
        after = reach(clone)
        assert not set(before) & set(after), "clone shares a node with the original"
        assert len(after) == len(before) and len({n.val for n in after.values()}) == len(after)
        assert shape(after) == want
        assert shape(reach(start)) == want, "original was modified"
        assert all(id(m) in after for n in after.values() for m in n.neighbors)

    for fn in (clone_graph_dfs, clone_graph):
        assert fn(None) is None
        check(fn, build([[]])[0])
        check(fn, build([[2], [1]])[0])
        check(fn, build([[1]])[0])
        check(fn, build([[2, 4], [1, 3], [2, 4], [1, 3]])[0])
        chain = build([[2]] + [[i - 1, i + 1] for i in range(2, 300)] + [[299]])
        check(fn, chain[0])

    rnd = random.Random(30)
    for _ in range(300):
        n = rnd.randint(1, 12)
        adj = [set() for _ in range(n)]
        for v in range(2, n + 1):
            u = rnd.randint(1, v - 1)
            adj[u - 1].add(v)
            adj[v - 1].add(u)
        for _ in range(rnd.randint(0, n)):
            u, v = rnd.randint(1, n), rnd.randint(1, n)
            adj[u - 1].add(v)
            adj[v - 1].add(u)
        graph = build([sorted(s) for s in adj])
        start = rnd.choice(graph)
        for fn in (clone_graph_dfs, clone_graph):
            check(fn, start)
