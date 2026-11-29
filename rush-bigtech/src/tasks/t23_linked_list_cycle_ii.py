"""Linked List Cycle II: find the node where the cycle begins."""

from figs import *


def _floyd_fig(vals, to):
    n, cw, gap, top = len(vals), 44, 26, 58
    nxt = lambda i: i + 1 if i + 1 < n else to
    s = f = 0
    while True:
        s, f = nxt(s), nxt(nxt(f))
        if s == f:
            break
    X = lambda i: 4 + i * (cw + gap) + cw / 2
    out = []
    for i, v in enumerate(vals):
        m = "d" if i == s else "g" if i == to else "w"
        out.append(rect(X(i) - cw / 2, top, cw, 30, m))
        out.append(text(X(i), top + 15, v, 14))
        if i < n - 1:
            out.append(line(X(i) + cw / 2, top + 15, X(i + 1) - cw / 2, top + 15, arrow=True))
    yb = top + 30
    out.append(path("M%s,%s C%s,%s %s,%s %s,%s" % (X(n - 1), yb, X(n - 1), yb + 44, X(to), yb + 44, X(to), yb + 2),
                    arrow=True))
    for i, s_ in ((0, "head"), (to, "start"), (s, "slow = fast")):
        out.append(text(X(i), 38, s_, 12, italic=True))
        out.append(line(X(i), 46, X(i), top - 1, arrow=True))
    for a, b, lab in ((0, to, "a = %d" % to), (to, s, "b = %d" % (s - to))):
        out.append(line(X(a) + 3, 10, X(b) - 3, 10, arrow=True, back=True))
        out.append(rect((X(a) + X(b)) / 2 - 22, 2, 44, 16, "w", stroke="none", sw=0))
        out.append(text((X(a) + X(b)) / 2, 10, lab, 12))
    return svg(n * (cw + gap) + 20, top + 30 + 46, *out)


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def cycle_start_set(head):
    seen = set()
    while head:
        if head in seen:
            return head
        seen.add(head)
        head = head.next
    return None


def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            slow = head
            while slow is not fast:
                slow = slow.next
                fast = fast.next
            return slow
    return None


