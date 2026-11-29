from figs import *
from figs import _tc


def coin_change_greedy(coins, amount):
    count = 0
    for c in sorted(coins, reverse=True):
        count += amount // c
        amount %= c
    return count if amount == 0 else -1


def coin_change_recursive(coins, amount):
    if amount == 0:
        return 0
    best = -1
    for c in coins:
        if c <= amount:
            sub = coin_change_recursive(coins, amount - c)
            if sub != -1 and (best == -1 or sub + 1 < best):
                best = sub + 1
    return best


def coin_change_memo(coins, amount):
    inf = float("inf")
    memo = {0: 0}

    def solve(rest):
        if rest < 0:
            return inf
        if rest not in memo:
            memo[rest] = 1 + min((solve(rest - c) for c in coins), default=inf)
        return memo[rest]

    ans = solve(amount)
    return -1 if ans == inf else ans


def coin_change(coins, amount):
    unreachable = amount + 1
    dp = [0] + [unreachable] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return dp[amount] if dp[amount] != unreachable else -1


def _coin_fig():
    coins, amount = [1, 2, 5], 11
    dp = [coin_change(coins, a) for a in range(amount + 1)]
    assert dp[11] == 3 and dp == [0, 1, 1, 2, 2, 1, 2, 2, 3, 3, 2, 3]
    chain, a = [amount], amount  # walk back: which coin gave the optimum
    while a:
        c = next(c for c in reversed(coins) if c <= a and dp[a - c] == dp[a] - 1)
        a -= c
        chain.append(a)
    assert chain == [11, 6, 1, 0]
    x0, cw, ch, top = 62, 36, 28, 4
    col = lambda i: x0 + i * cw + cw / 2
    out = []
    for r, (lab, vals) in enumerate([("amount", list(range(amount + 1))), ("dp", dp)]):
        out.append(rect(2, top + r * ch, x0 - 2, ch, "g"))
        out.append(text(2 + (x0 - 2) / 2, top + r * ch + ch / 2, lab, 13, bold=True))
        for i, v in enumerate(vals):
            m = "g" if r == 0 else ("k" if i == amount else ("d" if i in chain else "w"))
            out.append(rect(x0 + i * cw, top + r * ch, cw, ch, "g" if r == 0 else m))
            out.append(text(col(i), top + r * ch + ch / 2, v, 13, bold=(r == 0), fill=_tc("g" if r == 0 else m)))
    y0 = top + 2 * ch + 2
    for k in range(len(chain) - 1):
        a, b = chain[k], chain[k + 1]
        xa, xb = col(a), col(b)
        out.append(path("M%s,%s Q%s,%s %s,%s" % (xa, y0, (xa + xb) / 2, y0 + 2 * 20, xb, y0 + 1), arrow=True))
        out.append(text((xa + xb) / 2, y0 + 25, "-%d" % (a - b), 12, italic=True))
    return svg(x0 + (amount + 1) * cw + 4, y0 + 40, *out)


