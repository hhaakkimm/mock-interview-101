from figs import *
from figs import _tc


def min_jumps_dp(nums):
    n = len(nums)
    dp = [n] * n  # n means "not reached yet": a real answer is at most n - 1
    dp[0] = 0
    for i in range(n):
        for j in range(i + 1, min(n, i + nums[i] + 1)):
            dp[j] = min(dp[j], dp[i] + 1)
    return dp[-1]


def min_jumps(nums):
    jumps = end = far = 0
    for i in range(len(nums) - 1):
        far = max(far, i + nums[i])
        if i == end:
            jumps += 1
            end = far
    return jumps


def _jump_fig(arcs, levels):
    nums = [2, 3, 1, 1, 4]
    assert min_jumps(nums) == min_jumps_dp(nums) == 2
    lvl, seen, cur, d = [None] * 5, {0}, [0], 0
    while cur:
        for i in cur:
            lvl[i] = d
        nxt = [j for i in cur for j in range(i + 1, min(5, i + nums[i] + 1)) if j not in seen]
        seen |= set(nxt)
        cur, d = nxt, d + 1
    assert lvl == [0, 1, 1, 2, 2]
    cell, x0, top = 56, 6, 74
    out = []
    for i, v in enumerate(nums):
        m = ("w", "g", "d")[lvl[i]] if levels else ("k" if i in (0, 1, 4) else "w")
        out += [rect(x0 + i * cell, top, cell, cell, m), text(x0 + i * cell + cell / 2, top + cell / 2, v, 16, fill=_tc(m)),
                text(x0 + i * cell + cell / 2, top + cell + 13, i, 11, fill="#555")]
    cx = lambda i: x0 + i * cell + cell / 2
    if arcs:
        for a, b in ((0, 1), (1, 4)):
            peak = 14 + 10 * (b - a)
            out.append(path("M%s,%s Q%s,%s %s,%s" % (cx(a) + 6, top - 2, (cx(a) + cx(b)) / 2, top - 2 - 2 * peak, cx(b) - 6, top - 3), arrow=True))
            out.append(text((cx(a) + cx(b)) / 2, top - peak - 10, "+%d" % (b - a), 12, italic=True))
    if levels:
        yb = top + cell + 30
        for k, (a, b) in enumerate(((0, 0), (1, 2), (3, 4))):
            xa, xb = x0 + a * cell + 4, x0 + (b + 1) * cell - 4
            out += [path("M%s,%s v6 H%s v-6" % (xa, yb, xb), sw=1.2), text((xa + xb) / 2, yb + 17, "%d jump%s" % (k, "" if k == 1 else "s"), 12, italic=True)]
    return svg(x0 * 2 + 5 * cell, top + cell + (80 if levels else 30), *out)