TASK = dict(
    level="Medium",
    topics=["Linked list", "Two pointers", "Floyd's algorithm"],
    title=("Linked List Cycle II", "Начало цикла в списке"),
    setup=[ListNode],
    statement=(
        "You get the first node `head` of a singly linked list. Because of a bug, the last node may point "
        "back to one of the earlier nodes instead of `None`, so walking the list never ends.\n\n"
        "Return the node where that loop begins (the first node that is reached twice), "
        "or `None` if the list is healthy.\n\n"
        "Nodes must be compared by reference (`is`), not by value: values can repeat. "
        "Do not modify the list. The follow-up: can you do it with O(1) extra memory?",
        "Вам дан первый узел `head` односвязного списка. Из-за бага последний узел может указывать не на `None`, "
        "а на какой-то из предыдущих узлов, и тогда по списку можно идти бесконечно.\n\n"
        "Верните узел, с которого начинается петля (первый узел, в который мы попадаем во второй раз), "
        "или `None`, если петли нет.\n\n"
        "Узлы сравниваются по ссылке (`is`), а не по значению: значения могут повторяться. "
        "Список менять нельзя. Дополнительный вопрос: получится ли обойтись O(1) дополнительной памяти?",
    ),
    examples="""\
head: 3 -> 2 -> 0 -> -4 -+
           ^             |
           +-------------+
cycle_start(head) -> the node with value 2

head: 1 -> 2 -> 3 -> None
cycle_start(head) -> None

head: 1 -+          (the only node points to itself)
      ^  |
      +--+
cycle_start(head) -> the node with value 1""",
    figures=[
        dict(svg=chain([3, 2, 0, -4], cycle_to=1, head="head", marks={1: "d"}),
             caption=("The first example: the tail `-4` points back to the node with value 2, which is where the loop "
                      "starts (dark).",
                      "Первый пример: хвост `-4` указывает обратно на узел со значением 2 - с него начинается петля "
                      "(тёмный узел)."),
             after="question"),
        dict(svg=_floyd_fig([3, 2, 0, -4], 1),
             caption=("Here `slow` and `fast` first meet at `-4`: `a = 1`, `b = 2`, loop length `c = 3`, and "
                      "`a + b = c`. So `a = 1` step from the meeting point leads back to the loop start (-4 -> 2).",
                      "Здесь `slow` и `fast` впервые встречаются в узле `-4`: `a = 1`, `b = 2`, длина петли `c = 3`, "
                      "и `a + b = c`. Поэтому от точки встречи ровно `a = 1` шаг возвращает нас к началу петли "
                      "(-4 -> 2)."),
             after=2),
    ],
    clarify=[
        ("Can the list be empty? Yes - return `None`.",
         "Список может быть пустым? Да - тогда вернуть `None`."),
        ("Are values unique? No, so compare nodes by reference, never by `val`.",
         "Значения уникальны? Нет, поэтому узлы сравниваем по ссылке, а не по `val`."),
        ("May I change the list (mark nodes, reverse links)? Better not - the list may be shared.",
         "Можно менять список (помечать узлы, переворачивать ссылки)? Лучше нет: список может использоваться кем-то ещё."),
        ("Do we know the length of the list or of the loop? No, both are unknown.",
         "Длина списка или петли известна? Нет, ни то ни другое."),
    ],
    solutions=[
        dict(name=("Remember visited nodes", "Запоминаем посещённые узлы"),
             text=("Walk the list and put every node into a set. The first node that is already in the set is "
                   "the start of the loop: it is the first node we arrive at for the second time. "
                   "If we fall off the end (`None`), there is no loop.",
                   "Идём по списку и кладём каждый узел в множество. Первый узел, который уже лежит в множестве, - "
                   "это и есть начало петли: в него мы попали второй раз раньше всех остальных. "
                   "Если дошли до `None`, петли нет."),
             time="O(n)", space="O(n)", code=[cycle_start_set]),
        dict(name=("Floyd: tortoise and hare", "Алгоритм Флойда: черепаха и заяц"),
             text=("Phase 1. `slow` moves 1 step, `fast` moves 2. If there is no loop, `fast` reaches `None`. "
                   "If there is one, both end up inside it, and the gap between them shrinks by 1 every step, "
                   "so `fast` cannot jump over `slow` - they meet.\n\n"
                   "Phase 2. Why does restarting from `head` work? Let `a` be the distance from `head` to the loop "
                   "start, `c` the loop length, and let them meet `b` steps past the loop start. "
                   "`slow` has made `a + b` steps, `fast` twice as many, and the extra `a + b` steps are whole laps: "
                   "`a + b = k*c`. So `a = k*c - b`. From the meeting point, `a` steps first take us to the loop start "
                   "(`c - b` steps), then around `k - 1` full laps. And a pointer from `head` needs exactly `a` steps "
                   "to get there. Move both one step at a time - they meet at the start of the loop.",
                   "Фаза 1. `slow` делает 1 шаг, `fast` - 2. Если петли нет, `fast` упрётся в `None`. "
                   "Если петля есть, оба окажутся внутри неё, и расстояние между ними на каждом шаге сокращается на 1, "
                   "так что `fast` не может перепрыгнуть `slow` - они обязательно встретятся.\n\n"
                   "Фаза 2. Почему работает перезапуск с `head`? Пусть `a` - расстояние от `head` до начала петли, "
                   "`c` - длина петли, а встретились они в `b` шагах от начала петли. "
                   "`slow` прошёл `a + b` шагов, `fast` - вдвое больше, и лишние `a + b` шагов - это целые круги: "
                   "`a + b = k*c`. Отсюда `a = k*c - b`. Из точки встречи `a` шагов - это сначала `c - b` шагов "
                   "до начала петли, а потом ещё `k - 1` полных кругов. А указателю от `head` до начала петли "
                   "нужно ровно `a` шагов. Двигаем оба по одному шагу - встретятся они именно в начале петли."),
             time="O(n)", space="O(1)", code=[cycle_start]),
    ],
    hints=[
        ("Suppose memory is free. How do you notice that you have arrived at a node for the second time?",
         "Допустим, память не ограничена. Как заметить, что вы пришли в узел во второй раз?"),
        ("Now without memory: two runners on a ring, one twice as fast as the other. Will they meet? Where?",
         "Теперь без памяти: двое бегут по кругу, один вдвое быстрее. Они встретятся? Где?"),
        ("Write down three distances: head to loop start (`a`), loop start to meeting point (`b`), loop length (`c`). "
         "How far has each runner gone when they meet?",
         "Выпишите три расстояния: от `head` до начала петли (`a`), от начала петли до места встречи (`b`), "
         "длина петли (`c`). Сколько прошёл каждый к моменту встречи?"),
        ("After the meeting, where can you put a second pointer so that both reach the loop start at the same time?",
         "Куда после встречи поставить второй указатель, чтобы оба пришли в начало петли одновременно?"),
    ],
    edge=[
        ("Empty list, or `head.next` is `None` with no loop: the `while fast and fast.next` guard must cover both.",
         "Пустой список или `head.next` равен `None` без петли: условие `while fast and fast.next` должно покрыть оба случая."),
        ("A node pointing to itself: the loop start is that node, and the second phase ends instantly.",
         "Узел, указывающий сам на себя: начало петли - он же, вторая фаза завершается сразу."),
        ("The whole list is a loop (the tail points to `head`): the answer is `head`, so `a = 0`.",
         "Весь список - петля (хвост указывает на `head`): ответ `head`, то есть `a = 0`."),
        ("Repeated values: `head.val == slow.val` proves nothing, compare with `is`.",
         "Повторяющиеся значения: равенство `val` ничего не доказывает, сравнивайте через `is`."),
    ],
)


def test():
    import random
    rnd = random.Random(23)

    def build(n, pos):
        nodes = [ListNode(rnd.randint(0, 3)) for _ in range(n)]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        if n and pos >= 0:
            nodes[-1].next = nodes[pos]
            return nodes[0], nodes[pos]
        return (nodes[0] if nodes else None), None

    cases = [(n, pos) for n in range(0, 40) for pos in range(-1, n)]
    cases += [(rnd.randint(40, 300), rnd.randint(-1, 39)) for _ in range(100)]
    cases += [(5000, 0), (5000, 4999), (5000, -1)]
    for n, pos in cases:
        head, want = build(n, pos)
        assert cycle_start_set(head) is want, (n, pos)
        assert cycle_start(head) is want, (n, pos)
