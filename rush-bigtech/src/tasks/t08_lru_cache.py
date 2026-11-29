from figs import *


class LRUCacheNaive:
    def __init__(self, capacity):
        self.cap = capacity
        self.data = {}
        self.order = []  # keys, least recently used first

    def get(self, key):
        if key not in self.data:
            return -1
        self.order.remove(key)  # O(n) search
        self.order.append(key)
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.order.remove(key)
        elif len(self.data) == self.cap:
            del self.data[self.order.pop(0)]  # O(n) shift
        self.data[key] = value
        self.order.append(key)


class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.map = {}  # key -> Node
        self.head, self.tail = Node(), Node()  # sentinels
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _push_front(self, node):  # right after head = most recent
        node.prev, node.next = self.head, self.head.next
        self.head.next.prev = node
        self.head.next = node

    def get(self, key):
        node = self.map.get(key)
        if node is None:
            return -1
        self._remove(node)
        self._push_front(node)
        return node.val

    def put(self, key, value):
        node = self.map.get(key)
        if node is not None:
            node.val = value
            self._remove(node)
        else:
            if len(self.map) == self.cap:
                oldest = self.tail.prev
                self._remove(oldest)
                del self.map[oldest.key]
            node = self.map[key] = Node(key, value)
        self._push_front(node)


def lru_fig():
    """State after: put(1,10) put(2,20) get(1) with capacity 2 -> order from MRU: 1, 2."""
    nodes = [(1, 10), (2, 20)]
    h, y = 34, 30
    xs = [10, 116, 242, 368]
    ws = [56, 76, 76, 56]
    out = []
    labels = ["head", "1: 10", "2: 20", "tail"]
    for i in range(4):
        sent = i in (0, 3)
        out.append(rect(xs[i], y, ws[i], h, "w", dash=sent))
        out.append(text(xs[i] + ws[i] / 2, y + h / 2, labels[i], 13, mono=True, italic=sent))
    for i in range(3):
        a, b = xs[i] + ws[i], xs[i + 1]
        out.append(line(a, y + h / 2 - 6, b, y + h / 2 - 6, arrow=True))
        out.append(line(b, y + h / 2 + 6, a, y + h / 2 + 6, arrow=True))
    out.append(text(xs[1] + ws[1] / 2, 12, "MRU", 12, italic=True))
    out.append(text(xs[2] + ws[2] / 2, 12, "LRU", 12, italic=True))
    dy = 118
    out.append(text(34, dy + 14, "dict", 13, mono=True))
    for k, (key, _) in enumerate(nodes):
        cx = xs[k + 1] + ws[k + 1] / 2
        out.append(rect(cx - 22, dy, 44, 28, "g"))
        out.append(text(cx, dy + 14, key, 14, mono=True))
        out.append(line(cx, dy, cx, y + h + 2, arrow=True))
    return svg(440, 160, *out)


