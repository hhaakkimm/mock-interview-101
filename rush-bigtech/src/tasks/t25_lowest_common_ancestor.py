"""Lowest Common Ancestor of two nodes in a binary tree."""

from figs import *


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def lca_paths(root, p, q):
    def find(node, target, path):
        if node is None:
            return False
        path.append(node)
        if node is target or find(node.left, target, path) or find(node.right, target, path):
            return True
        path.pop()
        return False

    a, b = [], []
    find(root, p, a)
    find(root, q, b)
    i = 0
    while i < min(len(a), len(b)) and a[i] is b[i]:
        i += 1
    return a[i - 1]


def lca(root, p, q):
    if root is None or root is p or root is q:
        return root
    left = lca(root.left, p, q)
    right = lca(root.right, p, q)
    if left and right:
        return root
    return left or right


def _leaf(v):
    return (v, None, None)


_TREE25 = (3, (5, _leaf(6), (2, _leaf(7), _leaf(4))), (1, _leaf(0), _leaf(8)))


def _mk25(t):
    return None if t is None else TreeNode(t[0], _mk25(t[1]), _mk25(t[2]))


def _find25(n, v):
    if n is None:
        return None
    return n if n.val == v else _find25(n.left, v) or _find25(n.right, v)


def _fig25():
    root = _mk25(_TREE25)
    assert lca(root, _find25(root, 5), _find25(root, 1)).val == 3
    assert lca(root, _find25(root, 5), _find25(root, 4)).val == 5
    return tree(_TREE25, marks={5: "g", 1: "g", 3: "d"}, labels={5: "p", 1: "q", 3: "LCA"})


