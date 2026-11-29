"""Binary Tree Maximum Path Sum."""

from figs import *


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def max_path_sum_brute(root):
    paths = []

    def walk(node, path):
        if node:
            path = path + [node]
            paths.append(path)
            walk(node.left, path)
            walk(node.right, path)

    walk(root, [])
    best = None
    for a in paths:
        for b in paths:
            i = 0
            while i < min(len(a), len(b)) and a[i] is b[i]:
                i += 1
            total = sum(n.val for n in a[i - 1:]) + sum(n.val for n in b[i:])
            if best is None or total > best:
                best = total
    return best


def max_path_sum(root):
    best = None

    def gain(node):
        nonlocal best
        if node is None:
            return 0
        left = max(gain(node.left), 0)
        right = max(gain(node.right), 0)
        total = node.val + left + right
        if best is None or total > best:
            best = total
        return node.val + max(left, right)

    gain(root)
    return best


_TREE27 = (-10, (9, None, None), (20, (15, None, None), (7, None, None)))


def _mk27(t):
    return None if t is None else TreeNode(t[0], _mk27(t[1]), _mk27(t[2]))


def _gains27(t, out):
    if t is None:
        return 0
    g = t[0] + max(_gains27(t[1], out), _gains27(t[2], out), 0)
    out[t[0]] = g
    return g


def _fig27():
    assert max_path_sum(_mk27(_TREE27)) == 42 == 15 + 20 + 7
    return tree(_TREE27, marks={15: "d", 20: "d", 7: "d"})


def _fig27b():
    import re
    g = {}
    _gains27(_TREE27, g)
    assert g == {9: 9, 15: 15, 7: 7, 20: 35, -10: 25}
    s = tree(_TREE27, marks={20: "g"})
    # in-order slot and depth of every node, as tree() lays them out
    pos = {-10: (1, 0), 9: (0, 1), 20: (3, 1), 15: (2, 2), 7: (4, 2)}
    extra = ""
    for v, (i, d) in pos.items():
        x, y = 21 + 40 * i, 21 + 54 * d
        left = v == -10
        extra += text(x - 20 if left else x + 20, y, "gain %d" % g[v], 11, anchor="end" if left else "start", italic=True)
    w = int(re.search(r'viewBox="0 0 (\d+)', s).group(1))
    s = s.replace('viewBox="0 0 %d' % w, 'viewBox="0 0 %d' % (w + 24)).replace("width:%dpx" % w, "width:%dpx" % (w + 24))
    return s.replace("</svg>", extra + "</svg>")


