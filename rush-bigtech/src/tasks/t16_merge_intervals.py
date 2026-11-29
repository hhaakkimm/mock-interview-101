"""Merge Intervals."""

from figs import *


def merge_naive(intervals):
    res = [list(x) for x in intervals]
    changed = True
    while changed:
        changed = False
        for i in range(len(res)):
            for j in range(i + 1, len(res)):
                a, b = res[i], res[j]
                if a[0] <= b[1] and b[0] <= a[1]:
                    res[i] = [min(a[0], b[0]), max(a[1], b[1])]
                    res.pop(j)
                    changed = True
                    break
            if changed:
                break
    return sorted(res)


def merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


TASK = dict(
    level="Medium",
    topics=["Sorting", "Intervals"],
    title=("Merge Intervals", "Слияние отрезков"),
    statement=(
        "You are building a calendar view. You receive a list of meetings, each one a closed interval "
        "`[start, end]` (both ends included). Meetings that overlap, or merely touch (one ends exactly when "
        "another starts), must be shown as a single block.\n\n"
        "Return the list of merged blocks, sorted by start. The input is not sorted.",
        "Вы делаете календарь. На вход приходит список встреч, каждая - отрезок `[start, end]` "
        "(оба конца включены). Встречи, которые пересекаются или просто касаются друг друга "
        "(одна заканчивается ровно в тот момент, когда начинается другая), нужно показать одним блоком.\n\n"
        "Верните список получившихся блоков, отсортированный по началу. Входной список не отсортирован.",
    ),
    examples="""\
merge([[1,3],[8,10],[2,6],[15,18]])  -> [[1,6],[8,10],[15,18]]
merge([[1,4],[4,5]])                 -> [[1,5]]      (touching ends merge)
merge([[1,10],[2,3],[4,5]])          -> [[1,10]]     (nested intervals)
merge([])                            -> []""",
    figures=[
        dict(svg=intervals([(1, 3), (2, 6), (8, 10), (15, 18)], 0, 19, unit=24),
             caption=("The example sorted by start: `[1,3]` and `[2,6]` overlap, `[8,10]` and `[15,18]` stand alone.",
                      "Пример после сортировки по началу: `[1,3]` и `[2,6]` пересекаются, а `[8,10]` и `[15,18]` стоят отдельно."),
             after="question"),
        dict(svg=intervals([(1, 6, "[1,6]", "d"), (8, 10, "[8,10]", "d"), (15, 18, "[15,18]", "d")], 0, 19, unit=24),
             caption=("The merged result: `[1,3]` and `[2,6]` became `[1,6]`.",
                      "Результат слияния: `[1,3]` и `[2,6]` превратились в `[1,6]`."),
             after=2),
    ],
    clarify=[
        ("Do intervals that only touch, like `[1,4]` and `[4,5]`, count as overlapping? Yes, merge them.",
         "Отрезки, которые только касаются, например `[1,4]` и `[4,5]`, считаются пересекающимися? Да, их нужно слить."),
        ("Is the input sorted, and may I modify it? No, it is not sorted; better not to mutate the caller's list.",
         "Вход отсортирован? Можно ли его менять? Нет, не отсортирован; лучше не портить список вызывающего."),
        ("Is `start <= end` always true, and can an interval be a single point? Yes to both.",
         "Всегда ли `start <= end`, и бывает ли отрезок из одной точки? Да и да."),
        ("How big is the input? Up to about 10^5 intervals, so a cubic solution will not pass.",
         "Какой размер входа? Порядка 10^5 отрезков, так что кубическое решение не пройдёт."),
    ],
    solutions=[
        dict(name=("Merge any overlapping pair until none is left", "Сливаем любую пересекающуюся пару, пока такие есть"),
             text=("Work on a copy. Find any two intervals that overlap "
                   "(`a.start <= b.end and b.start <= a.end`), replace them by their union, and start over. "
                   "Stop when a full pass finds no pair. It is obviously correct because it does literally what "
                   "the statement says, but one pass costs O(n^2) and there can be up to n merges.",
                   "Работаем с копией. Ищем любые два отрезка, которые пересекаются "
                   "(`a.start <= b.end and b.start <= a.end`), заменяем их объединением и начинаем заново. "
                   "Останавливаемся, когда проход не нашёл ни одной пары. Решение очевидно верное - оно буквально "
                   "делает то, что сказано в условии, - но один проход стоит O(n^2), а слияний может быть до n."),
             time="O(n^3)", space="O(n)", code=[merge_naive]),
        dict(name=("Sort by start, then sweep", "Сортируем по началу и делаем один проход"),
             text=("Sort by start. Now an interval can only touch the block we are building right now: if its start "
                   "is `<=` the block's end, stretch the block's end with `max` (the new interval may be nested "
                   "inside, so do not just overwrite it); otherwise the block is finished and a new one begins.\n\n"
                   "Why it works: after sorting nothing later starts before the current block does, so once there "
                   "is a gap, no later interval can bridge it.",
                   "Сортируем по началу. Теперь новый отрезок может задеть только тот блок, который мы строим "
                   "прямо сейчас: если его начало `<=` конца блока, растягиваем конец через `max` (новый отрезок "
                   "может оказаться внутри, поэтому просто присвоить конец нельзя); иначе блок закончен, "
                   "и начинаем новый.\n\n"
                   "Почему это работает: после сортировки ничто из оставшегося не начинается раньше текущего блока, "
                   "поэтому если появилась щель, никакой следующий отрезок её не перекроет."),
             time="O(n log n)", space="O(n)", code=[merge]),
    ],
    hints=[
        ("In which order would it be easy to answer \"does this interval overlap what I have so far?\"",
         "В каком порядке было бы просто отвечать на вопрос \"пересекается ли этот отрезок с тем, что я уже собрал?\""),
        ("Sort by start. When extending the current block, is it enough to assign the new end?",
         "Отсортируйте по началу. Когда растягиваете блок, достаточно ли просто записать новый конец?"),
    ],
    edge=[
        ("Nested interval: `[1,10]` then `[2,3]`. Taking `max` for the end matters; assigning would shrink the block.",
         "Вложенный отрезок: `[1,10]`, затем `[2,3]`. Конец нужно брать через `max`, иначе блок сожмётся."),
        ("Touching ends (`[1,4]`, `[4,5]`) merge; a gap of 1 (`[1,4]`, `[5,6]`) does not (for real-valued time).",
         "Касание концов (`[1,4]`, `[4,5]`) сливается; зазор в единицу (`[1,4]`, `[5,6]`) - нет (время считаем вещественным)."),
        ("Empty list, single interval, identical duplicates, single-point intervals like `[3,3]`.",
         "Пустой список, один отрезок, одинаковые дубликаты, отрезки-точки вроде `[3,3]`."),
    ],
)


def lcg(seed):
    state = [seed]

    def rnd(n):
        state[0] = (state[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return (state[0] >> 8) % n
    return rnd


def reference(iv):
    pts = set()
    for s, e in iv:
        pts.update(range(2 * s, 2 * e + 1))
    runs = []
    for p in sorted(pts):
        if runs and p == runs[-1][1] + 1:
            runs[-1][1] = p
        else:
            runs.append([p, p])
    return [[a // 2, b // 2] for a, b in runs]


def test():
    assert merge([[1, 3], [8, 10], [2, 6], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
    assert merge([[1, 4], [4, 5]]) == [[1, 5]]
    assert merge([[1, 10], [2, 3], [4, 5]]) == [[1, 10]]
    assert merge([[1, 4], [5, 6]]) == [[1, 4], [5, 6]]
    assert merge([]) == []
    rnd = lcg(2024)
    for _ in range(4000):
        iv = []
        for _ in range(rnd(7)):
            s = rnd(12)
            iv.append([s, s + rnd(4)])
        keep = [x[:] for x in iv]
        want = reference(iv)
        assert merge(iv) == want, iv
        assert merge_naive(iv) == want, iv
        assert iv == keep, "input was mutated"
