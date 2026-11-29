from figs import *
from figs import _tc


def edit_distance_recursive(a, b):
    def go(i, j):
        if i == len(a):
            return len(b) - j
        if j == len(b):
            return len(a) - i
        if a[i] == b[j]:
            return go(i + 1, j + 1)
        return 1 + min(go(i + 1, j), go(i, j + 1), go(i + 1, j + 1))

    return go(0, 0)


def edit_distance_table(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    return dp[m][n]


def edit_distance(a, b):
    if len(b) > len(a):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            if ca == cb:
                cur.append(prev[j - 1])
            else:
                cur.append(1 + min(prev[j], cur[j - 1], prev[j - 1]))
        prev = cur
    return prev[-1]


def _edit_fig():
    a, b = "horse", "ros"
    m, n = len(a), len(b)
    dp = [[i + j if not (i and j) else 0 for j in range(n + 1)] for i in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j - 1] if a[i - 1] == b[j - 1] else 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    assert dp[m][n] == edit_distance(a, b) == 3
    i, j, cells = m, n, [(m, n)]
    while i or j:
        if i and j and dp[i][j] == dp[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            i, j = i - 1, j - 1
        elif i and dp[i][j] == dp[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
        cells.append((i, j))
    rows = [["", "ε"] + list(b)] + [[("ε" if r == 0 else a[r - 1])] + dp[r] for r in range(m + 1)]
    marks = {(r + 1, c + 1): "g" for r, c in cells}
    marks[(m + 1, n + 1)] = "k"
    return table(rows, marks=marks, cw=44, ch=28)


TASK = dict(
    level="Hard",
    topics=["Dynamic programming", "Strings"],
    title=("Edit Distance", "Расстояние редактирования"),
    statement=(
        "Given two strings `a` and `b`, return the minimum number of single-character operations that turn "
        "`a` into `b`. Allowed operations: insert a character, delete a character, replace a character "
        "with another one.\n\n"
        "This is the Levenshtein distance - the engine behind spell checkers (\"did you mean...?\") and "
        "diff tools.",
        "Даны две строки `a` и `b`. Верните минимальное число операций над одним символом, превращающих "
        "`a` в `b`. Разрешены: вставить символ, удалить символ, заменить символ на другой.\n\n"
        "Это расстояние Левенштейна - то, на чём работают проверка орфографии («возможно, вы имели в "
        "виду...») и программы сравнения файлов.",
    ),
    examples="""\
edit_distance("horse", "ros")        -> 3     horse -> rorse (replace h) -> rose (delete r) -> ros (delete e)
edit_distance("intention", "execution") -> 5
edit_distance("", "abc")             -> 3
edit_distance("same", "same")        -> 0

DP table for a = "horse" (rows) and b = "ros" (columns): cell = distance between prefixes
rows: prefixes of "horse" / строки: префиксы "horse"; columns: prefixes of "ros" / столбцы: префиксы "ros"

          ""   r   o   s
    ""     0   1   2   3
    h      1   1   2   3
    o      2   2   1   2
    r      3   2   2   2
    s      4   3   3   2
    e      5   4   4   3      <- answer in the bottom-right corner: 3""",
    figures=[
        dict(svg=_edit_fig(),
             caption=("DP table for \"horse\" -> \"ros\" (`ε` is the empty prefix). The shaded cells are one "
                      "optimal path from the corner back to the start; the answer 3 is in the corner.",
                      "Таблица ДП для \"horse\" -> \"ros\" (`ε` - пустой префикс). Серые клетки - один из "
                      "оптимальных путей от угла к началу; ответ 3 стоит в углу."),
             after=2),
    ],
    clarify=[
        ("Do insert, delete and replace all cost 1? Yes.",
         "Вставка, удаление и замена стоят по 1? Да."),
        ("Can the strings be empty? Yes, the answer is then the length of the other one.",
         "Строки могут быть пустыми? Да, тогда ответ - длина другой строки."),
        ("Is case significant and is the alphabet arbitrary? Yes, compare characters exactly.",
         "Регистр важен, алфавит произвольный? Да, символы сравниваем точно."),
        ("Do I need the sequence of operations or just the number? Only the number.",
         "Нужна сама последовательность операций или только число? Только число."),
    ],
    solutions=[
        dict(name=("Plain recursion", "Простая рекурсия"),
             text=("Look at the first characters, positions `i` in `a` and `j` in `b`. If they are equal, "
                   "keep them and solve the rest. Otherwise try all three operations and take the best: "
                   "delete `a[i]` (`i + 1`), insert `b[j]` (`j + 1`) or replace (both move). When one string "
                   "ends, the rest of the other must be inserted or deleted - its remaining length. "
                   "Every mismatch branches three ways, so the tree has about `3^(m + n)` calls, and the "
                   "same pairs `(i, j)` appear again and again.",
                   "Смотрим на первые символы: позиция `i` в `a` и `j` в `b`. Если они равны - оставляем и "
                   "решаем остаток. Иначе пробуем три операции и берём лучшую: удалить `a[i]` (`i + 1`), "
                   "вставить `b[j]` (`j + 1`) или заменить (двигаются обе). Когда одна строка кончилась, "
                   "остаток другой нужно вставить или удалить - это его длина. Каждое несовпадение даёт "
                   "три ветки, так что в дереве порядка `3^(m + n)` вызовов, причём одни и те же пары "
                   "`(i, j)` встречаются снова и снова."),
             time="O(3^(m+n))", space="O(m + n)", code=[edit_distance_recursive]),
        dict(name=("2D DP table", "Двумерная таблица ДП"),
             text=("Only the pairs `(i, j)` matter - there are `(m + 1) * (n + 1)`. Let `dp[i][j]` be the "
                   "distance between the first `i` characters of `a` and the first `j` of `b`. First row and "
                   "column: turning a prefix into the empty string (or back) costs its length. For the rest "
                   "(see the table above): equal last characters cost nothing, take `dp[i-1][j-1]`; "
                   "otherwise `1 + min` of three neighbours - up (delete from `a`), left (insert into `a`) "
                   "or diagonal (replace). The answer is the bottom-right cell.",
                   "Важны только пары `(i, j)` - их `(m + 1) * (n + 1)`. Пусть `dp[i][j]` - расстояние между "
                   "первыми `i` символами `a` и первыми `j` символами `b`. Первая строка и первый столбец: "
                   "превратить префикс в пустую строку (или обратно) стоит его длину. Остальное (смотрите "
                   "таблицу выше): если последние символы равны, это ничего не стоит - берём `dp[i-1][j-1]`; "
                   "иначе `1 + min` из трёх соседей - сверху (удаление из `a`), слева (вставка в `a`) или "
                   "по диагонали (замена). Ответ - правый нижний угол."),
             time="O(m * n)", space="O(m * n)", code=[edit_distance_table]),
        dict(name=("Two rows only", "Только две строки таблицы"),
             text=("Row `i` depends only on row `i - 1` and on the cell to its left, so the older rows can be "
                   "thrown away. Keep `prev` (the previous row) and build `cur` from it. The distance is "
                   "symmetric, so we swap the strings to keep the rows as short as possible: memory is "
                   "O(min(m, n)).",
                   "Строка `i` зависит только от строки `i - 1` и от клетки слева, поэтому старые строки можно "
                   "выбрасывать. Храним `prev` (предыдущую строку) и строим по ней `cur`. Расстояние "
                   "симметрично, поэтому строки можно поменять местами, чтобы ряды были покороче: память "
                   "O(min(m, n))."),
             time="O(m * n)", space="O(min(m, n))", code=[edit_distance]),
    ],
    hints=[
        ("Compare the first (or last) characters. What can you do with them?",
         "Сравните первые (или последние) символы. Что с ними можно сделать?"),
        ("If they differ, you have three moves. What smaller problem does each one leave?",
         "Если они различаются, есть три хода. Какую меньшую задачу оставляет каждый?"),
        ("How many different subproblems `(i, j)` exist? How many does the plain recursion visit?",
         "Сколько существует различных подзадач `(i, j)`? Сколько их посещает простая рекурсия?"),
        ("Which cells of the table does one cell depend on? Do you need the whole table in memory?",
         "От каких клеток таблицы зависит одна клетка? Нужна ли в памяти вся таблица?"),
    ],
    edge=[
        ("One or both strings empty: the answer is the length of the other (the first row / column of the table).",
         "Одна или обе строки пустые: ответ - длина другой (это первая строка / столбец таблицы)."),
        ("Equal strings -> 0; completely different strings of equal length -> that length (all replaces).",
         "Равные строки -> 0; совсем разные строки одной длины -> эта длина (одни замены)."),
        ("Mind the off-by-one: `dp[i][j]` is about prefixes, so it compares `a[i - 1]` and `b[j - 1]`.",
         "Осторожно с индексами: `dp[i][j]` про префиксы, поэтому сравниваются `a[i - 1]` и `b[j - 1]`."),
    ],
)


def test():
    import itertools
    import random

    def reference(a, b):
        memo = {}

        def go(i, j):
            if (i, j) not in memo:
                if i == len(a):
                    memo[i, j] = len(b) - j
                elif j == len(b):
                    memo[i, j] = len(a) - i
                else:
                    memo[i, j] = min(go(i + 1, j) + 1, go(i, j + 1) + 1,
                                     go(i + 1, j + 1) + (a[i] != b[j]))
            return memo[i, j]

        return go(0, 0)

    fns = (edit_distance_recursive, edit_distance_table, edit_distance)
    for fn in fns:
        assert fn("horse", "ros") == 3
        assert fn("intention", "execution") == 5 if fn is not edit_distance_recursive else True
        assert fn("", "abc") == 3 and fn("abc", "") == 3 and fn("", "") == 0
        assert fn("same", "same") == 0
        assert fn("abc", "xyz") == 3
        assert fn("kitten", "sitting") == 3 if fn is not edit_distance_recursive else True

    words = ["".join(p) for n in range(5) for p in itertools.product("ab", repeat=n)]
    for a in words:
        for b in words:
            want = reference(a, b)
            for fn in fns:
                assert fn(a, b) == want, (fn.__name__, a, b)

    rnd = random.Random(36)
    for _ in range(1500):
        a = "".join(rnd.choice("abc") for _ in range(rnd.randint(0, 9)))
        b = "".join(rnd.choice("abc") for _ in range(rnd.randint(0, 9)))
        want = reference(a, b)
        assert edit_distance_table(a, b) == want, (a, b)
        assert edit_distance(a, b) == want, (a, b)
        if len(a) + len(b) <= 11:
            assert edit_distance_recursive(a, b) == want, (a, b)
