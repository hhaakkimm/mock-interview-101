from figs import *
from figs import _tc


def num_trees_rec(n):
    if n <= 1:
        return 1
    return sum(num_trees_rec(root - 1) * num_trees_rec(n - root) for root in range(1, n + 1))


def num_trees_dp(n):
    g = [1] * (n + 1)
    for size in range(2, n + 1):
        g[size] = sum(g[root - 1] * g[size - root] for root in range(1, size + 1))
    return g[n]


def num_trees(n):
    c = 1
    for i in range(1, n + 1):
        c = c * (n + i) // i  # now c = C(n + i, i), always an integer
    return c // (n + 1)


def _inner(s):
    w, h = [float(v) for v in s.split('viewBox="0 0 ')[1].split('"')[0].split()]
    return w, h, s.split("</defs>", 1)[1][:-len("</svg>")]


def _all_bsts(lo, hi):
    if lo > hi:
        return [None]
    return [(v, l, r) for v in range(lo, hi + 1) for l in _all_bsts(lo, v - 1) for r in _all_bsts(v + 1, hi)]


def _bst_fig():
    trees = _all_bsts(1, 3)
    assert len(trees) == num_trees(3) == num_trees_dp(3) == 5
    out, x = [], 6
    for t in trees:
        w, h, inner = _inner(tree(t, r=13, dx=28, dy=44))
        out.append('<g transform="translate(%s,0)">%s%s</g>' % (x, inner, text(w / 2, 4 * 0 + 2 * 44 + 40, "root %d" % t[0], 12, italic=True)))
        x += w + 12
    return svg(x - 6, 2 * 44 + 56, *out)


