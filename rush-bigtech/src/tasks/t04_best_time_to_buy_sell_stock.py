from figs import *


def max_profit_brute(prices):
    best = 0
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            best = max(best, prices[j] - prices[i])
    return best


def max_profit(prices):
    best = 0
    lowest = float("inf")
    for price in prices:
        lowest = min(lowest, price)
        best = max(best, price - lowest)
    return best


TASK = dict(
    level="Easy",
    topics=["Greedy", "Arrays"],
    title=("Best Time to Buy and Sell Stock", "Лучшее время для покупки и продажи акций"),
    statement=(
        "`prices[i]` is the price of one share on day `i`. You may buy one share on some day and sell it on a "
        "later day - one transaction at most. Return the maximum profit you can make. If no trade makes money, "
        "return `0`.",
        "`prices[i]` - цена одной акции в день `i`. Можно один раз купить акцию и один раз продать её в один из "
        "следующих дней - не больше одной сделки. Верните максимальную прибыль. Если выгодной сделки нет, "
        "верните `0`.",
    ),
    examples="""\
max_profit([7, 1, 5, 3, 6, 4])  -> 5    (buy at 1, sell at 6)
max_profit([7, 6, 4, 3, 1])     -> 0    (prices only fall, do not trade)
max_profit([2, 4, 1])           -> 2    (buy at 2, sell at 4)
max_profit([5])                 -> 0""",
    figures=[
        dict(svg=bars([7, 1, 5, 3, 6, 4], marks={1: "k", 4: "k"}, above={1: "buy", 4: "sell"}, unit=34),
             caption=("Prices `[7, 1, 5, 3, 6, 4]`: the best trade is to buy at 1 and sell at 6 later, profit `6 - 1 = 5`.",
                      "Цены `[7, 1, 5, 3, 6, 4]`: лучшая сделка - купить за 1, а позже продать за 6, прибыль `6 - 1 = 5`."),
             after="question"),
    ],
    clarify=[
        ("Can I sell on the same day I buy? Pointless: it gives 0, and `0` is already the 'no trade' answer.",
         "Можно ли продать в тот же день, когда купил? Смысла нет: получится 0, а `0` и так ответ «не торговать»."),
        ("What if prices only go down? Return `0`, we may skip trading; a loss is never the answer.",
         "Что, если цены только падают? Возвращаем `0`: торговать не обязаны, убыток ответом быть не может."),
        ("Can I sell before I buy (short)? No, the sell day must come after the buy day.",
         "Можно ли сначала продать, потом купить (шорт)? Нет, день продажи должен идти после дня покупки."),
        ("Can the list be empty or have one element? Possibly; the answer is `0` for both.",
         "Список может быть пустым или из одного элемента? Возможно; в обоих случаях ответ `0`."),
    ],
    solutions=[
        dict(name=("Brute force: all buy/sell pairs", "Перебор всех пар покупка/продажа"),
             text=("Try every buy day `i` and every later sell day `j`, track the best `prices[j] - prices[i]`. "
                   "Starting `best` at 0 covers the 'no trade' case.",
                   "Перебираем день покупки `i` и каждый более поздний день продажи `j`, запоминаем лучшую разность "
                   "`prices[j] - prices[i]`. Стартуем с `best = 0` - так учитывается вариант «не торговать»."),
             time="O(n^2)", space="O(1)", code=[max_profit_brute]),
        dict(name=("One pass: cheapest price so far", "Один проход: минимальная цена на данный момент"),
             text=("Fix the sell day. The best day to buy for it is the cheapest day before it. So walk left to right, "
                   "keep `lowest`, the minimum price seen so far, and on every day ask: what if I sold today? "
                   "The profit is `price - lowest`.\n\n"
                   "This is a greedy idea: we never need to know which day was the cheapest, only its price.",
                   "Зафиксируем день продажи. Лучше всего для него купить в самый дешёвый день из предыдущих. "
                   "Значит, идём слева направо, помним `lowest` - минимальную цену на данный момент - и каждый день "
                   "спрашиваем себя: «А если продать сегодня?» Прибыль будет `price - lowest`.\n\n"
                   "Это жадная идея: номер самого дешёвого дня нам не нужен, достаточно его цены."),
             time="O(n)", space="O(1)", code=[max_profit]),
    ],
    hints=[
        ("Suppose you decided to sell on day `j`. Which buy day is then the best?",
         "Допустим, вы решили продавать в день `j`. В какой день тогда лучше всего было купить?"),
        ("Do you need to remember all earlier prices to answer that, or is one number enough?",
         "Нужно ли для этого помнить все прошлые цены, или хватит одного числа?"),
    ],
    edge=[
        ("Strictly decreasing prices: the answer is `0`, not a negative number.",
         "Цены строго убывают: ответ `0`, а не отрицательное число."),
        ("The trap `max(prices) - min(prices)` is wrong when the maximum comes before the minimum (`[7, 1, 5, 3, 6, 4]` gives 6, real answer is 5).",
         "Ловушка `max(prices) - min(prices)` ломается, когда максимум стоит раньше минимума (`[7, 1, 5, 3, 6, 4]` даст 6, а верный ответ 5)."),
        ("Empty list, single day, all prices equal: the answer is `0`.",
         "Пустой список, один день, все цены равны: ответ `0`."),
    ],
)


def test():
    for p, want in [([7, 1, 5, 3, 6, 4], 5), ([7, 6, 4, 3, 1], 0), ([2, 4, 1], 2), ([5], 0), ([], 0),
                    ([3, 3, 3], 0), ([1, 2], 1), ([2, 1], 0)]:
        assert max_profit_brute(p) == want, p
        assert max_profit(p) == want, p

    state = 99

    def rnd(m):
        nonlocal state
        state = (state * 1103515245 + 12345) % (1 << 31)
        return (state >> 8) % m

    for _ in range(3000):
        p = [rnd(12) for _ in range(rnd(10))]
        want = max([0] + [b - a for i, a in enumerate(p) for b in p[i + 1:]])
        assert max_profit_brute(p) == want, p
        assert max_profit(p) == want, p
