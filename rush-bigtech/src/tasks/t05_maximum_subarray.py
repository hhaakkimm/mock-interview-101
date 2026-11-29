from figs import *


def max_subarray_brute(nums):
    best = nums[0]
    for i in range(len(nums)):
        total = 0
        for j in range(i, len(nums)):
            total += nums[j]
            best = max(best, total)
    return best


def max_subarray(nums):
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best


def kadane_row(nums):
    cur, out = 0, []
    for i, x in enumerate(nums):
        cur = x if i == 0 else max(x, cur + x)
        out.append(cur)
    return out


_NUMS5 = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
_CUR5 = kadane_row(_NUMS5)
assert sum(_NUMS5[3:7]) == max(_CUR5) == 6


TASK = dict(
    level="Easy",
    topics=["Dynamic programming", "Greedy"],
    title=("Maximum Subarray", "Подмассив с максимальной суммой"),
    statement=(
        "Daily profit of a small shop is given as a list `nums` (negative numbers are loss days). Find the "
        "contiguous stretch of days, at least one day long, with the largest total profit, and return that total.",
        "Дневная прибыль небольшого магазина задана списком `nums` (отрицательные числа - убыточные дни). Найдите "
        "непрерывный отрезок дней, не короче одного дня, с наибольшей суммарной прибылью, и верните эту сумму.",
    ),
    examples="""\
max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4])  -> 6    ([4, -1, 2, 1])
max_subarray([5, 4, -1, 7, 8])                 -> 23   (the whole array)
max_subarray([1])                              -> 1
max_subarray([-3, -1, -2])                     -> -1   (best is a single element)""",
    figures=[
        dict(svg=array(_NUMS5, marks={3: "g", 4: "g", 5: "g", 6: "g"}, below=dict(enumerate(_CUR5))),
             caption=("Under each cell: the best sum of a subarray that ends there (`max(x, prev + x)`). It peaks at 6 on the grey stretch `[4, -1, 2, 1]`.",
                      "Под каждой ячейкой - лучшая сумма подмассива, который заканчивается в ней (`max(x, prev + x)`). Максимум 6 достигается на сером отрезке `[4, -1, 2, 1]`."),
             after=2),
    ],
    clarify=[
        ("Can the subarray be empty? No, at least one element. So for an all-negative array the answer is its largest element, not 0.",
         "Может ли подмассив быть пустым? Нет, минимум один элемент. Поэтому для массива из одних отрицательных "
         "чисел ответ - его наибольший элемент, а не 0."),
        ("Contiguous or any subset? Contiguous: elements next to each other.",
         "Подряд идущие элементы или любое подмножество? Подряд идущие, вплотную друг к другу."),
        ("Do I return the sum or the boundaries? Only the sum (finding the boundaries is a nice follow-up).",
         "Возвращать сумму или границы? Только сумму (границы - хороший дополнительный вопрос)."),
        ("Is the array non-empty? Yes, it has at least one element.",
         "Массив не пустой? Да, в нём минимум один элемент."),
    ],
    solutions=[
        dict(name=("Brute force: every start, running sum", "Перебор: каждое начало и накопленная сумма"),
             text=("Pick the start `i`, extend the end `j` one step at a time and keep a running sum, so we do not "
                   "recompute it. Recomputing each sum from scratch would be `O(n^3)`; the running sum brings it to `O(n^2)`.",
                   "Выбираем начало `i`, двигаем конец `j` по одному шагу и держим накопленную сумму, чтобы не "
                   "пересчитывать её заново. Если считать каждую сумму с нуля, получится `O(n^3)`; накопленная "
                   "сумма снижает до `O(n^2)`."),
             time="O(n^2)", space="O(1)", code=[max_subarray_brute]),
        dict(name=("Kadane's algorithm", "Алгоритм Кадане"),
             text=("Let `cur` be the best sum of a subarray that ends exactly at the current element. There are only "
                   "two options: start fresh with `x` alone (the past was dragging us down), or extend the best "
                   "subarray that ended at the previous element. So `cur = max(x, cur + x)`. "
                   "The answer is the largest `cur` over all positions.\n\n"
                   "Same thing in words: if the running sum became negative, throw it away - it can only hurt whatever comes next.",
                   "Пусть `cur` - лучшая сумма подмассива, который заканчивается ровно в текущем элементе. Вариантов "
                   "всего два: начать заново с одного `x` (прошлое только тянуло вниз) или продолжить лучший "
                   "подмассив, закончившийся в предыдущей позиции. Отсюда `cur = max(x, cur + x)`. "
                   "Ответ - наибольшее `cur` по всем позициям.\n\n"
                   "То же словами: если накопленная сумма стала отрицательной, выкидываем её - дальше она только "
                   "мешала бы."),
             time="O(n)", space="O(1)", code=[max_subarray]),
    ],
    hints=[
        ("Consider all subarrays that end at position `i`. Which one of them is the best?",
         "Рассмотрите все подмассивы, которые заканчиваются в позиции `i`. Какой из них лучший?"),
        ("How is the best subarray ending at `i` related to the best one ending at `i - 1`?",
         "Как лучший подмассив, заканчивающийся в `i`, связан с лучшим, заканчивающимся в `i - 1`?"),
        ("When is it better to abandon everything before `i` and start over?",
         "Когда выгоднее забыть всё, что было до `i`, и начать заново?"),
    ],
    edge=[
        ("All numbers negative: initialise `best` with `nums[0]`, not with 0, or you will return 0 for an empty subarray.",
         "Все числа отрицательные: инициализируйте `best` значением `nums[0]`, а не нулём, иначе вернёте 0 для пустого подмассива."),
        ("Single element: the loop does not run and the answer is that element.",
         "Один элемент: цикл не выполнится, ответ - этот элемент."),
        ("Zeros and large sums: in a fixed-width language mind overflow of the running sum.",
         "Нули и большие суммы: в языке с ограниченной разрядностью следите за переполнением накопленной суммы."),
    ],
)


def test():
    for nums, want in [([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6), ([5, 4, -1, 7, 8], 23), ([1], 1),
                       ([-3, -1, -2], -1), ([0], 0), ([-1, 2], 2)]:
        assert max_subarray_brute(nums) == want, nums
        assert max_subarray(nums) == want, nums

    def ref(nums):
        return max(sum(nums[i:j]) for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))

    from itertools import product
    for n in range(1, 7):
        for t in product(range(-2, 3), repeat=n):
            nums = list(t)
            assert max_subarray(nums) == max_subarray_brute(nums) == ref(nums), nums

    state = 5

    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % (1 << 31)
        return (state >> 8) % m

    for _ in range(1500):
        nums = [rnd(21) - 10 for _ in range(rnd(14) + 1)]
        assert max_subarray(nums) == max_subarray_brute(nums) == ref(nums), nums
