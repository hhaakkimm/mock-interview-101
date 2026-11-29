"""Validate Binary Search Tree."""

from figs import *


_BAD24 = (5, (1, None, None), (6, (3, None, None), (7, None, None)))
_OK24 = (5, (1, None, None), (7, (6, None, None), (8, None, None)))


def _bounds24(t, lo=None, hi=None, out=None):
    out = {} if out is None else out
    out[t[0]] = "(%s, %s)" % (lo, hi)
    if t[1]:
        _bounds24(t[1], lo, t[0], out)
    if t[2]:
        _bounds24(t[2], t[0], hi, out)
    return out


def _bounds_fig24(r=17):
    pos = {5: (150, 36), 1: (60, 92), 6: (255, 92), 3: (215, 148), 7: (295, 148)}
    lab, out = _bounds24(_BAD24), []
    for a, b in ((5, 1), (5, 6), (6, 3), (6, 7)):
        out.append(line(*pos[a], *pos[b]))
    for v, (x, y) in pos.items():
        out.append(circle(x, y, r, "k" if v == 3 else "w"))
        out.append(text(x, y, v, 13, fill="#fff" if v == 3 else "#000"))
        if v == 5:
            out.append(text(x, y - r - 9, lab[v], 11, italic=True))
        elif v == 6:
            out.append(text(x + r + 6, y, lab[v], 11, italic=True, anchor="start"))
        else:
            out.append(text(x, y + r + 10, lab[v], 11, italic=True))
    return svg(345, 190, *out)


def _side24(*items):
    return "".join('<span style="display:inline-block;margin:0 12px;vertical-align:top">%s'
                   '<div style="font-size:10pt">%s</div></span>' % it for it in items)


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def is_bst_wrong(root):
    # WRONG: only looks at direct children
    if root is None:
        return True
    if root.left and root.left.val >= root.val:
        return False
    if root.right and root.right.val <= root.val:
        return False
    return is_bst_wrong(root.left) and is_bst_wrong(root.right)


def is_bst(root):
    def ok(node, lo, hi):
        if node is None:
            return True
        if lo is not None and node.val <= lo:
            return False
        if hi is not None and node.val >= hi:
            return False
        return ok(node.left, lo, node.val) and ok(node.right, node.val, hi)

    return ok(root, None, None)


def is_bst_inorder(root):
    stack, node, prev = [], root, None
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        if prev is not None and node.val <= prev:
            return False
        prev = node.val
        node = node.right
    return True


