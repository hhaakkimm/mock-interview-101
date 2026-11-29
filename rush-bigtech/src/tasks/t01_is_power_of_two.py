"""Reference task: copy this shape for every new task (tNN_slug.py)."""
from figs import *


def is_power_of_two_loop(n):
    if n <= 0:
        return False
    while n % 2 == 0:
        n //= 2
    return n == 1


def is_power_of_two_count(n):
    return n > 0 and bin(n).count("1") == 1


def is_power_of_two(n):
    return n > 0 and n & (n - 1) == 0


TASK = dict(
    level="Easy",  # Easy | Medium | Hard
    topics=["Bit manipulation", "Math"],
    title=("Is Power of Two", "Степень двойки"),
    statement=(
        "Given an integer `n`, return `True` if it is an exact power of two "
        "(1, 2, 4, 8, 16, ...) and `False` otherwise.\n\n"
        "The final solution must not use loops, recursion or logarithms "
        "(floating point is not reliable for this).",
        "Дано целое число `n`. Верните `True`, если это ровно степень двойки "
        "(1, 2, 4, 8, 16, ...), и `False` в противном случае.\n\n"
        "В финальном решении не должно быть циклов, рекурсии и логарифмов "
        "(числа с плавающей точкой тут ненадёжны).",
    ),
    examples="""\
is_power_of_two(1)    -> True    (2^0)
is_power_of_two(16)   -> True    (2^4)
is_power_of_two(18)   -> False
is_power_of_two(0)    -> False
is_power_of_two(-8)   -> False""",
    figures=[
        dict(svg=table([["n", "n in binary", "n - 1", "n & (n - 1)"],
                        ["8", "1000", "0111", "0000"],
                        ["6", "0110", "0101", "0100"]],
                       marks={(1, 3): "g", (2, 3): "d"}, cw=96, ch=30),
             caption=("For `8` the single set bit vanishes and `n & (n - 1)` is `0`. For `6` the top bit survives, so the result is not `0`.",
                      "У `8` единственная единица исчезает, и `n & (n - 1)` равно `0`. У `6` старшая единица остаётся, поэтому результат не нуль."),
             after=3),
    ],
    clarify=[
        ("Can `n` be zero or negative? Yes - neither is a power of two.",
         "`n` может быть нулём или отрицательным? Да - они степенями двойки не считаются."),
        ("Is 1 a power of two? Yes, it is 2^0.",
         "Единица - это степень двойки? Да, это 2^0."),
    ],
    solutions=[
        dict(name=("Divide by two in a loop", "Делим на два в цикле"),
             text=("Reject `n <= 0`. Then keep halving while `n` is even. A power of two ends exactly at 1; "
                   "anything else gets stuck on an odd number greater than 1.",
                   "Сразу отсеиваем `n <= 0`. Затем делим на два, пока число чётное. Степень двойки дойдёт "
                   "ровно до 1, а любое другое число застрянет на нечётном числе больше 1."),
             time="O(log n)", space="O(1)", code=[is_power_of_two_loop]),
        dict(name=("Count the set bits", "Считаем единичные биты"),
             text=("A power of two has exactly one bit set in binary (`8 = 1000`). Count the ones.",
                   "В двоичной записи степени двойки ровно одна единица (`8 = 1000`). Считаем единицы."),
             time="O(log n)", space="O(log n)", code=[is_power_of_two_count]),
        dict(name=("Bit trick: n & (n - 1)", "Битовый трюк: n & (n - 1)"),
             text=("`n - 1` flips the lowest set bit to 0 and every zero below it to 1 (`1000 - 1 = 0111`). "
                   "So `n & (n - 1)` clears the lowest set bit. If that leaves 0, there was only one bit.",
                   "`n - 1` превращает младшую единицу в 0, а все нули правее неё - в единицы (`1000 - 1 = 0111`). "
                   "Значит, `n & (n - 1)` стирает младшую единицу. Если после этого получился 0 - единица была одна."),
             time="O(1)", space="O(1)", code=[is_power_of_two]),
    ],
    hints=[
        ("Write the first powers of two in binary. What do they have in common?",
         "Выпишите первые степени двойки в двоичном виде. Что у них общего?"),
        ("What happens to the bits when you subtract 1 from a power of two?",
         "Что происходит с битами, если вычесть 1 из степени двойки?"),
    ],
    edge=[
        ("`0` is the classic trap: `0 & -1 == 0`, so without the `n > 0` check it would be a false positive.",
         "`0` - классическая ловушка: `0 & -1 == 0`, без проверки `n > 0` вы вернёте `True` по ошибке."),
        ("Negative numbers: in a 32-bit language `INT_MIN & (INT_MIN - 1)` overflows - keep `n > 0` first.",
         "Отрицательные числа: в языке с 32-битными int `INT_MIN - 1` переполняется - проверяйте `n > 0` первым."),
    ],
)


def test():
    powers = {1 << k for k in range(60)}
    for n in list(range(-50, 5000)) + [1 << 40, (1 << 40) + 1, (1 << 40) - 1, -(1 << 40)]:
        want = n in powers
        assert is_power_of_two_loop(n) == want, n
        assert is_power_of_two_count(n) == want, n
        assert is_power_of_two(n) == want, n
