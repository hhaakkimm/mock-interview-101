"""LFU Cache with O(1) get/put."""

from figs import *


class LFUCacheNaive:
    def __init__(self, capacity):
        self.cap = capacity
        self.data = {}  # key -> [value, freq, last_used_tick]
        self.tick = 0

    def _use(self, key):
        self.tick += 1
        self.data[key][1] += 1
        self.data[key][2] = self.tick

    def get(self, key):
        if key not in self.data:
            return -1
        self._use(key)
        return self.data[key][0]

    def put(self, key, value):
        if self.cap <= 0:
            return
        if key in self.data:
            self.data[key][0] = value
            self._use(key)
            return
        if len(self.data) >= self.cap:
            victim = min(self.data, key=lambda k: (self.data[k][1], self.data[k][2]))
            del self.data[victim]
        self.tick += 1
        self.data[key] = [value, 1, self.tick]


class LFUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.data = {}     # key -> [value, freq]
        self.buckets = {}  # freq -> {key: None}, oldest key first
        self.min_freq = 0

    def _touch(self, key):
        entry = self.data[key]
        f = entry[1]
        del self.buckets[f][key]
        if not self.buckets[f]:
            del self.buckets[f]
            if self.min_freq == f:
                self.min_freq = f + 1
        entry[1] = f + 1
        self.buckets.setdefault(f + 1, {})[key] = None

    def get(self, key):
        if key not in self.data:
            return -1
        self._touch(key)
        return self.data[key][0]

    def put(self, key, value):
        if self.cap <= 0:
            return
        if key in self.data:
            self.data[key][0] = value
            self._touch(key)
            return
        if len(self.data) >= self.cap:
            bucket = self.buckets[self.min_freq]
            victim = next(iter(bucket))  # oldest key among the least used
            del bucket[victim]
            if not bucket:
                del self.buckets[self.min_freq]
            del self.data[victim]
        self.data[key] = [value, 1]
        self.buckets.setdefault(1, {})[key] = None
        self.min_freq = 1


def _lfu_fig(ops, victim):
    """Draw the real LFUCache state after `ops` (list of (method, args)); `victim` is the key to be evicted next."""
    c = LFUCache(2)
    for m, a in ops:
        getattr(c, m)(*a)
    rows = sorted(c.buckets) if c.buckets else [1]
    rows = [1, 2] if set(rows) <= {1, 2} else rows
    out, y0, rh = [], 34, 66
    out.append(text(190, 12, "oldest", 12, italic=True))
    out.append(line(214, 12, 330, 12, arrow=True))
    out.append(text(350, 12, "newest", 12, italic=True))
    for r, f in enumerate(rows):
        y = y0 + r * rh
        if f == c.min_freq:
            out.append(text(40, y + 20, "min_freq", 13, bold=True))
            out.append(line(80, y + 20, 104, y + 20, arrow=True))
        out.append(rect(110, y, 64, 40, "g"))
        out.append(text(142, y + 20, "freq %d" % f, 13, bold=True))
        keys = list(c.buckets.get(f, {}))
        for i in range(3):
            out.append(rect(184 + i * 44, y, 40, 40, "w", dash=True, stroke="#aaa", sw=1))
        for i, k in enumerate(keys):
            m = "k" if k == victim else "w"
            out.append(rect(184 + i * 44, y, 40, 40, m))
            out.append(text(204 + i * 44, y + 20, k, 14, fill="#fff" if m == "k" else "#000"))
            if k == victim:
                out.append(text(204 + i * 44, y + 52, "evict next", 11, italic=True))
    out.append(text(480, 12, "key -> (value, freq)", 12, italic=True))
    for r, k in enumerate(sorted(c.data)):
        v, f = c.data[k]
        out.append(rect(420, y0 + r * 34, 40, 28, "g"))
        out.append(text(440, y0 + r * 34 + 14, k, 13, bold=True))
        out.append(rect(460, y0 + r * 34, 90, 28, "w"))
        out.append(text(505, y0 + r * 34 + 14, "(%s, %s)" % (v, f), 13))
    return svg(556, y0 + len(rows) * rh + 4, *out)


