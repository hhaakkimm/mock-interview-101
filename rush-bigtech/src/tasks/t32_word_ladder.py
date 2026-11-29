from figs import *


def differ_by_one(a, b):
    return sum(x != y for x, y in zip(a, b)) == 1


def ladder_pairwise(begin, end, words):
    words = list(set(words))
    if end not in words:
        return 0
    dist = {begin: 1}
    queue, i = [begin], 0
    while i < len(queue):
        cur = queue[i]
        i += 1
        if cur == end:
            return dist[cur]
        for w in words:
            if w not in dist and differ_by_one(cur, w):
                dist[w] = dist[cur] + 1
                queue.append(w)
    return 0


def ladder_bfs(begin, end, words):
    words = set(words)
    if end not in words:
        return 0
    dist = {begin: 1}
    queue, i = [begin], 0
    while i < len(queue):
        cur = queue[i]
        i += 1
        for pos in range(len(cur)):
            for ch in "abcdefghijklmnopqrstuvwxyz":
                nxt = cur[:pos] + ch + cur[pos + 1:]
                if nxt in words and nxt not in dist:
                    if nxt == end:
                        return dist[cur] + 1
                    dist[nxt] = dist[cur] + 1
                    queue.append(nxt)
    return 0


def ladder_length(begin, end, words):
    words = set(words)
    if end not in words:
        return 0
    front, back = {begin}, {end}
    seen = {begin, end}
    steps = 1
    while front and back:
        if len(front) > len(back):
            front, back = back, front
        grown = set()
        for cur in front:
            for pos in range(len(cur)):
                for ch in "abcdefghijklmnopqrstuvwxyz":
                    nxt = cur[:pos] + ch + cur[pos + 1:]
                    if nxt in back:
                        return steps + 1
                    if nxt in words and nxt not in seen:
                        seen.add(nxt)
                        grown.add(nxt)
        front = grown
        steps += 1
    return 0


def _fig32():
    words = ["hit", "hot", "dot", "lot", "dog", "log", "cog"]
    assert ladder_length("hit", "cog", words[1:]) == 5
    pos = {"hit": (30, 70), "hot": (110, 70), "dot": (195, 30), "lot": (195, 110),
           "dog": (280, 30), "log": (280, 110), "cog": (360, 70)}
    edges = [(a, b) for i, a in enumerate(words) for b in words[i + 1:] if differ_by_one(a, b)]
    assert len(edges) == 9
    path = ["hit", "hot", "dot", "dog", "cog"]
    assert all(differ_by_one(a, b) for a, b in zip(path, path[1:]))
    bold = set(zip(path, path[1:]))
    return graph(pos, edges, marks={"hit": "g", "cog": "g"}, bold=bold, r=20, size=(400, 140))


