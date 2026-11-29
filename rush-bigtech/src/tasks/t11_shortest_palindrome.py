"""Shortest Palindrome: prepend characters only."""

from figs import *


def shortest_pal_brute(s):
    for m in range(len(s), 0, -1):  # longest palindromic prefix s[:m]
        p = s[:m]
        if p == p[::-1]:
            return s[m:][::-1] + s
    return s


def shortest_pal(s):
    t = list(s) + [None] + list(s[::-1])  # None can never equal a character
    pi = [0] * len(t)
    for i in range(1, len(t)):
        k = pi[i - 1]
        while k and t[i] != t[k]:
            k = pi[k - 1]
        if t[i] == t[k]:
            k += 1
        pi[i] = k
    m = pi[-1]  # length of the longest palindromic prefix of s
    return s[m:][::-1] + s


TASK = dict(
    level="Hard",
    topics=["Strings", "KMP", "Hashing"],
    title=("Shortest Palindrome", "Кратчайший палиндром"),
    statement=(
        "You may add characters to a string `s`, but only at its **beginning**. "
        "Return the shortest palindrome you can get this way.\n\n"
        "For example, you cannot touch the end of the string or insert letters in the middle - "
        "only glue something in front of it.",
        "К строке `s` можно дописывать символы, но только в её **начало**. "
        "Верните самый короткий палиндром, который так можно получить.\n\n"
        "Конец строки трогать нельзя, вставлять буквы в середину тоже - "
        "разрешено только приклеить что-то спереди."),
    examples="""\
shortest_pal("aacecaaa")  -> "aaacecaaa"
shortest_pal("abcd")      -> "dcbabcd"
shortest_pal("aba")       -> "aba"
shortest_pal("")          -> ""
""",
    figures=[
        dict(svg=array(list("aacecaaa"), marks={i: "g" for i in range(7)} | {7: "d"}, below={7: "tail"}),
             caption=("For `s = \"aacecaaa\"` the longest palindromic prefix is \"aacecaa\" (7 characters, grey). Only the tail \"a\" is left, so we put its mirror image in front: \"a\" + \"aacecaaa\".",
                      "Для `s = \"aacecaaa\"` самый длинный палиндромный префикс - \"aacecaa\" (7 символов, серые). Остаётся только хвост \"a\", и его отражение дописываем в начало: \"a\" + \"aacecaaa\"."),
             after="question"),
    ],
    clarify=[
        ("Can I add characters anywhere else, or only in front? Only in front.",
         "Можно ли добавлять символы не только в начало? Нет, только в начало."),
        ("If `s` is already a palindrome? Return it unchanged.",
         "Если `s` уже палиндром? Возвращаем без изменений."),
        ("Is there an alphabet limit or can `s` be empty? Any characters, including `#`; the empty string "
         "gives the empty string. Length up to about 5 * 10^4, so O(n^2) is too slow.",
         "Есть ограничения на алфавит, бывает ли пустая строка? Любые символы, в том числе `#`; "
         "пустая строка даёт пустую. Длина порядка 5 * 10^4, так что O(n^2) уже не пройдёт."),
    ],
    solutions=[
        dict(name=("Longest palindromic prefix, brute force", "Самый длинный палиндромный префикс, перебор"),
             text=("Say `s[:m]` is a palindrome. Then the rest `s[m:]` is the only part without a mirror "
                   "image, so we put its reverse in front: `reverse(s[m:]) + s`. The bigger `m`, the "
                   "less we add, so we want the **longest palindromic prefix**. Try `m` from `n` down to 1 "
                   "and stop at the first palindrome. Each check is O(n) and there are `n` of them.",
                   "Допустим, `s[:m]` - палиндром. Тогда зеркальной пары нет только у хвоста `s[m:]`, "
                   "и мы дописываем спереди его развёрнутую копию: `reverse(s[m:]) + s`. "
                   "Чем больше `m`, тем меньше дописываем, поэтому нам нужен **самый длинный палиндромный "
                   "префикс**. Перебираем `m` от `n` вниз до 1 и останавливаемся на первом палиндроме. "
                   "Одна проверка стоит O(n), а их до `n`."),
             time="O(n^2)", space="O(n)", code=[shortest_pal_brute]),
        dict(name=("Prefix function (KMP)", "Префикс-функция (КМП)"),
             text=("Here is the trick: a prefix `p` of `s` is a palindrome exactly when `p` equals "
                   "`reverse(p)`, and `reverse(p)` is a suffix of `reverse(s)`. So we need the longest "
                   "prefix of `s` that is also a suffix of `reverse(s)` - and that is a border, the "
                   "thing the KMP prefix function computes. Build `s + separator + reverse(s)` "
                   "and take the last value of the prefix function. The separator stops a match from "
                   "growing longer than `s` itself; we use `None`, which no character equals, so `#` "
                   "inside `s` is no problem.\n\n"
                   "A rolling hash (compare the hash of `s[:m]` with the hash of its reverse for every `m`) "
                   "also gives O(n), but it can collide and is harder to defend.",
                   "Трюк такой: префикс `p` строки `s` - палиндром ровно тогда, когда `p` совпадает с "
                   "`reverse(p)`, а `reverse(p)` - это суффикс `reverse(s)`. Значит, нужен самый длинный "
                   "префикс `s`, который одновременно является суффиксом `reverse(s)`. Это и есть граница "
                   "(border), а её как раз считает префикс-функция из КМП. Строим `s + разделитель + "
                   "reverse(s)` и берём последнее значение префикс-функции. Разделитель не даёт совпадению "
                   "стать длиннее самой `s`; мы берём `None`, который не равен ни одному символу, так что "
                   "`#` внутри `s` ничему не мешает.\n\n"
                   "Скользящий хеш (сравнивать хеш `s[:m]` с хешем её разворота для каждого `m`) тоже даёт O(n), "
                   "но возможны коллизии, и защищать такое решение сложнее."),
             time="O(n)", space="O(n)", code=[shortest_pal]),
    ],
    hints=[
        ("Which part of `s` already has its mirror image, and which part do you have to mirror?",
         "У какой части `s` зеркальная пара уже есть, а какую придётся отзеркалить?"),
        ("Reduce the problem: find the longest prefix of `s` that is a palindrome.",
         "Сведите задачу к другой: найдите самый длинный префикс `s`, который является палиндромом."),
        ("Does 'prefix of `s` equals suffix of `reverse(s)`' remind you of a classic string algorithm?",
         "Фраза «префикс `s` равен суффиксу `reverse(s)`» не напоминает вам классический алгоритм на строках?"),
        ("Why do you need a separator between `s` and `reverse(s)`?",
         "Зачем нужен разделитель между `s` и `reverse(s)`?"),
    ],
    edge=[
        ("Empty string and one-letter string: the answer is `s` itself.",
         "Пустая строка и строка из одной буквы: ответ - сама `s`."),
        ("All letters are the same, or `s` is already a palindrome: nothing to add.",
         "Все буквы одинаковые или `s` уже палиндром: добавлять нечего."),
        ("No palindromic prefix longer than 1 (`abcd`): add `n - 1` characters. Separator trap: "
         "without it, `aaaa` would match itself past the middle and give a wrong answer.",
         "Нет палиндромного префикса длиннее 1 (`abcd`): добавляем `n - 1` символов. Ловушка с разделителем: "
         "без него `aaaa` совпадёт сама с собой за серединой, и ответ будет неверным."),
    ],
)


def _ref(s):
    r = s[::-1]
    for k in range(len(s) + 1):
        cand = r[:k] + s
        if cand == cand[::-1]:
            return cand


def test():
    import itertools
    for f in (shortest_pal_brute, shortest_pal):
        assert f("aacecaaa") == "aaacecaaa"
        assert f("abcd") == "dcbabcd"
        assert f("aba") == "aba"
        assert f("") == ""
    for alpha, top in (("ab", 13), ("abc", 8), ("a#", 11)):
        for n in range(top):
            for tup in itertools.product(alpha, repeat=n):
                s = "".join(tup)
                want = _ref(s)
                assert shortest_pal_brute(s) == want, s
                assert shortest_pal(s) == want, s
    import random
    rnd = random.Random(11)
    for _ in range(300):
        s = "".join(rnd.choice("ab#") for _ in range(rnd.randint(1, 60)))
        assert shortest_pal(s) == _ref(s), s
