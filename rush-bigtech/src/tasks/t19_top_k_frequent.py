"""Top K Frequent Elements."""

from figs import *


def _bucket_fig(nums, k):
    count = {}
    for x in nums:
        count[x] = count.get(x, 0) + 1
    b = {c: [] for c in range(1, len(nums) + 1)}
    for x, c in count.items():
        b[c].append(x)
    marks, got = {}, 0
    for c in range(len(nums), 0, -1):  # same walk as the solution: mark the buckets that get collected
        if got >= k:
            break
        if b[c]:
            marks[(1, c)] = "d"
            got += len(b[c])
    rows = [["count"] + list(b), ["values"] + [",".join(map(str, v)) for v in b.values()]]
    return table(rows, marks=marks, cw=62)


def top_k_sort(nums, k):
    count = {}
    for x in nums:
        count[x] = count.get(x, 0) + 1
    ranked = sorted(count, key=lambda x: -count[x])
    return ranked[:k]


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


def top_k_heap(nums, k):
    count = {}
    for x in nums:
        count[x] = count.get(x, 0) + 1
    heap = []  # min-heap of (count, value), at most k items
    for x, c in count.items():
        if len(heap) < k:
            heap.append((c, x))
            sift_up(heap, len(heap) - 1)
        elif c > heap[0][0]:
            heap[0] = (c, x)
            sift_down(heap, 0)
    return [x for c, x in heap]


def top_k_bucket(nums, k):
    count = {}
    for x in nums:
        count[x] = count.get(x, 0) + 1
    buckets = [[] for _ in range(len(nums) + 1)]
    for x, c in count.items():
        buckets[c].append(x)
    res = []
    for c in range(len(nums), 0, -1):
        res.extend(buckets[c])
        if len(res) >= k:
            break
    return res[:k]


