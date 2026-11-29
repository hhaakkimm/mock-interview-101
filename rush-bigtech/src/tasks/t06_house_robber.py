from figs import *


def rob_recursive(nums):
    def go(i):
        if i >= len(nums):
            return 0
        return max(nums[i] + go(i + 2), go(i + 1))
    return go(0)


def rob_memo(nums):
    memo = {}

    def go(i):
        if i >= len(nums):
            return 0
        if i not in memo:
            memo[i] = max(nums[i] + go(i + 2), go(i + 1))
        return memo[i]
    return go(0)


def rob(nums):
    two_back = one_back = 0  # best total up to house i-2 and i-1
    for x in nums:
        two_back, one_back = one_back, max(one_back, two_back + x)
    return one_back


def rob_row(nums):
    dp, pick = [], []
    for i, x in enumerate(nums):
        dp.append(max(dp[i - 1] if i else 0, (dp[i - 2] if i > 1 else 0) + x))
    i = len(nums) - 1
    while i >= 0:  # walk back to see which houses were taken
        if i == 0 or dp[i] != dp[i - 1]:
            pick.append(i)
            i -= 2
        else:
            i -= 1
    return dp, sorted(pick)


_NUMS6 = [2, 7, 9, 3, 1]
_DP6, _PICK6 = rob_row(_NUMS6)
assert _DP6[-1] == 12 and _PICK6 == [0, 2, 4]


