from figs import *


def max_area_brute(h):
    best = 0
    for i in range(len(h)):
        for j in range(i + 1, len(h)):
            best = max(best, min(h[i], h[j]) * (j - i))
    return best


def max_area(h):
    l, r, best = 0, len(h) - 1, 0
    while l < r:
        best = max(best, min(h[l], h[r]) * (r - l))
        if h[l] < h[r]:
            l += 1
        else:
            r -= 1
    return best


TASK = dict(
    level="Medium",
    topics=["Two pointers", "Greedy", "Arrays"],
    title=("Container With Most Water", "Контейнер с наибольшим количеством воды"),
    statement=(
        "An array `h` describes `n` thin vertical walls standing on a line: wall `i` is at position `i` and has "
        "height `h[i]`. Pick any two walls and imagine a container between them. Its width is the distance between "
        "the walls and its water level is limited by the shorter wall, so it holds "
        "`min(h[i], h[j]) * (j - i)` units of water.\n\n"
        "Return the largest amount of water any container can hold. The walls cannot be tilted, and walls in "
        "between do not matter.",
        "Массив `h` описывает `n` тонких вертикальных стенок на одной линии: стенка `i` стоит в точке `i` и "
        "имеет высоту `h[i]`. Выберите любые две стенки - между ними получится ёмкость. Её ширина равна расстоянию "
        "между стенками, а уровень воды ограничен более низкой стенкой, поэтому вмещается "
        "`min(h[i], h[j]) * (j - i)` воды.\n\n"
        "Верните наибольший объём, который может вместить такая ёмкость. Стенки нельзя наклонять, а стенки "
        "между выбранными никак не влияют.",
    ),
    examples="""\
max_area([1, 8, 6, 2, 5, 4, 8, 3, 7]) -> 49    (walls at 1 and 8: min(8, 7) * 7)
max_area([1, 1])                      -> 1
max_area([4, 3, 2, 1, 4])             -> 16    (the two walls of height 4, width 4)
max_area([1, 2, 1])                   -> 2     (walls at 0 and 2: min(1, 1) * 2)""",
    figures=[
        dict(svg=bars([1, 8, 6, 2, 5, 4, 8, 3, 7], water=[0, 0] + [max(0, 7 - v) for v in [6, 2, 5, 4, 8, 3]] + [0, 0],
                      marks={1: "k", 8: "k"}, above={1: "l", 8: "r"}),
             caption=("The best container for the first example: walls 1 and 8, width 7, level min(8, 7) = 7, area 49.",
                      "Лучшая ёмкость для первого примера: стенки 1 и 8, ширина 7, уровень min(8, 7) = 7, объём 49."),
             after="question"),
        dict(svg=bars([1, 8, 6, 2, 5, 4, 8, 3, 7], marks={0: "g", 8: "g"}, above={0: "l", 8: "r"}),
             caption=("Two pointers start at the ends. The left wall (1) is shorter, so `l` moves right.",
                      "Два указателя стартуют с краёв. Левая стенка (1) ниже, поэтому `l` сдвигается вправо."),
             after=2),
    ],
    clarify=[
        ("Is it the same as Trapping Rain Water? No - here you pick just two walls and the walls between them are "
         "ignored.",
         "Это то же самое, что Trapping Rain Water? Нет - здесь выбираются только две стенки, а те, что между "
         "ними, не учитываются."),
        ("How many walls are there? At least two.",
         "Сколько стенок? Минимум две."),
        ("Can heights be zero? Yes, heights are non-negative integers.",
         "Высота может быть нулевой? Да, высоты - неотрицательные целые числа."),
        ("Do I return the walls or the area? Only the area.",
         "Нужно вернуть сами стенки или объём? Только объём."),
    ],
    solutions=[
        dict(name=("Brute force: every pair", "В лоб: перебрать все пары"),
             text=("Try every pair of walls, compute `min(h[i], h[j]) * (j - i)` and keep the maximum. "
                   "It is obviously correct, but with `n` walls there are about `n^2 / 2` pairs.",
                   "Перебираем все пары стенок, считаем `min(h[i], h[j]) * (j - i)` и храним максимум. Решение "
                   "очевидно верное, но пар у `n` стенок порядка `n^2 / 2`."),
             time="O(n^2)", space="O(1)", code=[max_area_brute]),
        dict(name=("Two pointers from the ends", "Два указателя с краёв"),
             text=("Start with the widest container: walls `0` and `n - 1`. Then move the pointer of the "
                   "shorter wall inward and repeat, remembering the best area.\n\n"
                   "Why is it safe? Take the current pair. Its area is limited by the shorter wall. Any other pair "
                   "that keeps this shorter wall is narrower, and its height is still at most the height of this "
                   "wall - so it cannot be better. That means the shorter wall is useless from now on, and we can "
                   "throw it away. Each step discards one wall, so we do `n - 1` steps.",
                   "Начинаем с самой широкой ёмкости: стенки `0` и `n - 1`. Дальше сдвигаем указатель у "
                   "более низкой стенки внутрь и повторяем, запоминая лучший объём.\n\n"
                   "Почему так можно? Возьмём текущую пару. Её объём ограничен низкой стенкой. Любая другая пара с "
                   "этой же низкой стенкой уже уже, а высота всё равно не больше высоты этой стенки - значит, "
                   "лучше она быть не может. Получается, низкая стенка нам больше не нужна, и её можно выкинуть. "
                   "На каждом шаге выбрасывается одна стенка, поэтому шагов `n - 1`."),
             time="O(n)", space="O(1)", code=[max_area]),
    ],
    hints=[
        ("Which container is the widest? What do you lose if you make it narrower?",
         "Какая ёмкость самая широкая? Что вы теряете, когда делаете её уже?"),
        ("When you shrink the width, the only way to get more water is a taller limiting wall. "
         "Which wall decides the height?",
         "Когда ширина уменьшается, больше воды можно получить, только если вырастет высота. "
         "Какая из двух стенок эту высоту определяет?"),
        ("If you move the taller wall instead, can the area ever improve?",
         "Если сдвинуть высокую стенку, может ли объём вырасти?"),
    ],
    edge=[
        ("Two walls: the answer is just `min(h[0], h[1])`, the width is 1.",
         "Две стенки: ответ просто `min(h[0], h[1])`, ширина равна 1."),
        ("Zeros and all-equal heights: with `[0, 0, 0]` the answer is `0`; with equal heights the answer is the "
         "height times `n - 1`.",
         "Нули и одинаковые высоты: для `[0, 0, 0]` ответ `0`; при равных высотах ответ - высота, умноженная на "
         "`n - 1`."),
        ("When `h[l] == h[r]` it does not matter which pointer moves - either wall is useless.",
         "Если `h[l] == h[r]`, неважно, какой указатель двигать - любая из стенок уже бесполезна."),
    ],
)


def test():
    assert max_area([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
    assert max_area([1, 1]) == 1
    assert max_area([4, 3, 2, 1, 4]) == 16
    assert max_area([1, 2, 1]) == 2
    assert max_area([0, 0, 0]) == 0
    seed = 12345

    def rnd(m):
        nonlocal seed
        seed = (seed * 1103515245 + 12345) % (1 << 31)
        return seed % m

    for _ in range(3000):
        h = [rnd(12) for _ in range(2 + rnd(12))]
        assert max_area(h) == max_area_brute(h), h
    for n in range(2, 7):  # exhaustive tiny cases
        for code in range(4 ** n):
            h = [(code >> (2 * i)) & 3 for i in range(n)]
            assert max_area(h) == max_area_brute(h), h