TASK = dict(
    level="Medium",
    topics=["Design", "Hash table", "Linked list"],
    title=("LRU Cache", "LRU-кэш"),
    statement=(
        "Build a cache with a fixed `capacity` that evicts the Least Recently Used entry when it is full. "
        "Both reading and writing count as 'use'.\n\n"
        "- `LRUCache(capacity)` - create an empty cache;\n\n"
        "- `get(key)` - return the value, or `-1` if the key is absent; the key becomes the most recently used;\n\n"
        "- `put(key, value)` - insert or update; if the cache overflows, first evict the least recently used key.\n\n"
        "`get` and `put` must both run in `O(1)` on average.",
        "Сделайте кэш фиксированной ёмкости `capacity`, который при переполнении выбрасывает давно неиспользуемую "
        "запись (Least Recently Used). «Использованием» считаются и чтение, и запись.\n\n"
        "- `LRUCache(capacity)` - создать пустой кэш;\n\n"
        "- `get(key)` - вернуть значение или `-1`, если ключа нет; ключ становится самым свежим;\n\n"
        "- `put(key, value)` - добавить или обновить; если кэш переполнился, сначала выбросить самый давно "
        "использованный ключ.\n\n"
        "И `get`, и `put` должны работать за `O(1)` в среднем.",
    ),
    examples="""\
c = LRUCache(2)
c.put(1, 10); c.put(2, 20)
c.get(1)       -> 10      # order, oldest first: 2, 1
c.put(3, 30)               # full: evicts key 2
c.get(2)       -> -1
c.put(1, 11)               # update counts as use: order 3, 1
c.put(4, 40)               # evicts key 3
c.get(3)       -> -1
c.get(1)       -> 11
c.get(4)       -> 40""",
    figures=[
        dict(svg=lru_fig(),
             caption=("The cache of the example after `put(1, 10)`, `put(2, 20)`, `get(1)`: key 1 is the most recent (next to `head`), key 2 the least recent (next to `tail`). The dict points straight at the nodes.",
                      "Кэш из примера после `put(1, 10)`, `put(2, 20)`, `get(1)`: ключ 1 самый свежий (рядом с `head`), ключ 2 самый старый (рядом с `tail`). Словарь указывает прямо на узлы."),
             after=2),
    ],
    clarify=[
        ("Does `get` count as a use? Yes - a read makes the key the most recent. So does an update through `put`.",
         "`get` считается использованием? Да - чтение делает ключ самым свежим. Обновление через `put` тоже."),
        ("What does `put` of an existing key do when the cache is full? It only updates the value; nothing is evicted.",
         "Что делает `put` уже существующего ключа при полном кэше? Только обновляет значение, ничего не вытесняется."),
        ("Can `capacity` be 0? No, at least 1.",
         "Может ли `capacity` быть равна 0? Нет, минимум 1."),
        ("Is thread safety needed? No, a single thread (a good follow-up question, though).",
         "Нужна потокобезопасность? Нет, один поток (хотя как дополнительный вопрос тема хорошая)."),
    ],
    solutions=[
        dict(name=("Naive: dict + list of keys", "В лоб: словарь и список ключей"),
             text=("Store values in a dict and keep a list of keys ordered by recency (oldest at the front). On every "
                   "access, find the key in the list, remove it and append it to the end; when evicting, pop the first "
                   "key. The dict is fast, but the list is not: `remove` and `pop(0)` walk or shift up to `n` items.",
                   "Значения храним в словаре, а ключи - в списке по порядку свежести (самый старый впереди). При каждом "
                   "обращении находим ключ в списке, удаляем и добавляем в конец; при вытеснении снимаем первый "
                   "ключ. Словарь быстрый, а вот список нет: `remove` и `pop(0)` проходят или сдвигают до `n` элементов."),
             time="get/put O(n)", space="O(capacity)", code=[LRUCacheNaive]),
        dict(name=("Hash map + doubly linked list", "Хеш-таблица и двусвязный список"),
             text=("The slow part is 'find a key in the order and move it'. Fix both halves:\n\n"
                   "- a doubly linked list keeps the order; moving a node to the front or removing it is `O(1)` "
                   "when we already hold the node (we only rewire four pointers);\n\n"
                   "- a dict `key -> node` hands us that node in `O(1)`.\n\n"
                   "The most recent node sits right after `head`, the least recent right before `tail`. "
                   "The two dummy sentinels remove all `None` checks at the ends. The node also stores its `key`, "
                   "so that after evicting `tail.prev` we know what to delete from the dict.\n\n"
                   "(In real Python you would reach for `OrderedDict`, which is exactly this structure; "
                   "interviewers usually want you to build it by hand.)",
                   "Медленная часть - «найти ключ в порядке и переставить». Чиним обе половины:\n\n"
                   "- двусвязный список хранит порядок; переставить узел в начало или удалить его за `O(1)`, "
                   "если узел уже у нас в руках (меняем всего четыре ссылки);\n\n"
                   "- словарь `key -> node` отдаёт нам этот узел за `O(1)`.\n\n"
                   "Самый свежий узел стоит сразу после `head`, самый старый - прямо перед `tail`. Два фиктивных "
                   "узла-сторожа убирают все проверки на `None` по краям. Сам узел хранит и `key`, чтобы после "
                   "вытеснения `tail.prev` мы знали, что удалять из словаря.\n\n"
                   "(В реальном Python вы взяли бы `OrderedDict` - это ровно такая структура; на собеседовании "
                   "обычно хотят, чтобы вы собрали её руками.)"),
             time="get/put O(1)", space="O(capacity)", code=[Node, LRUCache]),
    ],
    hints=[
        ("Which two operations must be fast? 'Find by key' and 'move to the most-recent end / remove the oldest'. One structure rarely does both.",
         "Какие две операции должны быть быстрыми? «Найти по ключу» и «переместить в самый свежий конец / убрать самый старый». Одна структура редко умеет обе."),
        ("Why is a singly linked list not enough to remove a node in `O(1)` when you hold only that node?",
         "Почему односвязного списка недостаточно, чтобы удалить узел за `O(1)`, если у вас есть только он сам?"),
        ("What should the dictionary store as values, so that you can reach the list position directly?",
         "Что словарь должен хранить в значениях, чтобы сразу попадать на позицию в списке?"),
        ("Can sentinel nodes at both ends help you get rid of special cases?",
         "Помогут ли фиктивные узлы по краям избавиться от особых случаев?"),
    ],
    edge=[
        ("`put` on an existing key must update in place and refresh recency without evicting anything, even when the cache is full.",
         "`put` существующего ключа должен обновить значение на месте и освежить ключ, ничего не вытесняя, даже при полном кэше."),
        ("Capacity 1: every new key evicts the previous one; sentinels make `head.next` and `tail.prev` the same node safely.",
         "Ёмкость 1: каждый новый ключ вытесняет предыдущий; благодаря сторожам `head.next` и `tail.prev` указывают на один узел без проблем."),
        ("Remove the evicted key from the dict, not only from the list - forgetting it is a silent memory leak and wrong `len`.",
         "Удаляйте вытесненный ключ и из словаря, а не только из списка - иначе тихая утечка памяти и неверный размер."),
        ("A stored value of `-1` or `0` is a valid value: test the node with `is None`, not with truthiness.",
         "Значение `-1` или `0` - допустимое значение: проверяйте узел через `is None`, а не на истинность."),
    ],
)


