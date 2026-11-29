"""Longest Substring Without Repeating Characters."""

from figs import *


def longest_unique_brute(s):
    best = 0
    for i in range(len(s)):
        seen = set()
        for j in range(i, len(s)):
            if s[j] in seen:
                break
            seen.add(s[j])
        best = max(best, len(seen))
    return best


def longest_unique_window(s):
    seen = set()
    left = best = 0
    for right, ch in enumerate(s):
        while ch in seen:
            seen.remove(s[left])
            left += 1
        seen.add(ch)
        best = max(best, right - left + 1)
    return best


def longest_unique(s):
    last = {}  # char -> index of its latest occurrence
    left = best = 0
    for right, ch in enumerate(s):
        if last.get(ch, -1) >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best


TASK = dict(
    level="Medium",
    topics=["Sliding window", "Hash table"],
    title=("Longest Substring Without Repeats", "Самая длинная подстрока без повторов"),
    statement=(
        "Given a string `s`, return the length of the longest substring in which all characters "
        "are different. A substring is a contiguous piece of the string.",
        "Дана строка `s`. Верните длину самой длинной подстроки, в которой все символы разные. "
        "Подстрока - это непрерывный кусок строки.",
    ),
    examples="""\
longest_unique("abcabcbb")  -> 3    ("abc")
longest_unique("bbbbb")     -> 1    ("b")
longest_unique("pwwkew")    -> 3    ("wke"; "pwke" is a subsequence, not a substring)
longest_unique("abba")      -> 2
longest_unique("")          -> 0
""",
    figures=[
        dict(svg=array(list("abcabcbb"), marks={0: "d", 1: "g", 2: "g", 3: "k"}, above={1: "l", 3: "r"}, below={0: "seen"}),
             caption=("At `r = 3` we read \"a\", last seen at index 0, inside the window. So `l` jumps to 1 and the window becomes \"bca\" (grey).",
                      "При `r = 3` читаем \"a\", который уже был на индексе 0, то есть внутри окна. Поэтому `l` перепрыгивает на 1, и окно становится \"bca\" (серое)."),
             after=2),
    ],
    clarify=[
        ("Return the length or the substring itself? Only the length.",
         "Нужна длина или сама подстрока? Только длина."),
        ("What is the alphabet? Any characters: letters, digits, spaces, symbols; case matters.",
         "Какой алфавит? Любые символы: буквы, цифры, пробелы, знаки; регистр важен."),
        ("Can the string be empty? Yes, the answer is then 0.",
         "Строка может быть пустой? Да, тогда ответ 0."),
        ("Substring or subsequence? Substring.",
         "Подстрока или подпоследовательность? Подстрока."),
    ],
    solutions=[
        dict(name=("Brute force: extend from each start", "Перебор: растим подстроку от каждого начала"),
             text=("For every starting position walk to the right, collecting characters into a set, "
                   "until you meet a repeat. The set size is the length for this start. "
                   "Correct, but it re-reads the same characters over and over: O(n^2) in the worst case "
                   "(more precisely O(n * min(n, alphabet))).",
                   "Для каждого начала идём вправо, складывая символы в множество, пока не встретим повтор. "
                   "Размер множества - это длина для данного начала. Верно, но одни и те же символы "
                   "читаются снова и снова: в худшем случае O(n^2) "
                   "(точнее, O(n * min(n, размер алфавита)))."),
             time="O(n^2)", space="O(min(n, alphabet))", code=[longest_unique_brute]),
        dict(name=("Sliding window with a set", "Скользящее окно с множеством"),
             text=("Keep a window `[left, right]` that never contains duplicates. Move `right` forward; "
                   "if the new character is already in the window, shrink from the left until it "
                   "is gone. Both pointers only go forward, so each character enters and leaves "
                   "the window at most once.",
                   "Держим окно `[left, right]`, в котором нет повторов. Двигаем `right` вперёд; если новый "
                   "символ уже есть в окне, сжимаем окно слева, пока он не исчезнет. Оба указателя идут "
                   "только вперёд, поэтому каждый символ входит в окно и выходит из него не больше "
                   "одного раза."),
             time="O(n)", space="O(min(n, alphabet))", code=[longest_unique_window]),
        dict(name=("Jump with last seen index", "Прыжок по индексу последнего вхождения"),
             text=("Why shrink one step at a time? Store for every character the index of its last "
                   "occurrence. When `ch` repeats inside the window, jump `left` right past that "
                   "occurrence in a single move. The check `last[ch] >= left` matters: an old occurrence "
                   "before `left` is already outside the window and must be ignored.",
                   "Зачем сжимать окно по одному шагу? Запомним для каждого символа индекс его последнего "
                   "вхождения. Когда `ch` повторился внутри окна, сразу перепрыгиваем `left` на позицию "
                   "после этого вхождения. Проверка `last[ch] >= left` важна: старое вхождение левее `left` "
                   "уже вне окна, и его нужно игнорировать."),
             time="O(n)", space="O(min(n, alphabet))", code=[longest_unique]),
    ],
    hints=[
        ("Which substrings do you actually need to examine? Can a good window be reused when it moves right?",
         "Какие подстроки на самом деле нужно проверять? Можно ли переиспользовать окно, когда оно "
         "сдвигается вправо?"),
        ("When a repeat appears, which end of the window has to move, and how far?",
         "Когда появился повтор, какой край окна нужно двигать и насколько?"),
        ("What do you need to store per character to move that end in one jump?",
         "Что нужно хранить для каждого символа, чтобы сдвинуть край за один прыжок?"),
    ],
    edge=[
        ("Empty string -> 0; a single character -> 1; all characters equal -> 1.",
         "Пустая строка -> 0; один символ -> 1; все символы одинаковые -> 1."),
        ("`abba`: at the last `a` its stored index (0) is already left of the window. Without the "
         "`>= left` check, `left` moves backwards and the answer becomes 3 instead of 2.",
         "`abba`: на последней `a` её сохранённый индекс (0) уже левее окна. Без проверки `>= left` "
         "`left` поедет назад, и ответ станет 3 вместо 2."),
        ("Non-letter characters (spaces, digits, unicode): don't assume 26 letters or a fixed-size array "
         "of 128 unless you were told so.",
         "Не только буквы (пробелы, цифры, юникод): не рассчитывайте на 26 букв или массив из 128 "
         "ячеек, пока вам этого не гарантировали."),
    ],
)


def test():
    import itertools
    import random

    def ref(s):
        best = 0
        for i in range(len(s)):
            for j in range(i, len(s) + 1):
                if len(set(s[i:j])) == j - i:
                    best = max(best, j - i)
        return best

    for f in (longest_unique_brute, longest_unique_window, longest_unique):
        assert f("abcabcbb") == 3
        assert f("bbbbb") == 1
        assert f("pwwkew") == 3
        assert f("abba") == 2
        assert f("") == 0
    for n in range(10):
        for tup in itertools.product("abc", repeat=n):
            s = "".join(tup)
            want = ref(s)
            assert longest_unique_brute(s) == want, s
            assert longest_unique_window(s) == want, s
            assert longest_unique(s) == want, s
    rnd = random.Random(14)
    for _ in range(300):
        s = "".join(rnd.choice("abcdefg h1") for _ in range(rnd.randint(0, 50)))
        want = ref(s)
        assert longest_unique_window(s) == want, s
        assert longest_unique(s) == want, s
