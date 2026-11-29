from figs import *
from figs import _tc


def unique_paths_rec(m, n):
    if m == 1 or n == 1:
        return 1
    return unique_paths_rec(m - 1, n) + unique_paths_rec(m, n - 1)


def unique_paths_dp(m, n):
    row = [1] * n
    for _ in range(1, m):
        for j in range(1, n):
            row[j] += row[j - 1]
    return row[-1]


def unique_paths_obstacles(grid):
    row = [0] * len(grid[0])
    row[0] = 1
    for line in grid:
        for j, blocked in enumerate(line):
            if blocked:
                row[j] = 0
            elif j:
                row[j] += row[j - 1]
    return row[-1]


def unique_paths(m, n):
    total, k = m + n - 2, min(m, n) - 1
    res = 1
    for i in range(1, k + 1):
        res = res * (total - k + i) // i
    return res


def _paths_fig():
    m, n = 3, 7
    rows = [[1] * n for _ in range(m)]
    for i in range(1, m):
        for j in range(1, n):
            rows[i][j] = rows[i - 1][j] + rows[i][j - 1]
    assert rows[-1][-1] == unique_paths(m, n) == unique_paths_dp(m, n) == 28
    return grid(rows, cell=44, marks={(0, 0): "g", (m - 1, n - 1): "k"})


TASK = dict(
    level="Medium",
    topics=["Combinatorics", "Dynamic programming", "Math"],
    title=("Unique Paths", "Количество путей на сетке"),
    statement=(
        "A robot stands in the top-left corner of a grid with `m` rows and `n` columns. "
        "It can only move one cell right or one cell down. How many different paths lead to the "
        "bottom-right corner?\n\n"
        "Follow-up: some cells hold obstacles (`1` in the grid, `0` is free). The robot cannot enter them. "
        "Count the paths again.",
        "Робот стоит в левом верхнем углу сетки из `m` строк и `n` столбцов. Он умеет двигаться только на "
        "одну клетку вправо или на одну клетку вниз. Сколько существует разных путей в правый нижний угол?\n\n"
        "Дополнительный вопрос: в некоторых клетках стоят препятствия (`1` в сетке, `0` - свободно), входить "
        "в них нельзя. Посчитайте пути ещё раз.",
    ),
    examples="""\
unique_paths(3, 7)   -> 28
unique_paths(3, 2)   -> 3     (R D D, D R D, D D R)
unique_paths(1, 5)   -> 1

unique_paths_obstacles([[0, 0, 0],
                        [0, 1, 0],
                        [0, 0, 0]])   -> 2
unique_paths_obstacles([[1, 0]])      -> 0""",
    figures=[
        dict(svg=_paths_fig(),
             caption=("Number of paths from the top-left cell to every cell of a 3 x 7 grid: each cell is the "
                      "sum of the cell above and the cell on the left. The answer 28 is in the corner.",
                      "Число путей из левого верхнего угла до каждой клетки сетки 3 x 7: каждая клетка - сумма "
                      "клетки сверху и клетки слева. Ответ 28 стоит в углу."),
             after=2),
    ],
    clarify=[
        ("Does the answer fit into a 32-bit integer? Assume yes (`m, n <= 100` and the answer is at most 2 * 10^9). "
         "In Python this is not an issue, in C++/Java mind the intermediate values.",
         "Ответ помещается в 32-битный int? Считаем, что да (`m, n <= 100`, ответ не больше 2 * 10^9). "
         "В Python это не проблема, а вот в C++/Java следите за промежуточными значениями."),
        ("Can the start or the finish be blocked in the obstacles version? Yes, then the answer is 0.",
         "Могут ли быть заблокированы старт или финиш в версии с препятствиями? Да, тогда ответ 0."),
        ("Can a path visit a cell twice? No, moving only right/down never returns to a cell.",
         "Может ли путь проходить по клетке дважды? Нет, при ходах только вправо и вниз вернуться "
         "в клетку нельзя."),
    ],
    solutions=[
        dict(name=("Plain recursion", "Простая рекурсия"),
             text=("The last move into the corner came either from the cell above or from the cell to the left, "
                   "so `paths(m, n) = paths(m - 1, n) + paths(m, n - 1)`. A single row or column has exactly "
                   "one path. This is correct, but it recomputes the same sub-grids again and again.",
                   "В угол мы пришли либо сверху, либо слева, поэтому "
                   "`paths(m, n) = paths(m - 1, n) + paths(m, n - 1)`. В сетке из одной строки или одного "
                   "столбца путь ровно один. Это верно, но одни и те же подсетки считаются снова и снова."),
             time="O(2^(m+n))", space="O(m+n)", code=[unique_paths_rec]),
        dict(name=("DP table (and the version with obstacles)", "Таблица ДП (и версия с препятствиями)"),
             text=("Let `dp[i][j]` be the number of ways to reach cell `(i, j)`: it is the sum of the cell above "
                   "and the cell to the left. The first row and column are all ones. We only need the "
                   "previous row, so one array is enough: `row[j] += row[j - 1]` means \"old value (from above) "
                   "plus the new left neighbour\".\n\n"
                   "Obstacles: a blocked cell gets 0 ways, everything else works the same. Putting `1` into "
                   "`row[0]` before the first row plays the role of \"one way to stand at the start\".",
                   "Пусть `dp[i][j]` - число способов дойти до клетки `(i, j)`: это сумма значений клетки "
                   "сверху и клетки слева. В первой строке и первом столбце везде единицы. Нужна только "
                   "предыдущая строка, так что хватает одного массива: `row[j] += row[j - 1]` значит "
                   "\"старое значение (сверху) плюс уже новый левый сосед\".\n\n"
                   "Препятствия: в заблокированной клетке способов 0, остальное считается так же. Единица в "
                   "`row[0]` перед первой строкой - это и есть \"один способ стоять на старте\"."),
             time="O(m * n)", space="O(n)", code=[unique_paths_dp, unique_paths_obstacles]),
        dict(name=("Closed form: C(m + n - 2, m - 1)", "Формула: C(m + n - 2, m - 1)"),
             text=("Any path makes exactly `m - 1` moves down and `n - 1` moves right, `m + n - 2` moves in total. "
                   "A path is fully described by which of those moves are \"down\", so the answer is "
                   "the binomial coefficient `C(m + n - 2, m - 1)`.\n\n"
                   "Do not compute through factorials: they overflow quickly. Instead build `C(total, k)` "
                   "step by step: after step `i` the value is `C(total - k + i, i)`, which is always an "
                   "integer. So multiply first, then divide by `i`, and the division is exact. "
                   "We take `k = min(m, n) - 1` to keep the loop short. (In Python big ints do not overflow, "
                   "in C++/Java use 64-bit and keep the multiply-then-divide order.)",
                   "В любом пути ровно `m - 1` шагов вниз и `n - 1` шагов вправо, всего `m + n - 2` шагов. "
                   "Путь полностью задаётся тем, какие из этих шагов - \"вниз\", так что ответ - биномиальный "
                   "коэффициент `C(m + n - 2, m - 1)`.\n\n"
                   "Через факториалы считать не стоит: они быстро переполняются. Вместо этого собираем "
                   "`C(total, k)` по шагам: после шага `i` значение равно `C(total - k + i, i)`, а это всегда "
                   "целое число. Поэтому сначала умножаем, потом делим на `i`, и деление выходит нацело. "
                   "Берём `k = min(m, n) - 1`, чтобы цикл был короче. (В Python большие числа не "
                   "переполняются, в C++/Java берите 64 бита и сохраняйте порядок \"сначала умножить, "
                   "потом поделить\".)"),
             time="O(min(m, n))", space="O(1)", code=[unique_paths]),
    ],
    hints=[
        ("How can the robot enter the bottom-right cell? From which cells?",
         "Как робот может попасть в правую нижнюю клетку? Из каких клеток?"),
        ("The same sub-problems repeat. Store the answer for every cell.",
         "Подзадачи повторяются. Запишите ответ для каждой клетки."),
        ("Every path has the same number of `R` and `D` moves, only the order differs. How many orders are there?",
         "В каждом пути одинаковое число ходов `R` и `D`, различается только порядок. Сколько всего порядков?"),
    ],
    edge=[
        ("A single row or a single column: exactly one path (and `k = 0` in the formula).",
         "Одна строка или один столбец: путь ровно один (в формуле при этом `k = 0`)."),
        ("`1 x 1` grid: the robot is already at the goal, so there is one (empty) path. "
         "With an obstacle on the only cell the obstacles version returns 0.",
         "Сетка `1 x 1`: робот уже на месте, путь один (пустой). Если на единственной клетке препятствие, "
         "версия с препятствиями вернёт 0."),
        ("Obstacle in the first row or column: all cells behind it in that row or column are unreachable, "
         "which the DP handles by itself (zeros propagate).",
         "Препятствие в первой строке или первом столбце: все клетки за ним в этой строке или столбце "
         "недостижимы, ДП учитывает это само (нули распространяются)."),
    ],
)