TASK = dict(
    level="Medium",
    topics=["Combinatorics", "Dynamic programming", "Catalan numbers"],
    title=("Unique Binary Search Trees", "Сколько различных BST"),
    statement=(
        "Given an integer `n`, count how many structurally different binary search trees can store exactly "
        "the keys `1, 2, ..., n` (every key once).\n\n"
        "Two trees are different if their shapes differ; the tree must remain a valid BST.",
        "Дано целое число `n`. Посчитайте, сколько существует структурно различных бинарных деревьев "
        "поиска, в которых хранятся ровно ключи `1, 2, ..., n` (каждый по одному разу).\n\n"
        "Деревья считаются разными, если у них разная форма; при этом дерево должно оставаться "
        "корректным BST.",
    ),
    examples="""\
num_trees(1)   -> 1
num_trees(2)   -> 2    (root 1 with right child 2, or root 2 with left child 1)
num_trees(3)   -> 5
num_trees(4)   -> 14
num_trees(19)  -> 1767263190""",
    figures=[
        dict(svg=_bst_fig(),
             caption=("All 5 binary search trees that store the keys 1, 2, 3: C3 = 5. Fixing the root (1, 2 or 3) "
                      "splits the rest into a left and a right part.",
                      "Все 5 двоичных деревьев поиска с ключами 1, 2, 3: C3 = 5. Выбор корня (1, 2 или 3) делит "
                      "остальные ключи на левую и правую части."),
             after="question"),
    ],
    clarify=[
        ("Do I have to build the trees or just count them? Only count.",
         "Нужно строить деревья или только считать? Только считать."),
        ("What is `num_trees(0)`? One: the empty tree. The recurrence relies on this.",
         "Чему равно `num_trees(0)`? Единице: пустое дерево. На этом держится рекуррентная формула."),
        ("How big is `n`? Up to 19, where the answer still fits into a 32-bit signed integer.",
         "Каково максимальное `n`? До 19: ответ ещё помещается в знаковый 32-битный int."),
    ],
    solutions=[
        dict(name=("Recursion over the choice of the root", "Рекурсия по выбору корня"),
             text=("Choose the root `r` out of `1..n`. All smaller keys must go to the left subtree, "
                   "all larger ones to the right. That is `r - 1` keys on the left and `n - r` on the right, and "
                   "the two sides are chosen independently, so we multiply: "
                   "`count(r - 1) * count(n - r)`. Sum over all roots.\n\n"
                   "Note that the count depends only on how many keys there are, not on their values. "
                   "The recursion, however, recomputes the same sizes constantly (about `3^n` calls).",
                   "Выберем корень `r` из `1..n`. Все меньшие ключи обязаны уйти в левое поддерево, все "
                   "большие - в правое. Слева получается `r - 1` ключей, справа `n - r`, причём стороны "
                   "выбираются независимо, поэтому перемножаем: `count(r - 1) * count(n - r)`. "
                   "Складываем по всем корням.\n\n"
                   "Заметьте: число деревьев зависит только от количества ключей, а не от их значений. "
                   "Но рекурсия снова и снова пересчитывает одни и те же размеры (около `3^n` вызовов)."),
             time="O(3^n)", space="O(n)", code=[num_trees_rec]),
        dict(name=("DP: G[n] = sum of G[i - 1] * G[n - i]", "ДП: G[n] = сумма G[i - 1] * G[n - i]"),
             text=("Let `G[m]` be the answer for `m` keys, with `G[0] = G[1] = 1`. The same formula as above, "
                   "but we compute sizes from small to large and store them, so each `G[m]` costs "
                   "one loop of length `m`.",
                   "Пусть `G[m]` - ответ для `m` ключей, `G[0] = G[1] = 1`. Формула та же, но размеры "
                   "считаем от малых к большим и запоминаем, так что каждое `G[m]` стоит один цикл длиной `m`."),
             time="O(n^2)", space="O(n)", code=[num_trees_dp]),
        dict(name=("Catalan numbers: C(2n, n) / (n + 1)", "Числа Каталана: C(2n, n) / (n + 1)"),
             text=("The recurrence `G[n] = sum G[i - 1] * G[n - i]` is exactly the definition of the Catalan "
                   "numbers: 1, 1, 2, 5, 14, 42, 132, ... They count many things that split \"into a left "
                   "part and a right part\": balanced bracket sequences, triangulations, BST shapes. "
                   "There is a closed form `C(2n, n) / (n + 1)`.\n\n"
                   "We compute `C(2n, n)` step by step: after step `i` the value is `C(n + i, i)`, an integer, "
                   "so multiplying first and then dividing by `i` is exact. In other languages, "
                   "watch for overflow of `c * (n + i)` and use 64 bits.",
                   "Рекуррентная формула `G[n] = sum G[i - 1] * G[n - i]` - это ровно определение чисел "
                   "Каталана: 1, 1, 2, 5, 14, 42, 132, ... Они считают много чего, что делится "
                   "\"на левую и правую часть\": правильные скобочные последовательности, триангуляции, формы "
                   "BST. Есть замкнутая формула `C(2n, n) / (n + 1)`.\n\n"
                   "`C(2n, n)` считаем по шагам: после шага `i` значение равно `C(n + i, i)`, то есть целое, "
                   "так что \"сначала умножить, потом поделить на `i`\" выходит нацело. В других языках "
                   "следите за переполнением `c * (n + i)` и берите 64 бита."),
             time="O(n)", space="O(1)", code=[num_trees]),
    ],
    hints=[
        ("Fix which key is the root. What can you say about the keys in the left and right subtrees?",
         "Зафиксируйте, какой ключ - корень. Что можно сказать о ключах в левом и правом поддеревьях?"),
        ("Does the number of shapes of a subtree depend on the actual key values, or only on their count?",
         "Зависит ли число форм поддерева от самих значений ключей или только от их количества?"),
        ("Left and right choices are independent: combine them with multiplication, then add over all roots.",
         "Выбор слева и справа независим: комбинируем умножением, а по всем корням складываем."),
        ("Compute the first values: 1, 1, 2, 5, 14. Do they remind you of a famous sequence?",
         "Посчитайте первые значения: 1, 1, 2, 5, 14. Не напоминает известную последовательность?"),
    ],
    edge=[
        ("`n = 0` and `n = 1` both give 1. Without `G[0] = 1` the sum would lose trees whose root has "
         "no left or no right child.",
         "`n = 0` и `n = 1` дают 1. Без `G[0] = 1` в сумме потерялись бы деревья, у корня которых нет "
         "левого или правого ребёнка."),
        ("Overflow: `C(2n, n)` is about `4^n`, so intermediate values in 32-bit languages break very early. "
         "The DP version stays within the final answer.",
         "Переполнение: `C(2n, n)` порядка `4^n`, поэтому промежуточные значения в 32-битных языках "
         "ломаются очень рано. ДП-версия не выходит за пределы итогового ответа."),
    ],
)


def test():
    known = [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862, 16796, 58786, 208012,
             742900, 2674440, 9694845, 35357670, 129644790, 477638700, 1767263190]
    for n, want in enumerate(known):
        assert num_trees_dp(n) == want, n
        assert num_trees(n) == want, n
        if n <= 12:
            assert num_trees_rec(n) == want, n
    assert num_trees(19) == 1767263190
    for n in range(0, 60):
        assert num_trees(n) == num_trees_dp(n), n

    def shapes(lo, hi):  # real enumeration of BST shapes as a reference
        if lo > hi:
            return [None]
        return [(l, r) for root in range(lo, hi + 1)
                for l in shapes(lo, root - 1) for r in shapes(root + 1, hi)]

    for n in range(0, 8):
        assert len(shapes(1, n)) == num_trees(n), n
