"""Number of Islands on a '1'/'0' grid."""

from figs import *


def num_islands_dfs(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen = set()

    def fill(r, c):
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != "1" or (r, c) in seen:
            return
        seen.add((r, c))
        fill(r + 1, c)
        fill(r - 1, c)
        fill(r, c + 1)
        fill(r, c - 1)

    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in seen:
                count += 1
                fill(r, c)
    return count


def num_islands(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen, count = set(), 0
    for r0 in range(rows):
        for c0 in range(cols):
            if grid[r0][c0] != "1" or (r0, c0) in seen:
                continue
            count += 1
            seen.add((r0, c0))
            stack = [(r0, c0)]
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if (0 <= nr < rows and 0 <= nc < cols
                            and grid[nr][nc] == "1" and (nr, nc) not in seen):
                        seen.add((nr, nc))
                        stack.append((nr, nc))
    return count


def num_islands_uf(grid):
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != "1":
                continue
            parent[(r, c)] = (r, c)
            count += 1
            for nb in ((r - 1, c), (r, c - 1)):
                if nb in parent:
                    a, b = find((r, c)), find(nb)
                    if a != b:
                        parent[a] = b
                        count -= 1
    return count


def _islands28(rows):
    seen, comps = set(), []
    for r in range(len(rows)):
        for c in range(len(rows[0])):
            if rows[r][c] == "1" and (r, c) not in seen:
                comp, stack = [], [(r, c)]
                seen.add((r, c))
                while stack:
                    a, b = stack.pop()
                    comp.append((a, b))
                    for na, nb in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if (0 <= na < len(rows) and 0 <= nb < len(rows[0]) and rows[na][nb] == "1"
                                and (na, nb) not in seen):
                            seen.add((na, nb))
                            stack.append((na, nb))
                comps.append(comp)
    return comps


def _fig28(rows, fills, want):
    comps = _islands28(rows)
    assert len(comps) == want == num_islands(rows)
    marks = {cell: fills[i % len(fills)] for i, comp in enumerate(comps) for cell in comp}
    return grid(rows, cell=34, marks=marks)


TASK = dict(
    level="Medium",
    topics=["Graphs", "DFS / BFS", "Union-Find", "Matrix"],
    title=("Number of Islands", "Количество островов"),
    statement=(
        "A satellite photo is a grid of characters: `'1'` is land, `'0'` is water. "
        "An island is a group of land cells connected horizontally or vertically (diagonals do not count). "
        "Everything outside the grid is water.\n\n"
        "Given `grid`, return how many islands there are. "
        "Please do not change the grid you were given (or say clearly that you do).",
        "Спутниковый снимок - это сетка символов: `'1'` - суша, `'0'` - вода. "
        "Остров - это группа клеток суши, соединённых по горизонтали или вертикали (по диагонали не считается). "
        "Всё за пределами сетки - вода.\n\n"
        "Дана сетка `grid`. Верните количество островов. "
        "Входную сетку лучше не менять (или честно оговорите, что меняете).",
    ),
    examples="""\
grid = ["11000",
        "11000",
        "00100",
        "00011"]
num_islands(grid) -> 3   (the 2x2 block, the lone cell, the pair at the bottom right)

grid = ["101",
        "010",
        "101"]
num_islands(grid) -> 5   (diagonal neighbours are NOT connected)

grid = [] or ["000"]
num_islands(grid) -> 0""",
    figures=[
        dict(svg=_fig28(["11000", "11000", "00100", "00011"], ["g", "d", "k"], 3),
             caption=("The first example: three islands, each shaded differently.",
                      "Первый пример: три острова, каждый закрашен по-своему."),
             after="question"),
        dict(svg=_fig28(["101", "010", "101"], ["d"], 5),
             caption=("Diagonal neighbours are not connected, so the second example has five separate islands.",
                      "Соседи по диагонали не считаются связанными, поэтому во втором примере пять отдельных островов."),
             after="question"),
    ],
    clarify=[
        ("Are diagonal neighbours connected? No, only up/down/left/right.",
         "Клетки по диагонали считаются соседними? Нет, только вверх, вниз, влево, вправо."),
        ("May I modify the input grid (sink visited land into water)? Let me avoid it - "
         "use a `seen` set; mutating is a trade-off to discuss.",
         "Можно менять входную сетку (топить посещённую сушу)? Давайте не будем: используем множество `seen`; "
         "изменение входа - компромисс, который стоит обсудить."),
        ("How large can the grid be? If it is 1000x1000, recursion depth becomes a real issue.",
         "Какого размера может быть сетка? Если 1000x1000, глубина рекурсии становится настоящей проблемой."),
        ("Is the grid rectangular, can it be empty? Rectangular; may be empty.",
         "Сетка прямоугольная, может быть пустой? Прямоугольная; может быть пустой."),
    ],
    solutions=[
        dict(name=("Recursive DFS flood fill", "Рекурсивная заливка (DFS)"),
             text=("Scan the grid cell by cell. When we meet land that is not yet visited, that is a new island: "
                   "count it, then 'flood' it - recursively visit all four neighbours and mark every land cell of this "
                   "island as seen. Later scans skip those cells. We use a `seen` set, so the caller's grid stays "
                   "untouched.\n\n"
                   "Caveat: in the worst case (a snake-shaped island) recursion goes `rows*cols` deep, "
                   "and Python's default limit is about 1000 frames - it crashes on big grids.",
                   "Просматриваем сетку клетка за клеткой. Встретили ещё не посещённую сушу - это новый остров: "
                   "прибавляем к счётчику и «заливаем» его: рекурсивно заходим во всех четырёх соседей и помечаем "
                   "каждую клетку суши этого острова как посещённую. Дальнейший просмотр эти клетки пропускает. "
                   "Используем множество `seen`, поэтому сетка вызывающего остаётся нетронутой.\n\n"
                   "Подвох: в худшем случае (остров-змейка) рекурсия уходит на `rows*cols` уровней, "
                   "а предел Python по умолчанию - около 1000 кадров, на больших сетках всё упадёт."),
             time="O(R*C)", space="O(R*C)", code=[num_islands_dfs]),
        dict(name=("Iterative fill with an explicit stack", "Итеративная заливка с явным стеком"),
             text=("The same algorithm, but the pending cells live in our own list instead of the call stack, "
                   "so depth is no longer a problem. A cell is marked `seen` when it is pushed, not when popped, "
                   "so it never enters the stack twice. Replacing `stack.pop()` with reading from the front of a "
                   "list through an index gives BFS - the island count is identical.",
                   "Тот же алгоритм, но клетки в ожидании лежат в нашем собственном списке, а не в стеке вызовов, "
                   "поэтому глубина больше не страшна. Клетку помечаем как `seen` при добавлении в стек, а не при "
                   "извлечении, чтобы она не попала туда дважды. Если вместо `stack.pop()` брать элементы "
                   "с начала списка по индексу, получится BFS - число островов то же самое."),
             time="O(R*C)", space="O(R*C)", code=[num_islands]),
        dict(name=("Union-Find", "Система непересекающихся множеств (Union-Find)"),
             text=("Every land cell starts as its own island (`count += 1`). Scanning row by row, we only look at the "
                   "neighbours above and to the left. If such a neighbour is land and belongs to another set, "
                   "merge the two sets and decrease the counter - two 'islands' just became one. "
                   "Path compression in `find` keeps the trees flat. Not shorter than DFS here, "
                   "but it shines when land is added over time and you must answer 'how many islands now?' "
                   "after every change.",
                   "Каждая клетка суши сначала считается отдельным островом (`count += 1`). Идём по строкам и смотрим "
                   "только на соседей сверху и слева. Если сосед - суша из другого множества, объединяем два "
                   "множества и уменьшаем счётчик: два «острова» только что стали одним. "
                   "Сжатие путей в `find` держит деревья плоскими. Короче DFS это не делает, "
                   "зато выручает, когда суша добавляется со временем, а ответ «сколько сейчас островов?» "
                   "нужен после каждого изменения."),
             time="O(R*C*α) ≈ O(R*C)", space="O(R*C)", code=[num_islands_uf]),
    ],
    hints=[
        ("Suppose you stand on a land cell. How would you find every cell of its island?",
         "Допустим, вы стоите на клетке суши. Как найти все клетки этого острова?"),
        ("How do you avoid walking in circles and counting an island twice?",
         "Как не ходить по кругу и не посчитать остров дважды?"),
        ("How many times does your scan have to start a new fill, and what does that number mean?",
         "Сколько раз просмотр должен запускать новую заливку и что означает это число?"),
        ("What breaks if the single island fills a 1000x1000 grid? Look at the call stack.",
         "Что сломается, если один остров займёт всю сетку 1000x1000? Посмотрите на стек вызовов."),
    ],
    edge=[
        ("Empty grid `[]` or empty rows: `grid[0]` raises `IndexError` - guard `rows = 0`.",
         "Пустая сетка `[]` или пустые строки: `grid[0]` бросит `IndexError` - обработайте `rows = 0`."),
        ("All water gives 0; all land gives 1.",
         "Сплошная вода - 0, сплошная суша - 1."),
        ("Diagonals: `[\"10\", \"01\"]` is two islands.",
         "Диагонали: `[\"10\", \"01\"]` - это два острова."),
        ("If you mutate the grid to mark visited cells, the caller's data is destroyed (and a `str` row cannot be "
         "changed at all) - copy it or use `seen`.",
         "Если помечать посещённое прямо в сетке, данные вызывающего будут испорчены (а строку `str` вообще нельзя "
         "изменить) - копируйте или используйте `seen`."),
    ],
)


def test():
    import copy
    import random

    def reference(grid):
        # label propagation: every land cell takes the smallest label among its neighbours until stable
        lab = {(r, c): (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "1"}
        changed = True
        while changed:
            changed = False
            for (r, c) in lab:
                for nb in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if nb in lab and lab[nb] < lab[(r, c)]:
                        lab[(r, c)] = lab[nb]
                        changed = True
        return len(set(lab.values()))

    fixed = [(["11000", "11000", "00100", "00011"], 3), (["101", "010", "101"], 5),
             (["11110", "11010", "11000", "00000"], 1), ([], 0), (["000"], 0), ([""], 0),
             (["1"], 1), (["10", "01"], 2)]
    for g, want in fixed:
        assert reference(g) == want, g
        for f in (num_islands_dfs, num_islands, num_islands_uf):
            assert f(g) == want, (f.__name__, g)

    rnd = random.Random(28)
    for _ in range(1500):
        rows, cols = rnd.randint(1, 7), rnd.randint(1, 7)
        p = rnd.choice([0.3, 0.5, 0.7])
        g = ["".join("1" if rnd.random() < p else "0" for _ in range(cols)) for _ in range(rows)]
        lg = [list(s) for s in g]
        snapshot = copy.deepcopy(lg)
        want = reference(g)
        for f in (num_islands_dfs, num_islands, num_islands_uf):
            assert f(g) == want, (f.__name__, g)
            assert f(lg) == want and lg == snapshot, f.__name__  # caller input is not mutated

    # a long snake: one island, 3600 cells deep - no recursion in the stack/union-find versions
    snake = []
    for r in range(60):
        snake.append("1" * 60 if r % 2 == 0 else ("0" * 59 + "1" if r % 4 == 1 else "1" + "0" * 59))
    assert num_islands(snake) == 1 and num_islands_uf(snake) == 1
    assert num_islands(["1" * 200] * 200) == 1
