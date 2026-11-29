from figs import *
from figs import _tc


class MedianFinderSort:
    def __init__(self):
        self.nums = []

    def add_num(self, x):
        self.nums.append(x)

    def find_median(self):
        s = sorted(self.nums)
        m = len(s) // 2
        return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2


class MedianFinderInsert:
    def __init__(self):
        self.nums = []

    def add_num(self, x):
        a = self.nums
        lo, hi = 0, len(a)
        while lo < hi:
            mid = (lo + hi) // 2
            if a[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        a.insert(lo, x)

    def find_median(self):
        a = self.nums
        m = len(a) // 2
        return a[m] if len(a) % 2 else (a[m - 1] + a[m]) / 2


class MinHeap:
    def __init__(self):
        self.a = []

    def __len__(self):
        return len(self.a)

    def push(self, x):
        a = self.a
        a.append(x)
        i = len(a) - 1
        while i and a[(i - 1) // 2] > a[i]:
            p = (i - 1) // 2
            a[p], a[i] = a[i], a[p]
            i = p

    def pop(self):
        a = self.a
        top, last = a[0], a.pop()
        if a:
            a[0] = last
            i, n = 0, len(a)
            while True:
                c = 2 * i + 1
                if c + 1 < n and a[c + 1] < a[c]:
                    c += 1
                if c >= n or a[i] <= a[c]:
                    break
                a[i], a[c] = a[c], a[i]
                i = c
        return top


class MedianFinder:
    def __init__(self):
        self.lo = MinHeap()  # lower half, values stored negated (a max-heap)
        self.hi = MinHeap()  # upper half

    def add_num(self, x):
        self.lo.push(-x)
        self.hi.push(-self.lo.pop())
        if len(self.hi) > len(self.lo):
            self.lo.push(-self.hi.pop())

    def find_median(self):
        if len(self.lo) > len(self.hi):
            return -self.lo.a[0]
        return (self.hi.a[0] - self.lo.a[0]) / 2


def _inner(s):
    w, h = [float(v) for v in s.split('viewBox="0 0 ')[1].split('"')[0].split()]
    return w, h, s.split("</defs>", 1)[1][:-len("</svg>")]


def _spec(a, i=0):
    return None if i >= len(a) else (a[i], _spec(a, 2 * i + 1), _spec(a, 2 * i + 2))


def _heap_fig(k):
    stream = [5, 2, 8, 1, 9][:k]
    mf, ref = MedianFinder(), MedianFinderSort()
    for x in stream:
        mf.add_num(x)
        ref.add_num(x)
    assert mf.find_median() == ref.find_median()
    lo, hi = [-v for v in mf.lo.a], list(mf.hi.a)
    marks_lo, marks_hi = {lo[0]: "d"}, {hi[0]: "d"}
    W, y0 = 540, 36
    out = [text(120, 12, "lo: max-heap, lower half", 13, bold=True), text(420, 12, "hi: min-heap, upper half", 13, bold=True),
           line(270, 4, 270, 150, dash=True)]
    for spec, mk, cxm in ((_spec(lo), marks_lo, 120), (_spec(hi), marks_hi, 420)):
        w, h, inner = _inner(tree(spec, marks=mk))
        out.append('<g transform="translate(%s,%s)">%s</g>' % (cxm - w / 2, y0, inner))
    med = mf.find_median()
    out += [text(270, 164, "median = %s" % ("%g" % med), 14, bold=True)]
    if len(lo) == len(hi):
        out.append(text(270, 184, "(%d + %d) / 2" % (lo[0], hi[0]), 12, italic=True))
    else:
        out.append(text(270, 184, "top of lo", 12, italic=True))
    return svg(W, 196, *out)


TASK = dict(
    level="Hard",
    topics=["Heap", "Design", "Two heaps"],
    title=("Find Median from Data Stream", "Медиана потока чисел"),
    statement=(
        "Numbers arrive one at a time, and at any moment someone may ask for the median of everything seen so "
        "far. Design a class with two methods:\n\n"
        "- `add_num(x)` - take a new number from the stream;\n"
        "- `find_median()` - return the median: the middle value of the sorted numbers, or the average of the "
        "two middle ones when their count is even.",
        "Числа приходят по одному, и в любой момент могут спросить медиану всего, что пришло к этому "
        "моменту. Спроектируйте класс с двумя методами:\n\n"
        "- `add_num(x)` - принять новое число из потока;\n"
        "- `find_median()` - вернуть медиану: серединное значение отсортированных чисел, а при чётном "
        "количестве - среднее арифметическое двух средних.",
    ),
    examples="""\
mf = MedianFinder()
mf.add_num(1)
mf.add_num(2)
mf.find_median()   -> 1.5
mf.add_num(3)
mf.find_median()   -> 2
mf.add_num(-5)
mf.find_median()   -> 1.5     (sorted: -5, 1, 2, 3)""",
    figures=[
        dict(svg=_heap_fig(4),
             caption=("Stream 5, 2, 8, 1 (four numbers). The halves are balanced, the darker nodes are the tops; "
                      "the median is the average of the two tops: (2 + 5) / 2 = 3.5.",
                      "Поток 5, 2, 8, 1 (четыре числа). Половины одинаковы по размеру, тёмные узлы - вершины куч; "
                      "медиана - среднее двух вершин: (2 + 5) / 2 = 3.5."),
             after=3),
        dict(svg=_heap_fig(5),
             caption=("After the fifth number, 9: `lo` has one extra element, so the median is simply its top, 5.",
                      "После пятого числа, 9: в `lo` на один элемент больше, поэтому медиана - просто её вершина, "
                      "5."),
             after=3),
    ],
    clarify=[
        ("Can `find_median` be called before any number is added? No, at least one number is guaranteed.",
         "Можно ли вызвать `find_median` до первого `add_num`? Нет, хотя бы одно число уже будет."),
        ("Integers or floats, negatives allowed? Integers, negatives allowed.",
         "Целые или дробные, отрицательные можно? Целые, отрицательные допускаются."),
        ("How are calls distributed? Assume both methods are called often, so both should be fast.",
         "Как распределены вызовы? Считаем, что оба метода вызываются часто, значит, быстрыми должны "
         "быть оба."),
        ("Are the values in a small range (say 0..100)? Not assumed. If they were, a counting array would give "
         "`O(1)` for `add_num` and `O(range)` for a query.",
         "Значения лежат в небольшом диапазоне (скажем, 0..100)? Не предполагаем. Если бы лежали, хватило бы "
         "массива счётчиков: `add_num` за `O(1)`, запрос за `O(диапазон)`."),
    ],
    solutions=[
        dict(name=("Keep a list, sort on every query", "Список и сортировка при каждом запросе"),
             text=("Append numbers to a list. When the median is requested, sort a copy and take the middle. "
                   "Easy to get right, but every query pays for a full sort.",
                   "Складываем числа в список. Когда просят медиану, сортируем и берём середину. Легко "
                   "написать без ошибок, но каждый запрос платит за полную сортировку."),
             time="add O(1), median O(n log n)", space="O(n)", code=[MedianFinderSort]),
        dict(name=("Sorted list with binary search insertion", "Отсортированный список и вставка бинарным поиском"),
             text=("Keep the list sorted all the time. A hand-written binary search finds the place for "
                   "the new number in `O(log n)`, then `insert` shifts the tail. The median is then just the "
                   "middle element(s). The shifting is the remaining `O(n)` cost, though it is a fast "
                   "memory move.",
                   "Список всегда отсортирован. Бинарный поиск, написанный вручную, находит место для нового "
                   "числа за `O(log n)`, а `insert` сдвигает хвост. Медиана - это просто средний элемент "
                   "(или два). Остаётся `O(n)` на сдвиг, хотя это быстрое копирование памяти."),
             time="add O(n), median O(1)", space="O(n)", code=[MedianFinderInsert]),
        dict(name=("Two heaps", "Две кучи"),
             text=("We do not need full order, only the middle. Split the numbers into the lower half "
                   "(a max-heap `lo`) and the upper half (a min-heap `hi`). The median is always at the "
                   "tops of the heaps. We keep two invariants: everything in `lo` is `<=` everything in `hi`, "
                   "and `len(lo)` is equal to `len(hi)` or one more.\n\n"
                   "Adding a number: push it into `lo`, move `lo`'s maximum to `hi` (this keeps the order "
                   "between halves), and if `hi` became larger, move its minimum back to `lo`.\n\n"
                   "We write one min-heap by hand: an array where the children of `i` are `2i + 1` and "
                   "`2i + 2`. `push` adds at the end and sifts up while the parent is bigger. `pop` takes the "
                   "root, puts the last element in its place and sifts it down, swapping with the smaller "
                   "child. For the max-heap we store negated values.",
                   "Полный порядок нам не нужен, нужна только середина. Делим числа на нижнюю половину "
                   "(max-куча `lo`) и верхнюю (min-куча `hi`). Медиана всегда лежит на вершинах куч. "
                   "Держим два инварианта: всё в `lo` не больше всего в `hi`, и `len(lo)` равна `len(hi)` "
                   "или на единицу больше.\n\n"
                   "Добавление числа: кладём его в `lo`, перекладываем максимум `lo` в `hi` (так порядок "
                   "между половинами сохраняется), и если `hi` стала больше, возвращаем её минимум в `lo`.\n\n"
                   "Одну min-кучу пишем вручную: массив, где дети элемента `i` - это `2i + 1` и `2i + 2`. "
                   "`push` добавляет в конец и поднимает вверх, пока родитель больше. `pop` забирает корень, "
                   "ставит на его место последний элемент и опускает вниз, меняя с меньшим из детей. "
                   "Для max-кучи храним числа с обратным знаком."),
             time="add O(log n), median O(1)", space="O(n)", code=[MinHeap, MedianFinder]),
    ],
    hints=[
        ("Which part of the sorted order do you really need to answer a query?",
         "Какая часть отсортированного порядка действительно нужна, чтобы ответить на запрос?"),
        ("Imagine the numbers split into a lower half and an upper half. What do you need from each half?",
         "Представьте, что числа разделены на нижнюю и верхнюю половины. Что нужно знать про каждую?"),
        ("Which data structure gives the maximum of one half and the minimum of the other in `O(1)`, "
         "with cheap insertion?",
         "Какая структура отдаёт максимум одной половины и минимум другой за `O(1)` с дешёвой вставкой?"),
        ("How do you keep the halves balanced when a new number lands on the wrong side?",
         "Как сохранять баланс половин, если новое число попало не в ту сторону?"),
    ],
    edge=[
        ("A single number: the median is that number (`lo` has 1 element, `hi` is empty).",
         "Одно число: медиана равна ему (в `lo` один элемент, `hi` пуста)."),
        ("Duplicates and negative numbers: nothing special, but check that negating values in `lo` "
         "does not mix up the signs when reading the median.",
         "Повторы и отрицательные числа: ничего особенного, но следите, чтобы инверсия знака в `lo` "
         "не перепутала знаки при чтении медианы."),
        ("Even count: the answer is a fraction (`(1 + 2) / 2 = 1.5`), so return a float, "
         "and avoid integer division in languages that truncate.",
         "Чётное количество: ответ дробный (`(1 + 2) / 2 = 1.5`), возвращайте число с плавающей точкой и "
         "избегайте целочисленного деления в языках, где оно отсекает дробную часть."),
    ],
)


def _median(nums):
    s = sorted(nums)
    m = len(s) // 2
    return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2


def test():
    import random
    for cls in (MedianFinderSort, MedianFinderInsert, MedianFinder):
        mf = cls()
        mf.add_num(1)
        mf.add_num(2)
        assert mf.find_median() == 1.5
        mf.add_num(3)
        assert mf.find_median() == 2
        mf.add_num(-5)
        assert mf.find_median() == 1.5
    rng = random.Random(42)
    for _ in range(40):  # the hand-written heap alone
        h, items = MinHeap(), [rng.randint(-20, 20) for _ in range(rng.randint(1, 60))]
        for x in items:
            h.push(x)
        assert [h.pop() for _ in items] == sorted(items)
    for seed in range(60):
        rng = random.Random(seed)
        span = rng.choice([3, 10, 1000])
        finders = [MedianFinderSort(), MedianFinderInsert(), MedianFinder()]
        seen = []
        for _ in range(rng.randint(1, 120)):
            x = rng.randint(-span, span)
            seen.append(x)
            want = _median(seen)
            for f in finders:
                f.add_num(x)
                assert f.find_median() == want, (type(f).__name__, seen)