def _brute(grid, i=0, j=0):
    if i == len(grid) or j == len(grid[0]) or grid[i][j]:
        return 0
    if i == len(grid) - 1 and j == len(grid[0]) - 1:
        return 1
    return _brute(grid, i + 1, j) + _brute(grid, i, j + 1)


def test():
    assert unique_paths(3, 7) == unique_paths_dp(3, 7) == unique_paths_rec(3, 7) == 28
    assert unique_paths(3, 2) == 3 and unique_paths(1, 5) == 1 and unique_paths(1, 1) == 1
    assert unique_paths(100, 1) == 1 and unique_paths(18, 18) == 2333606220
    assert unique_paths_obstacles([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) == 2
    assert unique_paths_obstacles([[1, 0]]) == 0 and unique_paths_obstacles([[0]]) == 1
    assert unique_paths_obstacles([[0, 1]]) == 0 and unique_paths_obstacles([[0, 0], [1, 0]]) == 1
    for m in range(1, 9):
        for n in range(1, 9):
            want = unique_paths_rec(m, n)
            assert unique_paths_dp(m, n) == want, (m, n)
            assert unique_paths(m, n) == want, (m, n)
            assert unique_paths_obstacles([[0] * n for _ in range(m)]) == want, (m, n)
    for m in range(1, 60):
        for n in range(1, 60):
            assert unique_paths(m, n) == unique_paths_dp(m, n), (m, n)
    import random
    rng = random.Random(40)
    for _ in range(1500):
        m, n = rng.randint(1, 6), rng.randint(1, 6)
        grid = [[1 if rng.random() < 0.25 else 0 for _ in range(n)] for _ in range(m)]
        assert unique_paths_obstacles(grid) == _brute(grid), grid