TASK = dict(
    level="Hard",
    topics=["Design", "Hash table", "Linked list"],
    title=("LFU Cache", "LFU-кэш"),
    statement=(
        "You are building a cache for a service that has room for only `capacity` entries. "
        "When the cache is full and a new key arrives, evict the key that has been used the "
        "**fewest** times. If several keys share the lowest use count, evict the one that was "
        "used **longest ago** (least recently used).\n\n"
        "Implement `LFUCache(capacity)` with two methods:\n\n"
        "- `get(key)` - return the value, or `-1` if the key is not in the cache;\n"
        "- `put(key, value)` - insert a new key or update an existing one.\n\n"
        "Every `get` hit and every `put` counts as one use of the key (a freshly inserted key has "
        "exactly one use). Both methods must run in O(1) on average.",
        "Вы делаете кэш для сервиса, в котором помещается всего `capacity` записей. "
        "Когда кэш полон и приходит новый ключ, нужно выкинуть тот ключ, которым пользовались "
        "**реже всего**. Если таких несколько - выкидываем того, к которому обращались "
        "**давнее всех** (то есть least recently used).\n\n"
        "Реализуйте `LFUCache(capacity)` с двумя методами:\n\n"
        "- `get(key)` - вернуть значение или `-1`, если ключа в кэше нет;\n"
        "- `put(key, value)` - добавить новый ключ или обновить существующий.\n\n"
        "Каждый успешный `get` и каждый `put` считается одним использованием ключа "
        "(только что добавленный ключ использован ровно один раз). "
        "Оба метода должны работать за O(1) в среднем.",
    ),
    examples="""\
cache = LFUCache(2)
put(1, 1)
put(2, 2)
get(1)      -> 1      (key 1 used 2 times, key 2 once)
put(3, 3)   evicts key 2 (fewest uses)
get(2)      -> -1
get(3)      -> 3      (keys 1 and 3 both used 2 times)
put(4, 4)   evicts key 1 (tie, 1 was used longer ago)
get(1)      -> -1
get(3)      -> 3
get(4)      -> 4""",
    figures=[
        dict(svg=_lfu_fig([("put", (1, 1)), ("put", (2, 2)), ("get", (1,))], victim=2),
             caption=("State of the example after `get(1)`: key 2 is alone in the bucket `min_freq = 1`, so `put(3, 3)` evicts it.",
                      "Состояние из примера после `get(1)`: ключ 2 один в корзине `min_freq = 1`, поэтому `put(3, 3)` выкинет именно его."),
             after=2),
        dict(svg=_lfu_fig([("put", (1, 1)), ("put", (2, 2)), ("get", (1,)), ("put", (3, 3)), ("get", (2,)), ("get", (3,))], victim=1),
             caption=("After `get(3)` bucket 1 is empty, so `min_freq` became 2. Keys 1 and 3 are tied; key 1 is first in line, so `put(4, 4)` evicts it.",
                      "После `get(3)` корзина 1 опустела, и `min_freq` стал равен 2. Ключи 1 и 3 равны по частоте, но ключ 1 стоит первым, поэтому `put(4, 4)` выкинет его."),
             after=2),
    ],
    clarify=[
        ("Does updating an existing key with `put` count as a use? Yes, exactly like `get`.",
         "Обновление существующего ключа через `put` считается использованием? Да, так же, как и `get`."),
        ("What does `get` return for a missing key, and does a miss change anything? It returns `-1`, "
         "nothing changes.",
         "Что возвращает `get` для отсутствующего ключа, и меняет ли промах что-нибудь? Возвращает `-1`, "
         "ничего не меняется."),
        ("Can the capacity be 0? Yes - then `put` stores nothing and every `get` returns `-1`.",
         "Ёмкость может быть нулевой? Да - тогда `put` ничего не хранит, а любой `get` возвращает `-1`."),
        ("Is O(n) eviction acceptable? No, both operations must be O(1) on average.",
         "Можно ли выкидывать за O(n)? Нет, обе операции должны быть O(1) в среднем."),
    ],
    solutions=[
        dict(name=("Scan for the victim", "Ищем жертву полным перебором"),
             text=("Keep for every key its value, its use count and the time of its last use (a global "
                   "counter that grows on every operation). `get` and `put` are plain dictionary work. "
                   "Only the eviction is slow: scan all keys and take the minimum by `(count, last_used)`. "
                   "Correct, and a good first answer, but one eviction costs O(n).",
                   "Для каждого ключа храним значение, число использований и время последнего обращения "
                   "(глобальный счётчик, который растёт на каждой операции). `get` и `put` - это обычная "
                   "работа со словарём. Медленно только вытеснение: пробегаем по всем ключам и берём минимум "
                   "по паре `(число обращений, время последнего)`. Работает верно и годится как первый ответ, "
                   "но одно вытеснение стоит O(n)."),
             time="get O(1), put O(n)", space="O(capacity)", code=[LFUCacheNaive]),
        dict(name=("Buckets by frequency + min_freq", "Корзины по частоте + min_freq"),
             text=("What do we really need on eviction? The oldest key among those with the "
                   "smallest count. So group keys into buckets: `freq -> keys in order of use`. "
                   "Eviction takes the first key of the bucket `min_freq`. "
                   "On every use a key moves from bucket `f` to bucket `f + 1` (appended at the end, so "
                   "the oldest stays first). If the bucket `f` became empty and `f` was the minimum, "
                   "then `min_freq` becomes `f + 1` - the key we just moved lives there. A brand new key "
                   "always has frequency 1, so `min_freq = 1` after an insert.\n\n"
                   "Instead of `OrderedDict` or a linked list, use a plain `dict` per bucket: "
                   "Python dicts remember insertion order, `next(iter(d))` is the oldest key, and "
                   "`del` plus re-insert elsewhere is O(1). (In other languages: a doubly linked list per "
                   "bucket. CPython can skip over deleted slots at the front of a dict, which is fine "
                   "in practice, but say it out loud.)",
                   "Давайте подумаем, что нам нужно при вытеснении. Самый давний ключ среди тех, у кого "
                   "число обращений минимально. Значит, раскладываем ключи по корзинам: "
                   "`частота -> ключи в порядке использования`. Вытесняем первый ключ из корзины `min_freq`. "
                   "При каждом обращении ключ переезжает из корзины `f` в корзину `f + 1` (в конец, так что "
                   "самый старый остаётся первым). Если корзина `f` опустела и `f` была минимальной, "
                   "то `min_freq` становится `f + 1` - ведь именно туда мы только что переложили ключ. "
                   "Новый ключ всегда стартует с частоты 1, поэтому после вставки `min_freq = 1`.\n\n"
                   "Вместо `OrderedDict` или связного списка берём обычный `dict` на каждую корзину: "
                   "словари в Python помнят порядок вставки, `next(iter(d))` даёт самый старый ключ, "
                   "а удалить и вставить в другую корзину - O(1). (В других языках тут двусвязный список "
                   "на корзину. CPython может пропускать удалённые слоты в начале словаря - на практике это "
                   "не страшно, но на собеседовании лучше проговорить.)"),
             time="O(1) average per operation", space="O(capacity)", code=[LFUCache]),
    ],
    hints=[
        ("Forget the cache for a second: for each use count, which keys have it, and in what order?",
         "Забудьте на секунду про кэш: для каждого числа использований - какие ключи его имеют и в каком порядке?"),
        ("Group keys by frequency. What structure gives you 'oldest key' and 'remove from the middle' in O(1)?",
         "Сгруппируйте ключи по частоте. Какая структура даёт и «самый старый ключ», и «удаление из "
         "середины» за O(1)?"),
        ("How do you find the smallest frequency without scanning? Track it, and ask when it can change.",
         "Как найти минимальную частоту без перебора? Хранить её отдельно - и подумать, когда она может "
         "измениться."),
    ],
    edge=[
        ("`capacity = 0`: `put` must not try to evict from an empty cache.",
         "`capacity = 0`: `put` не должен пытаться вытеснять из пустого кэша."),
        ("Updating an existing key when the cache is full must not evict anything.",
         "Обновление существующего ключа в полном кэше ничего не вытесняет."),
        ("Forgetting to bump `min_freq` when its bucket empties, or to reset it to 1 on insert - "
         "the two classic bugs.",
         "Забыли сдвинуть `min_freq`, когда его корзина опустела, или сбросить в 1 при вставке - "
         "две классические ошибки."),
    ],
)


