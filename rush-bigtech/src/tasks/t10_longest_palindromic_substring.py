"""Longest Palindromic Substring."""

from figs import *


def longest_pal_brute(s):
    best = ""
    for i in range(len(s)):
        for j in range(i, len(s)):
            t = s[i:j + 1]
            if len(t) > len(best) and t == t[::-1]:
                best = t
    return best


def longest_pal(s):
    start, end = 0, 0  # inclusive bounds of the best palindrome so far
    for c in range(len(s)):
        for l, r in ((c, c), (c, c + 1)):  # odd and even centers
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1
                r += 1
            if r - l - 1 > end - start + 1:
                start, end = l + 1, r - 1
    return s[start:end + 1]


def longest_pal_manacher(s):
    t = "#" + "#".join(s) + "#"
    n = len(t)
    p = [0] * n  # p[i] = palindrome radius around t[i] = its length in s
    c = r = 0    # center and right edge of the rightmost palindrome
    for i in range(n):
        if i < r:
            p[i] = min(r - i, p[2 * c - i])
        while i - p[i] - 1 >= 0 and i + p[i] + 1 < n and t[i - p[i] - 1] == t[i + p[i] + 1]:
            p[i] += 1
        if i + p[i] > r:
            c, r = i, i + p[i]
    best = max(range(n), key=lambda i: p[i])  # first maximum = leftmost
    start = (best - p[best]) // 2
    return s[start:start + p[best]]


