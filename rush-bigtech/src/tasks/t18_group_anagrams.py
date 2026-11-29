"""Group Anagrams."""

from figs import *


def _anagram_groups(words):
    g = {}
    for w in words:
        g.setdefault("".join(sorted(w)), []).append(w)
    return g


def _groups_fig(words):
    out, bw = [], 48
    for i, (key, ws) in enumerate(_anagram_groups(words).items()):
        y = 6 + i * 40
        out.append(rect(4, y, 60, 30, "g"))
        out.append(text(34, y + 15, key, 14, mono=True))
        out.append(line(64, y + 15, 92, y + 15, arrow=True))
        for j, w in enumerate(ws):
            out.append(rect(94 + j * (bw + 6), y, bw, 30))
            out.append(text(94 + j * (bw + 6) + bw / 2, y + 15, w, 14))
    return svg(94 + 3 * (bw + 6) + 4, 6 + len(_anagram_groups(words)) * 40, *out)


def group_pairwise(words):
    def same(a, b):
        if len(a) != len(b):
            return False
        left = {}
        for ch in a:
            left[ch] = left.get(ch, 0) + 1
        for ch in b:
            if left.get(ch, 0) == 0:
                return False
            left[ch] -= 1
        return True

    groups = []
    for w in words:
        for g in groups:
            if same(g[0], w):
                g.append(w)
                break
        else:
            groups.append([w])
    return groups


def group_sorted_key(words):
    groups = {}
    for w in words:
        groups.setdefault("".join(sorted(w)), []).append(w)
    return list(groups.values())


def group_count_key(words):
    groups = {}
    for w in words:
        counts = [0] * 26
        for ch in w:
            counts[ord(ch) - ord("a")] += 1
        groups.setdefault(tuple(counts), []).append(w)
    return list(groups.values())