TASK = dict(
    level="Medium",
    topics=["Heap", "Bucket sort", "Hash table"],
    title=("Top K Frequent Elements", "K самых частых элементов"),
    statement=(
        "You have a log of events: a list of integers `nums` (say, product ids) and a number `k`. Return the `k` "
        "values that occur most often.\n\n"
        "The answer is guaranteed to be unambiguous: the `k`-th most frequent value occurs strictly more often "
        "than the `(k+1)`-th. You may return the values in any order. Your algorithm must be faster than "
        "O(n log n).",
        "У вас есть журнал событий: список целых чисел `nums` (например, id товаров) и число `k`. Верните `k` "
        "значений, которые встречаются чаще всего.\n\n"
        "Ответ гарантированно однозначный: `k`-е по частоте значение встречается строго чаще, чем `(k+1)`-е. "
        "Вернуть значения можно в любом порядке. Алгоритм должен работать быстрее, чем за O(n log n).",
    ),
    examples="""\
top_k_frequent([1,1,1,2,2,3], 2)  -> [1, 2]     (any order)
top_k_frequent([7], 1)            -> [7]
top_k_frequent([4,4,5,5,5,6], 1)  -> [5]
top_k_frequent([3,3,1,2,2], 2)    -> [3, 2]     (1 occurs once, so no tie at the border)""",
    figures=[
        dict(svg=_bucket_fig([1, 1, 1, 2, 2, 3], 2),
             caption=("Buckets for `[1,1,1,2,2,3]`: the index is the frequency. Walking from the right we take "
                      "bucket 3 (value 1) and bucket 2 (value 2) and stop, because `k = 2`.",
                      "Корзины для `[1,1,1,2,2,3]`: индекс - это частота. Идём справа налево: берём корзину 3 "
                      "(значение 1) и корзину 2 (значение 2) и останавливаемся, потому что `k = 2`."),
             after=3),
    ],
    clarify=[
        ("What if two values tie at the border? The input is guaranteed not to do that, so the answer is unique.",
         "Что если на границе два значения с одинаковой частотой? Такого во входе не бывает, ответ однозначен."),
        ("What are the limits on `k`? `1 <= k <= number of distinct values`.",
         "Какие ограничения на `k`? `1 <= k <= числа различных значений`."),
        ("What is the range of values? Arbitrary integers, possibly negative, so I cannot index an array by value.",
         "Какие значения бывают? Любые целые, в том числе отрицательные, так что массив по значению не индексируем."),
        ("What does \"better than O(n log n)\" mean? O(n log k) is fine, O(n) is best. Is the order inside the answer "
         "important? No.",
         "Что значит \"лучше O(n log n)\"? Подойдёт O(n log k), идеально - O(n). Важен ли порядок в ответе? Нет."),
    ],
    solutions=[
        dict(name=("Count, then sort everything", "Считаем и сортируем всё"),
             text=("Count occurrences in a hash table, sort the distinct values by count descending and take the "
                   "first `k`. It is the first thing to say out loud, but it sorts all `m` distinct values when we "
                   "only need `k` of them. In the worst case `m` is close to `n`, so this is O(n log n).",
                   "Считаем вхождения в хеш-таблице, сортируем различные значения по убыванию частоты и берём "
                   "первые `k`. Это то, что надо сказать вслух первым делом, но мы сортируем все `m` различных "
                   "значений, хотя нужны только `k`. В худшем случае `m` почти равно `n`, то есть это O(n log n)."),
             time="O(n log n)", space="O(n)", code=[top_k_sort]),
        dict(name=("Min-heap of size k", "Мин-куча размера k"),
             text=("Keep a min-heap of `(count, value)` with at most `k` items; its root is the weakest of the "
                   "current top `k`. Take each distinct value: if the heap is not full, push it; otherwise, if it "
                   "beats the root, replace the root and sift down. At the end the heap holds the answer.\n\n"
                   "Each of the `m` values costs O(log k), so no full sort is needed. The heap is written by hand: "
                   "`sift_up` after adding at the end, `sift_down` after replacing the root.",
                   "Держим мин-кучу из пар `(count, value)` не больше чем на `k` элементов; в корне лежит самый "
                   "слабый из текущих `k` лучших. Берём очередное значение: если куча не заполнена - добавляем; "
                   "иначе, если оно сильнее корня, заменяем корень и просеиваем вниз. В конце в куче как раз ответ.\n\n"
                   "Каждое из `m` значений стоит O(log k), полная сортировка не нужна. Кучу пишем руками: "
                   "`sift_up` после добавления в конец, `sift_down` после замены корня."),
             time="O(n log k)", space="O(n)", code=[sift_up, sift_down, top_k_heap]),
        dict(name=("Bucket sort by frequency", "Блочная сортировка по частоте"),
             text=("A count is an integer between 1 and `n`, so we can index by count. Make `n + 1` buckets; "
                   "put every value into the bucket of its frequency. Then walk the buckets from the highest "
                   "count down, collecting values until we have `k`. No comparisons between values at all: "
                   "linear time.",
                   "Частота - это целое число от 1 до `n`, значит, по ней можно индексировать. Заводим `n + 1` "
                   "корзин и кладём каждое значение в корзину с его частотой. Дальше идём по корзинам от самой "
                   "большой частоты вниз и собираем значения, пока не наберём `k`. Никаких сравнений значений "
                   "между собой - время линейное."),
             time="O(n)", space="O(n)", code=[top_k_bucket]),
    ],
    hints=[
        ("The first step is the same for every approach: what do you compute from the raw list?",
         "Первый шаг у всех подходов один и тот же: что нужно посчитать по исходному списку?"),
        ("Do you need the full order of all values, or only the best `k`? What small structure always knows its "
         "weakest member?",
         "Нужен ли полный порядок всех значений или только лучшие `k`? Какая небольшая структура всегда знает "
         "своего самого слабого?"),
        ("Counts are integers from 1 to `n`. Could you use a count as an array index?",
         "Частоты - целые числа от 1 до `n`. Нельзя ли использовать частоту как индекс массива?"),
    ],
    edge=[
        ("`k` equals the number of distinct values: return all of them (the heap never evicts anything).",
         "`k` равно числу различных значений: возвращаем все (куча ничего не вытесняет)."),
        ("One distinct value repeated many times, or `n = 1`.",
         "Одно значение повторяется много раз, либо `n = 1`."),
        ("Negative numbers and zero among the values: never use the value itself as an index.",
         "Среди значений есть отрицательные и ноль: само значение как индекс использовать нельзя."),
        ("In the heap replace the root only when the new count is strictly greater; on equal counts nothing changes.",
         "В куче корень заменяем, только если новая частота строго больше; при равенстве ничего не меняется."),
    ],
)


def test():
    funcs = (top_k_sort, top_k_heap, top_k_bucket)
    for f in funcs:
        assert set(f([1, 1, 1, 2, 2, 3], 2)) == {1, 2}
        assert f([7], 1) == [7]
        assert f([4, 4, 5, 5, 5, 6], 1) == [5]
        assert set(f([3, 3, 1, 2, 2], 2)) == {3, 2}
        assert set(f([-1, -1, 0, 0, 0, 5], 3)) == {-1, 0, 5}
    state = [31]

    def rnd(n):
        state[0] = (state[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return (state[0] >> 8) % n

    used = 0
    for _ in range(6000):
        nums = [rnd(9) - 3 for _ in range(rnd(30) + 1)]
        count = {}
        for x in nums:
            count[x] = count.get(x, 0) + 1
        by_count = sorted(count.values(), reverse=True)
        k = rnd(len(count)) + 1
        if k < len(by_count) and by_count[k - 1] == by_count[k]:
            continue
        used += 1
        want = set(sorted(count, key=lambda x: -count[x])[:k])
        for f in funcs:
            got = f(nums, k)
            assert len(got) == k and set(got) == want, (f.__name__, nums, k)
    assert used > 1000
