"""3Sum."""

from figs import *


def three_sum_brute(nums):
    found = set()
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if nums[i] + nums[j] + nums[k] == 0:
                    found.add(tuple(sorted((nums[i], nums[j], nums[k]))))
    return [list(t) for t in found]


def three_sum_hash(nums):
    found = set()
    for i in range(len(nums)):
        seen = set()
        for j in range(i + 1, len(nums)):
            need = -nums[i] - nums[j]
            if need in seen:
                found.add(tuple(sorted((nums[i], nums[j], need))))
            seen.add(nums[j])
    return [list(t) for t in found]


def three_sum(nums):
    nums = sorted(nums)
    out = []
    for i in range(len(nums) - 2):
        if nums[i] > 0:
            break
        if i and nums[i] == nums[i - 1]:
            continue
        lo, hi = i + 1, len(nums) - 1
        while lo < hi:
            s = nums[i] + nums[lo] + nums[hi]
            if s < 0:
                lo += 1
            elif s > 0:
                hi -= 1
            else:
                out.append([nums[i], nums[lo], nums[hi]])
                lo += 1
                hi -= 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
    return out


TASK = dict(
    level="Medium",
    topics=["Two pointers", "Sorting"],
    title=("3Sum", "Три числа с нулевой суммой"),
    statement=(
        "Given a list of integers `nums`, find all distinct triplets of numbers `a, b, c`, taken from three "
        "different positions, such that `a + b + c == 0`.\n\n"
        "The answer must not contain duplicate triplets: two triplets are the same if they consist of the same "
        "numbers, in any order. The order of triplets in the answer and of numbers inside a triplet is up to you.",
        "Дан список целых чисел `nums`. Найдите все различные тройки чисел `a, b, c`, взятые из трёх разных "
        "позиций, для которых `a + b + c == 0`.\n\n"
        "Повторяющихся троек в ответе быть не должно: две тройки одинаковы, если состоят из одних и тех же "
        "чисел (порядок не важен). Порядок троек в ответе и порядок чисел внутри тройки - любой.",
    ),
    examples="""\
three_sum([-1,0,1,2,-1,-4])  -> [[-1,-1,2], [-1,0,1]]
three_sum([0,0,0,0])         -> [[0,0,0]]
three_sum([1,2,-2,-1])       -> []
three_sum([0,1,1])           -> []""",
    figures=[
        dict(svg=array([-4, -1, -1, 0, 1, 2], marks={1: "k", 2: "d", 5: "d"}, above={1: "i", 2: "lo", 5: "hi"}),
             caption=("The sorted array with `i` fixed at index 1 (value -1), `lo` at index 2 and `hi` at index 5: "
                      "-1 + (-1) + 2 = 0, so `[-1, -1, 2]` is a triplet.",
                      "Отсортированный массив: `i` зафиксирован на индексе 1 (значение -1), `lo` стоит на индексе 2, "
                      "`hi` - на индексе 5. Сумма -1 + (-1) + 2 = 0, значит, `[-1, -1, 2]` - искомая тройка."),
             after=3),
    ],
    clarify=[
        ("Can one element be used twice? No - three different positions. But two equal values at different "
         "positions are fine (`-1, -1, 2`).",
         "Можно ли брать один элемент дважды? Нет, нужны три разные позиции. Но два равных значения "
         "с разных позиций брать можно (`-1, -1, 2`)."),
        ("Are duplicate triplets allowed in the answer? No, each combination of values appears once.",
         "Допускаются ли повторы троек в ответе? Нет, каждая комбинация значений ровно один раз."),
        ("How large is `nums`? Up to a few thousand, so O(n^3) is too slow; aim for O(n^2).",
         "Какого размера `nums`? До нескольких тысяч, поэтому O(n^3) не подходит; целимся в O(n^2)."),
        ("May I sort the input or return triplets in any order? Yes to both.",
         "Можно ли отсортировать вход и вернуть тройки в любом порядке? Да, и то и другое."),
    ],
    solutions=[
        dict(name=("Brute force over all triples", "Перебор всех троек"),
             text=("Try every triple of positions `i < j < k`. When the sum is 0, sort the triple and put it into a "
                   "set, so equal combinations collapse into one. Simple and clearly correct, but cubic.",
                   "Перебираем все тройки позиций `i < j < k`. Если сумма равна 0, сортируем тройку и кладём в "
                   "множество, чтобы одинаковые комбинации схлопнулись. Просто и точно верно, но кубически долго."),
             time="O(n^3)", space="O(answer)", code=[three_sum_brute]),
        dict(name=("Fix one number, hash set for the other two", "Фиксируем одно число, а для двух других - хеш-множество"),
             text=("Fix the first number `x`. Now we need two numbers with sum `-x` among the later ones - that is "
                   "Two Sum. Walk `j` to the right and keep the values already passed in a set: the partner "
                   "`-x - nums[j]` is there if some earlier element completes the triple. Every triple is "
                   "found when `j` reaches its last element. Duplicates are still removed with a set of sorted tuples.",
                   "Фиксируем первое число `x`. Теперь среди следующих нужно найти два числа с суммой `-x` - это "
                   "обычная задача Two Sum. Идём `j` вправо и складываем пройденные значения в множество: если "
                   "пара `-x - nums[j]` там есть, тройка собрана. Каждая тройка находится, когда `j` доходит до "
                   "её последнего элемента. Дубликаты по-прежнему убираем множеством отсортированных кортежей."),
             time="O(n^2)", space="O(n + answer)", code=[three_sum_hash]),
        dict(name=("Sort + two pointers", "Сортировка и два указателя"),
             text=("Sort the array. For each first number `nums[i]` put `lo` right after it and `hi` at the end. "
                   "If the sum is too small, move `lo` up (we need something bigger); if too big, move `hi` down; "
                   "if zero, record it and move both.\n\n"
                   "Duplicates: equal numbers are neighbours after sorting, so just skip them - an `i` equal to the "
                   "previous `i`, and a `lo` equal to the previous `lo` after a hit. Once `nums[i] > 0` no triple "
                   "can sum to 0, so we stop. No set needed.",
                   "Сортируем массив. Для каждого первого числа `nums[i]` ставим `lo` сразу после него, а `hi` в "
                   "конец. Сумма мала - двигаем `lo` вправо (нужно побольше); велика - двигаем `hi` влево; "
                   "равна нулю - записываем тройку и двигаем оба.\n\n"
                   "Дубликаты: после сортировки равные числа стоят рядом, их просто пропускаем - `i`, равный "
                   "предыдущему, и `lo`, равный предыдущему после найденной тройки. Когда `nums[i] > 0`, нулевую "
                   "сумму уже не получить, и мы выходим. Множество не нужно."),
             time="O(n^2)", space="O(n)", code=[three_sum]),
    ],
    hints=[
        ("Fix one number. What smaller problem do you get for the rest?",
         "Зафиксируйте одно число. Какая задача поменьше остаётся для остальных?"),
        ("Two Sum on a sorted array can be solved without a hash table. How, using two indices?",
         "Two Sum на отсортированном массиве решается без хеш-таблицы. Как это сделать двумя индексами?"),
        ("How do you avoid duplicate triplets without a set? What does sorting do to equal numbers?",
         "Как избежать одинаковых троек без множества? Что сортировка делает с равными числами?"),
    ],
    edge=[
        ("`[0,0,0,0]` must give exactly one triplet `[0,0,0]`, not four.",
         "`[0,0,0,0]` должен дать ровно одну тройку `[0,0,0]`, а не четыре."),
        ("Fewer than 3 elements, or all numbers positive / all negative: the answer is empty.",
         "Меньше трёх элементов, либо все числа положительные / все отрицательные: ответ пустой."),
        ("Skip duplicates after recording a hit, not before: `[-2,0,0,2,2]` must give `[-2,0,2]` once.",
         "Дубликаты пропускаем после найденной тройки, а не до неё: `[-2,0,0,2,2]` даёт `[-2,0,2]` один раз."),
    ],
)


def test():
    def norm(res):
        return sorted(tuple(sorted(t)) for t in res)

    funcs = (three_sum_brute, three_sum_hash, three_sum)
    for f in funcs:
        assert norm(f([-1, 0, 1, 2, -1, -4])) == [(-1, -1, 2), (-1, 0, 1)]
        assert norm(f([0, 0, 0, 0])) == [(0, 0, 0)]
        assert norm(f([1, 2, -2, -1])) == []
        assert norm(f([0, 1, 1])) == []
        assert norm(f([-2, 0, 0, 2, 2])) == [(-2, 0, 2)]
        assert norm(f([])) == []
    state = [7]

    def rnd(n):
        state[0] = (state[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return (state[0] >> 8) % n

    for _ in range(3000):
        nums = [rnd(11) - 5 for _ in range(rnd(10))]
        keep = list(nums)
        want = norm(three_sum_brute(nums))
        for f in funcs[1:]:
            got = f(nums)
            assert len(got) == len(set(map(tuple, got))), (f.__name__, nums)
            assert norm(got) == want, (f.__name__, nums)
        assert nums == keep
