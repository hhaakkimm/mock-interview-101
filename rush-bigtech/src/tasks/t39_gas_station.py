from figs import *
from figs import _tc
import math


def can_complete_circuit_brute(gas, cost):
    n = len(gas)
    for start in range(n):
        tank = 0
        for k in range(n):
            i = (start + k) % n
            tank += gas[i] - cost[i]
            if tank < 0:
                break
        else:
            return start
    return -1


def can_complete_circuit(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:
            start = i + 1
            tank = 0
    return start


def _gas_figs():
    gas, cost = [1, 2, 3, 4, 5], [3, 4, 5, 1, 2]
    n, start = 5, can_complete_circuit(gas, cost)
    assert start == 3 == can_complete_circuit_brute(gas, cost)
    tank, arrive = 0, []
    for k in range(n):
        i = (start + k) % n
        tank += gas[i] - cost[i]
        arrive.append(tank)
        assert tank >= 0
    assert arrive == [3, 6, 4, 2, 0]
    cx, cy, R, r = 190, 160, 100, 18
    ang = [math.radians(-90 + 72 * i) for i in range(n)]
    out = []
    d = 0.2 + 0.07
    for i in range(n):
        a, b = ang[i] + d, ang[(i + 1) % n] + (2 * math.pi if i == n - 1 else 0) - d
        out.append(path("M%.1f,%.1f A%s,%s 0 0 1 %.1f,%.1f" % (cx + R * math.cos(a), cy + R * math.sin(a), R, R,
                                                               cx + R * math.cos(b), cy + R * math.sin(b)), arrow=True))
        mid = (a + b) / 2
        out.append(text(cx + (R - 30) * math.cos(mid), cy + (R - 30) * math.sin(mid), "cost %d" % cost[i], 12, italic=True))
    for i in range(n):
        x, y = cx + R * math.cos(ang[i]), cy + R * math.sin(ang[i])
        m = "k" if i == start else "w"
        out += [circle(x, y, r, m), text(x, y, i, 14, fill=_tc(m)),
                text(cx + (R + 38) * math.cos(ang[i]), cy + (R + 38) * math.sin(ang[i]), "gas %d" % gas[i], 12)]
        if i == start:
            out.append(text(cx + (R + 38) * math.cos(ang[i]), cy + (R + 38) * math.sin(ang[i]) + 15, "start", 12, bold=True))
    ring = svg(380, 320, *out)
    # one-pass table
    diff = [g - c for g, c in zip(gas, cost)]
    s = t = 0
    rows = [["i"] + list(range(n)), ["gas-cost"] + diff, ["tank"], ["start"]]
    marks = {}
    for i in range(n):
        t += diff[i]
        rows[2].append(t)
        if t < 0:
            marks[(2, i + 1)] = "d"
            s, t = i + 1, 0
        rows[3].append(s)
    assert s == start
    return ring, table(rows, marks=marks, cw=64, ch=28)


_GAS_RING, _GAS_TABLE = _gas_figs()


TASK = dict(
    level="Medium",
    topics=["Greedy", "Array"],
    title=("Gas Station", "Заправки по кругу"),
    statement=(
        "There are `n` gas stations on a circular road. Station `i` gives you `gas[i]` litres of fuel, "
        "and driving from station `i` to the next one (`(i + 1) % n`) burns `cost[i]` litres. "
        "The tank has unlimited size and starts empty.\n\n"
        "Return the index of a station where you can start and drive once around the circle in the direction of "
        "growing indices, or `-1` if it is impossible. If an answer exists, it is unique.",
        "На круговой дороге стоят `n` заправок. Заправка `i` даёт `gas[i]` литров топлива, а дорога от "
        "заправки `i` до следующей (`(i + 1) % n`) сжигает `cost[i]` литров. Бак бесконечный и в начале пустой.\n\n"
        "Верните индекс заправки, с которой можно стартовать и проехать круг один раз в сторону "
        "увеличения индексов, либо `-1`, если это невозможно. Если ответ существует, он единственный.",
    ),
    examples="""\
gas  = [1, 2, 3, 4, 5]
cost = [3, 4, 5, 1, 2]
can_complete_circuit(gas, cost)   -> 3    (3 -> 4 -> 0 -> 1 -> 2 -> 3)

can_complete_circuit([2, 3, 4], [3, 4, 3])   -> -1    (9 litres in total, 10 needed)
can_complete_circuit([5], [4])               -> 0""",
    figures=[
        dict(svg=_GAS_RING,
             caption=("The first example as a ring: station `i` gives `gas[i]`, the road to the next station "
                      "costs `cost[i]`. Starting at station 3 the tank on arrival is 3, 6, 4, 2, 0 - never negative.",
                      "Первый пример в виде кольца: станция `i` даёт `gas[i]`, дорога до следующей стоит "
                      "`cost[i]`. Со станции 3 бак по прибытии: 3, 6, 4, 2, 0 - ни разу не уходит в минус."),
             after="question"),
        dict(svg=_GAS_TABLE,
             caption=("One pass over the same example: whenever the running tank goes negative (dark cell) the "
                      "start jumps to the next station. It stays at 3.",
                      "Один проход по тому же примеру: как только накопленный бак уходит в минус (тёмная клетка), "
                      "старт переносится на следующую станцию. В итоге остаётся 3."),
             after=2),
    ],
    clarify=[
        ("May the tank be exactly empty when I arrive at a station? Yes, it must just never go below zero.",
         "Можно ли приехать на заправку с ровно пустым баком? Да, главное, чтобы бак ни разу не ушёл в минус."),
        ("Do I refuel at the starting station before driving? Yes.",
         "Заправляюсь ли я на стартовой станции перед выездом? Да."),
        ("Can I drive in both directions? No, only forward (increasing index, wrapping around).",
         "Можно ли ехать в обе стороны? Нет, только вперёд (индексы растут, после последнего снова нулевой)."),
        ("How large is `n`? Up to 10^5, so trying every start in `O(n^2)` is too slow.",
         "Каков размер `n`? До 10^5, так что перебор всех стартов за `O(n^2)` слишком медленный."),
    ],
    solutions=[
        dict(name=("Try every starting station", "Пробуем каждую заправку как старт"),
             text=("For each candidate start, drive around the circle, adding `gas[i] - cost[i]` at every "
                   "station. If the tank dips below zero, this start fails; if we get through all `n` stations, "
                   "we have the answer. Simple and correct, but we redo almost the same road for every start.",
                   "Для каждого кандидата на старт едем по кругу, на каждой заправке прибавляя "
                   "`gas[i] - cost[i]`. Если бак ушёл в минус, этот старт не подходит; если проехали все `n` "
                   "заправок, ответ найден. Просто и верно, но для каждого старта мы заново едем почти "
                   "ту же самую дорогу."),
             time="O(n^2)", space="O(1)", code=[can_complete_circuit_brute]),
        dict(name=("One pass: reset the start when the tank goes negative",
                   "Один проход: сбрасываем старт, когда бак ушёл в минус"),
             text=("Let `d[i] = gas[i] - cost[i]` be the net change at station `i`. Drive from the current "
                   "`start`, keeping a running `tank`. If it goes negative after station `i`, move the start to "
                   "`i + 1` and empty the tank. At the end, if the total `sum(d)` is not negative, "
                   "`start` is the answer, otherwise `-1`.\n\n"
                   "Why it works, in plain words:\n\n"
                   "- If all the fuel in the world is less than all the road costs, nobody can finish: `-1`.\n"
                   "- Say we started at `s` and got stuck right after `i`. Then no station between `s` and `i` "
                   "works either: we reached each of them with a non-negative tank, and starting there with an "
                   "empty one is never better. So we skip all of them at once.\n"
                   "- If the total is not negative, the last start we settled on really works. Going from it "
                   "to the end of the array we never got stuck. The stations before it form failed pieces, each "
                   "with a negative balance, and together they owe some deficit. The tank we bring to the end "
                   "of the array covers this deficit, because the total is not negative. No dip inside "
                   "those pieces is deeper than their total deficit.",
                   "Пусть `d[i] = gas[i] - cost[i]` - изменение бака на станции `i`. Едем от текущего "
                   "`start`, ведя счётчик `tank`. Если после станции `i` он стал отрицательным, переносим старт на "
                   "`i + 1` и обнуляем бак. В конце, если общая сумма `sum(d)` неотрицательна, ответ - "
                   "`start`, иначе `-1`.\n\n"
                   "Почему это работает, простыми словами:\n\n"
                   "- Если всего топлива в мире меньше, чем стоит вся дорога, не проедет никто: `-1`.\n"
                   "- Допустим, мы стартовали в `s` и застряли сразу после `i`. Тогда ни одна станция между "
                   "`s` и `i` тоже не подойдёт: к каждой из них мы приезжали с неотрицательным баком, а старт с "
                   "пустым баком не может быть лучше. Поэтому все их пропускаем разом.\n"
                   "- Если сумма неотрицательна, последний выбранный старт действительно подходит. От него до "
                   "конца массива мы ни разу не застревали. Станции перед ним - это неудачные куски, у каждого "
                   "отрицательный баланс, и вместе они задолжали некоторый дефицит. Бак, с которым мы "
                   "добираемся до конца массива, этот дефицит покрывает: сумма-то неотрицательна. Ни одна "
                   "просадка внутри этих кусков не глубже их общего дефицита."),
             time="O(n)", space="O(1)", code=[can_complete_circuit]),
    ],
    hints=[
        ("If the total fuel is less than the total cost, what can you say immediately?",
         "Если всего топлива меньше, чем всего расхода, что можно сказать сразу?"),
        ("Work with `gas[i] - cost[i]`. Suppose you start at `s` and fail at `i`. Can any station in between be a good start?",
         "Работайте с `gas[i] - cost[i]`. Допустим, вы стартовали в `s` и застряли в `i`. Может ли хорошим "
         "стартом быть какая-то станция между ними?"),
        ("So where is the next sensible candidate for the start?",
         "Где тогда находится следующий разумный кандидат на старт?"),
    ],
    edge=[
        ("A single station: the answer is `0` if `gas[0] >= cost[0]`, otherwise `-1`.",
         "Одна заправка: ответ `0`, если `gas[0] >= cost[0]`, иначе `-1`."),
        ("Total fuel equals total cost exactly: a solution may still exist (the tank just ends empty).",
         "Топлива ровно столько, сколько нужно на всю дорогу: решение может существовать (бак просто "
         "в конце окажется пустым)."),
        ("The answer is the last station (`gas = [1, 3]`, `cost = [2, 1]`): the reset moves `start` to the "
         "end of the array, and it must never become `n` when the total is fine.",
         "Ответ - последняя заправка (`gas = [1, 3]`, `cost = [2, 1]`): сброс переносит `start` в конец "
         "массива, и при нормальной общей сумме он никогда не станет равным `n`."),
    ],
)


def _ok(gas, cost, s):
    n = len(gas)
    tank = 0
    for k in range(n):
        i = (s + k) % n
        tank += gas[i] - cost[i]
        if tank < 0:
            return False
    return True


def test():
    assert can_complete_circuit_brute([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3
    assert can_complete_circuit([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3
    assert can_complete_circuit([2, 3, 4], [3, 4, 3]) == -1
    assert can_complete_circuit_brute([2, 3, 4], [3, 4, 3]) == -1
    assert can_complete_circuit([5], [4]) == 0 and can_complete_circuit([4], [5]) == -1
    assert can_complete_circuit([3, 1], [1, 2]) == 0 and can_complete_circuit([1, 3], [2, 1]) == 1
    import random
    rng = random.Random(39)
    seen = set()
    for _ in range(4000):
        n = rng.randint(1, 8)
        gas = [rng.randint(0, 6) for _ in range(n)]
        cost = [rng.randint(0, 6) for _ in range(n)]
        valid = [s for s in range(n) if _ok(gas, cost, s)]
        for f in (can_complete_circuit_brute, can_complete_circuit):
            r = f(gas, cost)
            if valid:
                assert r in valid, (f.__name__, gas, cost, r)
            else:
                assert r == -1, (f.__name__, gas, cost, r)
        seen.add(bool(valid))
    assert seen == {True, False}
