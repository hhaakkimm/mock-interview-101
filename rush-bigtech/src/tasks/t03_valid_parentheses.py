from figs import *


def is_valid_replace(s):
    while "()" in s or "[]" in s or "{}" in s:
        s = s.replace("()", "").replace("[]", "").replace("{}", "")
    return s == ""


def is_valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:
            stack.append(ch)
    return not stack


def stack_steps(s):
    """Stack contents after each character of s (columns of boxes, bottom = oldest)."""
    pairs = {")": "(", "]": "[", "}": "{"}
    st, cols = [], []
    for ch in s:
        if ch in pairs:
            assert st.pop() == pairs[ch]
            act = "pop"
        else:
            st.append(ch)
            act = "push"
        cols.append((ch, act, list(st)))
    assert not st
    return cols


def stack_fig(s):
    cols = stack_steps(s)
    colw, bw, bh = 72, 44, 28
    rows = max(len(c[2]) for c in cols)
    floor = 46 + rows * bh
    out = []
    for i, (ch, act, st) in enumerate(cols):
        cx = 4 + i * colw + colw / 2
        out.append(text(cx, 12, ch, 17, bold=True, mono=True))
        out.append(text(cx, 31, act, 12, italic=True))
        for j, c in enumerate(st):
            out.append(rect(cx - bw / 2, floor - (j + 1) * bh, bw, bh, "g" if j == len(st) - 1 else "w"))
            out.append(text(cx, floor - j * bh - bh / 2, c, 15, mono=True))
        if not st:
            out.append(text(cx, floor - bh / 2, "empty", 12, italic=True))
        out.append(line(cx - 30, floor, cx + 30, floor, sw=1.8))
    return svg(len(cols) * colw + 8, floor + 8, *out)