class _Ref:
    """Trivially correct model: keys ordered by recency, linear scan."""

    def __init__(self, cap):
        self.cap, self.val, self.freq, self.order = cap, {}, {}, []

    def _use(self, k):
        self.freq[k] += 1
        self.order.remove(k)
        self.order.append(k)

    def get(self, k):
        if k not in self.val:
            return -1
        self._use(k)
        return self.val[k]

    def put(self, k, v):
        if self.cap <= 0:
            return
        if k in self.val:
            self.val[k] = v
            self._use(k)
            return
        if len(self.val) >= self.cap:
            m = min(self.freq.values())
            victim = next(x for x in self.order if self.freq[x] == m)
            self.order.remove(victim)
            del self.val[victim], self.freq[victim]
        self.val[k], self.freq[k] = v, 1
        self.order.append(k)


def test():
    import random
    for cls in (LFUCacheNaive, LFUCache):
        c = cls(2)
        c.put(1, 1)
        c.put(2, 2)
        assert c.get(1) == 1
        c.put(3, 3)
        assert c.get(2) == -1
        assert c.get(3) == 3
        c.put(4, 4)
        assert c.get(1) == -1
        assert c.get(3) == 3
        assert c.get(4) == 4
    rnd = random.Random(9)
    for seed in range(400):
        cap = rnd.randint(0, 5)
        keys = rnd.randint(1, 8)
        impls = [LFUCacheNaive(cap), LFUCache(cap)]
        ref = _Ref(cap)
        for step in range(200):
            k = rnd.randrange(keys)
            if rnd.random() < 0.5:
                v = rnd.randrange(1000)
                ref.put(k, v)
                for c in impls:
                    c.put(k, v)
            else:
                want = ref.get(k)
                for c in impls:
                    assert c.get(k) == want, (type(c), seed, step)