def test():
    c = LRUCache(2)
    c.put(1, 10), c.put(2, 20)
    assert c.get(1) == 10
    c.put(3, 30)
    assert c.get(2) == -1
    c.put(1, 11)
    c.put(4, 40)
    assert c.get(3) == -1 and c.get(1) == 11 and c.get(4) == 40

    class Model:  # trivially correct: list of [key, value], oldest first
        def __init__(self, cap):
            self.cap, self.items = cap, []

        def get(self, key):
            for i, kv in enumerate(self.items):
                if kv[0] == key:
                    self.items.append(self.items.pop(i))
                    return kv[1]
            return -1

        def put(self, key, value):
            for i, kv in enumerate(self.items):
                if kv[0] == key:
                    self.items.pop(i)
                    break
            else:
                if len(self.items) == self.cap:
                    self.items.pop(0)
            self.items.append([key, value])

    state = 77

    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % (1 << 31)
        return (state >> 8) % m

    for cls in (LRUCacheNaive, LRUCache):
        for seed in range(80):
            state = seed * 104729 + 3
            cap = 1 + seed % 5
            real, model = cls(cap), Model(cap)
            for _ in range(300):
                k = rnd(8)
                if rnd(2):
                    v = rnd(5) - 2
                    real.put(k, v)
                    model.put(k, v)
                else:
                    assert real.get(k) == model.get(k), (cls.__name__, cap, k)
            if cls is LRUCache:  # structure check: list order == model order, map consistent
                keys, n = [], real.tail.prev
                while n is not real.head:
                    keys.append(n.key)
                    n = n.prev
                assert keys == [kv[0] for kv in model.items] and len(real.map) == len(keys)