TASK = dict(
    level="Easy",
    topics=["Stack", "Strings"],
    title=("Valid Parentheses", "Правильные скобки"),
    statement=(
        "A code editor must check that the brackets in a line are balanced. The string `s` consists only of the "
        "characters `(`, `)`, `[`, `]`, `{`, `}`. Return `True` if it is valid and `False` otherwise.\n\n"
        "A string is valid when:\n\n"
        "- every opening bracket is closed by a bracket of the same type;\n\n"
        "- brackets are closed in the right order (the most recently opened one is closed first).",
        "Редактор кода должен проверять, что скобки в строке расставлены правильно. Строка `s` состоит только из "
        "символов `(`, `)`, `[`, `]`, `{`, `}`. Верните `True`, если расстановка правильная, и `False`, если нет.\n\n"
        "Строка правильная, когда:\n\n"
        "- каждая открывающая скобка закрыта скобкой того же типа;\n\n"
        "- скобки закрываются в правильном порядке (последняя открытая закрывается первой).",
    ),
    examples="""\
is_valid("()[]{}")   -> True
is_valid("([{}])")   -> True
is_valid("(]")       -> False   (wrong type)
is_valid("([)]")     -> False   (wrong order)
is_valid("((")       -> False   (never closed)
is_valid("")         -> True""",
    figures=[
        dict(svg=stack_fig("([{}])"),
             caption=("The stack after each character of `([{}])` (top box in grey). Every closing bracket meets its partner on top, and the stack ends empty.",
                      "Стек после каждого символа строки `([{}])` (верхний элемент серый). Каждая закрывающая скобка находит пару на верхушке, и в конце стек пуст."),
             after=2),
    ],
    clarify=[
        ("Can the string contain other characters? No, only these six brackets.",
         "В строке могут быть другие символы? Нет, только эти шесть скобок."),
        ("Is the empty string valid? Yes, there is nothing to break.",
         "Пустая строка считается правильной? Да, ломать в ней нечего."),
        ("Do we need to say where the error is? No, just `True` or `False`.",
         "Нужно ли указывать, где ошибка? Нет, достаточно `True` или `False`."),
    ],
    solutions=[
        dict(name=("Cancel neighbouring pairs", "Стираем соседние пары"),
             text=("In any valid string some innermost pair stands side by side: `()`, `[]` or `{}`. Delete such pairs "
                   "again and again. A valid string shrinks to the empty string; an invalid one gets stuck with something "
                   "left. Each round is a pass over the string and there can be up to `n / 2` rounds.",
                   "В любой правильной строке есть самая внутренняя пара, где скобки стоят рядом: `()`, `[]` или `{}`. "
                   "Стираем такие пары снова и снова. Правильная строка сожмётся до пустой, а неправильная застрянет, "
                   "и что-то останется. Каждый круг - это проход по строке, а кругов может быть до `n / 2`."),
             time="O(n^2)", space="O(n)", code=[is_valid_replace]),
        dict(name=("Stack", "Стек"),
             text=("Think of a stack of plates: the last opened bracket must be the first one closed - exactly how a "
                   "stack behaves. Walk through the string. An opening bracket goes onto the stack. A closing bracket "
                   "must match the top of the stack: pop it and compare. If the stack is empty or the types differ, "
                   "the answer is `False`. At the end the stack must be empty, otherwise some bracket was never closed.\n\n"
                   "A single counter is not enough: it handles one bracket type, but cannot tell `([)]` from `([])`.",
                   "Представьте стопку тарелок: последняя открытая скобка должна закрыться первой - ровно как работает "
                   "стек. Идём по строке. Открывающую скобку кладём в стек. Закрывающая должна совпасть с верхушкой "
                   "стека: снимаем её и сравниваем. Если стек пуст или типы не совпали - ответ `False`. В конце "
                   "стек должен быть пуст, иначе какая-то скобка так и осталась незакрытой.\n\n"
                   "Одного счётчика не хватит: он справится с одним типом скобок, но не отличит `([)]` от `([])`."),
             time="O(n)", space="O(n)", code=[is_valid]),
    ],
    hints=[
        ("Solve it first for a single bracket type, `(` and `)` only. What do you need to keep while scanning?",
         "Сначала решите для одного типа скобок, только `(` и `)`. Что нужно помнить по ходу прохода?"),
        ("For three types, a count is not enough: which bracket must be closed next? Which data structure gives it to you?",
         "Для трёх типов счётчика мало: какую скобку нужно закрыть следующей? Какая структура данных вам её отдаст?"),
        ("What must be true about your structure when the string ends?",
         "Что должно выполняться для вашей структуры, когда строка закончилась?"),
    ],
    edge=[
        ("A closing bracket arrives while the stack is empty (`\")(\"`, `\"]\"`): check `not stack` before popping.",
         "Закрывающая скобка приходит при пустом стеке (`\")(\"`, `\"]\"`): проверьте `not stack` до того, как снимать."),
        ("Leftover opening brackets (`\"((\"`): returning `True` right after the loop is a classic bug, check the stack is empty.",
         "Остались открытые скобки (`\"((\"`): вернуть `True` сразу после цикла - классическая ошибка, проверьте, что стек пуст."),
        ("Odd length can never be valid - a free early exit, but not required for correctness.",
         "Нечётная длина никогда не бывает правильной - бесплатный ранний выход, но для корректности он не обязателен."),
    ],
)


def test():
    for s, want in [("()[]{}", True), ("([{}])", True), ("(]", False), ("([)]", False),
                    ("((", False), ("", True), (")", False), ("{[]}", True), ("(()", False), ("())", False)]:
        assert is_valid(s) == want, s
        assert is_valid_replace(s) == want, s

    openers = {"(": ")", "[": "]", "{": "}"}

    def ref(s):  # independent recursive-descent check
        def seq(i):
            while i is not None and i < len(s) and s[i] in openers:
                j = seq(i + 1)
                if j is None or j >= len(s) or s[j] != openers[s[i]]:
                    return None
                i = j + 1
            return i
        return seq(0) == len(s)

    from itertools import product
    for n in range(8):
        for t in product("()[]{}", repeat=n):
            s = "".join(t)
            want = ref(s)
            assert is_valid(s) == want, s
            assert is_valid_replace(s) == want, s

    state = 7

    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % (1 << 31)
        return (state >> 8) % m

    def gen(depth):
        out = ""
        while rnd(3) and len(out) < 30:
            o = "([{"[rnd(3)]
            out += o + (gen(depth - 1) if depth else "") + openers[o]
        return out

    for _ in range(500):
        s = gen(4)
        assert is_valid(s) and is_valid_replace(s) and ref(s), s
        if s:
            k = rnd(len(s))
            bad = s[:k] + "()[]{}"[rnd(6)] + s[k + 1:]
            assert is_valid(bad) == ref(bad) == is_valid_replace(bad), bad
            assert not is_valid(s[:k] + s[k + 1:]), s  # dropping one char breaks balance