TASK = dict(
    level="Hard",
    topics=["Graphs", "BFS"],
    title=("Word Ladder", "Лестница слов"),
    statement=(
        "Turn the word `begin` into the word `end`, changing exactly one letter per step. Every word you get "
        "after a step (including `end`) must be in the dictionary `words`; `begin` itself does not have to be. "
        "Return the number of words in the SHORTEST such chain, counting both `begin` and `end`, or `0` if "
        "no chain exists.\n\n"
        "Hint of the idea: words are cities, and a road connects two words that differ in one letter.",
        "Превратите слово `begin` в слово `end`, меняя за шаг ровно одну букву. Каждое слово, получившееся "
        "после шага (включая `end`), должно быть в словаре `words`; само `begin` в словаре быть не обязано. "
        "Верните количество слов в КРАТЧАЙШЕЙ такой цепочке, считая и `begin`, и `end`, или `0`, если "
        "цепочки не существует.\n\n"
        "Подсказка про идею: слова - это города, а дорога соединяет два слова, отличающихся одной буквой.",
    ),
    examples="""\
begin = "hit", end = "cog", words = ["hot","dot","dog","lot","log","cog"]
ladder_length(...) -> 5      hit -> hot -> dot -> dog -> cog

begin = "hit", end = "cog", words = ["hot","dot","dog","lot","log"]
ladder_length(...) -> 0      "cog" is not in the dictionary

begin = "a", end = "c", words = ["a","b","c"]
ladder_length(...) -> 2      a -> c""",
    figures=[
        dict(svg=_fig32(),
             caption=("Words from the first example, an edge joins words that differ in one letter. The bold path "
                      "`hit -> hot -> dot -> dog -> cog` has 5 words, so the answer is `5` "
                      "(`hit -> hot -> lot -> log -> cog` is just as short).",
                      "Слова из первого примера; ребро соединяет слова, отличающиеся одной буквой. Жирный путь "
                      "`hit -> hot -> dot -> dog -> cog` состоит из 5 слов, значит ответ `5` "
                      "(путь через `lot` и `log` ничем не длиннее)."),
             after="question"),
    ],
    clarify=[
        ("Do all words have the same length and use only lowercase letters? Yes.",
         "Все слова одной длины и только из строчных латинских букв? Да."),
        ("Must `begin` be in the dictionary? No. And is `end` required to be in it? Yes, otherwise the answer is 0.",
         "`begin` обязан быть в словаре? Нет. А `end`? Да, иначе ответ 0."),
        ("Do we count words or steps? Words, including both ends (steps + 1).",
         "Считаем слова или шаги? Слова, включая оба конца (шагов на один меньше)."),
        ("Can `begin` equal `end`? Assume not. Can the dictionary contain duplicates? Yes, harmless.",
         "`begin` может совпадать с `end`? Считаем, что нет. В словаре бывают дубликаты? Да, это безвредно."),
    ],
    solutions=[
        dict(name=("BFS, comparing words pairwise", "BFS со сравнением слов попарно"),
             text=("Every step costs the same (one letter), so \"fewest steps\" means BFS: explore words in "
                   "layers - everything one step from `begin`, then two steps, and so on. The first time we "
                   "reach `end` it is the shortest way. `dist` stores the chain length to each word and also "
                   "works as the visited set. To find neighbours of `cur` we scan the whole dictionary and "
                   "compare letter by letter.\n\n"
                   "It is correct but slow when the dictionary is big: N words, each compared with N others, "
                   "each comparison costs L.",
                   "Каждый шаг стоит одинаково (одна буква), поэтому «минимум шагов» - это BFS: обходим слова "
                   "слоями - всё, что в одном шаге от `begin`, потом в двух шагах и так далее. Первый раз дойдя "
                   "до `end`, мы нашли кратчайший путь. В `dist` лежит длина цепочки до каждого слова, и он же "
                   "служит множеством «уже были». Соседей слова `cur` ищем так: перебираем весь словарь и "
                   "сравниваем побуквенно.\n\n"
                   "Это верно, но медленно на большом словаре: N слов, каждое сравниваем с N другими, "
                   "а одно сравнение стоит L."),
             time="O(N^2 * L)", space="O(N * L)", code=[differ_by_one, ladder_pairwise]),
        dict(name=("BFS, generate neighbours by changing one letter", "BFS, соседей порождаем заменой буквы"),
             text=("Flip the viewpoint: do not search the dictionary for neighbours, generate them. A word of "
                   "length L has only `L * 25` possible one-letter variants. Build each (slicing costs L) and "
                   "check it in a hash set in O(L). Per word that is about `26 * L * L` work, independent of "
                   "the dictionary size. Words are short (L is around 5-10) while N may be 10^4-10^5, so this "
                   "is a huge win.",
                   "Посмотрим с другой стороны: не ищем соседей в словаре, а порождаем их. У слова длины L всего "
                   "`L * 25` вариантов с одной изменённой буквой. Собираем каждый (срез стоит L) и проверяем в "
                   "хеш-множестве за O(L). На одно слово выходит порядка `26 * L * L` работы, и она не зависит "
                   "от размера словаря. Слова короткие (L около 5-10), а N может быть 10^4-10^5, так что "
                   "выигрыш огромный."),
             time="O(N * 26 * L^2)", space="O(N * L)", code=[ladder_bfs]),
        dict(name=("Bidirectional BFS", "Двусторонний BFS"),
             text=("Search from both ends at once. Keep two frontiers (sets of words): the one from `begin` and "
                   "the one from `end`. Each round grow the SMALLER one by one layer. If a generated word is "
                   "already in the other frontier, the two searches have met and the chain length is "
                   "`steps + 1`. Why it helps: if each word has about b neighbours, one BFS to depth d "
                   "touches about b^d words, two searches to depth d/2 touch only about 2 * b^(d/2). "
                   "The worst case does not change, but in practice it is much faster.",
                   "Ищем сразу с двух концов. Держим два фронта (множества слов): от `begin` и от `end`. "
                   "Каждый раунд расширяем МЕНЬШИЙ из них на один слой. Если порождённое слово уже есть в "
                   "другом фронте - поиски встретились, и длина цепочки равна `steps + 1`. Чем это полезно: "
                   "если у слова примерно b соседей, то один BFS на глубину d трогает около b^d слов, а два "
                   "поиска на глубину d/2 - всего около 2 * b^(d/2). Худший случай не меняется, но на практике "
                   "это заметно быстрее."),
             time="O(N * 26 * L^2) worst", space="O(N * L)", code=[ladder_length]),
    ],
    hints=[
        ("Think of words as nodes and one-letter differences as edges. What is the question now?",
         "Представьте слова вершинами, а отличие в одну букву - рёбрами. Какой теперь вопрос?"),
        ("Shortest path in an unweighted graph - which traversal gives it?",
         "Кратчайший путь в графе без весов - какой обход его даёт?"),
        ("How do you find the neighbours of a word without comparing it to the entire dictionary?",
         "Как найти соседей слова, не сравнивая его со всем словарём?"),
        ("Could you also start from `end`? When do the two searches meet?",
         "А можно ли идти ещё и от `end`? Когда два поиска встретятся?"),
    ],
    edge=[
        ("`end` is not in the dictionary: return 0 immediately.",
         "`end` нет в словаре: сразу возвращаем 0."),
        ("`begin` is not in the dictionary (allowed) - do not look it up, just start from it.",
         "`begin` нет в словаре (это допустимо) - не ищем его там, просто стартуем с него."),
        ("The answer counts words: for neighbouring words it is 2, not 1.",
         "Ответ считается в словах: для соседних слов это 2, а не 1."),
        ("Mark words visited when you ENQUEUE them, otherwise the queue fills with duplicates.",
         "Помечайте слово посещённым при ДОБАВЛЕНИИ в очередь, иначе в ней накопятся дубликаты."),
    ],
)