TASK = dict(
    level="Medium",
    topics=["Dynamic programming"],
    title=("Coin Change", "Размен монет"),
    statement=(
        "You have an unlimited supply of coins of several denominations and a target `amount`. Find the "
        "FEWEST coins that add up to exactly `amount`. If it is impossible, return `-1`.",
        "У вас неограниченный запас монет нескольких номиналов и нужная сумма `amount`. Найдите НАИМЕНЬШЕЕ "
        "число монет, дающих ровно `amount`. Если набрать нельзя - верните `-1`.",
    ),
    examples="""\
coin_change([1, 2, 5], 11)   -> 3     (5 + 5 + 1)
coin_change([2], 3)          -> -1
coin_change([5], 0)          -> 0     (zero coins make zero)
coin_change([1, 3, 4], 6)    -> 2     (3 + 3), but greedy gives 4 + 1 + 1 = 3 coins""",
    figures=[
        dict(svg=_coin_fig(),
             caption=("`dp[a]` is the fewest coins for amount `a` with coins 1, 2, 5. The arrows walk back from "
                      "`dp[11] = 3`: take 5, then 5, then 1.",
                      "`dp[a]` - наименьшее число монет для суммы `a` при номиналах 1, 2, 5. Стрелки идут назад "
                      "от `dp[11] = 3`: берём 5, ещё 5 и 1."),
             after=4),
    ],
    clarify=[
        ("Is the supply of each coin unlimited? Yes.",
         "Запас каждой монеты неограничен? Да."),
        ("What is the answer for `amount = 0`? Zero coins.",
         "Что отвечать для `amount = 0`? Ноль монет."),
        ("Are denominations positive integers, maybe unsorted? Yes to both; do not rely on the order.",
         "Номиналы - положительные целые, возможно не по порядку? Да, на порядок не полагаемся."),
        ("Do I need the coins themselves or only their count? Only the count.",
         "Нужны сами монеты или только их число? Только число."),
    ],
    solutions=[
        dict(name=("Greedy: the tempting wrong answer", "Жадность: соблазнительный, но неверный ответ"),
             text=("Take the biggest coin as many times as it fits, then the next one, and so on. It works for "
                   "real-life money, so it feels right. But for coins `[1, 3, 4]` and amount `6` it gives "
                   "`4 + 1 + 1` = 3 coins, while `3 + 3` needs only 2. A locally best choice (the biggest "
                   "coin) can ruin the rest. Say this out loud in the interview - and move on to DP.",
                   "Берём самую крупную монету столько раз, сколько влезает, потом следующую и так далее. "
                   "С реальными деньгами это работает, поэтому кажется верным. Но для монет `[1, 3, 4]` и "
                   "суммы `6` получим `4 + 1 + 1` = 3 монеты, а `3 + 3` - всего две. Локально лучший выбор "
                   "(самая крупная монета) может испортить всё остальное. Скажите об этом вслух на "
                   "собеседовании - и переходите к динамическому программированию."),
             time="O(k log k)", space="O(k)", code=[coin_change_greedy]),
        dict(name=("Plain recursion", "Простая рекурсия"),
             text=("Think about the LAST coin used: if it is `c`, the rest is the same problem for "
                   "`amount - c`. So `best(amount) = 1 + min(best(amount - c))` over all coins, and "
                   "`best(0) = 0`. This is correct but exponential: with coins `[1, 2]`, `best(5)` calls "
                   "`best(4)` and `best(3)`, `best(4)` calls `best(3)` and `best(2)` - the same sub-amounts "
                   "are solved again and again, the call tree grows like Fibonacci.",
                   "Подумайте о ПОСЛЕДНЕЙ использованной монете: если это `c`, то остаток - та же задача для "
                   "`amount - c`. Значит, `best(amount) = 1 + min(best(amount - c))` по всем монетам, а "
                   "`best(0) = 0`. Это верно, но экспоненциально: для монет `[1, 2]` `best(5)` вызывает "
                   "`best(4)` и `best(3)`, `best(4)` вызывает `best(3)` и `best(2)` - одни и те же суммы "
                   "решаются снова и снова, дерево вызовов растёт как числа Фибоначчи."),
             time="O(k^amount) worst", space="O(amount)", code=[coin_change_recursive]),
        dict(name=("Top-down with memoisation", "Сверху вниз с запоминанием"),
             text=("Same recursion, but each sub-amount is computed once and stored in a dictionary `memo`. "
                   "There are only `amount + 1` different sub-amounts and each tries `k` coins. In Python "
                   "the recursion depth is up to `amount`, so for big amounts it hits the recursion limit.",
                   "Та же рекурсия, но каждая подсумма считается один раз и кладётся в словарь `memo`. "
                   "Различных подсумм всего `amount + 1`, и в каждой перебираем `k` монет. В Python глубина "
                   "рекурсии доходит до `amount`, так что для больших сумм упрёмся в лимит рекурсии."),
             time="O(amount * k)", space="O(amount)", code=[coin_change_memo]),
        dict(name=("Bottom-up table", "Снизу вверх: таблица"),
             text=("`dp[a]` is the fewest coins for amount `a`. Fill it from 0 upward: `dp[0] = 0`, and "
                   "`dp[a] = 1 + min(dp[a - c])` over coins `c <= a`. When we compute `dp[a]`, all smaller "
                   "amounts are ready. Unreachable amounts hold the marker `amount + 1` (more coins than "
                   "could ever be needed), so no special `-1` handling inside the loop. No recursion, so no "
                   "depth limit.",
                   "`dp[a]` - наименьшее число монет для суммы `a`. Заполняем с нуля вверх: `dp[0] = 0`, "
                   "`dp[a] = 1 + min(dp[a - c])` по монетам `c <= a`. Когда считаем `dp[a]`, все меньшие "
                   "суммы уже готовы. Недостижимым суммам даём метку `amount + 1` (монет больше, чем может "
                   "понадобиться), так что внутри цикла особая обработка `-1` не нужна. Рекурсии нет - "
                   "значит, и лимита глубины нет."),
             time="O(amount * k)", space="O(amount)", code=[coin_change]),
    ],
    hints=[
        ("Try greedy on `[1, 3, 4]`, amount 6. Does it hold up?",
         "Попробуйте жадность на `[1, 3, 4]` и сумме 6. Она выдерживает проверку?"),
        ("Suppose you knew the answer for every smaller amount. How would you get the answer for `amount`?",
         "Допустим, вы знаете ответ для всех меньших сумм. Как получить ответ для `amount`?"),
        ("Draw the recursion tree for `[1, 2]`, amount 5. Which calls repeat?",
         "Нарисуйте дерево рекурсии для `[1, 2]` и суммы 5. Какие вызовы повторяются?"),
    ],
    edge=[
        ("`amount = 0` -> 0, even if the coin list could not make anything else.",
         "`amount = 0` -> 0, даже если эти монеты больше ничего набрать не могут."),
        ("Every coin is larger than the amount -> -1.",
         "Все монеты больше суммы -> -1."),
        ("Unreachable amounts (`[2]`, 3): never mix \"infinity\" with a real answer - use a marker and check it at the end.",
         "Недостижимые суммы (`[2]`, 3): не смешивайте «бесконечность» с настоящим ответом - ставьте метку и проверяйте её в конце."),
    ],
)


