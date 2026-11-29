"""Subarrays with exactly K different integers."""

from figs import *


def count_k_distinct_brute(nums, k):
    total = 0
    for i in range(len(nums)):
        seen = set()
        for j in range(i, len(nums)):
            seen.add(nums[j])
            if len(seen) == k:
                total += 1
            elif len(seen) > k:
                break
    return total


def count_k_distinct(nums, k):
    def at_most(m):
        if m <= 0:
            return 0
        cnt = {}
        left = res = 0
        for right, x in enumerate(nums):
            cnt[x] = cnt.get(x, 0) + 1
            while len(cnt) > m:
                y = nums[left]
                cnt[y] -= 1
                if cnt[y] == 0:
                    del cnt[y]
                left += 1
            res += right - left + 1  # subarrays ending at `right`
        return res

    return at_most(k) - at_most(k - 1)


def _windows_fig():
    a, k, cell = [1, 2, 1, 2, 3], 2, 34
    subs = [(i, j) for i in range(len(a)) for j in range(i, len(a)) if len(set(a[i:j + 1])) == k]
    assert len(subs) == 7
    out = []
    for i, v in enumerate(a):
        out.append(rect(2 + i * cell, 2, cell, cell, "g"))
        out.append(text(2 + i * cell + cell / 2, 2 + cell / 2, v, 14))
        out.append(text(2 + i * cell + cell / 2, cell + 14, i, 11, fill="#555"))
    for r, (i, j) in enumerate(subs):
        y = cell + 26 + r * 22
        out.append(rect(2 + i * cell + 3, y, (j - i + 1) * cell - 6, 16, "d", rx=3))
        out.append(text(2 + len(a) * cell + 14, y + 8, "[%s]" % ",".join(map(str, a[i:j + 1])), 12, anchor="start", mono=True))
    return svg(2 + len(a) * cell + 130, cell + 32 + len(subs) * 22, *out)


