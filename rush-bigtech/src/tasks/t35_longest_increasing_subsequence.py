from figs import *
from figs import _tc
from bisect import bisect_left


def lis_brute_force(nums):
    n = len(nums)
    best = 0
    for mask in range(1 << n):
        prev, length, ok = None, 0, True
        for i in range(n):
            if mask >> i & 1:
                if prev is not None and nums[i] <= prev:
                    ok = False
                    break
                prev = nums[i]
                length += 1
        if ok and length > best:
            best = length
    return best


def lis_dp(nums):
    best = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i] and best[j] + 1 > best[i]:
                best[i] = best[j] + 1
    return max(best, default=0)


def lis_length(nums):
    tails = []
    for x in nums:
        lo, hi = 0, len(tails)
        while lo < hi:
            mid = (lo + hi) // 2
            if tails[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        if lo == len(tails):
            tails.append(x)
        else:
            tails[lo] = x
    return len(tails)


def _lis_figs():
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    idx = [2, 4, 5, 6]
    seq = [nums[i] for i in idx]
    assert seq == sorted(set(seq)) and lis_length(nums) == lis_dp(nums) == len(idx) == 4
    arr = array(nums, marks={i: "d" for i in idx})
    tails, rows, marks = [], [["x", "t[0]", "t[1]", "t[2]", "t[3]"]], {}
    for x in nums:
        p = bisect_left(tails, x)
        if p == len(tails):
            tails.append(x)
        else:
            tails[p] = x
        marks[(len(rows), p + 1)] = "d"
        rows.append([x] + tails + [""] * (4 - len(tails)))
    assert len(tails) == 4 and rows[-1][1:] == [2, 3, 7, 18]
    return arr, table(rows, marks=marks, cw=52, ch=26)


_LIS_ARR, _LIS_TAILS = _lis_figs()


TASK = dict(
    level="Medium",
    topics=["Dynamic programming", "Binary search"],
    title=("Longest Increasing Subsequence", "Самая длинная возрастающая подпоследовательность"),
    statement=(
        "Given an array of integers `nums`, return the length of the longest STRICTLY increasing subsequence. "
        "A subsequence keeps the original order but may skip elements (it does not have to be contiguous).",
        "Дан массив целых чисел `nums`. Верните длину самой длинной СТРОГО возрастающей подпоследовательности. "
        "Подпоследовательность сохраняет исходный порядок, но может пропускать элементы (подряд идти не обязана).",
    ),
    examples="""\
lis_length([10, 9, 2, 5, 3, 7, 101, 18])   -> 4     (e.g. 2, 3, 7, 101)
lis_length([0, 1, 0, 3, 2, 3])             -> 4     (0, 1, 2, 3)
lis_length([7, 7, 7, 7])                   -> 1     (strict: equal numbers do not count)
lis_length([])                             -> 0""",
    figures=[
        dict(svg=_LIS_ARR,
             caption=("One longest increasing subsequence of the first example: 2, 3, 7, 101 (length 4). "
                      "Another one is 2, 5, 7, 101.",
                      "Одна из самых длинных возрастающих подпоследовательностей первого примера: 2, 3, 7, 101 "
                      "(длина 4). Есть и другая: 2, 5, 7, 101."),
             after="question"),
        dict(svg=_LIS_TAILS,
             caption=("The `tails` array after each number (the dark cell is the one that was appended or "
                      "replaced). Its final length, 4, is the answer; the values 2, 3, 7, 18 are not a "
                      "subsequence to print.",
                      "Массив `tails` после каждого числа (тёмная клетка - добавленная или заменённая). Итоговая "
                      "длина 4 и есть ответ, а сами значения 2, 3, 7, 18 как подпоследовательность выводить "
                      "нельзя."),
             after=3),
    ],
    clarify=[
        ("Strictly or non-strictly increasing? Strictly: `7, 7` is not increasing.",
         "Строго или нестрого возрастающая? Строго: `7, 7` - не возрастание."),
        ("Subsequence or substring (contiguous)? Subsequence - elements may be skipped.",
         "Подпоследовательность или подстрока (подряд)? Подпоследовательность - элементы можно пропускать."),
        ("Do I return the length or the subsequence itself? Only the length.",
         "Нужна длина или сама подпоследовательность? Только длина."),
        ("Can the array be empty, contain negatives or duplicates? Yes to all.",
         "Массив бывает пустым, с отрицательными числами и повторами? Да, всё это возможно."),
    ],
    solutions=[
        dict(name=("Brute force over all subsequences", "Перебор всех подпоследовательностей"),
             text=("Every subset of positions is a candidate: a bitmask from 0 to `2^n - 1` says which "
                   "elements to take. Check that the chosen ones strictly increase and keep the longest. "
                   "Fine as a statement of the problem, useless beyond n of about 20.",
                   "Каждое подмножество позиций - кандидат: битовая маска от 0 до `2^n - 1` говорит, какие "
                   "элементы взять. Проверяем, что выбранные строго растут, и запоминаем самую длинную. Как "
                   "формулировка задачи годится, но дальше n порядка 20 бесполезно."),
             time="O(2^n * n)", space="O(1)", code=[lis_brute_force]),
        dict(name=("DP: best subsequence ending at each element", "ДП: лучшая подпоследовательность, заканчивающаяся в каждом элементе"),
             text=("Let `best[i]` be the length of the longest increasing subsequence that ENDS exactly at "
                   "`nums[i]`. It extends the best one ending at any earlier, smaller element: "
                   "`best[i] = 1 + max(best[j])` over `j < i` with `nums[j] < nums[i]` (or just 1 if there is "
                   "none). The answer is the maximum of `best`. Two nested loops, so quadratic.",
                   "Пусть `best[i]` - длина самой длинной возрастающей подпоследовательности, которая "
                   "ЗАКАНЧИВАЕТСЯ ровно в `nums[i]`. Она продолжает лучшую из тех, что кончаются в более "
                   "раннем и меньшем элементе: `best[i] = 1 + max(best[j])` по `j < i` с `nums[j] < nums[i]` "
                   "(или просто 1, если таких нет). Ответ - максимум по `best`. Два вложенных цикла, "
                   "значит квадрат."),
             time="O(n^2)", space="O(n)", code=[lis_dp]),
        dict(name=("Tails array + binary search", "Массив хвостов и бинарный поиск"),
             text=("Keep `tails`, where `tails[k]` is the SMALLEST possible last value of an increasing "
                   "subsequence of length `k + 1`. The array is always sorted. For each `x` find the first "
                   "`tails[i] >= x` by binary search: if there is none, `x` extends the longest one, so append "
                   "it; otherwise replace `tails[i]` with `x` - we found an equally long subsequence with a "
                   "smaller (better) ending. The answer is `len(tails)`. Use `<` in the search for a strict "
                   "sequence (equal values must replace, not extend).\n\n"
                   "Warning: `tails` is NOT the subsequence itself, only its length is meaningful. For "
                   "`[4, 5, 1]` it ends as `[1, 5]`, but 1 comes after 5 in the array, so `1, 5` is not "
                   "a subsequence. The length (2) is right anyway.",
                   "Держим массив `tails`, где `tails[k]` - НАИМЕНЬШЕЕ возможное последнее значение "
                   "возрастающей подпоследовательности длины `k + 1`. Массив всегда отсортирован. Для каждого "
                   "`x` бинарным поиском находим первый `tails[i] >= x`: если такого нет, `x` продолжает самую "
                   "длинную подпоследовательность - добавляем в конец; иначе заменяем `tails[i]` на `x` - мы "
                   "нашли столь же длинную подпоследовательность с меньшим (лучшим) концом. Ответ - "
                   "`len(tails)`. Для строгого возрастания в поиске нужно `<` (равное значение должно "
                   "заменять, а не продлевать).\n\n"
                   "Внимание: `tails` - это НЕ сама подпоследовательность, осмысленна только его длина. Для "
                   "`[4, 5, 1]` он закончится как `[1, 5]`, но в массиве 1 стоит после 5, поэтому `1, 5` не "
                   "подпоследовательность. Длина (2) при этом верная."),
             time="O(n log n)", space="O(n)", code=[lis_length]),
    ],
    hints=[
        ("Solve it by hand for `[10, 9, 2, 5, 3, 7, 101, 18]`. Which choices did you make and why?",
         "Решите вручную для `[10, 9, 2, 5, 3, 7, 101, 18]`. Какие выборы вы делали и почему?"),
        ("Define the answer for the sequence that must END at position i. Can you build it from smaller ones?",
         "Определите ответ для подпоследовательности, которая обязана ЗАКАНЧИВАТЬСЯ в позиции i. Можно ли собрать его из меньших?"),
        ("Among all increasing subsequences of the same length, which one is the most useful for future extension?",
         "Из всех возрастающих подпоследовательностей одной длины - какая полезнее всего для будущего продления?"),
        ("If you keep only the best (smallest) ending per length, what order do those endings have? What search fits?",
         "Если хранить для каждой длины только лучший (наименьший) конец, в каком порядке они лежат? Какой поиск подходит?"),
    ],
    edge=[
        ("Empty array -> 0; one element -> 1.",
         "Пустой массив -> 0; один элемент -> 1."),
        ("All equal (`[7, 7, 7]`) -> 1; a wrong `<=` in the binary search would give a larger answer.",
         "Все равны (`[7, 7, 7]`) -> 1; неверное `<=` в бинарном поиске дало бы больший ответ."),
        ("Strictly decreasing array -> 1, strictly increasing -> n.",
         "Строго убывающий массив -> 1, строго возрастающий -> n."),
    ],
)


def test():
    import itertools
    import random

    for fn in (lis_brute_force, lis_dp, lis_length):
        assert fn([10, 9, 2, 5, 3, 7, 101, 18]) == 4
        assert fn([0, 1, 0, 3, 2, 3]) == 4
        assert fn([7, 7, 7, 7]) == 1
        assert fn([]) == 0
        assert fn([4, 5, 1]) == 2
        assert fn([5, 4, 3, 2, 1]) == 1
        assert fn([1, 2, 3, 4, 5]) == 5

    for n in range(8):
        for nums in itertools.product(range(3), repeat=n):
            want = lis_brute_force(list(nums))
            assert lis_dp(list(nums)) == want, nums
            assert lis_length(list(nums)) == want, nums

    rnd = random.Random(35)
    for _ in range(500):
        nums = [rnd.randint(-5, 8) for _ in range(rnd.randint(0, 13))]
        want = lis_brute_force(nums)
        assert lis_dp(nums) == want and lis_length(nums) == want, nums
    for _ in range(300):
        nums = [rnd.randint(0, 60) for _ in range(rnd.randint(0, 200))]
        assert lis_length(nums) == lis_dp(nums), nums