def test():
    import random

    def reference(coins, amount):
        level, seen, steps = {0}, {0}, 0
        while level:
            if amount in level:
                return steps
            level = {s + c for s in level for c in coins if s + c <= amount} - seen
            seen |= level
            steps += 1
        return -1

    good = (coin_change_recursive, coin_change_memo, coin_change)
    for fn in good:
        assert fn([1, 2, 5], 11) == 3
        assert fn([2], 3) == -1
        assert fn([5], 0) == 0
        assert fn([1, 3, 4], 6) == 2
        assert fn([186, 419, 83, 408], 6249) == 20 if fn is coin_change else True
    assert coin_change_greedy([1, 2, 5], 11) == 3
    assert coin_change_greedy([1, 3, 4], 6) == 3  # greedy is wrong here: the optimum is 2

    rnd = random.Random(34)
    greedy_wrong = 0
    for _ in range(3000):
        coins = rnd.sample(range(1, 10), rnd.randint(1, 4))
        amount = rnd.randint(0, 14)
        want = reference(coins, amount)
        for fn in good:
            assert fn(coins, amount) == want, (fn.__name__, coins, amount)
        greedy_wrong += coin_change_greedy(coins, amount) != want
    assert greedy_wrong > 0
    for _ in range(300):
        coins = rnd.sample(range(1, 40), rnd.randint(1, 6))
        amount = rnd.randint(0, 150)
        want = reference(coins, amount)
        assert coin_change(coins, amount) == want
        assert coin_change_memo(coins, amount) == want
