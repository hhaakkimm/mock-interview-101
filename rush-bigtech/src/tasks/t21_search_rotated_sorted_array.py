"""Search in Rotated Sorted Array."""

from figs import *


def _rot_fig():
    nums, cell, top = [4, 5, 6, 7, 0, 1, 2], 40, 34
    ptr = {0: "lo", 3: "mid", 6: "hi"}
    out = []
    for i, v in enumerate(nums):
        x = 2 + i * cell
        out.append(rect(x, top, cell, cell, "g" if i < 4 else "d"))
        out.append(text(x + cell / 2, top + cell / 2, v, 14))
        out.append(text(x + cell / 2, top + cell + 12, i, 11, fill="#555"))
    for i, s in ptr.items():
        cx = 2 + i * cell + cell / 2
        out.append(text(cx, 8, s, 13, bold=True))
        out.append(line(cx, 17, cx, top - 2, arrow=True))
    xp = 2 + 4 * cell
    out.append(line(xp, top - 6, xp, top + cell + 38, dash=True, sw=1.6))
    out.append(text(xp, top + cell + 52, "pivot", 12, italic=True))
    out.append(text(2 + 2 * cell, top + cell + 28, "sorted", 12, italic=True))
    out.append(text(2 + 5.5 * cell, top + cell + 28, "sorted", 12, italic=True))
    return svg(7 * cell + 4, top + cell + 62, *out)


def search_linear(nums, target):
    for i, x in enumerate(nums):
        if x == target:
            return i
    return -1


def find_min_index(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]:
            lo = mid + 1
        else:
            hi = mid
    return lo


def search_two_pass(nums, target):
    n = len(nums)
    if n == 0:
        return -1
    shift = find_min_index(nums)
    lo, hi = 0, n - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        real = (mid + shift) % n
        if nums[real] == target:
            return real
        if nums[real] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:  # left half is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:  # right half is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1