def test():
    import random

    def reference(begin, end, words):
        words = set(words)
        if end not in words:
            return 0
        level, seen, length = [begin], {begin}, 1
        while level:
            if end in level:
                return length
            level = [w for w in words if w not in seen and any(differ_by_one(w, c) for c in level)]
            seen.update(level)
            length += 1
        return 0

    fns = (ladder_pairwise, ladder_bfs, ladder_length)
    big = ["hot", "dot", "dog", "lot", "log", "cog"]
    for fn in fns:
        assert fn("hit", "cog", big) == 5
        assert fn("hit", "cog", big[:-1]) == 0
        assert fn("a", "c", ["a", "b", "c"]) == 2
        assert fn("hot", "dog", ["hot", "dog", "dot"]) == 3
        assert fn("hit", "hot", ["hot", "hot"]) == 2
        assert fn("ab", "cd", ["ac", "cc", "cd"]) == 4

    rnd = random.Random(32)
    for _ in range(1500):
        length = rnd.randint(1, 4)
        pool = ["".join(rnd.choice("abc") for _ in range(length)) for _ in range(rnd.randint(1, 20))]
        begin, end = rnd.choice(pool), rnd.choice(pool)
        if rnd.random() < 0.3:
            begin = "".join(rnd.choice("abc") for _ in range(length))
        if begin == end:
            continue
        want = reference(begin, end, pool)
        for fn in fns:
            assert fn(begin, end, pool) == want, (fn.__name__, begin, end, pool)