TASK = dict(
    level="Easy",
    topics=["Dynamic programming"],
    title=("House Robber", "Грабитель домов"),
    statement=(
        "A thief walks along a street. House `i` holds `nums[i]` coins. The houses have a linked alarm: if the thief "
        "breaks into two neighbouring houses on the same night, the police arrive. Return the maximum amount of "
        "money that can be taken without ever robbing two adjacent houses.",
        "Вор идёт по улице. В доме `i` лежит `nums[i]` монет. У соседних домов общая сигнализация: если за одну "
        "ночь обокрасть два соседних дома, приедет полиция. Верните максимальную сумму, которую можно унести, "
        "не грабя никогда два соседних дома.",
    ),
    examples="""\
rob([1, 2, 3, 1])     -> 4    (houses 0 and 2: 1 + 3)
rob([2, 7, 9, 3, 1])  -> 12   (houses 0, 2, 4: 2 + 9 + 1)
rob([2, 1, 1, 2])     -> 4    (houses 0 and 3)
rob([5])              -> 5
rob([])               -> 0""",
    figures=[
        dict(svg=array(_NUMS6, marks={i: "g" for i in _PICK6}, below=dict(enumerate(_DP6))),
             caption=("Houses `[2, 7, 9, 3, 1]`: the grey ones (0, 2, 4) are robbed, `2 + 9 + 1 = 12`. Under each cell: the best total using the houses up to it.",
                      "Дома `[2, 7, 9, 3, 1]`: серые (0, 2, 4) грабим, `2 + 9 + 1 = 12`. Под каждой ячейкой - лучшая сумма, если брать дома только до неё."),
             after=3),
    ],
    clarify=[
        ("Are the amounts non-negative? Yes, so skipping a house never pays off by itself.",
         "Суммы неотрицательные? Да, поэтому пропускать дом ради самого пропуска никогда не выгодно."),
        ("Is the street a line or a circle? A line: the first and the last houses are not neighbours.",
         "Улица - прямая или кольцо? Прямая: первый и последний дом не соседи."),
        ("Can the list be empty? Yes, then the answer is `0`.",
         "Список может быть пустым? Да, тогда ответ `0`."),
        ("Do I return the amount or the list of houses? Only the amount.",
         "Возвращать сумму или список домов? Только сумму."),
    ],
    solutions=[
        dict(name=("Recursion: rob or skip", "Рекурсия: грабим или пропускаем"),
             text=("Stand at house `i`. Either rob it and jump to `i + 2`, or skip it and go to `i + 1`. "
                   "Take the better of the two. This is correct, but the same suffixes are solved again and again "
                   "(`go(3)` is reached via `go(1)` and via `go(2)`), so the number of calls grows like Fibonacci.",
                   "Стоим у дома `i`. Либо грабим его и перепрыгиваем на `i + 2`, либо пропускаем и идём к `i + 1`. "
                   "Берём лучший из двух вариантов. Верно, но одни и те же хвосты решаются снова и снова "
                   "(до `go(3)` можно дойти и через `go(1)`, и через `go(2)`), и число вызовов растёт как числа Фибоначчи."),
             time="O(2^n)", space="O(n)", code=[rob_recursive]),
        dict(name=("Top-down with memoization", "Сверху вниз с запоминанием"),
             text=("The answer for house `i` depends only on `i`, so remember it in a dict the first time it is computed. "
                   "Now each of the `n` states is solved once. Recursion depth is `n`, so for very long streets prefer the loop below.",
                   "Ответ для дома `i` зависит только от `i`, поэтому записываем его в словарь при первом вычислении. "
                   "Теперь каждое из `n` состояний решается один раз. Глубина рекурсии - `n`, так что для очень "
                   "длинной улицы лучше цикл ниже."),
             time="O(n)", space="O(n)", code=[rob_memo]),
        dict(name=("Bottom-up, two variables", "Снизу вверх на двух переменных"),
             text=("Let `best[i]` be the most we can get from the first `i` houses. For the last house there are two "
                   "choices: skip it (`best[i-1]`) or rob it and add to what we had two houses back (`best[i-2] + x`). "
                   "`best[i] = max(best[i-1], best[i-2] + x)`.\n\n"
                   "Each step looks only at the two previous values, so a whole table is unnecessary: keep two variables.",
                   "Пусть `best[i]` - максимум, который можно взять из первых `i` домов. Для последнего дома два "
                   "варианта: пропустить его (`best[i-1]`) или ограбить и прибавить то, что было на два дома назад "
                   "(`best[i-2] + x`). Итого `best[i] = max(best[i-1], best[i-2] + x)`.\n\n"
                   "Каждый шаг смотрит лишь на два предыдущих значения, поэтому таблица не нужна - хватит двух переменных."),
             time="O(n)", space="O(1)", code=[rob]),
    ],
    hints=[
        ("Look at the last house only. What are your two options, and what is left to solve in each?",
         "Посмотрите только на последний дом. Какие у вас два варианта и что остаётся решить в каждом?"),
        ("Does the optimal answer for a prefix depend on how you got there, or only on its length?",
         "Зависит ли оптимальный ответ для префикса от того, как вы туда пришли, или только от его длины?"),
        ("How many previous answers does each new answer actually need?",
         "Сколько предыдущих ответов на самом деле нужно для каждого нового?"),
    ],
    edge=[
        ("Greedy fails: 'take the richest house' or 'take all even/odd houses' both break on `[2, 1, 1, 2]` (answer 4, even-only gives 3).",
         "Жадность не работает: «брать самый богатый дом» и «брать все чётные/нечётные» ломаются на `[2, 1, 1, 2]` (ответ 4, только чётные дадут 3)."),
        ("Empty list and one house: the loop handles both (answers `0` and `nums[0]`) without special cases.",
         "Пустой список и один дом: цикл справляется с обоими случаями (ответы `0` и `nums[0]`) без особых веток."),
        ("Zeros between big houses, e.g. `[9, 0, 0, 9]`: the answer 18 skips two houses in a row, which is allowed.",
         "Нули между богатыми домами, например `[9, 0, 0, 9]`: ответ 18 пропускает два дома подряд, это разрешено."),
    ],
)


def test():
    for nums, want in [([1, 2, 3, 1], 4), ([2, 7, 9, 3, 1], 12), ([2, 1, 1, 2], 4), ([5], 5), ([], 0),
                       ([9, 0, 0, 9], 18), ([0, 0], 0), ([3, 10, 3], 10)]:
        for f in (rob_recursive, rob_memo, rob):
            assert f(nums) == want, (f.__name__, nums)

    def ref(nums):  # all subsets without neighbours, via bitmask
        best = 0
        for mask in range(1 << len(nums)):
            if mask & (mask >> 1):
                continue
            best = max(best, sum(nums[i] for i in range(len(nums)) if mask >> i & 1))
        return best

    state = 31

    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % (1 << 31)
        return (state >> 8) % m

    for _ in range(1500):
        nums = [rnd(10) for _ in range(rnd(13))]
        want = ref(nums)
        for f in (rob_recursive, rob_memo, rob):
            assert f(nums) == want, (f.__name__, nums)
    assert rob(list(range(1, 101))) == sum(range(2, 101, 2))
    assert rob_memo(list(range(1, 101))) == sum(range(2, 101, 2))
