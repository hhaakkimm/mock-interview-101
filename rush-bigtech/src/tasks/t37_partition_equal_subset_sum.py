from figs import *
from figs import _tc


def can_partition_backtrack(nums):
    total = sum(nums)
    if total % 2:
        return False

    def go(i, rest):
        if rest == 0:
            return True
        if i == len(nums) or rest < 0:
            return False
        return go(i + 1, rest - nums[i]) or go(i + 1, rest)

    return go(0, total // 2)


def can_partition_set(nums):
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    sums = {0}
    for x in nums:
        sums |= {s + x for s in sums if s + x <= target}
    return target in sums


def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    dp = [True] + [False] * target
    for x in nums:
        for s in range(target, x - 1, -1):
            dp[s] = dp[s] or dp[s - x]
    return dp[target]


def can_partition_bits(nums):
    total = sum(nums)
    if total % 2:
        return False
    bits = 1
    for x in nums:
        bits |= bits << x
    return bits >> (total // 2) & 1 == 1


def _subset_fig():
    nums, target = [1, 5, 11, 5], 11
    assert can_partition(nums) and sum(nums) == 2 * target
    sums, states = {0}, [("start", {0})]
    for x in nums:
        sums = sums | {s + x for s in sums if s + x <= target}
        states.append(("+%d" % x, set(sums)))
    assert target in sums
    x0, cw, ch = 54, 32, 28
    out = [rect(2, 4, x0 - 2, ch, "g"), text(2 + (x0 - 2) / 2, 4 + ch / 2, "sum", 13, bold=True)]
    for s in range(target + 1):
        out += [rect(x0 + s * cw, 4, cw, ch, "g"), text(x0 + s * cw + cw / 2, 4 + ch / 2, s, 13, bold=True)]
    for r, (lab, st) in enumerate(states, 1):
        y = 4 + r * ch
        out += [rect(2, y, x0 - 2, ch, "g"), text(2 + (x0 - 2) / 2, y + ch / 2, lab, 13, bold=True)]
        for s in range(target + 1):
            m = "k" if (s == target and s in st and all(s not in q for _, q in states[:r - 1])) else ("g" if s in st else "w")
            out += [rect(x0 + s * cw, y, cw, ch, m), text(x0 + s * cw + cw / 2, y + ch / 2, int(s in st), 13, fill=_tc(m))]
    return svg(x0 + (target + 1) * cw + 4, 4 + (len(states) + 1) * ch + 4, *out)


TASK = dict(
    level="Medium",
    topics=["Dynamic programming", "0/1 knapsack", "Backtracking"],
    title=("Partition Equal Subset Sum", "Разделить массив на две равные по сумме части"),
    statement=(
        "Two friends find a pile of coins. The values are positive integers in the array `nums`. "
        "They want to split the pile so that both get exactly the same total, and every coin goes "
        "to one of them.\n\n"
        "Return `True` if such a split exists, otherwise `False`.",
        "Двое друзей нашли кучу монет. Номиналы - положительные целые числа в массиве `nums`. "
        "Они хотят поделить кучу так, чтобы у обоих вышла ровно одинаковая сумма, а каждая монета "
        "досталась кому-то одному.\n\n"
        "Верните `True`, если так поделить можно, и `False`, если нельзя.",
    ),
    examples="""\
can_partition([1, 5, 11, 5])   -> True    ([1, 5, 5] and [11])
can_partition([1, 2, 3, 5])    -> False   (sum 11 is odd)
can_partition([2, 2])          -> True
can_partition([1, 2, 5])       -> False   (sum 8, but nothing adds up to 4)
can_partition([7])             -> False""",
    figures=[
        dict(svg=_subset_fig(),
             caption=("Reachable sums (1 = reachable) for `[1, 5, 11, 5]` after each number is added. "
                      "Half of the total 22 is 11: it becomes reachable as soon as the 11 is added (the subset `{11}`), "
                      "and the other half is then `1 + 5 + 5`.",
                      "Достижимые суммы (1 - достижима) для `[1, 5, 11, 5]` после добавления каждого числа. "
                      "Половина от 22 - это 11: она появляется, как только добавлена 11 (подмножество `{11}`), а "
                      "вторая половина - это `1 + 5 + 5`."),
             after=2),
    ],
    clarify=[
        ("Are all numbers positive? Yes, `1 <= nums[i] <= 100`, up to 200 numbers. "
         "So the total is bounded (at most 20 000), which is what makes an `O(n * sum)` solution fine.",
         "Все числа положительные? Да, `1 <= nums[i] <= 100`, чисел не больше 200. "
         "Значит, сумма ограничена (не больше 20 000), и решение за `O(n * сумма)` нас устраивает."),
        ("Do I return the two groups or only yes/no? Only `True` / `False`.",
         "Нужны сами группы или только ответ да/нет? Только `True` / `False`."),
        ("Can a group be empty? With positive numbers and equal sums the total is positive, "
         "so both groups are non-empty automatically.",
         "Может ли одна из групп быть пустой? При положительных числах и равных суммах общая сумма "
         "положительна, так что обе группы непустые сами собой."),
    ],
    solutions=[
        dict(name=("Backtracking: take it or skip it", "Перебор: берём монету или пропускаем"),
             text=("If the total is odd, the answer is `False` right away. Otherwise we look for any subset with "
                   "sum `total / 2` (the rest then automatically has the same sum). For each number there are two "
                   "choices: put it in the subset or leave it out. We stop on success and prune when the "
                   "remainder goes negative. In the worst case that is every subset.",
                   "Если общая сумма нечётная, сразу `False`. Иначе ищем любое подмножество с суммой `total / 2` "
                   "(у оставшихся монет тогда автоматически такая же сумма). Для каждого числа два варианта: "
                   "положить в подмножество или не класть. Останавливаемся при успехе и отсекаем ветку, если "
                   "остаток ушёл в минус. В худшем случае перебираются все подмножества."),
             time="O(2^n)", space="O(n)", code=[can_partition_backtrack]),
        dict(name=("Set of reachable sums", "Множество достижимых сумм"),
             text=("Many branches of the recursion end up at the same sum, so remember sums instead of paths. "
                   "Keep a set of every sum we can build from the numbers seen so far (it starts as `{0}`). "
                   "A new number `x` turns each `s` into a new candidate `s + x`; sums above the target are useless "
                   "and dropped. The set never has more than `target + 1` elements.",
                   "Многие ветки рекурсии приходят в одну и ту же сумму, поэтому запоминаем суммы, а не пути. "
                   "Храним множество всех сумм, которые можно собрать из уже просмотренных чисел (сначала это `{0}`). "
                   "Новое число `x` порождает из каждой суммы `s` кандидата `s + x`; суммы больше цели "
                   "бесполезны, их выбрасываем. Элементов в множестве не больше `target + 1`."),
             time="O(n * sum)", space="O(sum)", code=[can_partition_set]),
        dict(name=("1D boolean DP (0/1 knapsack)", "Одномерное DP (рюкзак 0/1)"),
             text=("`dp[s]` means: some subset of the numbers processed so far has sum exactly `s`. "
                   "Processing `x`, we set `dp[s] = dp[s] or dp[s - x]`.\n\n"
                   "Why do we go over `s` downwards? `dp[s - x]` must still describe the situation "
                   "before `x` was considered. Going upwards, `dp[s - x]` may have just been updated "
                   "with this very `x`, and we would use the same coin twice. Going downwards, the cells "
                   "with smaller indices are not touched yet in this round.",
                   "`dp[s]` значит: из уже обработанных чисел можно набрать ровно `s`. Обрабатывая `x`, "
                   "пишем `dp[s] = dp[s] or dp[s - x]`.\n\n"
                   "Почему `s` перебираем вниз? `dp[s - x]` должно описывать состояние до появления `x`. "
                   "Если идти вверх, `dp[s - x]` могло только что обновиться с помощью этого же `x`, и мы "
                   "взяли бы одну монету дважды. А при движении вниз клетки с меньшими индексами в этом "
                   "раунде ещё не тронуты."),
             time="O(n * sum)", space="O(sum)", code=[can_partition]),
        dict(name=("Bonus: a Python int as a bitset", "Бонус: целое число как набор битов"),
             text=("Store the reachable sums as bits of one big integer: bit `s` is 1 if sum `s` is reachable. "
                   "Adding a number `x` is `bits | (bits << x)`: every reachable sum shifts by `x` and "
                   "we keep the old ones too. The shift is one fast machine-level operation on the whole "
                   "number, so there is no inner loop and no direction to worry about. In languages with fixed-size "
                   "ints use `bitset<N>`.",
                   "Достижимые суммы храним как биты одного большого числа: бит `s` равен 1, если сумма `s` "
                   "достижима. Добавить число `x` - это `bits | (bits << x)`: каждая достижимая сумма сдвигается "
                   "на `x`, а старые остаются. Сдвиг - одна быстрая операция над всем числом сразу, так что "
                   "внутреннего цикла нет и о направлении думать не надо. В языках с int фиксированного "
                   "размера берите `bitset<N>`."),
             time="O(n * sum / 64)", space="O(sum / 8) bytes", code=[can_partition_bits]),
    ],
    hints=[
        ("When is it impossible right away? Look at the total.",
         "Когда ответ понятен сразу? Посмотрите на общую сумму."),
        ("Reformulate: instead of two groups, find one subset whose sum is exactly half of the total.",
         "Переформулируйте: вместо двух групп ищем одно подмножество с суммой ровно в половину общей."),
        ("Process numbers one by one. After each, which sums can you reach? Which ones did the new number add?",
         "Обрабатывайте числа по одному. Какие суммы достижимы после каждого? Что добавило новое число?"),
        ("Write it as a 1D table `dp[s]`. In which direction must you loop over `s` so that each number is used once?",
         "Запишите это как одномерную таблицу `dp[s]`. В какую сторону надо идти по `s`, чтобы каждое число "
         "использовалось один раз?"),
    ],
    edge=[
        ("Odd total: nothing to compute, return `False` (and `total / 2` would not be an integer).",
         "Нечётная сумма: считать нечего, возвращаем `False` (да и `total / 2` не было бы целым)."),
        ("One element (`[7]`) or a number bigger than half of the total (`[1, 1, 10]`): "
         "the inner loop is just empty, the answer is `False`.",
         "Один элемент (`[7]`) или число больше половины суммы (`[1, 1, 10]`): внутренний цикл пустой, "
         "ответ `False`."),
        ("Large values: the table has `sum / 2` cells, so with huge numbers `O(n * sum)` becomes slow "
         "and memory-hungry. The DP is pseudo-polynomial.",
         "Большие значения: в таблице `sum / 2` клеток, и при огромных числах `O(n * sum)` становится медленным "
         "и тяжёлым по памяти. Это псевдополиномиальное решение."),
    ],
)


def test():
    cases = [([1, 5, 11, 5], True), ([1, 2, 3, 5], False), ([2, 2], True),
             ([1, 2, 5], False), ([7], False), ([1, 1, 10], False), ([3, 3, 3, 4, 5], True)]
    fns = [can_partition_backtrack, can_partition_set, can_partition, can_partition_bits]
    for nums, want in cases:
        for f in fns:
            assert f(list(nums)) == want, (f.__name__, nums)
    import random
    rng = random.Random(37)
    for _ in range(1500):
        nums = [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]
        total = sum(nums)
        want = any(2 * sum(x for i, x in enumerate(nums) if mask >> i & 1) == total
                   for mask in range(1 << len(nums)))
        for f in fns:
            assert f(list(nums)) == want, (f.__name__, nums)
    big = [rng.randint(1, 100) for _ in range(120)]
    assert can_partition(big) == can_partition_set(big) == can_partition_bits(big)