TASK = dict(
    level="Medium",
    topics=["Trees", "DFS", "Recursion"],
    title=("Lowest Common Ancestor", "Наименьший общий предок"),
    setup=[TreeNode],
    statement=(
        "A company org chart is a binary tree: every manager has at most two direct reports. "
        "Given the `root` and two employees `p` and `q` (both are nodes of the tree), find the lowest manager "
        "who is above both of them - the deepest node that has `p` and `q` in its subtree.\n\n"
        "A node counts as an ancestor of itself, so if `p` is above `q`, the answer is `p`. "
        "Values in the tree are unique. Return the node itself.",
        "Оргструктура компании - это бинарное дерево: у каждого руководителя не больше двух подчинённых. "
        "Даны корень `root` и два сотрудника `p` и `q` (оба есть в дереве). Найдите самого низкого руководителя, "
        "который стоит выше обоих, то есть самый глубокий узел, в чьём поддереве есть и `p`, и `q`.\n\n"
        "Узел считается предком самого себя: если `p` выше `q`, ответ - `p`. "
        "Значения в дереве уникальны. Нужно вернуть сам узел.",
    ),
    examples="""\
          3
        /   \\
       5     1
      / \\   / \\
     6   2 0   8
        / \\
       7   4

level order: [3,5,1,6,2,0,8,None,None,7,4]

lca(root, 5, 1) -> 3
lca(root, 5, 4) -> 5     (a node is its own ancestor)
lca(root, 7, 4) -> 2""",
    figures=[
        dict(svg=_fig25(),
             caption=("The tree of the examples. For `p = 5` and `q = 1` the paths from the root split at `3`, "
                      "so the LCA is `3`. For `p = 5`, `q = 4` the answer is `5` itself.",
                      "Дерево из примеров. Для `p = 5` и `q = 1` пути от корня расходятся в `3`, это и есть LCA. "
                      "Для `p = 5`, `q = 4` ответом будет сам узел `5`."),
             after="question"),
    ],
    clarify=[
        ("Is it a plain binary tree or a search tree? Plain: no ordering of values (the BST case is a follow-up).",
         "Это обычное бинарное дерево или дерево поиска? Обычное, порядка значений нет (случай BST - дополнительный вопрос)."),
        ("Are `p` and `q` guaranteed to be in the tree? Yes. If not, the answer needs an extra check.",
         "Гарантировано ли, что `p` и `q` есть в дереве? Да. Если нет, нужна дополнительная проверка."),
        ("Can `p` equal `q`? Yes - then the answer is that node.",
         "`p` может совпадать с `q`? Да, тогда ответ - этот самый узел."),
        ("Do nodes have a parent pointer? No, only `left` and `right`.",
         "У узлов есть ссылка на родителя? Нет, только `left` и `right`."),
    ],
    solutions=[
        dict(name=("Store both root paths and compare", "Сохраняем два пути от корня и сравниваем"),
             text=("Find the path from the root to `p` and the path to `q` (DFS: push the node, try the children, "
                   "pop if the target is not below). The two paths start together. "
                   "The last node they share is the lowest common ancestor.",
                   "Находим путь от корня до `p` и путь до `q` (DFS: кладём узел в путь, пробуем детей, "
                   "если цель не найдена - убираем узел). Оба пути начинаются одинаково. "
                   "Последний общий узел этих путей и есть наименьший общий предок."),
             time="O(n)", space="O(h)", code=[lca_paths]),
        dict(name=("One recursive pass", "Один рекурсивный проход"),
             text=("Ask each subtree: 'does it contain `p` or `q`?' The function returns the first of them it meets, "
                   "or `None`. At a node look at the answers from both sides:\n\n"
                   "- both sides returned something: `p` and `q` are in different subtrees, so this node is the answer\n"
                   "- only one side returned something: pass it up (it is either the LCA already found below, or a "
                   "single target)\n\n"
                   "If the node itself is `p` or `q`, return it at once: the other target is either inside its "
                   "subtree (then this node is the answer) or elsewhere (and the parent will see answers from both sides).",
                   "Спросим у каждого поддерева: «есть ли тут `p` или `q`?» Функция возвращает первый найденный из них "
                   "или `None`. В узле смотрим на ответы обеих сторон:\n\n"
                   "- обе стороны что-то вернули: `p` и `q` в разных поддеревьях, значит, ответ - этот узел\n"
                   "- вернула только одна сторона: поднимаем её результат вверх (это либо уже найденный ниже ответ, "
                   "либо одиночная цель)\n\n"
                   "Если сам узел равен `p` или `q`, возвращаем его сразу: вторая цель либо внутри его поддерева "
                   "(тогда ответ - этот узел), либо где-то в другом месте (тогда родитель увидит ответы с обеих сторон)."),
             time="O(n)", space="O(h)", code=[lca]),
    ],
    hints=[
        ("How would you find the ancestors of one node? And of two nodes - what do their ancestor lists have in common?",
         "Как найти всех предков одного узла? А двух - что общего в их списках предков?"),
        ("If you know the paths from the root to `p` and to `q`, where do they split?",
         "Если известны пути от корня до `p` и до `q`, где они расходятся?"),
        ("Can one recursive call report to its parent only 'I found something' without storing paths? "
         "What does the parent conclude when both children report?",
         "Может ли рекурсивный вызов просто сообщать родителю «я что-то нашёл», без хранения путей? "
         "Что понимает родитель, когда сообщили оба ребёнка?"),
        ("Follow-up: if the tree is a BST, no search is needed. Walk down from the root: if both values are smaller, "
         "go left; if both are larger, go right; otherwise the current node is the answer. O(h) time, O(1) space.",
         "Дополнительно: если дерево - BST, поиск не нужен. Идём вниз от корня: оба значения меньше - влево, "
         "оба больше - вправо, иначе текущий узел и есть ответ. Время O(h), память O(1)."),
    ],
    edge=[
        ("`p` is an ancestor of `q` (or the reverse): the answer is `p` itself, not its parent.",
         "`p` - предок `q` (или наоборот): ответ - сам `p`, а не его родитель."),
        ("`p` is `q`: the answer is that node.",
         "`p` совпадает с `q`: ответ - этот узел."),
        ("A degenerate tree (a chain) is `n` levels deep: recursion may hit Python's depth limit.",
         "Вырожденное дерево (цепочка) имеет глубину `n`: рекурсия может упереться в лимит глубины Python."),
        ("If one of the targets might be missing, the one-pass version returns the other one - confirm both exist first.",
         "Если одной из целей может не быть, однопроходная версия вернёт другую - сначала убедитесь, что обе есть."),
    ],
)


def test():
    import random

    def from_level(vals):
        if not vals or vals[0] is None:
            return None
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

    def index(root):
        nodes, parent, stack = {}, {}, [root]
        while stack:
            x = stack.pop()
            nodes[x.val] = x
            for c in (x.left, x.right):
                if c:
                    parent[c] = x
                    stack.append(c)
        return nodes, parent

    def brute(parent, p, q):
        up = {p}
        while p in parent:
            p = parent[p]
            up.add(p)
        while q not in up:
            q = parent[q]
        return q

    root = from_level([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4])
    nodes, _ = index(root)
    for f in (lca_paths, lca):
        assert f(root, nodes[5], nodes[1]).val == 3
        assert f(root, nodes[5], nodes[4]).val == 5
        assert f(root, nodes[7], nodes[4]).val == 2
        assert f(root, nodes[6], nodes[6]).val == 6
        assert f(root, nodes[3], nodes[8]).val == 3

    rnd = random.Random(25)
    for _ in range(1500):
        n = rnd.randint(1, 14)
        vals = rnd.sample(range(100), n)
        ns = [TreeNode(v) for v in vals]
        for i in range(1, n):
            while True:
                p = ns[rnd.randrange(i)]
                side = rnd.choice(("left", "right"))
                if getattr(p, side) is None:
                    setattr(p, side, ns[i])
                    break
        nodes, parent = index(ns[0])
        p, q = rnd.choice(ns), rnd.choice(ns)
        want = brute(parent, p, q)
        assert lca_paths(ns[0], p, q) is want
        assert lca(ns[0], p, q) is want
