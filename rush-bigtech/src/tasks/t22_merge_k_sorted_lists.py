"""Merge K Sorted Lists."""

from figs import *


def _merge_fig(lists):
    lab, bw, gap, x0, rh = 70, 36, 22, 4, 40
    fills = ["w", "g", "d"]
    out = []

    def row(y, vals, fl):
        for j, v in enumerate(vals):
            x = x0 + lab + j * (bw + gap)
            out.append(rect(x, y, bw, 28, fl[j]))
            out.append(text(x + bw / 2, y + 14, v, 14))
            out.append(line(x + bw, y + 14, x + bw + gap, y + 14, arrow=True) if j < len(vals) - 1 else
                       line(x + bw, y + 14, x + bw + 16, y + 14, arrow=True) + text(x + bw + 34, y + 14, "null", 12, mono=True))

    for i, l in enumerate(lists):
        out.append(text(x0, 6 + i * rh + 14, "lists[%d]" % i, 12, anchor="start", mono=True))
        row(6 + i * rh, l, [fills[i]] * len(l))
    merged = sorted((v, i) for i, l in enumerate(lists) for v in l)
    y = 6 + len(lists) * rh + 18
    out.append(line(x0 + lab + 20, y - 18, x0 + lab + 20, y - 2, arrow=True))
    out.append(text(x0 + lab + 30, y - 10, "merge", 12, italic=True, anchor="start"))
    out.append(text(x0, y + 14, "result", 12, anchor="start", mono=True))
    row(y, [v for v, _ in merged], [fills[i] for _, i in merged])
    return svg(x0 + lab + len(merged) * (bw + gap) + 36, y + 36, *out)


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def merge_collect(lists):
    vals = []
    for node in lists:
        while node:
            vals.append(node.val)
            node = node.next
    dummy = tail = ListNode()
    for v in sorted(vals):
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def merge_two(a, b):
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


def merge_one_by_one(lists):
    res = None
    for node in lists:
        res = merge_two(res, node)
    return res


def merge_divide(lists):
    if not lists:
        return None
    while len(lists) > 1:
        lists = [merge_two(lists[i], lists[i + 1] if i + 1 < len(lists) else None)
                 for i in range(0, len(lists), 2)]
    return lists[0]


