from figs import *


class MinStackScan:
    def __init__(self):
        self.items = []

    def push(self, x):
        self.items.append(x)

    def pop(self):
        self.items.pop()

    def top(self):
        return self.items[-1]

    def get_min(self):
        return min(self.items)


class MinStack:
    def __init__(self):
        self.items = []
        self.mins = []  # non-increasing record of minimums

    def push(self, x):
        self.items.append(x)
        if not self.mins or x <= self.mins[-1]:
            self.mins.append(x)

    def pop(self):
        if self.items.pop() == self.mins[-1]:
            self.mins.pop()

    def top(self):
        return self.items[-1]

    def get_min(self):
        return self.mins[-1]


class MinStackPairs:
    def __init__(self):
        self.items = []  # (value, min of everything up to and including it)

    def push(self, x):
        low = min(x, self.items[-1][1]) if self.items else x
        self.items.append((x, low))

    def pop(self):
        self.items.pop()

    def top(self):
        return self.items[-1][0]

    def get_min(self):
        return self.items[-1][1]


class MinStackEncoded:
    def __init__(self):
        self.diffs = []  # x - min at the moment of push
        self.min = 0

    def push(self, x):
        if not self.diffs:
            self.min = x
            self.diffs.append(0)
            return
        self.diffs.append(x - self.min)
        if x < self.min:
            self.min = x

    def pop(self):
        d = self.diffs.pop()
        if d < 0:  # this push made a new minimum; restore the old one
            self.min -= d

    def top(self):
        d = self.diffs[-1]
        return self.min if d < 0 else self.min + d

    def get_min(self):
        return self.min


def two_stacks(pushes):
    items, mins = [], []
    for x in pushes:  # same rule as MinStack above
        items.append(x)
        if not mins or x <= mins[-1]:
            mins.append(x)
    bw, bh, rows = 54, 30, len(items)
    out = []
    for name, st, x0 in (("items", items, 70), ("mins", mins, 230)):
        floor = 14 + rows * bh
        out.append(line(x0, 14, x0, floor, sw=1.8))
        out.append(line(x0, floor, x0 + bw, floor, sw=1.8))
        out.append(line(x0 + bw, 14, x0 + bw, floor, sw=1.8))
        for j, v in enumerate(st):
            out.append(rect(x0 + 2, floor - (j + 1) * bh, bw - 4, bh - 2, "g" if j == len(st) - 1 else "w"))
            out.append(text(x0 + bw / 2, floor - j * bh - bh / 2 - 1, v, 15))
        ty = floor - len(st) * bh + bh / 2 - 1
        out.append(text(x0 - 22, ty, "top", 12, italic=True))
        out.append(line(x0 - 8, ty, x0 + 4, ty, arrow=True))
        out.append(text(x0 + bw / 2, floor + 16, name, 13, mono=True))
    return svg(350, 14 + rows * bh + 30, *out), items, mins


_FIG7, _I7, _M7 = two_stacks([-2, 0, -3])
assert _I7 == [-2, 0, -3] and _M7 == [-2, -3]


