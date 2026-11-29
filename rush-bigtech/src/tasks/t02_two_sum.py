from figs import *


def two_sum_brute(nums, target):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []


def two_sum_sorted(nums, target):
    order = sorted(range(len(nums)), key=lambda i: nums[i])
    lo, hi = 0, len(order) - 1
    while lo < hi:
        s = nums[order[lo]] + nums[order[hi]]
        if s == target:
            return sorted([order[lo], order[hi]])
        if s < target:
            lo += 1
        else:
            hi -= 1
    return []


def two_sum(nums, target):
    seen = {}  # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
    return []


TASK = dict(
    level="Easy",
    topics=["Hash table", "Arrays"],
    title=("Two Sum", "Два числа с заданной суммой"),
    statement=(
        "You have a row of gift cards with different balances and want to pay exactly `target` "
        "using two of them. Given the list `nums` of balances, find two different positions `i < j` "
        "such that `nums[i] + nums[j] == target` and return them as `[i, j]`.\n\n"
        "Every input has exactly one such pair, and one card cannot be used twice.",
        "Перед вами ряд подарочных карт с разными суммами на балансе, и нужно заплатить ровно `target`, "
        "использовав две карты. Дан список балансов `nums`. Найдите две разные позиции `i < j`, для которых "
        "`nums[i] + nums[j] == target`, и верните их как `[i, j]`.\n\n"
        "В каждом входе такая пара ровно одна, а одну карту дважды использовать нельзя.",
    ),
    examples="""\
two_sum([2, 7, 11, 15], 9)  -> [0, 1]    (2 + 7)
two_sum([3, 2, 4], 6)       -> [1, 2]    (2 + 4)
two_sum([3, 3], 6)          -> [0, 1]    (equal values, two positions)
two_sum([-1, -2, -3], -5)   -> [1, 2]""",
    figures=[
        dict(svg=array([2, 7, 11, 15], marks={0: "g", 1: "k"}, above={1: "i"},
                       below={0: "seen: {2: 0}", 1: "need 9-7 = 2: found"}, cell=104),
             caption=("One pass with a hash table, target 9. At `i = 1` (value 7) we need 2, and 2 is already in the "
                      "table at index 0, so the answer is `[0, 1]`.",
                      "Один проход с хеш-таблицей, цель 9. При `i = 1` (значение 7) нужна двойка, а она уже лежит в "
                      "таблице с индексом 0 - ответ `[0, 1]`."),
             after=3),
    ],
    clarify=[
        ("Do we return the values or the indices? The indices, as `[i, j]` with `i < j`.",
         "Возвращаем значения или индексы? Индексы, в виде `[i, j]`, где `i < j`."),
        ("Can the same element be used twice? No - two different positions. But two equal values at different positions are fine.",
         "Можно ли взять один элемент дважды? Нет, нужны две разные позиции. А вот два одинаковых значения на разных позициях - можно."),
        ("Can there be several answers or none? The statement guarantees exactly one. (If there were none, we would return an empty list.)",
         "Ответов может быть несколько или ни одного? По условию ровно один. (Если бы его не было, вернули бы пустой список.)"),
        ("Are numbers negative, is the array sorted? Negatives are allowed, the array is not sorted.",
         "Числа бывают отрицательные, массив отсортирован? Отрицательные бывают, отсортирован массив не обязан быть."),
    ],
    solutions=[
        dict(name=("Brute force: all pairs", "Перебор всех пар"),
             text=("Try every pair `(i, j)` with `i < j` and check the sum. Simple and correct, but for each element "
                   "we rescan the whole tail of the array.",
                   "Перебираем все пары `(i, j)`, где `i < j`, и проверяем сумму. Просто и верно, но для каждого "
                   "элемента мы заново просматриваем весь хвост массива."),
             time="O(n^2)", space="O(1)", code=[two_sum_brute]),
        dict(name=("Sort + two pointers", "Сортировка и два указателя"),
             text=("Sort the indices by value. Put one pointer at the smallest value and one at the largest. "
                   "If the sum is too small, only moving the left pointer right can increase it; if too big, "
                   "move the right pointer left. Each step throws away one candidate for good. "
                   "We sort indices (not values) because the answer needs the original positions.",
                   "Сортируем индексы по значениям. Один указатель ставим на самое маленькое значение, другой - на "
                   "самое большое. Сумма мала - увеличить её может только сдвиг левого указателя вправо; велика - "
                   "двигаем правый влево. Каждый шаг навсегда отбрасывает одного кандидата. Сортируем именно "
                   "индексы, а не значения: в ответе нужны исходные позиции."),
             time="O(n log n)", space="O(n)", code=[two_sum_sorted]),
        dict(name=("One pass with a hash table", "Один проход и хеш-таблица"),
             text=("For the current number `x` the partner is fixed: `target - x`. So instead of searching for it, "
                   "just ask a dict: have I already seen this value? If yes, its stored index and the current one "
                   "are the answer. If not, remember `x -> i` and move on.\n\n"
                   "We look up before we insert, so an element can never pair with itself "
                   "(`[3, 3]`, target 6 still works: the second 3 finds the first).",
                   "Для текущего числа `x` напарник определён однозначно: `target - x`. Поэтому не ищем его по "
                   "массиву, а просто спрашиваем у словаря: «Такое значение мне уже встречалось?» Если да - "
                   "сохранённый индекс и текущий и есть ответ. Если нет - запоминаем `x -> i` и идём дальше.\n\n"
                   "Сначала смотрим в словарь и только потом записываем, поэтому элемент не может спариться "
                   "сам с собой (`[3, 3]` и 6 работает: вторая тройка находит первую)."),
             time="O(n)", space="O(n)", code=[two_sum]),
    ],
    hints=[
        ("Fix `nums[i]`. What exact value are you looking for among the other elements?",
         "Зафиксируйте `nums[i]`. Какое именно значение вам нужно среди остальных элементов?"),
        ("Can you answer 'have I seen this value before, and where?' without scanning the array?",
         "Можно ли ответить на вопрос «видел ли я это значение раньше и где?», не просматривая массив?"),
        ("Do you need two passes, or can you build the lookup table while walking?",
         "Нужно ли два прохода, или таблицу можно строить прямо по ходу?"),
    ],
    edge=[
        ("Equal values (`[3, 3]`, target 6): insert into the dict after the lookup, not before.",
         "Одинаковые значения (`[3, 3]`, цель 6): записывайте в словарь после проверки, а не до неё."),
        ("`target = 2 * x` for a single `x`: a naive 'is `target - x` in the set' wrongly pairs `x` with itself.",
         "`target = 2 * x` при единственном `x`: наивная проверка «есть ли `target - x` в множестве» ошибочно "
         "спарит `x` с самим собой."),
        ("Negatives and zeros: `[0, 4, 0]`, target 0. Do not assume positive numbers (no early `break` on `x > target`).",
         "Отрицательные числа и нули: `[0, 4, 0]`, цель 0. Не считайте числа положительными (не обрывайте цикл на `x > target`)."),
    ],
)


def test():
    cases = [([2, 7, 11, 15], 9, [0, 1]), ([3, 2, 4], 6, [1, 2]), ([3, 3], 6, [0, 1]),
             ([-1, -2, -3], -5, [1, 2]), ([0, 4, 0], 0, [0, 2])]
    for f in (two_sum_brute, two_sum_sorted, two_sum):
        for nums, target, want in cases:
            assert f(nums, target) == want, (f.__name__, nums, target)

    state = 12345

    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % (1 << 31)
        return (state >> 8) % m

    for _ in range(3000):
        nums = [rnd(11) - 5 for _ in range(rnd(9) + 2)]
        target = rnd(21) - 10
        exists = any(nums[i] + nums[j] == target for i in range(len(nums)) for j in range(i + 1, len(nums)))
        for f in (two_sum_brute, two_sum_sorted, two_sum):
            r = f(nums, target)
            if exists:
                assert len(r) == 2 and 0 <= r[0] < r[1] < len(nums) and nums[r[0]] + nums[r[1]] == target, (f.__name__, nums, target, r)
            else:
                assert r == [], (f.__name__, nums, target, r)