TASK = dict(
    level="Medium",
    topics=["Greedy", "Dynamic programming", "BFS"],
    title=("Jump Game II", "Прыжки по массиву: минимум шагов"),
    statement=(
        "You stand on the first cell of an array `nums` of non-negative integers. The number `nums[i]` is the "
        "longest jump you can make forward from cell `i`: you may jump any distance from 1 to `nums[i]`.\n\n"
        "The last cell is guaranteed to be reachable. Return the minimum number of jumps needed to get there.",
        "Вы стоите на первой клетке массива `nums` из неотрицательных целых чисел. Число `nums[i]` - "
        "самый длинный прыжок вперёд из клетки `i`: можно прыгнуть на любое расстояние от 1 до `nums[i]`.\n\n"
        "Последняя клетка гарантированно достижима. Верните минимальное число прыжков, за которое до неё "
        "можно добраться.",
    ),
    examples="""\
min_jumps([2, 3, 1, 1, 4])   -> 2    (0 -> 1 -> 4)
min_jumps([2, 3, 0, 1, 4])   -> 2
min_jumps([1, 1, 1, 1])      -> 3
min_jumps([5, 1, 1, 1, 1])   -> 1
min_jumps([0])               -> 0    (already at the end)""",
    figures=[
        dict(svg=_jump_fig(True, False),
             caption=("The first example: the shortest route is `0 -> 1 -> 4`, a jump of 1 and then a jump of 3.",
                      "Первый пример: кратчайший путь `0 -> 1 -> 4` - прыжок на 1, затем на 3."),
             after="question"),
        dict(svg=_jump_fig(False, True),
             caption=("The same array cut into levels: cells reachable with 0, 1 and 2 jumps. The answer is the "
                      "level of the last cell.",
                      "Тот же массив, разбитый на уровни: клетки, до которых можно добраться за 0, 1 и 2 прыжка. "
                      "Ответ - уровень последней клетки."),
             after=2),
    ],
    clarify=[
        ("Is `nums[i]` the exact jump length or the maximum? The maximum: any shorter jump is also allowed.",
         "`nums[i]` - точная длина прыжка или максимум? Максимум: любой более короткий прыжок тоже разрешён."),
        ("Can there be zeros? Yes, but the last cell is guaranteed to be reachable anyway.",
         "Могут ли быть нули? Да, но последняя клетка всё равно гарантированно достижима."),
        ("How long can the array be? Up to 10^4, so `O(n^2)` is borderline and `O(n)` is the goal.",
         "Какой длины может быть массив? До 10^4, так что `O(n^2)` на грани, а целимся в `O(n)`."),
        ("Only the number of jumps, not the path itself? Only the number.",
         "Нужно только число прыжков, а не сам путь? Только число."),
    ],
    solutions=[
        dict(name=("DP over cells", "ДП по клеткам"),
             text=("Let `dp[j]` be the minimum number of jumps to reach cell `j`. Start with `dp[0] = 0`. "
                   "Standing at `i`, we can improve every cell from `i + 1` to `i + nums[i]` to "
                   "`dp[i] + 1`. We go left to right, so by the time we are at `i` its value is final. "
                   "The cost is a nested loop.",
                   "Пусть `dp[j]` - минимальное число прыжков до клетки `j`, `dp[0] = 0`. Стоя в `i`, мы можем "
                   "улучшить каждую клетку от `i + 1` до `i + nums[i]` до значения `dp[i] + 1`. Идём слева "
                   "направо, поэтому к моменту, когда мы дошли до `i`, его значение уже окончательное. "
                   "Цена - вложенный цикл."),
             time="O(n^2)", space="O(n)", code=[min_jumps_dp]),
        dict(name=("Greedy: BFS by levels without a queue", "Жадность: BFS по уровням без очереди"),
             text=("Think of it as BFS. Level 0 is cell 0. Level 1 is everything reachable with one jump, "
                   "and so on. Because shorter jumps are allowed, each level is one contiguous range of cells "
                   "`[0 .. end]`, so we only need its right border.\n\n"
                   "Walk through the cells. For each `i` inside the current level, remember the farthest cell we "
                   "could reach from it (`far`). When we arrive at `end`, the current level is over: "
                   "one more jump is unavoidable, and the next level ends at `far`.\n\n"
                   "Why this is right: the next level is exactly `max(i + nums[i])` over all `i` of the current "
                   "level, and to beat it you would need a cell that BFS has put into an earlier level - "
                   "which contradicts that levels are the shortest distances. The loop stops before the last "
                   "cell, otherwise we would count a jump from the finish.",
                   "Представьте это как BFS. Уровень 0 - клетка 0. Уровень 1 - всё, что достижимо одним прыжком, "
                   "и так далее. Раз короткие прыжки разрешены, каждый уровень - это один сплошной отрезок "
                   "клеток `[0 .. end]`, и нам нужна только его правая граница.\n\n"
                   "Идём по клеткам. Для каждой `i` внутри текущего уровня запоминаем, как далеко можно "
                   "уйти из неё (`far`). Когда дошли до `end`, текущий уровень закончился: ещё один прыжок "
                   "неизбежен, а следующий уровень заканчивается в `far`.\n\n"
                   "Почему это верно: следующий уровень - это ровно `max(i + nums[i])` по всем `i` текущего "
                   "уровня. Чтобы зайти дальше, нужна клетка с более раннего уровня, а такой клетки нет - "
                   "уровни BFS и есть кратчайшие расстояния. Цикл останавливается перед последней клеткой, "
                   "иначе мы бы посчитали прыжок, сделанный уже с финиша."),
             time="O(n)", space="O(1)", code=[min_jumps]),
    ],
    hints=[
        ("Which cells can you reach with exactly one jump? With two jumps? What does that set look like?",
         "Какие клетки достижимы ровно за один прыжок? За два? Как выглядит это множество?"),
        ("The cells reachable within `k` jumps always form a prefix of the array. You only need its right end.",
         "Клетки, достижимые не более чем за `k` прыжков, всегда образуют начало массива. Нужен только его "
         "правый конец."),
        ("While scanning the current range, track the farthest cell you could reach from any cell in it.",
         "Пока идёте по текущему отрезку, следите, как далеко можно уйти из любой его клетки."),
    ],
    edge=[
        ("One element: you are already at the end, the answer is 0. That is why the loop runs to `n - 2`.",
         "Один элемент: вы уже в конце, ответ 0. Именно поэтому цикл идёт до `n - 2`."),
        ("A zero in the middle (`[2, 3, 0, 1, 4]`) is fine as long as some earlier cell jumps over it.",
         "Ноль посреди массива (`[2, 3, 0, 1, 4]`) не мешает, если какая-то ранняя клетка перепрыгивает его."),
        ("A huge first value (`[100, 1, 1]`): `far` goes beyond the array, which is harmless "
         "because we never index with it.",
         "Огромное первое значение (`[100, 1, 1]`): `far` выходит за пределы массива, это безвредно - "
         "мы им ничего не индексируем."),
    ],
)


def _reachable(nums):
    far = 0
    for i, x in enumerate(nums):
        if i > far:
            return False
        far = max(far, i + x)
    return far >= len(nums) - 1


def _bfs(nums):
    dist = {0: 0}
    queue = [0]
    for i in queue:
        for j in range(i + 1, min(len(nums), i + nums[i] + 1)):
            if j not in dist:
                dist[j] = dist[i] + 1
                queue.append(j)
    return dist[len(nums) - 1]


def test():
    cases = [([2, 3, 1, 1, 4], 2), ([2, 3, 0, 1, 4], 2), ([1, 1, 1, 1], 3),
             ([5, 1, 1, 1, 1], 1), ([0], 0), ([100, 1, 1], 1), ([1, 2, 1, 1, 1], 3)]
    for nums, want in cases:
        assert min_jumps_dp(nums) == want, nums
        assert min_jumps(nums) == want, nums
    import random
    rng = random.Random(38)
    checked = 0
    while checked < 2000:
        nums = [rng.randint(0, 5) for _ in range(rng.randint(1, 12))]
        if not _reachable(nums):
            continue
        checked += 1
        want = _bfs(nums)
        assert min_jumps_dp(nums) == want, nums
        assert min_jumps(nums) == want, nums