TASK = dict(
    level="Medium",
    topics=["Stack", "Design"],
    title=("Min Stack", "Стек с минимумом"),
    statement=(
        "Design a stack that, besides the usual operations, can tell its smallest element at any moment:\n\n"
        "- `push(x)` - put `x` on top;\n\n"
        "- `pop()` - remove the top element;\n\n"
        "- `top()` - return the top element without removing it;\n\n"
        "- `get_min()` - return the smallest element currently in the stack.\n\n"
        "All four operations must run in `O(1)` time.",
        "Спроектируйте стек, который кроме обычных операций в любой момент умеет назвать свой наименьший элемент:\n\n"
        "- `push(x)` - положить `x` наверх;\n\n"
        "- `pop()` - убрать верхний элемент;\n\n"
        "- `top()` - вернуть верхний элемент, не убирая его;\n\n"
        "- `get_min()` - вернуть наименьший элемент среди тех, что сейчас в стеке.\n\n"
        "Все четыре операции должны работать за `O(1)`.",
    ),
    examples="""\
s = MinStack()
s.push(5); s.push(3); s.push(7)
s.get_min()  -> 3
s.pop()                      # removes 7
s.top()      -> 3
s.pop()                      # removes 3
s.get_min()  -> 5            # the minimum "goes back" to the previous one
s.top()      -> 5""",
    figures=[
        dict(svg=_FIG7,
             caption=("The two stacks after `push(-2)`, `push(0)`, `push(-3)`. The `0` is not smaller than the current minimum `-2`, so it never enters `mins`; `get_min()` reads the top of `mins`: `-3`.",
                      "Два стека после `push(-2)`, `push(0)`, `push(-3)`. Ноль не меньше текущего минимума, поэтому в `mins` он не попадает; `get_min()` читает верхушку `mins`: `-3`."),
             after=2),
    ],
    clarify=[
        ("Can `pop`, `top` or `get_min` be called on an empty stack? No, we assume they never are (otherwise raise an error).",
         "Могут ли `pop`, `top` или `get_min` вызывать на пустом стеке? Нет, считаем, что не вызывают (иначе бросаем ошибку)."),
        ("Does `pop` have to return the removed value? Not required; only `top` returns a value.",
         "Должен ли `pop` возвращать убранное значение? Не обязательно; значение возвращает только `top`."),
        ("Are duplicates allowed? Yes, and they matter for `get_min` after a `pop`.",
         "Дубликаты возможны? Да, и они важны для `get_min` после `pop`."),
        ("Is extra memory allowed? Yes, `O(n)` total is fine; the point is the `O(1)` time per operation.",
         "Можно ли тратить дополнительную память? Да, `O(n)` в сумме допустимо; смысл в `O(1)` на операцию."),
    ],
    solutions=[
        dict(name=("Naive: scan for the minimum", "В лоб: ищем минимум проходом"),
             text=("A plain stack on top of a list. `push`, `pop`, `top` are `O(1)`, but `get_min` has to look at every "
                   "element.",
                   "Обычный стек на списке. `push`, `pop`, `top` работают за `O(1)`, но `get_min` вынужден просмотреть "
                   "все элементы."),
             time="push/pop/top O(1), get_min O(n)", space="O(n)", code=[MinStackScan]),
        dict(name=("Second stack of minimums", "Второй стек для минимумов"),
             text=("Key observation: the minimum only changes at the moment of a push or a pop, and it always goes "
                   "back to what it was before. So keep a second stack with the successive minimums. Push `x` onto it "
                   "when `x <= ` its top (equal too!). On `pop`, if the removed value equals the top of the min stack, "
                   "remove that one as well.\n\n"
                   "With `<` instead of `<=`, popping one of two equal minimums would remove the only record of the minimum.",
                   "Главное наблюдение: минимум меняется только при `push` или `pop`, и при откате он всегда "
                   "возвращается к тому, что было раньше. Значит, ведём второй стек с последовательными минимумами. "
                   "`x` кладём в него, если `x <= ` его верхушки (равные тоже!). При `pop`, если убранное значение "
                   "совпало с верхушкой стека минимумов, убираем и её.\n\n"
                   "Со строгим `<` удаление одного из двух равных минимумов стёрло бы единственную запись о минимуме."),
             time="O(1)", space="O(n)", code=[MinStack]),
        dict(name=("One stack of pairs", "Один стек из пар"),
             text=("Store with each element the minimum of everything below and including it: `(value, min_so_far)`. "
                   "The current minimum is just the second field of the top pair. There is nothing to keep in sync - "
                   "`pop` simply drops the pair together with its minimum. The price is two numbers per element.",
                   "Вместе с каждым элементом храним минимум всего, что лежит под ним и его самого: `(значение, минимум)`. "
                   "Текущий минимум - это второе поле верхней пары. Синхронизировать ничего не нужно: `pop` просто "
                   "выбрасывает пару вместе с её минимумом. Цена - два числа на элемент."),
             time="O(1)", space="O(n)", code=[MinStackPairs]),
        dict(name=("Encoded differences (one number per element)", "Кодирование разностями (одно число на элемент)"),
             text=("Keep one variable `min` and, for each element, only the difference `x - min` at the moment of push. "
                   "A negative difference means 'this push created a new minimum', and it also remembers the old one: "
                   "`old_min = min - diff`. `top()` is `min` in that case and `min + diff` otherwise.\n\n"
                   "Neat, but fragile: in languages with fixed-width integers the differences can overflow. "
                   "Python ints do not, so it is safe here.",
                   "Держим одну переменную `min`, а для каждого элемента храним лишь разность `x - min` на момент "
                   "добавления. Отрицательная разность означает «этот `push` создал новый минимум» и заодно хранит "
                   "старый: `old_min = min - diff`. `top()` в этом случае равен `min`, иначе `min + diff`.\n\n"
                   "Красиво, но хрупко: в языках с целыми фиксированной ширины разности могут переполниться. "
                   "В Python целые не переполняются, поэтому здесь это безопасно."),
             time="O(1)", space="O(n)", code=[MinStackEncoded]),
    ],
    hints=[
        ("When does the minimum of a stack change? Think about what a `push` and a `pop` can do to it.",
         "Когда меняется минимум стека? Подумайте, что с ним могут сделать `push` и `pop`."),
        ("After you `pop` the current minimum, which value becomes the minimum? Was it known at the time of the push?",
         "После `pop` текущего минимума какое значение станет минимумом? Было ли оно известно в момент `push`?"),
        ("Can you attach the answer to 'what is the minimum if this element is on top' to each element?",
         "Можно ли прикрепить к каждому элементу ответ на вопрос «каков минимум, если этот элемент на верхушке»?"),
    ],
    edge=[
        ("Duplicate minimums (`push 2, push 2, pop, get_min`): the second-stack version must push on `<=`.",
         "Повторяющиеся минимумы (`push 2, push 2, pop, get_min`): в варианте со вторым стеком нужно класть при `<=`."),
        ("Popping the last element, then pushing again: the minimum must be reset, not inherited from the old data.",
         "Убрали последний элемент и снова добавили: минимум нужно сбросить, а не унаследовать от старых данных."),
        ("Negative values and `0`: do not use `0` or `None` as the 'no minimum yet' marker; check for emptiness instead.",
         "Отрицательные значения и `0`: не используйте `0` или `None` как метку «минимума ещё нет», проверяйте пустоту стека."),
    ],
)


def test():
    s = MinStack()
    s.push(5), s.push(3), s.push(7)
    assert s.get_min() == 3
    s.pop()
    assert s.top() == 3
    s.pop()
    assert s.get_min() == 5 and s.top() == 5

    state = 2024

    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % (1 << 31)
        return (state >> 8) % m

    for cls in (MinStackScan, MinStack, MinStackPairs, MinStackEncoded):
        for seed in range(60):
            state = seed * 7919 + 1
            st, model = cls(), []
            for _ in range(300):
                if model and rnd(5) < 2:
                    st.pop()
                    model.pop()
                else:
                    x = rnd(9) - 4
                    st.push(x)
                    model.append(x)
                if model:
                    assert st.top() == model[-1], (cls.__name__, model)
                    assert st.get_min() == min(model), (cls.__name__, model)
