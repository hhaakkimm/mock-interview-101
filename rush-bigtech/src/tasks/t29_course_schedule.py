"""Course Schedule: detect a cycle in a directed graph and return a valid order."""

from figs import *


def find_order_scan(n, prereqs):
    done, order = set(), []
    progress = True
    while len(order) < n and progress:
        progress = False
        for c in range(n):
            if c not in done and all(b in done for a, b in prereqs if a == c):
                done.add(c)
                order.append(c)
                progress = True
    return order if len(order) == n else []


def find_order_dfs(n, prereqs):
    after = [[] for _ in range(n)]
    for a, b in prereqs:
        after[b].append(a)
    state = [0] * n  # 0 = new, 1 = on the current path, 2 = finished
    order = []

    def visit(u):
        if state[u] == 1:
            return False
        if state[u] == 2:
            return True
        state[u] = 1
        for v in after[u]:
            if not visit(v):
                return False
        state[u] = 2
        order.append(u)
        return True

    for u in range(n):
        if not visit(u):
            return []
    return order[::-1]


def find_order(n, prereqs):
    after = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in prereqs:
        after[b].append(a)
        indeg[a] += 1
    queue = [u for u in range(n) if indeg[u] == 0]
    i = 0
    while i < len(queue):
        u = queue[i]
        i += 1
        for v in after[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    return queue if len(queue) == n else []


def _fig29():
    pre = [[1, 0], [2, 0], [3, 1], [3, 2]]
    order = find_order(4, pre)
    assert order == [0, 1, 2, 3]
    nodes = {0: (30, 65), 1: (110, 25), 2: (110, 105), 3: (190, 65)}
    return graph(nodes, [(a, b) for b, a in pre], directed=True, size=(222, 130))


def _fig29b():
    pre = [[1, 0], [2, 1], [0, 2]]
    assert find_order(3, pre) == []
    nodes = {0: (110, 25), 1: (170, 105), 2: (50, 105)}
    return graph(nodes, [(a, b) for b, a in pre], directed=True, marks={0: "g", 1: "g", 2: "g"}, size=(222, 130))


TASK = dict(
    level="Medium",
    topics=["Graphs", "Topological sort", "Cycle detection"],
    title=("Course Schedule", "Расписание курсов"),
    statement=(
        "A university has `n` courses numbered `0 .. n-1`. Some of them have prerequisites: "
        "a pair `[a, b]` means that course `b` must be finished before you can start course `a`.\n\n"
        "Can a student finish all courses? If yes, return one valid order in which to take them (a list of all `n` "
        "courses); if not, return an empty list `[]`. Any valid order is accepted.",
        "В университете `n` курсов с номерами `0 .. n-1`. У некоторых есть требования: "
        "пара `[a, b]` означает, что курс `b` нужно закончить до того, как вы начнёте курс `a`.\n\n"
        "Может ли студент пройти все курсы? Если да, верните один допустимый порядок прохождения (список из всех "
        "`n` курсов); если нет, верните пустой список `[]`. Подойдёт любой допустимый порядок.",
    ),
    examples="""\
find_order(4, [[1,0],[2,0],[3,1],[3,2]]) -> [0,1,2,3]    (also [0,2,1,3] is fine)

      0 ---> 1 ---> 3          an arrow b -> a: "b before a"
       \\            ^
        +---> 2 ----+

find_order(2, [[1,0],[0,1]]) -> []     (0 needs 1 and 1 needs 0: a cycle)
find_order(3, []) -> [0,1,2]
find_order(1, [[0,0]]) -> []           (a course that requires itself)""",
    figures=[
        dict(svg=_fig29(),
             caption=("The first example: an arrow `a -> b` means \"take `a` before `b`\". One valid order is "
                      "`[0, 1, 2, 3]`, `[0, 2, 1, 3]` works too.",
                      "Первый пример: стрелка `a -> b` значит \"сначала `a`, потом `b`\". Один из допустимых порядков - "
                      "`[0, 1, 2, 3]`, подойдёт и `[0, 2, 1, 3]`."),
             after="question"),
        dict(svg=_fig29b(),
             caption=("Another input, `n = 3`, `[[1,0],[2,1],[0,2]]`: the arrows `0 -> 1 -> 2 -> 0` form a cycle, "
                      "no course can go first, the answer is `[]`.",
                      "Другой вход: `n = 3`, `[[1,0],[2,1],[0,2]]`. Стрелки `0 -> 1 -> 2 -> 0` образуют цикл, "
                      "ни один курс нельзя взять первым, ответ `[]`."),
             after=2),
    ],
    clarify=[
        ("Do I return a yes/no or an order? Both are needed: a valid order, or `[]` when impossible.",
         "Нужно вернуть да/нет или порядок? Нужно и то и другое: допустимый порядок или `[]`, если нельзя."),
        ("If several orders are valid, does it matter which? No, any one.",
         "Если допустимых порядков несколько, важно какой? Нет, любой."),
        ("Can pairs repeat, or a course require itself? Yes, both can happen: a self-requirement is a cycle.",
         "Пары могут повторяться, курс может требовать сам себя? Да, и то и другое возможно: самотребование - это цикл."),
        ("Can there be courses with no prerequisites at all and nobody depending on them? Yes, they must appear in the order too.",
         "Могут быть курсы вообще без связей? Да, они тоже должны попасть в порядок."),
    ],
    solutions=[
        dict(name=("Repeatedly pick any available course", "Много раз выбираем любой доступный курс"),
             text=("Go over the courses; take one if all its prerequisites are already done. "
                   "Repeat until the whole pass takes nothing new. If everything was taken, the order is ready; "
                   "if we got stuck, the remaining courses wait for each other in a cycle. "
                   "It is correct but slow: each pass rescans the whole list of pairs for every course.",
                   "Идём по курсам и берём тот, у которого все требования уже выполнены. Повторяем, пока целый "
                   "проход не перестанет приносить новые курсы. Если взяли всё - порядок готов; "
                   "если застряли, оставшиеся курсы ждут друг друга по кругу. "
                   "Работает верно, но медленно: на каждом проходе для каждого курса заново перебираются все пары."),
             time="O(n^2 * m)", space="O(n)", code=[find_order_scan]),
        dict(name=("DFS with three colours", "DFS с тремя цветами"),
             text=("Draw an arrow `b -> a` for every pair. A cycle means that while exploring from a course "
                   "we come back to a course that is still 'in progress'.\n\n"
                   "- state 0 (white): not seen yet\n"
                   "- state 1 (grey): on the current DFS path - meeting it again means a cycle\n"
                   "- state 2 (black): fully explored, safe\n\n"
                   "When a course is finished (all courses that depend on it are explored), append it to `order`. "
                   "That list is built from the end: a course lands there after everything that comes later, "
                   "so reversing it gives a valid schedule. Caveat: recursion depth can reach `n`.",
                   "Нарисуем стрелку `b -> a` для каждой пары. Цикл - это когда, исследуя курсы, мы возвращаемся "
                   "в курс, который ещё «в процессе».\n\n"
                   "- состояние 0 (белый): ещё не видели\n"
                   "- состояние 1 (серый): лежит на текущем пути DFS - встретить его снова значит цикл\n"
                   "- состояние 2 (чёрный): полностью обработан, безопасен\n\n"
                   "Когда курс обработан (все зависящие от него курсы разобраны), добавляем его в `order`. "
                   "Этот список строится с конца: курс попадает в него после всего, что должно идти позже, "
                   "поэтому развёрнутый список и есть допустимое расписание. Подвох: глубина рекурсии "
                   "может достигать `n`."),
             time="O(n + m)", space="O(n + m)", code=[find_order_dfs]),
        dict(name=("Kahn's algorithm: in-degrees and a queue", "Алгоритм Кана: степени входа и очередь"),
             text=("For every course count how many prerequisites it still waits for (its in-degree). "
                   "Courses with 0 are free to take now - put them in the queue. Take a course from the queue, "
                   "'finish' it: for each course that depends on it decrease the counter, and when it hits 0, "
                   "that course becomes free too. The queue is a list with a read index. "
                   "The order in which courses leave the queue is the schedule. If fewer than `n` courses came out, "
                   "the rest are stuck waiting on each other: a cycle. No recursion at all.",
                   "Для каждого курса считаем, сколько требований он ещё ждёт (степень входа). Курсы с нулём можно "
                   "брать прямо сейчас - кладём их в очередь. Берём курс из очереди и «проходим» его: у каждого "
                   "зависящего от него курса уменьшаем счётчик, и когда он падает до нуля, этот курс тоже "
                   "становится свободным. Очередь - список с индексом чтения. "
                   "Порядок, в котором курсы выходят из очереди, и есть расписание. Если вышло меньше `n` курсов, "
                   "остальные застряли и ждут друг друга: значит, цикл. Рекурсии нет вообще."),
             time="O(n + m)", space="O(n + m)", code=[find_order]),
    ],
    hints=[
        ("Model it as a graph: courses are vertices, each pair is an arrow. When is it impossible to finish?",
         "Смоделируйте граф: курсы - вершины, каждая пара - стрелка. Когда пройти всё невозможно?"),
        ("Which course can you surely take first? And what changes after you take it?",
         "Какой курс точно можно взять первым? И что меняется после того, как вы его взяли?"),
        ("Kahn: keep a counter of unfinished prerequisites per course. DFS: what does it mean to meet a vertex "
         "that is still on your current path?",
         "Кан: храните для каждого курса счётчик невыполненных требований. DFS: что значит снова встретить "
         "вершину, которая ещё на вашем текущем пути?"),
        ("How do you tell, at the end of Kahn's algorithm, that a cycle exists?",
         "Как по окончании алгоритма Кана понять, что есть цикл?"),
    ],
    edge=[
        ("`n = 0` or no pairs at all: every course is free, any order works (`[]` for `n = 0` is a valid answer).",
         "`n = 0` или вообще нет пар: все курсы свободны, подойдёт любой порядок (для `n = 0` валиден и `[]`)."),
        ("A self-requirement `[a, a]` is a cycle: its in-degree never reaches 0.",
         "Самотребование `[a, a]` - это цикл: его степень входа никогда не станет нулём."),
        ("A cycle in one corner while the rest of the graph is fine: the answer is still `[]`, not a partial order.",
         "Цикл в одном углу графа, а остальной граф в порядке: ответ всё равно `[]`, а не частичный порядок."),
        ("Duplicate pairs: keep the counter and the decrement symmetric (count and subtract once per pair).",
         "Повторяющиеся пары: счётчик и уменьшение должны быть симметричны (прибавляем и вычитаем по одному разу на пару)."),
    ],
)


def test():
    import itertools
    import random

    def valid(n, prereqs, order):
        pos = {c: i for i, c in enumerate(order)}
        return len(order) == n == len(pos) and all(pos[b] < pos[a] for a, b in prereqs)

    def feasible(n, prereqs):
        return any(valid(n, prereqs, p) for p in itertools.permutations(range(n)))

    funcs = (find_order_scan, find_order_dfs, find_order)
    for n, pr, ok in [(4, [[1, 0], [2, 0], [3, 1], [3, 2]], True), (2, [[1, 0], [0, 1]], False),
                      (3, [], True), (1, [[0, 0]], False), (0, [], True),
                      (3, [[1, 0], [2, 1], [0, 2]], False), (5, [[1, 0], [3, 2], [4, 3], [2, 4]], False),
                      (3, [[1, 0], [1, 0], [2, 1]], True)]:
        for f in funcs:
            res = f(n, pr)
            assert (valid(n, pr, res) if ok else res == []), (f.__name__, n, pr, res)

    rnd = random.Random(29)
    seen = {True: 0, False: 0}
    for _ in range(2500):
        n = rnd.randint(1, 6)
        pr = [[rnd.randrange(n), rnd.randrange(n)] for _ in range(rnd.randint(0, 8))]
        if rnd.random() < 0.5:  # bias towards DAGs: force b < a in a random relabelling
            perm = list(range(n))
            rnd.shuffle(perm)
            pr = [[perm[max(a, b)], perm[min(a, b)]] for a, b in pr if a != b]
        ok = feasible(n, pr)
        seen[ok] += 1
        for f in funcs:
            res = f(n, pr)
            assert (valid(n, pr, res) if ok else res == []), (f.__name__, n, pr, res)
    assert seen[True] > 300 and seen[False] > 300

    chain = [[i + 1, i] for i in range(3000)]
    assert find_order(3001, chain) == list(range(3001))
