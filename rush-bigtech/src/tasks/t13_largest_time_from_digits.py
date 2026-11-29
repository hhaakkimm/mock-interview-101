"""Largest Time for Given Digits."""

from figs import *


def largest_time_brute(digits):
    def permutations(items):
        if len(items) <= 1:
            return [items]
        out = []
        for i in range(len(items)):
            for rest in permutations(items[:i] + items[i + 1:]):
                out.append([items[i]] + rest)
        return out

    best = -1
    for a, b, c, d in permutations(list(digits)):
        hours, minutes = a * 10 + b, c * 10 + d
        if hours < 24 and minutes < 60:
            best = max(best, hours * 60 + minutes)
    if best < 0:
        return ""
    return "%02d:%02d" % (best // 60, best % 60)


def largest_time(digits):
    def build(pool, prefix):
        pos = len(prefix)
        if pos == 4:
            return prefix
        limit = (2, 3 if prefix[:1] == [2] else 9, 5, 9)[pos]
        for i, d in enumerate(pool):  # pool is sorted, biggest first
            if d > limit or (i and pool[i - 1] == d):
                continue
            found = build(pool[:i] + pool[i + 1:], prefix + [d])
            if found:
                return found
        return None

    res = build(sorted(digits, reverse=True), [])
    return "" if res is None else "%d%d:%d%d" % tuple(res)


def _clock_fig():
    d = [1, 2, 3, 4]
    assert largest_time(d) == "23:41"
    lim = ["<= 2", "<= 3 after 2", "<= 5", "<= 9"]
    out = [text(150, 10, "digits left: 4 3 2 1 (biggest first)", 12, italic=True)]
    for i, v in enumerate([2, 3, 4, 1]):
        x = 20 + i * 70 + (20 if i > 1 else 0)
        out.append(rect(x, 28, 56, 56, "g", rx=4))
        out.append(text(x + 28, 56, v, 26, bold=True))
        out.append(text(x + 28, 100, lim[i], 11, italic=True))
    out.append(text(20 + 2 * 70 + 8, 54, ":", 30, bold=True))
    return svg(330, 114, *out)


TASK = dict(
    level="Medium",
    topics=["Permutations", "Combinatorics", "Brute force"],
    title=("Largest Time from Four Digits", "Самое позднее время из четырёх цифр"),
    statement=(
        "You are given exactly four digits. Use each of them exactly once to build a time in 24-hour "
        "format `HH:MM`, and make it as late as possible. Valid times run from `00:00` to `23:59`.\n\n"
        "Return the time as a string `\"HH:MM\"`, or an empty string if no valid time can be built.",
        "Даны ровно четыре цифры. Используйте каждую ровно один раз, чтобы собрать время в 24-часовом "
        "формате `ЧЧ:ММ`, причём как можно более позднее. Допустимые значения - от `00:00` до `23:59`.\n\n"
        "Верните время строкой `\"HH:MM\"` или пустую строку, если собрать корректное время нельзя.",
    ),
    examples="""\
largest_time([1, 2, 3, 4])  -> "23:41"
largest_time([5, 5, 5, 5])  -> ""
largest_time([0, 0, 0, 0])  -> "00:00"
largest_time([2, 0, 6, 6])  -> "06:26"
""",
    figures=[
        dict(svg=_clock_fig(),
             caption=("Digit by digit for `[1, 2, 3, 4]`: take the biggest digit that fits each slot: 2, then 3 (allowed because the hour starts with 2), 4, 1.",
                      "По цифрам для `[1, 2, 3, 4]`: в каждый разряд берём самую большую подходящую цифру: 2, потом 3 (можно, раз час начинается с 2), 4, 1."),
             after=2),
    ],
    clarify=[
        ("Exactly four digits, each from 0 to 9, and repeats allowed? Yes.",
         "Всегда ровно четыре цифры от 0 до 9, и повторы допустимы? Да."),
        ("Is `24:00` a valid time? No, the last valid minute of the day is `23:59`.",
         "`24:00` считается корректным временем? Нет, последняя минута суток - `23:59`."),
        ("Must every digit be used? Yes, each exactly once.",
         "Нужно использовать все цифры? Да, каждую ровно один раз."),
        ("Output format? Always `HH:MM` with leading zeros, or an empty string.",
         "Формат ответа? Всегда `HH:MM` с ведущими нулями или пустая строка."),
    ],
    solutions=[
        dict(name=("Try all 24 permutations", "Перебираем все 24 перестановки"),
             text=("Four digits can be ordered in `4! = 4 * 3 * 2 * 1 = 24` ways: 4 choices for the first "
                   "slot, 3 for the second, and so on. That is tiny, so we can simply generate all of "
                   "them, keep those with hours below 24 and minutes below 60, and pick the maximum. "
                   "To compare times, turn them into minutes since midnight. The permutations are written "
                   "by hand with a small recursion: pick one item for the front, permute the rest.\n\n"
                   "Since the input size is fixed, this is O(1). Duplicate digits just produce repeated "
                   "permutations, which is harmless.",
                   "Четыре цифры можно расставить `4! = 4 * 3 * 2 * 1 = 24` способами: 4 варианта для "
                   "первого места, 3 для второго и так далее. Это мало, так что можно спокойно "
                   "сгенерировать все, оставить те, где часы меньше 24 и минуты меньше 60, и взять "
                   "максимум. Чтобы сравнивать время, переводим его в минуты от полуночи. "
                   "Перестановки пишем руками небольшой рекурсией: выбираем одну цифру на первое место, "
                   "остальные переставляем.\n\n"
                   "Размер входа фиксирован, поэтому это O(1). Одинаковые цифры дадут повторяющиеся "
                   "перестановки - это не мешает."),
             time="O(4! * 4) = O(1)", space="O(4!) = O(1)", code=[largest_time_brute]),
        dict(name=("Digit by digit with backtracking", "По цифрам, с откатом"),
             text=("A later time is always the lexicographically larger digit string (for valid times). "
                   "So fill the four slots left to right, each time trying the biggest remaining digit "
                   "that is allowed: first digit at most 2, second at most 3 if the first is 2 "
                   "(otherwise at most 9), third at most 5, fourth at most 9. If a slot has no suitable "
                   "digit, go back and try the next smaller digit one step earlier. "
                   "The first complete answer is the largest one. "
                   "In the worst case this still visits at most 24 branches, but usually it prunes a lot "
                   "and it generalises: no permutations list and no time arithmetic.",
                   "Для корректных времён более позднее время - это лексикографически большая строка из "
                   "цифр. Поэтому заполняем четыре места слева направо и каждый раз пробуем самую большую "
                   "из оставшихся цифр, которая допустима: первая не больше 2, вторая не больше 3, если "
                   "первая 2 (иначе не больше 9), третья не больше 5, четвёртая не больше 9. "
                   "Если для места не нашлось подходящей цифры - возвращаемся на шаг назад и пробуем "
                   "следующую по величине. Первый собранный до конца вариант и будет самым большим. "
                   "В худшем случае веток всё равно не больше 24, но обычно мы отсекаем почти всё, "
                   "и обходимся без списка перестановок и арифметики со временем."),
             time="O(1) (at most 24 leaves)", space="O(1)", code=[largest_time]),
    ],
    hints=[
        ("How many different orderings of four digits exist? Is that number small enough to try them all?",
         "Сколько существует способов расставить четыре цифры? Достаточно ли это мало, чтобы перебрать все?"),
        ("How do you compare two times quickly? Think of minutes since midnight.",
         "Как быстро сравнить два времени? Подумайте про «минуты от полуночи»."),
        ("Which digits can stand in the first position? What does that say about the greedy order?",
         "Какие цифры могут стоять на первом месте? Что это говорит о жадном порядке выбора?"),
        ("If the greedy choice leads to a dead end, what do you do?",
         "Что делать, если жадный выбор привёл в тупик?"),
    ],
    edge=[
        ("No valid time: `[5, 5, 5, 5]` or `[2, 6, 6, 6]` - the empty string.",
         "Корректного времени нет: `[5, 5, 5, 5]` или `[2, 6, 6, 6]` - пустая строка."),
        ("The greedy start is a trap: `[2, 0, 6, 6]` starts with 2 but 26 is not a valid hour; "
         "the answer is `06:26`.",
         "Жадное начало - ловушка: в `[2, 0, 6, 6]` первая цифра 2, но 26 - не час; ответ `06:26`."),
        ("`[0, 0, 0, 0]` gives `00:00`; don't confuse 'zero' with 'no answer'.",
         "`[0, 0, 0, 0]` даёт `00:00`; не путайте «ноль» с «ответа нет»."),
    ],
)


def test():
    for f in (largest_time_brute, largest_time):
        assert f([1, 2, 3, 4]) == "23:41"
        assert f([5, 5, 5, 5]) == ""
        assert f([0, 0, 0, 0]) == "00:00"
        assert f([2, 0, 6, 6]) == "06:26"
    times = [(h * 60 + m, [h // 10, h % 10, m // 10, m % 10]) for h in range(24) for m in range(60)]
    for a in range(10):
        for b in range(10):
            for c in range(10):
                for d in range(10):
                    digits = sorted([a, b, c, d])
                    ok = [t for t, ds in times if sorted(ds) == digits]
                    want = "" if not ok else "%02d:%02d" % (max(ok) // 60, max(ok) % 60)
                    assert largest_time_brute([a, b, c, d]) == want, (a, b, c, d)
                    assert largest_time([a, b, c, d]) == want, (a, b, c, d)
