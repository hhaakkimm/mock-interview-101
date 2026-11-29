"""Trapping Rain Water."""

from figs import *


_H20 = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
_L20 = [max(_H20[:i + 1]) for i in range(len(_H20))]
_R20 = [max(_H20[i:]) for i in range(len(_H20))]
_W20 = [min(a, b) - h for a, b, h in zip(_L20, _R20, _H20)]


def trap_naive(h):
    total = 0
    for i in range(len(h)):
        left = max(h[j] for j in range(i + 1))
        right = max(h[j] for j in range(i, len(h)))
        total += min(left, right) - h[i]
    return total


def trap_prefix(h):
    n = len(h)
    left, right = [0] * n, [0] * n
    best = 0
    for i in range(n):
        best = max(best, h[i])
        left[i] = best
    best = 0
    for i in range(n - 1, -1, -1):
        best = max(best, h[i])
        right[i] = best
    return sum(min(l, r) - x for l, r, x in zip(left, right, h))


def trap(h):
    lo, hi = 0, len(h) - 1
    left_max = right_max = total = 0
    while lo < hi:
        if h[lo] < h[hi]:
            left_max = max(left_max, h[lo])
            total += left_max - h[lo]
            lo += 1
        else:
            right_max = max(right_max, h[hi])
            total += right_max - h[hi]
            hi -= 1
    return total