TASK = dict(
    level="Medium",
    topics=["Hash table", "Strings", "Sorting"],
    title=("Group Anagrams", "Группировка анаграмм"),
    statement=(
        "You get a list of lowercase words. Put words that are anagrams of each other into the same group: "
        "they use exactly the same letters the same number of times, like `listen` and `silent`.\n\n"
        "Return the groups. The order of groups and the order of words inside a group do not matter.",
        "Дан список слов из строчных букв. Сложите в одну группу слова, которые являются анаграммами друг "
        "друга: в них одни и те же буквы по одному и тому же числу раз, как в `listen` и `silent`.\n\n"
        "Верните список групп. Порядок групп и порядок слов внутри группы не важен.",
    ),
    examples="""\
group_anagrams(["eat","tea","tan","ate","nat","bat"])
    -> [["eat","tea","ate"], ["tan","nat"], ["bat"]]
group_anagrams([""])      -> [[""]]
group_anagrams(["a"])     -> [["a"]]""",
    figures=[
        dict(svg=_groups_fig(["eat", "tea", "tan", "ate", "nat", "bat"]),
             caption=("Each word goes into the bucket of its key, the word's letters in sorted order: `eat`, `tea` and "
                      "`ate` all give `aet`.",
                      "Каждое слово попадает в корзину со своим ключом - буквами слова в отсортированном порядке: "
                      "`eat`, `tea` и `ate` дают один и тот же ключ `aet`."),
             after=2),
    ],
    clarify=[
        ("Which characters can appear? Only `a`-`z`. (With Unicode we would use a dictionary instead of 26 slots.)",
         "Какие символы бывают в словах? Только `a`-`z`. (С Unicode вместо 26 ячеек понадобился бы словарь.)"),
        ("Can a word be empty or repeat? Yes to both; keep every occurrence.",
         "Бывают ли пустые слова и повторы? Да и да, оставляем все вхождения."),
        ("Does the order of groups or words matter? No, any order is fine.",
         "Важен ли порядок групп и слов? Нет, любой порядок подойдёт."),
        ("How big is the input? Up to ~10^4 words of length up to ~100, so comparing all pairs is wasteful.",
         "Какой размер входа? До ~10^4 слов длиной до ~100, так что сравнивать все пары расточительно."),
    ],
    solutions=[
        dict(name=("Compare with each existing group", "Сравниваем с каждой уже созданной группой"),
             text=("Keep a list of groups. For each word, compare it with the first word of every group using a "
                   "letter-count check; join the first group that matches, or open a new one. Works, but every "
                   "word may be compared against every group, which is quadratic in the number of words.",
                   "Храним список групп. Для каждого слова сравниваем его с первым словом каждой группы по "
                   "подсчёту букв; попали в подходящую - добавляем, иначе открываем новую. Работает, но слово "
                   "может сравниваться со всеми группами, а это квадрат от числа слов."),
             time="O(n^2 * L)", space="O(n * L)", code=[group_pairwise]),
        dict(name=("Sorted letters as a dictionary key", "Отсортированные буквы как ключ словаря"),
             text=("Anagrams become the same string once their letters are sorted: `eat`, `tea`, `ate` all give "
                   "`aet`. So use the sorted string as a key and append the word to that key's list. "
                   "One pass, no pairwise comparisons.",
                   "Анаграммы превращаются в одну и ту же строку, если отсортировать буквы: `eat`, `tea`, `ate` "
                   "дают `aet`. Значит, берём отсортированную строку как ключ и добавляем слово в список по этому "
                   "ключу. Один проход, никаких попарных сравнений."),
             time="O(n * L log L)", space="O(n * L)", code=[group_sorted_key]),
        dict(name=("Letter-count signature as a key", "Ключ - сигнатура из частот букв"),
             text=("Sorting is more than we need. The word's identity is just how many times each letter occurs. "
                   "Count the 26 letters in a list and turn it into a tuple (lists cannot be dictionary keys). "
                   "That removes the `log L` factor.",
                   "Сортировка - это больше, чем нужно. Слово определяется тем, сколько раз встречается каждая "
                   "буква. Считаем 26 букв в списке и превращаем его в кортеж (список нельзя использовать как ключ "
                   "словаря). Так мы избавляемся от множителя `log L`."),
             time="O(n * (L + 26))", space="O(n * L)", code=[group_count_key]),
    ],
    hints=[
        ("What do two anagrams share that you can compute from a single word, without looking at the other?",
         "Что общего у двух анаграмм, и можно ли вычислить это по одному слову, не глядя на второе?"),
        ("Use that shared value as a dictionary key.",
         "Используйте это общее значение как ключ словаря."),
        ("Sorting the letters works. Can you get the same key by counting instead?",
         "Сортировка букв подходит. А можно ли получить такой же ключ подсчётом?"),
    ],
    edge=[
        ("Empty string: it is an anagram only of other empty strings, and must form its own group.",
         "Пустая строка - анаграмма только другой пустой строки, она образует собственную группу."),
        ("Same length, different counts: `aab` and `abb` are not anagrams. A length check alone is not enough.",
         "Одинаковая длина, но разные частоты: `aab` и `abb` не анаграммы. Одной проверки длины мало."),
        ("All words in one group, or all words in separate groups.",
         "Все слова в одной группе или, наоборот, каждое в своей."),
    ],
)


def test():
    def norm(groups):
        return sorted(sorted(g) for g in groups)

    funcs = (group_pairwise, group_sorted_key, group_count_key)
    for f in funcs:
        assert norm(f(["eat", "tea", "tan", "ate", "nat", "bat"])) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
        assert norm(f([""])) == [[""]]
        assert norm(f(["a"])) == [["a"]]
        assert norm(f(["aab", "abb", "baa"])) == [["aab", "baa"], ["abb"]]
        assert norm(f([])) == []
    state = [99]

    def rnd(n):
        state[0] = (state[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return (state[0] >> 8) % n

    for _ in range(2000):
        words = ["".join("abc"[rnd(3)] for _ in range(rnd(5))) for _ in range(rnd(12))]
        want = {}
        for w in words:
            want.setdefault(tuple((c, w.count(c)) for c in "abc"), []).append(w)
        want = norm(want.values())
        for f in funcs:
            assert norm(f(words)) == want, (f.__name__, words)