TASK = dict(
    level="Hard",
    topics=["Sliding window", "Hash table"],
    title=("Subarrays with K Different Integers", "Подмассивы с ровно K разными числами"),
    statement=(
        "Given an array of positive integers `nums` and an integer `k`, count the contiguous "
        "subarrays that contain **exactly** `k` different values.\n\n"
        "For instance, `[1, 2, 1, 3]` has three different values, while `[1, 2, 1]` has only two.",
        "Дан массив положительных целых чисел `nums` и число `k`. Посчитайте непрерывные подмассивы, "
        "в которых **ровно** `k` разных значений.\n\n"
        "Например, в `[1, 2, 1, 3]` три разных значения, а в `[1, 2, 1]` только два.",
    ),
    examples="""\
count_k_distinct([1, 2, 1, 2, 3], 2)  -> 7
   [1,2] [2,1] [1,2] [2,3] [1,2,1] [2,1,2] [1,2,1,2]
count_k_distinct([1, 2, 1, 3, 4], 3)  -> 3
   [1,2,1,3] [2,1,3] [1,3,4]
count_k_distinct([5, 5, 5], 1)        -> 6
""",
    figures=[
        dict(svg=_windows_fig(),
             caption=("The 7 subarrays of `[1, 2, 1, 2, 3]` with exactly 2 distinct values, one bar each; the bar shows which cells it covers.",
                      "Все 7 подмассивов `[1, 2, 1, 2, 3]` ровно с двумя различными значениями - по одной полосе на каждый, она показывает, какие элементы он покрывает."),
             after="question"),
    ],
    clarify=[
        ("Subarray or subsequence? Subarray - contiguous elements.",
         "Подмассив или подпоследовательность? Подмассив - элементы идут подряд."),
        ("Are equal subarrays at different positions counted separately? Yes, we count positions.",
         "Одинаковые подмассивы в разных местах считаются отдельно? Да, считаем по позициям."),
        ("Value and size limits? Values and `k` between 1 and `n`, `n` up to about 2 * 10^4, "
         "so O(n^2) is borderline and O(n) is expected.",
         "Какие ограничения на значения и размер? Значения и `k` от 1 до `n`, `n` порядка 2 * 10^4: "
         "O(n^2) на грани, ждём O(n)."),
        ("What if `k` is larger than the number of distinct values in the whole array? The answer is 0.",
         "А если `k` больше, чем разных значений во всём массиве? Ответ 0."),
    ],
    solutions=[
        dict(name=("Brute force: grow each subarray", "Перебор: растим подмассив от каждого начала"),
             text=("Fix the start `i`, extend the end `j` and keep the set of values. "
                   "Count every moment the set has exactly `k` elements. Once it exceeds `k` it can "
                   "only grow, so stop. Simple and correct, but O(n^2) in the worst case.",
                   "Фиксируем начало `i`, двигаем конец `j` и ведём множество значений. "
                   "Считаем каждый момент, когда в множестве ровно `k` элементов. Как только их стало "
                   "больше `k`, дальше будет только больше, так что выходим. Просто и верно, "
                   "но в худшем случае O(n^2)."),
             time="O(n^2)", space="O(n)", code=[count_k_distinct_brute]),
        dict(name=("Sliding window: atMost(K) - atMost(K-1)", "Скользящее окно: atMost(K) - atMost(K-1)"),
             text=("\"Exactly `k`\" is awkward for a window, because the window is not monotone: "
                   "shrinking it may or may not lower the count. \"At most `m`\" is easy: for every "
                   "right end, move `left` as far as needed to have at most `m` distinct values. "
                   "Every start in `[left, right]` works, so we add `right - left + 1` subarrays.\n\n"
                   "Now look: subarrays with at most `k` distinct = (exactly `k`) + (at most `k - 1`). "
                   "So `exactly(k) = atMost(k) - atMost(k - 1)`. Two linear passes with a hash table "
                   "of counts.",
                   "«Ровно `k`» окну неудобно: оно не монотонно, при сужении счётчик то падает, "
                   "то нет. А «не больше `m`» - легко: для каждого правого конца двигаем `left` ровно "
                   "настолько, чтобы разных значений стало не больше `m`. Любое начало из `[left, right]` "
                   "подходит, поэтому прибавляем `right - left + 1` подмассивов.\n\n"
                   "А теперь смотрите: подмассивов с не более чем `k` разными = (ровно `k`) + (не более "
                   "`k - 1`). Значит, `ровно(k) = atMost(k) - atMost(k - 1)`. Два линейных прохода "
                   "и хеш-таблица со счётчиками."),
             time="O(n)", space="O(n)", code=[count_k_distinct]),
    ],
    hints=[
        ("Counting subarrays with at most `k` distinct values is much easier than exactly `k`. Why?",
         "Считать подмассивы с не более чем `k` разными значениями гораздо проще, чем с ровно `k`. Почему?"),
        ("For a fixed right end, how many valid starts are there in the 'at most' version?",
         "Для фиксированного правого конца: сколько допустимых начал в версии «не более»?"),
        ("How are 'at most `k`', 'at most `k - 1`' and 'exactly `k`' related?",
         "Как связаны «не более `k`», «не более `k - 1`» и «ровно `k`»?"),
    ],
    edge=[
        ("`k` larger than the number of distinct values in the array: the answer is 0.",
         "`k` больше числа разных значений в массиве: ответ 0."),
        ("All elements equal with `k = 1`: every subarray counts, `n(n + 1) / 2` of them. "
         "Use 64-bit integers in other languages for big `n`.",
         "Все элементы равны и `k = 1`: подходит каждый подмассив, их `n(n + 1) / 2`. "
         "В других языках для больших `n` берите 64-битные числа."),
        ("Forgetting to delete a key when its count drops to 0 makes `len(cnt)` lie - classic bug.",
         "Если не удалять ключ, когда его счётчик упал до 0, `len(cnt)` начнёт врать - классическая ошибка."),
    ],
)


def test():
    import itertools
    for f in (count_k_distinct_brute, count_k_distinct):
        assert f([1, 2, 1, 2, 3], 2) == 7
        assert f([1, 2, 1, 3, 4], 3) == 3
        assert f([5, 5, 5], 1) == 6
        assert f([], 1) == 0
    for n in range(0, 9):
        for tup in itertools.product((1, 2, 3), repeat=n):
            for k in range(1, 5):
                a = list(tup)
                want = sum(1 for i in range(n) for j in range(i, n) if len(set(a[i:j + 1])) == k)
                assert count_k_distinct_brute(a, k) == want, (a, k)
                assert count_k_distinct(a, k) == want, (a, k)
    import random
    rnd = random.Random(12)
    for _ in range(300):
        n = rnd.randint(1, 60)
        a = [rnd.randint(1, rnd.randint(1, 8)) for _ in range(n)]
        k = rnd.randint(1, 7)
        assert count_k_distinct(a, k) == count_k_distinct_brute(a, k), (a, k)