TASK = dict(
    level="Hard",
    topics=["Two pointers", "Stack", "DP", "Arrays"],
    title=("Trapping Rain Water", "Дождевая вода между столбиками"),
    statement=(
        "An elevation map is a list of non-negative integers; each number is the height of a bar of width 1. "
        "After a rain, water collects in the dips between the bars.\n\n"
        "Return how many units of water stay on the map. Water that reaches the left of the first bar or the "
        "right of the last bar runs away and is not counted.",
        "Рельеф задан списком неотрицательных целых чисел: каждое число - высота столбика шириной 1. "
        "После дождя вода собирается во впадинах между столбиками.\n\n"
        "Верните, сколько единиц воды остаётся на карте. Вода, которая дошла до края слева от первого или "
        "справа от последнего столбика, утекает и не считается.",
    ),
    examples="""\
trap([0,1,0,2,1,0,1,3,2,1,2,1])  -> 6
trap([4,2,0,3,2,5])              -> 9
trap([3,0,3])                    -> 3    (one dip of depth 3)
trap([1,2,3,4])                  -> 0    (nothing to hold water)
trap([])                         -> 0""",
    figures=[
        dict(svg=bars(_H20, water=_W20),
             caption=("The first example: the hatched cells hold water, in total %d units." % sum(_W20),
                      "Первый пример: штриховкой показана вода, всего её %d единиц." % sum(_W20)),
             after="question"),
        dict(svg=table([["i"] + list(range(12)), ["h"] + _H20, ["left"] + _L20, ["right"] + _R20,
                        ["water"] + _W20], cw=38),
             caption=("The same example in numbers: `left[i]`, `right[i]` and the water `min(left, right) - h` on each "
                      "position.",
                      "Тот же пример в числах: `left[i]`, `right[i]` и вода `min(left, right) - h` над каждой "
                      "позицией."),
             after=2),
    ],
    clarify=[
        ("Are all heights non-negative integers? Yes.",
         "Все высоты - неотрицательные целые? Да."),
        ("Does water leak over the two ends? Yes, the outer edges are open; only dips between two walls hold water.",
         "Утекает ли вода через два края? Да, края открыты; воду держат только впадины между двумя стенками."),
        ("How long can the array be? Around 2 * 10^4, so an O(n^2) solution is too slow; we want O(n).",
         "Какой длины бывает массив? Порядка 2 * 10^4, так что O(n^2) слишком медленно; нужно O(n)."),
        ("Is the answer bounded? It can be as large as `n * max_height`, which matters in languages with 32-bit ints.",
         "Ограничен ли ответ? Он может достигать `n * max_height`, это важно в языках с 32-битными int."),
    ],
    solutions=[
        dict(name=("Look at each cell separately", "Смотрим на каждую клетку отдельно"),
             text=("Take one position `i`. Water above it stands at the level of the lower of its two walls: the "
                   "tallest bar to the left and the tallest to the right (both counting `i` itself). So the cell "
                   "holds `min(left_max, right_max) - h[i]`. Add this up over all positions. "
                   "Each position rescans the array to find both maxima.",
                   "Берём одну позицию `i`. Вода над ней стоит на уровне более низкой из двух стенок: самого "
                   "высокого столбика слева и самого высокого справа (оба считаем вместе с самим `i`). Значит, "
                   "здесь помещается `min(left_max, right_max) - h[i]`. Складываем по всем позициям. "
                   "Каждая позиция заново просматривает массив, чтобы найти оба максимума."),
             time="O(n^2)", space="O(1)", code=[trap_naive]),
        dict(name=("Prefix and suffix maxima", "Префиксные и суффиксные максимумы"),
             text=("The slow part is recomputing the same maxima again and again. Precompute them once: "
                   "`left[i]` is the maximum of `h[0..i]`, `right[i]` is the maximum of `h[i..n-1]`, each filled in "
                   "one pass. Then the answer is the sum of `min(left[i], right[i]) - h[i]`.",
                   "Медленно здесь то, что одни и те же максимумы считаются снова и снова. Посчитаем их один раз: "
                   "`left[i]` - максимум на `h[0..i]`, `right[i]` - максимум на `h[i..n-1]`, оба массива "
                   "заполняются за один проход. Ответ - сумма `min(left[i], right[i]) - h[i]`."),
             time="O(n)", space="O(n)", code=[trap_prefix]),
        dict(name=("Two pointers", "Два указателя"),
             text=("We do not need both maxima exactly, only the smaller one. Walk two pointers inward and always "
                   "move the one that stands at the lower bar. Say that is the left one: the right side already "
                   "has a wall at least as tall as `h[hi]`, which is taller than `h[lo]`, so the left running "
                   "maximum alone decides the water at `lo`. Add `left_max - h[lo]` and step. "
                   "The right side is symmetric.",
                   "Оба максимума точно знать не обязательно, нужен только меньший. Двигаем два указателя "
                   "навстречу друг другу и всегда сдвигаем тот, который стоит на более низком столбике. Пусть это "
                   "левый: справа уже есть стенка не ниже `h[hi]`, а она выше `h[lo]`, поэтому воду в `lo` "
                   "определяет только левый максимум. Прибавляем `left_max - h[lo]` и шагаем. "
                   "Правая сторона устроена симметрично."),
             time="O(n)", space="O(1)", code=[trap]),
    ],
    hints=[
        ("Look at a single position. What decides how much water sits on top of it?",
         "Посмотрите на одну позицию. От чего зависит, сколько воды над ней стоит?"),
        ("You need two numbers per position: the tallest bar on each side. Can you avoid recomputing them?",
         "Для каждой позиции нужны два числа: самый высокий столбик с каждой стороны. Можно ли не считать их заново?"),
        ("Only the lower of the two walls matters. Can you move toward the lower side without knowing the other "
         "maximum exactly?",
         "Важна только более низкая из двух стенок. Можно ли двигаться со стороны более низкой, не зная второй "
         "максимум точно?"),
    ],
    edge=[
        ("Fewer than 3 bars, or heights that only go up or only go down: the answer is 0.",
         "Меньше трёх столбиков, либо высоты только растут или только убывают: ответ 0."),
        ("Zeros at the edges and a flat map: no water, no negative contributions.",
         "Нули по краям и плоская карта: воды нет, отрицательных слагаемых не бывает."),
        ("Equal heights at both pointers: either side can move, the result is the same.",
         "Одинаковая высота у обоих указателей: можно двигать любой, результат тот же."),
    ],
)


def test():
    funcs = (trap_naive, trap_prefix, trap)
    fixed = [([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1], 6), ([4, 2, 0, 3, 2, 5], 9), ([3, 0, 3], 3),
             ([1, 2, 3, 4], 0), ([], 0), ([5], 0), ([2, 0, 2], 2)]
    for f in funcs:
        for h, want in fixed:
            assert f(h) == want, (f.__name__, h)

    def reference(h):
        # fill water layer by layer
        total = 0
        for level in range(1, max(h, default=0) + 1):
            idx = [i for i, x in enumerate(h) if x >= level]
            if idx:
                total += sum(1 for i in range(idx[0], idx[-1] + 1) if h[i] < level)
        return total

    def all_arrays(n, top):
        if n == 0:
            yield []
            return
        for rest in all_arrays(n - 1, top):
            for v in range(top):
                yield rest + [v]

    for n in range(0, 7):
        for h in all_arrays(n, 4):
            want = reference(h)
            for f in funcs:
                assert f(h) == want, (f.__name__, h)
    state = [5]

    def rnd(m):
        state[0] = (state[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return (state[0] >> 8) % m

    for _ in range(1500):
        h = [rnd(12) for _ in range(rnd(25))]
        want = reference(h)
        for f in funcs:
            assert f(h) == want, (f.__name__, h)
