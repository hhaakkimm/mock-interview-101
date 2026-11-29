"""Product of Array Except Self."""

from figs import *


def product_brute(nums):
    out = []
    for i in range(len(nums)):
        p = 1
        for j, x in enumerate(nums):
            if j != i:
                p *= x
        out.append(p)
    return out


def product_division(nums):
    total, zeros = 1, 0
    for x in nums:
        if x == 0:
            zeros += 1
        else:
            total *= x
    if zeros > 1:
        return [0] * len(nums)
    if zeros == 1:
        return [total if x == 0 else 0 for x in nums]
    return [total // x for x in nums]


def product_except_self(nums):
    n = len(nums)
    out = [1] * n
    left = 1
    for i in range(n):  # out[i] = product of everything to the left of i
        out[i] = left
        left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1):  # multiply by everything to the right of i
        out[i] *= right
        right *= nums[i]
    return out


TASK = dict(
    level="Medium",
    topics=["Arrays", "Prefix / Suffix"],
    title=("Product of Array Except Self", "Произведение всех элементов, кроме текущего"),
    statement=(
        "Given an array of integers `nums`, return an array `answer` of the same length where "
        "`answer[i]` is the product of **all elements except** `nums[i]`.\n\n"
        "Do it in O(n) time and **without using division**.",
        "Дан массив целых чисел `nums`. Верните массив `answer` той же длины, в котором `answer[i]` - "
        "произведение **всех элементов, кроме** `nums[i]`.\n\n"
        "Нужно уложиться в O(n) по времени и **не использовать деление**.",
    ),
    examples="""\
product_except_self([1, 2, 3, 4])      -> [24, 12, 8, 6]
product_except_self([-1, 1, 0, -3, 3]) -> [0, 0, 9, 0, 0]
product_except_self([7])               -> [1]
""",
    figures=[
        dict(svg=table([["i", 0, 1, 2, 3], ["nums", 1, 2, 3, 4], ["prefix", 1, 1, 2, 6], ["suffix", 24, 12, 4, 1], ["answer", 24, 12, 8, 6]],
                       marks={(4, c): "g" for c in range(1, 5)}, cw=70),
             caption=("`prefix[i]` is the product of everything left of `i`, `suffix[i]` of everything right of it; the answer is their product, e.g. `prefix[2] * suffix[2] = 2 * 4 = 8`.",
                      "`prefix[i]` - произведение всего, что левее `i`, `suffix[i]` - всего, что правее; ответ - их произведение, например `prefix[2] * suffix[2] = 2 * 4 = 8`."),
             after=3),
    ],
    clarify=[
        ("Can the array contain zeros or negative numbers? Yes, both.",
         "В массиве бывают нули и отрицательные числа? Да, и те и другие."),
        ("Is division really forbidden? Yes, and O(n) time is required.",
         "Деление правда нельзя? Да, и нужно O(n) по времени."),
        ("What is the answer for a single element? `[1]` - the product of an empty set is 1.",
         "Что для массива из одного элемента? `[1]` - произведение пустого набора равно 1."),
        ("Does the output array count as extra space? No, only additional memory beyond it counts. "
         "Products fit into the integer type.",
         "Входит ли выходной массив в дополнительную память? Нет, считается только память сверх него. "
         "Произведения помещаются в целый тип."),
    ],
    solutions=[
        dict(name=("Brute force", "Перебор в лоб"),
             text=("For each `i` multiply all the other elements. Obviously correct, "
                   "but `n` products of `n - 1` numbers each is O(n^2).",
                   "Для каждого `i` перемножаем все остальные элементы. Очевидно верно, но это `n` "
                   "произведений по `n - 1` чисел, то есть O(n^2)."),
             time="O(n^2)", space="O(1)", code=[product_brute]),
        dict(name=("Total product / x (and why zeros break it)", "Общее произведение / x (и почему ломают нули)"),
             text=("The tempting idea: multiply everything once and divide by `nums[i]`. "
                   "It is O(n), but the task forbids division, and zeros ruin it: "
                   "with no zeros it works; with exactly one zero only that position gets a non-zero answer "
                   "(the product of the others); with two or more zeros every answer is 0. "
                   "Dividing by zero would simply crash. So you have to count zeros separately, "
                   "and this special-casing is a sign that the approach is fragile. "
                   "In other languages integer overflow of the total makes it worse.",
                   "Соблазнительная идея: перемножить всё один раз и делить на `nums[i]`. "
                   "Это O(n), но деление запрещено, а нули всё ломают: "
                   "если нулей нет - работает; если нуль ровно один - ненулевой ответ только в его позиции "
                   "(произведение остальных); если нулей два и больше - все ответы нули. "
                   "Деление на ноль просто уронит программу. Приходится отдельно считать нули, "
                   "и такая возня с частными случаями - признак хрупкого подхода. "
                   "В других языках к этому добавляется переполнение общего произведения."),
             time="O(n)", space="O(1)", code=[product_division]),
        dict(name=("Prefix product x suffix product", "Произведение слева x произведение справа"),
             text=("Look at it differently: the product of everything except `i` is "
                   "(product of everything to the left of `i`) times (product of everything to the right). "
                   "No division needed. First pass left to right: put the running product of the left "
                   "part into `out[i]`. Second pass right to left: multiply `out[i]` by the running "
                   "product of the right part. We reuse the output array as the prefix array, "
                   "so the extra space is O(1).",
                   "Посмотрим иначе: произведение всех, кроме `i`, - это (произведение всего слева от `i`) "
                   "умножить на (произведение всего справа). Делить не нужно. Первый проход слева направо: "
                   "кладём в `out[i]` накопленное произведение левой части. Второй проход справа налево: "
                   "умножаем `out[i]` на накопленное произведение правой части. Выходной массив "
                   "работает и как массив префиксов, поэтому дополнительной памяти O(1)."),
             time="O(n)", space="O(1) extra (output not counted)", code=[product_except_self]),
    ],
    hints=[
        ("What is `answer[i]` if you split the array at position `i`?",
         "Чем становится `answer[i]`, если разрезать массив в позиции `i`?"),
        ("Can you get 'product of everything to the left of `i`' for all `i` in one pass?",
         "Можно ли получить «произведение всего слева от `i`» для всех `i` за один проход?"),
        ("Do you need a separate array for the right products, or can you keep a single running variable?",
         "Нужен ли отдельный массив для произведений справа или хватит одной бегущей переменной?"),
    ],
    edge=[
        ("Zeros: one zero makes every other answer 0; two zeros make all answers 0. "
         "The prefix/suffix solution handles this without special cases.",
         "Нули: один нуль обнуляет все ответы, кроме своей позиции; два нуля обнуляют всё. "
         "Решение с префиксами и суффиксами обходится без особых случаев."),
        ("A single element returns `[1]`; an empty array returns `[]`.",
         "Один элемент даёт `[1]`; пустой массив - `[]`."),
        ("Negative numbers flip signs but change nothing in the logic; in a 32-bit language "
         "watch the overflow.",
         "Отрицательные числа меняют знаки, но логику не трогают; в языке с 32-битными числами "
         "следите за переполнением."),
    ],
)


def test():
    import random
    for f in (product_brute, product_division, product_except_self):
        assert f([1, 2, 3, 4]) == [24, 12, 8, 6]
        assert f([-1, 1, 0, -3, 3]) == [0, 0, 9, 0, 0]
        assert f([7]) == [1]
        assert f([]) == []
        assert f([0, 0, 3]) == [0, 0, 0]
    rnd = random.Random(15)
    for _ in range(1000):
        a = [rnd.randint(-4, 4) for _ in range(rnd.randint(0, 8))]
        want = []
        for i in range(len(a)):
            p = 1
            for j in range(len(a)):
                if j != i:
                    p *= a[j]
            want.append(p)
        assert product_brute(a) == want, a
        assert product_division(a) == want, a
        assert product_except_self(a) == want, a