def sift_up(h, i):
    while i and h[i] < h[(i - 1) // 2]:
        parent = (i - 1) // 2
        h[i], h[parent] = h[parent], h[i]
        i = parent


def sift_down(h, i):
    n = len(h)
    while True:
        small = i
        for child in (2 * i + 1, 2 * i + 2):
            if child < n and h[child] < h[small]:
                small = child
        if small == i:
            return
        h[i], h[small] = h[small], h[i]
        i = small


def merge_heap(lists):
    heap = []  # (value, list index, node); the index keeps nodes from being compared
    for i, node in enumerate(lists):
        if node:
            heap.append((node.val, i, node))
            sift_up(heap, len(heap) - 1)
    dummy = tail = ListNode()
    while heap:
        _, i, node = heap[0]
        tail.next = node
        tail = node
        if node.next:
            heap[0] = (node.next.val, i, node.next)
        else:
            heap[0] = heap[-1]
            heap.pop()
        sift_down(heap, 0)
    return dummy.next


TASK = dict(
    level="Hard",
    topics=["Heap", "Divide and conquer", "Linked list"],
    title=("Merge K Sorted Lists", "Слияние K отсортированных списков"),
    statement=(
        "You have `k` singly linked lists, each sorted in ascending order. Merge them into one sorted linked "
        "list and return its head.\n\n"
        "You may relink the existing nodes. Some of the lists can be empty (`None`), and `k` can be 0.",
        "У вас есть `k` односвязных списков, каждый отсортирован по возрастанию. Слейте их в один "
        "отсортированный односвязный список и верните его голову.\n\n"
        "Существующие узлы можно перелинковывать. Часть списков может быть пустой (`None`), и `k` может "
        "быть равно 0.",
    ),
    examples="""\
Each [..] below stands for a linked list, [] for None.
merge_k_lists([[1,4,5],[1,3,4],[2,6]])  -> [1,1,2,3,4,4,5,6]
merge_k_lists([])                       -> []
merge_k_lists([[],[]])                  -> []
merge_k_lists([[],[3]])                 -> [3]""",
    figures=[
        dict(svg=_merge_fig([[1, 4, 5], [1, 3, 4], [2, 6]]),
             caption=("The three lists of the first example and the merged result; shading shows which list each "
                      "node came from.",
                      "Три списка из первого примера и результат слияния; заливка показывает, из какого списка пришёл "
                      "узел."),
             after="question"),
    ],
    clarify=[
        ("Are the lists sorted ascending, and may values repeat? Yes ascending; repeats are fine.",
         "Списки отсортированы по возрастанию, значения могут повторяться? Да, по возрастанию; повторы бывают."),
        ("May I reuse and modify the input nodes? Yes, relinking is allowed.",
         "Можно ли переиспользовать и менять входные узлы? Да, перелинковка разрешена."),
        ("Can `k` be 0 or some lists be empty? Yes to both.",
         "Может ли `k` быть 0 и могут ли списки быть пустыми? Да и да."),
        ("What are the sizes? `k` up to ~10^4 and `N` (total nodes) up to ~10^4 to 10^5, so the cost in terms of "
         "both `k` and `N` matters.",
         "Какие размеры? `k` порядка 10^4 и `N` (всего узлов) порядка 10^4-10^5, так что важна цена и по `k`, и по `N`."),
    ],
    setup=[ListNode],
    solutions=[
        dict(name=("Collect all values and sort", "Собираем все значения и сортируем"),
             text=("Walk all lists, put the values into one Python list, sort it and build a fresh linked list. "
                   "Easy to get right, but it throws away the fact that every list is already sorted and "
                   "needs O(N) extra memory.",
                   "Проходим по всем спискам, складываем значения в один список, сортируем и строим новый "
                   "связный список. Легко написать без ошибок, но мы выбрасываем информацию о том, что каждый "
                   "список уже отсортирован, и тратим O(N) дополнительной памяти."),
             time="O(N log N)", space="O(N)", code=[merge_collect]),
        dict(name=("Merge one by one", "Сливаем по одному"),
             text=("Merging two sorted lists is a classic two-pointer job (`merge_two`). Keep a running result and "
                   "merge the lists into it one at a time. The catch: the result grows, and early elements get "
                   "re-walked in almost every merge. With `k` lists of about equal size the cost is O(k * N).",
                   "Слияние двух отсортированных списков - классическая задача на два указателя (`merge_two`). "
                   "Держим накопленный результат и вливаем в него списки по одному. Подвох: результат растёт, и "
                   "первые элементы пробегаются почти при каждом слиянии. Для `k` списков примерно одной длины "
                   "это O(k * N)."),
             time="O(k * N)", space="O(1)", code=[merge_two, merge_one_by_one]),
        dict(name=("Divide and conquer: merge in pairs", "Разделяй и властвуй: сливаем парами"),
             text=("Same `merge_two`, but balanced like a tournament: merge list 0 with 1, 2 with 3 and so on, then "
                   "merge the results in pairs again. There are `log k` rounds, and each round touches every node "
                   "once, so O(N log k). We only relink nodes: no extra memory except the list of heads.",
                   "Тот же `merge_two`, но по схеме турнира: сливаем список 0 с 1, 2 с 3 и так далее, потом "
                   "результаты снова парами. Раундов `log k`, и в каждом раунде каждый узел задействован один раз, "
                   "итого O(N log k). Мы только перелинковываем узлы, лишняя память нужна лишь под список голов."),
             time="O(N log k)", space="O(1)", code=[merge_two, merge_divide]),
        dict(name=("Min-heap of the current heads", "Мин-куча из текущих голов списков"),
             text=("At any moment the next output node is the smallest of the `k` current heads. Keep those heads "
                   "in a min-heap: take the root, append it to the result, and replace it with its successor "
                   "(or drop it when its list ends). The heap has at most `k` items, so each of `N` nodes costs "
                   "O(log k). Entries are `(value, list index, node)`; the unique index guarantees nodes are never "
                   "compared with each other.",
                   "В любой момент следующий узел результата - самый маленький из `k` текущих голов. Держим эти "
                   "головы в мин-куче: берём корень, добавляем его в результат и ставим на его место следующий "
                   "узел того же списка (или убираем, если список закончился). В куче не больше `k` элементов, "
                   "поэтому каждый из `N` узлов стоит O(log k). Элементы - `(value, индекс списка, node)`; "
                   "уникальный индекс гарантирует, что сами узлы между собой не сравниваются."),
             time="O(N log k)", space="O(k)", code=[sift_up, sift_down, merge_heap]),
    ],
    hints=[
        ("Merging two sorted lists is easy. Can you reduce `k` lists to repeated two-list merges?",
         "Слить два отсортированных списка просто. Можно ли свести `k` списков к повторным слияниям двух?"),
        ("Merging into one growing result is wasteful. In what order should the merges happen so that "
         "each node is walked only `log k` times?",
         "Вливать всё в один растущий результат расточительно. В каком порядке сливать, чтобы каждый узел "
         "проходился всего `log k` раз?"),
        ("Alternatively: which `k` nodes are the only candidates for \"next smallest\"? What structure gives you "
         "the minimum of `k` items fast?",
         "Или иначе: какие `k` узлов - единственные кандидаты на роль \"следующего минимального\"? Какая структура "
         "быстро отдаёт минимум из `k` элементов?"),
    ],
    edge=[
        ("`k = 0`, all lists empty, or only one non-empty list.",
         "`k = 0`, все списки пусты или непустой только один."),
        ("Equal values in different lists: with the heap use a tie-breaker (list index) so Python never has to "
         "compare nodes (in other languages the comparator must handle ties).",
         "Равные значения в разных списках: в куче нужен тай-брейкер (индекс списка), чтобы Python не сравнивал "
         "узлы (в других языках компаратор должен уметь обрабатывать равенство)."),
        ("Lists of very different lengths: merge-one-by-one degrades, pairwise merging does not.",
         "Списки очень разной длины: слияние по одному деградирует, слияние парами - нет."),
        ("A dummy head node removes the special case for the first node of the result.",
         "Фиктивная голова убирает особый случай для первого узла результата."),
    ],
)


def test():
    def build(arr):
        dummy = tail = ListNode()
        for v in arr:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next

    def dump(node):
        out = []
        while node:
            out.append(node.val)
            node = node.next
        return out

    funcs = (merge_collect, merge_one_by_one, merge_divide, merge_heap)
    fixed = [([[1, 4, 5], [1, 3, 4], [2, 6]], [1, 1, 2, 3, 4, 4, 5, 6]), ([], []), ([[], []], []),
             ([[], [3]], [3]), ([[5]], [5]), ([[2], [1]], [1, 2])]
    for f in funcs:
        for arrs, want in fixed:
            assert dump(f([build(a) for a in arrs])) == want, (f.__name__, arrs)
    state = [17]

    def rnd(n):
        state[0] = (state[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return (state[0] >> 8) % n

    for _ in range(2500):
        arrs = [sorted(rnd(8) for _ in range(rnd(6))) for _ in range(rnd(8))]
        want = sorted(v for a in arrs for v in a)
        for f in funcs:
            assert dump(f([build(a) for a in arrs])) == want, (f.__name__, arrs)