TASK = dict(
    level="Hard",
    topics=["Trees", "DFS", "Dynamic programming"],
    title=("Binary Tree Maximum Path Sum", "Максимальная сумма пути в дереве"),
    setup=[TreeNode],
    statement=(
        "Every node of a binary tree holds an integer score, possibly negative. "
        "A path is a chain of nodes where each neighbouring pair is connected by an edge; "
        "it may start and end at any nodes, may go up and then down (turning once, at its highest node), "
        "uses each node at most once, and contains at least one node. "
        "It does not have to pass through the root.\n\n"
        "Given the `root`, return the largest possible sum of the scores along a path.",
        "В каждом узле бинарного дерева записано целое число (возможно, отрицательное). "
        "Путь - это цепочка узлов, где соседние узлы соединены ребром; он может начинаться и заканчиваться "
        "в любых узлах, может подниматься вверх, а потом спускаться (поворот один, в самом верхнем узле пути), "
        "каждый узел использует не больше одного раза и содержит хотя бы один узел. "
        "Через корень путь проходить не обязан.\n\n"
        "Дан корень `root`. Верните наибольшую возможную сумму значений на пути.",
    ),
    examples="""\
    -10                1               -3
    /  \\              / \\
   9    20           2   3
       /  \\
      15   7

level order: [-10,9,20,None,None,15,7]   [1,2,3]   [-3]

max_path_sum(root) -> 42   (15 -> 20 -> 7; the root is not used)
max_path_sum(root) -> 6    (2 -> 1 -> 3)
max_path_sum(root) -> -3   (a path needs at least one node)""",
    figures=[
        dict(svg=_fig27(),
             caption=("The best path of the first example is `15 -> 20 -> 7` (dark nodes): 15 + 20 + 7 = 42. "
                      "The negative root is simply left out.",
                      "Лучший путь первого примера - `15 -> 20 -> 7` (тёмные узлы): 15 + 20 + 7 = 42. "
                      "Отрицательный корень в путь просто не попадает."),
             after="question"),
        dict(svg=_fig27b(),
             caption=("The value computed for every node: its own value plus the better downward branch "
                      "(or nothing). At `20` the path may bend: 20 + 15 + 7 = 42, but only 35 can be passed up.",
                      "Значение, которое считается для каждого узла: он сам плюс лучшая из ветвей вниз (или ничего). "
                      "В узле `20` путь может изогнуться: 20 + 15 + 7 = 42, а вверх уходит только 35."),
             after=2),
    ],
    clarify=[
        ("Must the path end at a leaf or pass through the root? No, any two nodes, any place in the tree.",
         "Путь обязан заканчиваться в листе или проходить через корень? Нет, любые два узла, в любом месте дерева."),
        ("Can all values be negative? Yes - then the answer is the largest single node, not 0.",
         "Все значения могут быть отрицательными? Да, тогда ответ - наибольший одиночный узел, а не 0."),
        ("Can a path branch into three directions at a node? No, a path is a line: at most one turn, "
         "at its top node, using two of its children.",
         "Путь может в узле разветвляться на три стороны? Нет, путь - это линия: один поворот в верхнем узле, "
         "где используются два ребёнка."),
        ("Is the tree non-empty? Yes, at least one node.",
         "Дерево непустое? Да, хотя бы один узел."),
    ],
    solutions=[
        dict(name=("Brute force over all pairs of nodes", "Перебор всех пар узлов"),
             text=("In a tree, between any two nodes there is exactly one path, and every valid path is such a path "
                   "(a single node is the pair `(u, u)`). Record the root-to-node path of every node. "
                   "For a pair `(u, v)` the two root paths share a prefix; the last shared node is the top of the path, "
                   "so the path sum is `u`'s part from that node down plus `v`'s part below it. "
                   "Take the maximum over all pairs. There are `O(n^2)` pairs and each sum costs up to `O(n)`.",
                   "В дереве между любыми двумя узлами ровно один путь, и каждый допустимый путь - именно такой "
                   "(одиночный узел - это пара `(u, u)`). Запомним путь от корня до каждого узла. "
                   "Для пары `(u, v)` два пути от корня имеют общее начало; последний общий узел - верхушка пути, "
                   "поэтому сумма пути - это часть `u` от этого узла вниз плюс часть `v` ниже него. "
                   "Берём максимум по всем парам. Пар `O(n^2)`, и сумма каждой стоит до `O(n)`."),
             time="O(n^3)", space="O(n^2)", code=[max_path_sum_brute]),
        dict(name=("One DFS: best downward gain", "Один DFS: лучший спуск вниз"),
             text=("Think of each node as the possible top of the best path. The path through it goes down the left "
                   "branch and down the right one, so its sum is `node.val + left_gain + right_gain`, where a gain is "
                   "the best sum of a chain going down from the child - and a negative gain is simply dropped "
                   "(use `max(gain, 0)`: it is better not to go that way at all).\n\n"
                   "But to its parent a node can give only one branch: a downward chain cannot fork, "
                   "so it returns `node.val + max(left, right)`. "
                   "Update a global answer at every node with the 'both sides' sum. One pass, each node visited once.",
                   "Представьте, что каждый узел - возможная верхушка лучшего пути. Путь через него спускается по "
                   "левой ветке и по правой, поэтому его сумма - `node.val + left_gain + right_gain`, где gain - "
                   "лучшая сумма цепочки, идущей вниз от ребёнка, а отрицательный gain просто отбрасываем "
                   "(`max(gain, 0)`: выгоднее вообще не идти в ту сторону).\n\n"
                   "Но родителю узел может отдать только одну ветку: цепочка вниз не умеет раздваиваться, "
                   "поэтому функция возвращает `node.val + max(left, right)`. "
                   "В каждом узле обновляем глобальный ответ суммой «с обеих сторон». Один проход, "
                   "каждый узел посещается один раз."),
             time="O(n)", space="O(h)", code=[max_path_sum]),
    ],
    hints=[
        ("Simplify: suppose you know the top (highest) node of the best path. What do you add to its value?",
         "Упростим: пусть верхний узел лучшего пути известен. Что нужно добавить к его значению?"),
        ("Which two numbers do you want from each child, and what do you do with a negative one?",
         "Какое число нужно получить от каждого ребёнка и что делать, если оно отрицательное?"),
        ("What may a node report to its parent: a path that bends (uses both children) or a straight chain? Why?",
         "Что узел может сообщить родителю: путь с изгибом (оба ребёнка) или прямую цепочку? Почему?"),
        ("So you need two different values per node: the one you return and the one you compare with the answer.",
         "Значит, на узел нужно два разных числа: то, что вы возвращаете, и то, что сравниваете с ответом."),
    ],
    edge=[
        ("All values negative: initialise the answer with `None` (or the root value), not with 0, "
         "otherwise an empty path would win.",
         "Все значения отрицательные: начальное значение ответа - `None` (или значение корня), а не 0, иначе победит пустой путь."),
        ("A single node: the answer is its value.",
         "Один узел: ответ - его значение."),
        ("A path that does not pass through the root, as in `[-10,9,20,None,None,15,7]`: take the maximum over all nodes, "
         "not just the root's sum.",
         "Путь не через корень, как в `[-10,9,20,None,None,15,7]`: берите максимум по всем узлам, а не сумму в корне."),
        ("Do not return the bent sum to the parent - it would use a node's two branches plus the parent's: a fork.",
         "Не возвращайте родителю сумму с изгибом - получится, что узел использует две ветки и ещё родителя: развилка."),
    ],
)