TASK = dict(
    level="Medium",
    topics=["Trees", "DFS", "BST"],
    title=("Validate Binary Search Tree", "Проверка бинарного дерева поиска"),
    setup=[TreeNode],
    statement=(
        "A binary tree is a search tree (BST) if for every node all values in its left subtree are strictly "
        "smaller than the node's value, and all values in its right subtree are strictly larger.\n\n"
        "Given the `root` of a binary tree, return `True` if it is a valid BST, otherwise `False`. "
        "Duplicates are not allowed.",
        "Бинарное дерево называется деревом поиска (BST), если для каждого узла все значения в левом поддереве "
        "строго меньше значения узла, а все значения в правом поддереве строго больше.\n\n"
        "Дан корень `root` бинарного дерева. Верните `True`, если это корректное BST, иначе `False`. "
        "Дубликаты не допускаются.",
    ),
    examples="""\
      2                 5                   5
     / \\               / \\                 / \\
    1   3             1   4               1   6
                         / \\                 / \\
is_bst -> True          3   6               3   7
                     is_bst -> False     is_bst -> False
                     (4 < 5, wrong side) (3 < 5, hidden deep in the right subtree)

level order: [2,1,3]    [5,1,4,None,None,3,6]    [5,1,6,None,None,3,7]""",
    figures=[
        dict(svg=_side24((tree(_BAD24, marks={3: "k"}, labels={3: "3 < 5 !"}), "invalid / неверное"),
                         (tree(_OK24), "valid / верное")),
             caption=("Left: every parent agrees with its children (1 < 5 < 6, 3 < 6 < 7), yet `3` sits in the right "
                      "subtree of `5`, so the tree is not a BST. Right: a valid tree.",
                      "Слева: каждый родитель согласован со своими детьми (1 < 5 < 6, 3 < 6 < 7), но `3` лежит в "
                      "правом поддереве `5`, так что это не BST. Справа - корректное дерево."),
             after=1),
        dict(svg=_bounds_fig24(),
             caption=("The allowed interval `(lo, hi)` of every node of the left tree. For `3` it is `(5, 6)`, and "
                      "3 is not inside, so the answer is `False`.",
                      "Допустимый интервал `(lo, hi)` для каждого узла левого дерева. Для `3` это `(5, 6)`, а 3 в него "
                      "не попадает, поэтому ответ `False`."),
             after=2),
    ],
    clarify=[
        ("Can values repeat? Assume no: equal values make the tree invalid (strict inequalities).",
         "Значения могут повторяться? Считаем, что нет: равные значения делают дерево некорректным (неравенства строгие)."),
        ("Is an empty tree valid? Yes.",
         "Пустое дерево корректно? Да."),
        ("What range do values have? Any integers, including the minimum possible one - so do not use a fake `-inf` "
         "sentinel such as `INT_MIN` as the initial bound.",
         "Какой диапазон значений? Любые целые, в том числе самое маленькое возможное - поэтому нельзя брать "
         "`INT_MIN` как начальную границу."),
        ("How deep can the tree be? If it can be a 100000-long chain, a recursive solution is risky.",
         "Насколько глубоким может быть дерево? Если это может быть цепочка в 100000 узлов, рекурсия рискованна."),
    ],
    solutions=[
        dict(name=("Tempting but wrong: compare with children", "Соблазнительно, но неверно: сравнение с детьми"),
             text=("Check `left.val < node.val < right.val` at every node and recurse. It looks right and it "
                   "passes many tests, but the BST rule is about the whole subtree, not just the children. "
                   "In the third example above every parent is fine with its children, yet `3` lies in the right "
                   "subtree of `5`. Always ask the interviewee to try a tree with a small value deep on the "
                   "wrong side.",
                   "На каждом узле проверяем `left.val < node.val < right.val` и спускаемся вниз. Выглядит верно "
                   "и проходит многие тесты, но правило BST касается всего поддерева, а не только детей. "
                   "В третьем примере выше каждый родитель согласован со своими детьми, но `3` сидит в правом "
                   "поддереве `5`. Попросите кандидата проверить дерево, где маленькое значение спрятано глубоко "
                   "с неправильной стороны."),
             time="O(n)", space="O(h)", code=[is_bst_wrong]),
        dict(name=("Recursion with (lo, hi) bounds", "Рекурсия с границами (lo, hi)"),
             text=("Every node must lie strictly inside an open interval `(lo, hi)` inherited from its ancestors. "
                   "Going left, the node's value becomes the new upper bound; going right, the new lower bound. "
                   "Start with no bounds (`None`) - this is why no `INT_MIN`/`INT_MAX` tricks are needed. "
                   "Each node is visited once.",
                   "Каждый узел должен лежать строго внутри интервала `(lo, hi)`, унаследованного от предков. "
                   "Идём влево - значение узла становится новой верхней границей, идём вправо - новой нижней. "
                   "Стартуем без границ (`None`), поэтому хитрости с `INT_MIN`/`INT_MAX` не нужны. "
                   "Каждый узел посещается один раз."),
             time="O(n)", space="O(h)", code=[is_bst]),
        dict(name=("Iterative in-order, keep the previous value", "Итеративный in-order с предыдущим значением"),
             text=("In-order traversal (left, node, right) of a BST visits values in strictly increasing order. "
                   "So walk the tree in-order with an explicit stack and compare each value with the previous one. "
                   "The first value that is not larger gives `False`. No recursion, so no stack overflow on "
                   "deep trees. Keeping `prev` as `None` at the start avoids the `-inf` problem again.",
                   "Обход in-order (левое, узел, правое) у BST выдаёт значения строго по возрастанию. "
                   "Поэтому обходим дерево in-order с явным стеком и сравниваем каждое значение с предыдущим. "
                   "Первое значение, которое не больше предыдущего, даёт `False`. Рекурсии нет, значит, "
                   "глубокое дерево не переполнит стек вызовов. `prev = None` в начале снова спасает от "
                   "проблемы с `-inf`."),
             time="O(n)", space="O(h)", code=[is_bst_inorder]),
    ],
    hints=[
        ("Is it enough to compare a node with its children? Draw a tree where it is not.",
         "Хватает ли сравнить узел с детьми? Нарисуйте дерево, где не хватает."),
        ("What does a node's ancestor tell you about the allowed range of all values below it?",
         "Что предок говорит о допустимом диапазоне для всех значений ниже него?"),
        ("Which traversal order lists a BST in sorted order?",
         "Какой порядок обхода выдаёт BST в отсортированном виде?"),
    ],
    edge=[
        ("Duplicates: `[2,2,2]` is invalid with strict inequalities - use `<=` / `>=` in the failure checks.",
         "Дубликаты: `[2,2,2]` некорректно при строгих неравенствах - в проверках на ошибку нужны `<=` / `>=`."),
        ("Minimum/maximum integer in the tree: a numeric sentinel for the bounds can wrongly reject it.",
         "Минимальное или максимальное целое в дереве: числовой «бесконечный» ограничитель может его ошибочно отвергнуть."),
        ("Empty tree and single node are valid.",
         "Пустое дерево и одиночный узел корректны."),
        ("A long chain: recursion depth equals the height - mention the iterative variant.",
         "Длинная цепочка: глубина рекурсии равна высоте дерева - упомяните итеративный вариант."),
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

    def values(node):
        return [] if node is None else values(node.left) + [node.val] + values(node.right)

    def brute(node):
        if node is None:
            return True
        return (all(v < node.val for v in values(node.left))
                and all(v > node.val for v in values(node.right))
                and brute(node.left) and brute(node.right))

    def rand_tree(rnd, n, lo, hi):
        nodes = [TreeNode(rnd.randint(lo, hi)) for _ in range(n)]
        for i in range(1, n):
            while True:
                p = nodes[rnd.randrange(i)]
                side = rnd.choice(("left", "right"))
                if getattr(p, side) is None:
                    setattr(p, side, nodes[i])
                    break
        return nodes[0] if nodes else None

    def bst_by_insert(rnd, n, lo, hi):
        root = None
        for _ in range(n):
            v = rnd.randint(lo, hi)
            if root is None:
                root = TreeNode(v)
                continue
            cur = root
            while True:
                if v == cur.val:
                    break
                side = "left" if v < cur.val else "right"
                if getattr(cur, side) is None:
                    setattr(cur, side, TreeNode(v))
                    break
                cur = getattr(cur, side)
        return root

    fixed = [([2, 1, 3], True), ([5, 1, 4, None, None, 3, 6], False),
             ([5, 1, 6, None, None, 3, 7], False), ([], True), ([7], True),
             ([2, 2, 2], False), ([-2147483648], True), ([-2147483648, None, 2147483647], True),
             ([2, 1, 3, 0, None, None, 4], True), ([10, 5, 15, None, None, 6, 20], False)]
    for vals, want in fixed:
        t = from_level(vals)
        assert is_bst(t) == want and is_bst_inorder(t) == want, vals
    assert is_bst_wrong(from_level([5, 1, 6, None, None, 3, 7])) is True  # the trap

    rnd = random.Random(24)
    seen = {True: 0, False: 0}
    wrong_differs = 0
    for _ in range(3000):
        n = rnd.randint(0, 9)
        t = rand_tree(rnd, n, 0, 6) if rnd.random() < 0.5 else bst_by_insert(rnd, n, 0, 12)
        if t and rnd.random() < 0.3:  # corrupt a valid BST by overwriting one value
            stack = [t]
            nodes = []
            while stack:
                x = stack.pop()
                nodes.append(x)
                stack += [c for c in (x.left, x.right) if c]
            rnd.choice(nodes).val = rnd.randint(0, 12)
        want = brute(t)
        seen[want] += 1
        assert is_bst(t) == want
        assert is_bst_inorder(t) == want
        wrong_differs += is_bst_wrong(t) != want
    assert seen[True] > 200 and seen[False] > 200 and wrong_differs > 0