TASK = dict(
    level="Medium",
    topics=["Strings", "Dynamic programming", "Two pointers"],
    title=("Longest Palindromic Substring", "Самая длинная палиндромная подстрока"),
    statement=(
        "Given a string `s`, find its longest substring that reads the same from left to right and "
        "from right to left (a palindrome). A substring is a contiguous piece of `s`, not a "
        "subsequence. If several palindromes share the maximal length, return the leftmost one.",
        "Дана строка `s`. Найдите в ней самую длинную подстроку, которая читается одинаково слева "
        "направо и справа налево (палиндром). Подстрока - это непрерывный кусок `s`, а не "
        "подпоследовательность. Если несколько палиндромов имеют максимальную длину, верните самый левый.",
    ),
    examples="""\
longest_pal("babad")         -> "bab"     ("aba" is as long, but "bab" is further left)
longest_pal("cbbd")          -> "bb"
longest_pal("forgeeksskeegfor") -> "geeksskeeg"
longest_pal("abacdfgdcaba")  -> "aba"
longest_pal("a")             -> "a"
""",
    figures=[
        dict(svg=array(list("babad"), marks={0: "g", 1: "k", 2: "g"}, above={0: "l", 2: "r"}, below={1: "center"}),
             caption=("Center `i = 1` in \"babad\": `s[0] == s[2]` (\"b\" = \"b\"), so the palindrome grows to \"bab\"; the next step would go out of the string.",
                      "Центр `i = 1` в \"babad\": `s[0] == s[2]` (\"b\" = \"b\"), поэтому палиндром вырастает до \"bab\"; следующий шаг уже выйдет за границу строки."),
             after=2),
    ],
    clarify=[
        ("Substring or subsequence? Substring - contiguous characters.",
         "Подстрока или подпоследовательность? Подстрока - символы идут подряд."),
        ("Is the comparison case-sensitive, and are there spaces or punctuation to skip? "
         "Case-sensitive, every character counts as is.",
         "Регистр важен? Пробелы и знаки препинания пропускать? Регистр важен, каждый символ считается как есть."),
        ("Can the string be empty, and how long can it get? At least 1 character, up to about 1000; "
         "an O(n^2) answer is expected, O(n) is a bonus.",
         "Строка может быть пустой, и какой длины она бывает? Минимум 1 символ, максимум порядка 1000; "
         "ждём O(n^2), а O(n) - приятный бонус."),
        ("Which one to return on a tie? The leftmost.",
         "Что возвращать при равенстве длин? Самый левый."),
    ],
    solutions=[
        dict(name=("Brute force: check every substring", "Перебор: проверяем каждую подстроку"),
             text=("There are O(n^2) substrings, and checking whether one is a palindrome costs O(n). "
                   "Take every `(i, j)`, test it, remember the longest. Slow, but it is the reference we "
                   "can trust.",
                   "Подстрок O(n^2), а проверка палиндромности каждой стоит O(n). Перебираем все пары "
                   "`(i, j)`, проверяем и запоминаем самую длинную. Медленно, зато это эталон, которому "
                   "можно верить."),
             time="O(n^3)", space="O(n)", code=[longest_pal_brute]),
        dict(name=("Expand around the center", "Раскрываем от центра"),
             text=("A palindrome is a mirror around its center. So instead of guessing the borders, guess "
                   "the center and grow outwards while the two characters match. Centers are the `n` "
                   "letters (odd length) and the `n - 1` gaps between letters (even length), "
                   "about `2n` in total. Each expansion costs O(n) at most, no extra memory.",
                   "Палиндром - это зеркало вокруг центра. Поэтому вместо того, чтобы угадывать границы, "
                   "угадываем центр и расширяемся в обе стороны, пока символы совпадают. Центров всего "
                   "около `2n`: `n` букв (нечётная длина) и `n - 1` промежутков между буквами "
                   "(чётная длина). Каждое расширение стоит O(n) в худшем случае, дополнительной памяти не нужно."),
             time="O(n^2)", space="O(1)", code=[longest_pal]),
        dict(name=("Manacher's algorithm", "Алгоритм Манакера"),
             text=("First, put `#` between all letters so every palindrome becomes odd-length and we "
                   "need one kind of center only. Keep `p[i]`, the radius around `i`, and the palindrome "
                   "that reaches furthest to the right (center `c`, edge `r`). "
                   "If `i` lies inside it, its mirror `2c - i` has already been computed, and "
                   "`p[i]` can start from `min(r - i, p[mirror])` instead of 0. "
                   "Each expansion pushes `r` to the right and `r` never goes back, so the total is O(n). "
                   "It is rarely required in interviews, but it is nice to know it exists.",
                   "Сначала вставляем `#` между всеми буквами - так любой палиндром становится нечётной "
                   "длины, и нужен только один вид центра. Для каждой позиции `i` храним радиус `p[i]` и "
                   "помним палиндром, который дальше всех уходит вправо (центр `c`, правая граница `r`). "
                   "Если `i` лежит внутри него, то для зеркальной позиции `2c - i` ответ уже посчитан, "
                   "и `p[i]` можно начинать не с нуля, а с `min(r - i, p[зеркало])`. "
                   "Каждое расширение двигает `r` вправо, назад `r` не возвращается, поэтому всего O(n). "
                   "На собеседованиях это требуют редко, но знать, что такой алгоритм есть, полезно."),
             time="O(n)", space="O(n)", code=[longest_pal_manacher]),
    ],
    hints=[
        ("A palindrome is symmetric. What single position determines it?",
         "Палиндром симметричен. Какая одна позиция однозначно его задаёт?"),
        ("How many possible centers are there? Don't forget palindromes of even length like `abba`.",
         "Сколько вообще может быть центров? Не забудьте палиндромы чётной длины вроде `abba`."),
        ("If `s[l] == s[r]` for a center, what do you check next, and when do you stop?",
         "Если для центра `s[l] == s[r]`, что проверяем дальше и когда останавливаемся?"),
    ],
    edge=[
        ("Even-length palindromes (`cbbd`) have no central letter - the expand-from-one-point version misses them.",
         "У палиндромов чётной длины (`cbbd`) нет центральной буквы - если расширяться только от одной "
         "буквы, их пропустите."),
        ("The whole string is a palindrome, or all characters are different (answer: the first letter).",
         "Вся строка - палиндром, либо все символы разные (ответ - первая буква)."),
        ("A long run of one letter, like `aaaa...a`: every center expands to the border - the O(n^2) worst case.",
         "Длинная серия одной буквы `aaaa...a`: каждый центр расширяется до края - худший случай для O(n^2)."),
    ],
)


def test():
    import itertools
    assert longest_pal_brute("babad") == "bab"
    for f in (longest_pal_brute, longest_pal, longest_pal_manacher):
        assert f("babad") == "bab"
        assert f("cbbd") == "bb"
        assert f("a") == "a"
        assert f("abacdfgdcaba") == "aba"
        assert f("forgeeksskeegfor") == "geeksskeeg"
    for alpha, top in (("ab", 11), ("abc", 7)):
        for n in range(0, top):
            for tup in itertools.product(alpha, repeat=n):
                s = "".join(tup)
                want = longest_pal_brute(s)
                assert longest_pal(s) == want, s
                assert longest_pal_manacher(s) == want, s
    import random
    rnd = random.Random(10)
    for _ in range(300):
        s = "".join(rnd.choice("abc") for _ in range(rnd.randint(1, 40)))
        want = longest_pal_brute(s)
        assert longest_pal(s) == want, s
        assert longest_pal_manacher(s) == want, s