TASK = dict(
    level="Medium",
    topics=["Binary search"],
    title=("Search in Rotated Sorted Array", "Поиск в повёрнутом отсортированном массиве"),
    statement=(
        "A sorted array of distinct integers was cut at some unknown position and the two parts were swapped: "
        "`[0,1,2,4,5,6,7]` may become `[4,5,6,7,0,1,2]`. You get such an array and a `target`.\n\n"
        "Return the index of `target`, or `-1` if it is not there. Your solution must run in O(log n).",
        "Отсортированный массив из различных целых чисел разрезали в неизвестном месте и поменяли части "
        "местами: `[0,1,2,4,5,6,7]` может превратиться в `[4,5,6,7,0,1,2]`. Вам дают такой массив и число "
        "`target`.\n\n"
        "Верните индекс `target` или `-1`, если его нет. Решение должно работать за O(log n).",
    ),
    examples="""\
search([4,5,6,7,0,1,2], 0)  -> 4
search([4,5,6,7,0,1,2], 3)  -> -1
search([3,1], 1)            -> 1
search([1,2,3], 3)          -> 2     (rotation by 0 is possible)
search([1], 0)              -> -1""",
    figures=[
        dict(svg=_rot_fig(),
             caption=("`[4,5,6,7,0,1,2]` breaks between 7 and 0: both parts are sorted. For `target = 0` the first "
                      "step has `nums[lo] <= nums[mid]`, so the left half is sorted, and 0 is not in `[4, 7]`: "
                      "go right.",
                      "`[4,5,6,7,0,1,2]` ломается между 7 и 0, и обе части отсортированы. Для `target = 0` на первом "
                      "шаге `nums[lo] <= nums[mid]`, значит, левая половина отсортирована, а 0 в `[4, 7]` нет: "
                      "идём вправо."),
             after=3),
    ],
    clarify=[
        ("Are all values distinct? Yes. (With duplicates the worst case degrades to O(n).)",
         "Все значения различны? Да. (С дубликатами худший случай превращается в O(n).)"),
        ("Can the array be not rotated at all? Yes, a rotation by 0 is allowed.",
         "Может ли массив быть вообще не повёрнут? Да, поворот на 0 допустим."),
        ("Do we know the rotation amount? No, it is unknown and not given.",
         "Известна ли величина поворота? Нет, она неизвестна и не передаётся."),
        ("Can the array be empty? Handle it gracefully and return `-1`.",
         "Может ли массив быть пустым? Обработайте и верните `-1`."),
    ],
    solutions=[
        dict(name=("Linear scan", "Линейный проход"),
             text=("Check every element. It is correct and trivial, and a good thing to say first, "
                   "but it ignores that the array is almost sorted, and we were asked for O(log n).",
                   "Проверяем каждый элемент. Это верно и тривиально, и с этого полезно начать, "
                   "но так мы не используем, что массив почти отсортирован, а нужно O(log n)."),
             time="O(n)", space="O(1)", code=[search_linear]),
        dict(name=("Find the pivot, then binary search", "Находим точку разворота, потом бинарный поиск"),
             text=("The smallest element marks where the rotation happened. Find its index by binary search: "
                   "if `nums[mid] > nums[hi]`, the minimum is to the right of `mid`; otherwise it is at `mid` or "
                   "to the left. Knowing the shift, run an ordinary binary search on the virtual sorted array "
                   "where position `mid` maps to `(mid + shift) % n`.",
                   "Самый маленький элемент показывает, где произошёл поворот. Находим его индекс бинарным "
                   "поиском: если `nums[mid] > nums[hi]`, минимум правее `mid`; иначе он в `mid` или левее. "
                   "Зная сдвиг, делаем обычный бинарный поиск по \"виртуальному\" отсортированному массиву, где "
                   "позиция `mid` соответствует `(mid + shift) % n`."),
             time="O(log n)", space="O(1)", code=[find_min_index, search_two_pass]),
        dict(name=("One pass: modified binary search", "Один проход: бинарный поиск с поправкой"),
             text=("Look at `mid`. The rotation break cannot be in both halves at once, so at least one of "
                   "`[lo..mid]` and `[mid..hi]` is sorted. Detect it with `nums[lo] <= nums[mid]` "
                   "(then the left half is sorted). Now check whether `target` lies within the sorted half's range: "
                   "if yes, go into that half; if no, it can only be in the other one. Each step still halves the "
                   "search range.",
                   "Смотрим на `mid`. Излом не может быть сразу в обеих половинах, значит, хотя бы одна из "
                   "`[lo..mid]` и `[mid..hi]` отсортирована. Определяем её условием `nums[lo] <= nums[mid]` "
                   "(тогда отсортирована левая). Теперь проверяем, попадает ли `target` в диапазон отсортированной "
                   "половины: да - идём в неё, нет - он может быть только в другой. Область поиска по-прежнему "
                   "сокращается вдвое на каждом шаге."),
             time="O(log n)", space="O(1)", code=[search]),
    ],
    hints=[
        ("Pick `mid` and compare it with the ends. Is one of the two halves always in perfect order?",
         "Возьмите `mid` и сравните его с краями. Всегда ли одна из двух половин идёт в идеальном порядке?"),
        ("If you know which half is sorted, how can you tell whether `target` is inside it?",
         "Если вы знаете, какая половина отсортирована, как понять, лежит ли в ней `target`?"),
        ("Alternatively: what single position tells you how the array was rotated, and can you find it in O(log n)?",
         "Или иначе: какая одна позиция показывает, как повёрнут массив, и можно ли найти её за O(log n)?"),
    ],
    edge=[
        ("Use `<=` in `nums[lo] <= nums[mid]`: when `lo == mid` (one or two elements left) the left half is a "
         "single sorted element. With `<` `[3,1]` breaks.",
         "В `nums[lo] <= nums[mid]` нужен именно `<=`: при `lo == mid` (остался один-два элемента) левая "
         "половина - один отсортированный элемент. С `<` ломается `[3,1]`."),
        ("Not rotated (`[1,2,3]`), rotated by 1 or by `n - 1`.",
         "Массив не повёрнут (`[1,2,3]`), повёрнут на 1 или на `n - 1`."),
        ("Target smaller than the minimum or larger than the maximum; single-element array; empty array.",
         "`target` меньше минимума или больше максимума; массив из одного элемента; пустой массив."),
    ],
)


def test():
    funcs = (search_linear, search_two_pass, search)
    for f in funcs:
        assert f([4, 5, 6, 7, 0, 1, 2], 0) == 4
        assert f([4, 5, 6, 7, 0, 1, 2], 3) == -1
        assert f([3, 1], 1) == 1
        assert f([1, 2, 3], 3) == 2
        assert f([1], 0) == -1
        assert f([], 5) == -1
    for n in range(1, 12):
        for offset in (-4, 0):
            base = [3 * i + offset for i in range(n)]
            for r in range(n):
                nums = base[r:] + base[:r]
                for target in range(offset - 3, 3 * n + 3):
                    want = nums.index(target) if target in nums else -1
                    for f in funcs:
                        assert f(nums, target) == want, (f.__name__, nums, target)