def test():
    import random

    def from_level(vals):
        root = TreeNode(vals[0])
        queue, k, i = [root], 0, 1
        while k < len(queue) and i < len(vals):
            node = queue[k]
            k += 1
            if vals[i] is not None:
                node.left = TreeNode(vals[i])
                queue.append(node.left)
            i += 1
            if i < len(vals) and vals[i] is not None:
                node.right = TreeNode(vals[i])
                queue.append(node.right)
            i += 1
        return root

    for vals, want in [([-10, 9, 20, None, None, 15, 7], 42), ([1, 2, 3], 6), ([-3], -3),
                       ([2, -1], 2), ([-1, -2, -3], -1), ([5, 4, 8, 11, None, 13, 4, 7, 2], 48),
                       ([1, -2, -3, 1, 3, -2, None, -1], 3)]:
        t = from_level(vals)
        assert max_path_sum_brute(t) == want, vals
        assert max_path_sum(t) == want, vals

    rnd = random.Random(27)
    for _ in range(2500):
        n = rnd.randint(1, 10)
        lo = rnd.choice([-10, -10, -10, -9])
        hi = rnd.choice([10, 3, -1])  # sometimes only negative values
        ns = [TreeNode(rnd.randint(lo, max(lo, hi))) for _ in range(n)]
        for i in range(1, n):
            while True:
                p = ns[rnd.randrange(i)]
                side = rnd.choice(("left", "right"))
                if getattr(p, side) is None:
                    setattr(p, side, ns[i])
                    break
        assert max_path_sum(ns[0]) == max_path_sum_brute(ns[0])
