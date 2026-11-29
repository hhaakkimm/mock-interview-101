"""Serialize and Deserialize Binary Tree."""

from figs import *


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def serialize(root):
    out = []

    def walk(node):
        if node is None:
            out.append("#")
            return
        out.append(str(node.val))
        walk(node.left)
        walk(node.right)

    walk(root)
    return ",".join(out)


def deserialize(s):
    tokens = s.split(",")
    pos = 0

    def build():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        if tok == "#":
            return None
        node = TreeNode(int(tok))
        node.left = build()
        node.right = build()
        return node

    return build()


def serialize_bfs(root):
    out, queue, i = [], [root], 0
    while i < len(queue):
        node = queue[i]
        i += 1
        if node is None:
            out.append("#")
        else:
            out.append(str(node.val))
            queue.append(node.left)
            queue.append(node.right)
    return ",".join(out)


def deserialize_bfs(s):
    tokens = s.split(",")
    if tokens[0] == "#":
        return None
    root = TreeNode(int(tokens[0]))
    queue, i, pos = [root], 0, 1
    while i < len(queue):
        node = queue[i]
        i += 1
        if tokens[pos] != "#":
            node.left = TreeNode(int(tokens[pos]))
            queue.append(node.left)
        if tokens[pos + 1] != "#":
            node.right = TreeNode(int(tokens[pos + 1]))
            queue.append(node.right)
        pos += 2
    return root


def _fig26():
    root = TreeNode(1, TreeNode(2), TreeNode(3, TreeNode(-40), TreeNode(5)))
    s = serialize(root)
    assert s == "1,2,#,#,3,-40,#,#,5,#,#"
    cells = s.split(",")
    return array(cells, marks={i: "g" for i, c in enumerate(cells) if c == "#"})


_TREE26 = (1, (2, None, None), (3, (-40, None, None), (5, None, None)))


TASK = dict(
    level="Hard",
    topics=["Trees", "DFS", "BFS", "Design"],
    title=("Serialize and Deserialize Binary Tree", "Сериализация и десериализация дерева"),
    setup=[TreeNode],
    statement=(
        "You need to send a binary tree over the network or save it to a file, so it has to become a plain string "
        "and later turn back into the same tree.\n\n"
        "Write `serialize(root)` that returns a string and `deserialize(s)` that rebuilds the tree from it. "
        "The format is up to you, but the round trip must be exact: same shape, same values "
        "(values are integers: negative and multi-digit ones included). The decoder gets only the string.",
        "Бинарное дерево нужно передать по сети или сохранить в файл, значит, его надо превратить в обычную "
        "строку, а потом получить из неё точно такое же дерево.\n\n"
        "Напишите `serialize(root)`, которая возвращает строку, и `deserialize(s)`, которая восстанавливает "
        "дерево по строке. Формат на ваше усмотрение, но круг должен замыкаться точно: та же форма, те же значения "
        "(значения - целые числа, в том числе отрицательные и многозначные). Декодер получает только строку.",
    ),
    examples="""\
      1
     / \\
    2   3
       / \\
     -40   5

level order: [1,2,3,None,None,-40,5]

serialize(root)      -> "1,2,#,#,3,-40,#,#,5,#,#"       (preorder, '#' = no child)
serialize_bfs(root)  -> "1,2,3,#,#,-40,5,#,#,#,#"       (level by level)
deserialize(serialize(root)) -> a tree equal to root
serialize(None) -> "#\"""",
    figures=[
        dict(svg=tree(_TREE26),
             caption=("The tree from the examples.", "Дерево из примеров."),
             after="question"),
        dict(svg=_fig26(),
             caption=("Its preorder serialization: root, then the whole left subtree, then the right one. "
                      "Every missing child is written as `#` (grey).",
                      "Прямой обход этого дерева: корень, затем всё левое поддерево, затем правое. "
                      "Каждый отсутствующий потомок записан как `#` (серые клетки)."),
             after=1),
    ],
    clarify=[
        ("Is there a required format? No, any string; only `deserialize(serialize(t))` must equal `t`.",
         "Есть ли требования к формату? Нет, любая строка; важно лишь, чтобы `deserialize(serialize(t))` совпадало с `t`."),
        ("What are the values? Integers, possibly negative or with many digits - so a separator is mandatory.",
         "Какие значения? Целые, возможно отрицательные и многозначные, поэтому разделитель обязателен."),
        ("Can the tree be empty? Yes - the string for it must still decode to `None`.",
         "Дерево может быть пустым? Да, и его строка должна декодироваться в `None`."),
        ("Can I keep state (a global counter) between the two calls? No, the functions must be stateless.",
         "Можно хранить состояние (глобальные переменные) между вызовами? Нет, функции должны быть без состояния."),
    ],
    solutions=[
        dict(name=("Preorder DFS with null markers", "Прямой обход (DFS) с маркерами пустых мест"),
             text=("Preorder alone is not enough: the values `1,2,3` fit many different trees. The fix is to write "
                   "a marker (`#`) for every missing child. Then the sequence is self-describing: read a token, "
                   "if it is `#` the subtree is empty, otherwise create a node and recursively build its left "
                   "subtree, then its right one, consuming tokens in the very order they were written. "
                   "Values are separated with commas, so `-40` and `12` stay intact; `#` cannot clash with a number.",
                   "Одного прямого обхода мало: значения `1,2,3` подходят для множества разных деревьев. "
                   "Спасают маркеры: для каждого отсутствующего ребёнка пишем `#`. Тогда последовательность "
                   "описывает дерево однозначно: читаем токен; если это `#` - поддерево пустое, иначе создаём "
                   "узел и рекурсивно строим левое поддерево, затем правое, забирая токены в том же порядке, "
                   "в каком их записали. Значения разделены запятыми, поэтому `-40` и `12` не разваливаются, "
                   "а `#` не спутать с числом."),
             time="O(n)", space="O(n)", code=[serialize, deserialize]),
        dict(name=("Level-order BFS with a hand-made queue", "Обход по уровням (BFS) с самодельной очередью"),
             text=("Same idea, level by level. Serializing: take nodes from the queue in order and write each value "
                   "(or `#`), pushing both children, `None` included. Deserializing: the first token is the root; "
                   "then for every node taken from the queue the next two tokens are exactly its left and right "
                   "child. The queue is a plain list plus a read index, so popping from the front costs O(1). "
                   "This is the format LeetCode shows, and it is iterative, so deep trees do not overflow the "
                   "call stack.",
                   "Та же идея, но по уровням. Сериализация: берём узлы из очереди по порядку, пишем значение "
                   "(или `#`) и кладём в очередь обоих детей, включая `None`. Десериализация: первый токен - "
                   "корень; дальше для каждого узла из очереди следующие два токена - это ровно его левый и "
                   "правый ребёнок. Очередь - обычный список с индексом чтения, поэтому взять элемент из начала "
                   "стоит O(1). Так выглядит формат в LeetCode, и он итеративный, значит, глубокое дерево "
                   "не переполнит стек вызовов."),
             time="O(n)", space="O(n)", code=[serialize_bfs, deserialize_bfs]),
    ],
    hints=[
        ("Is the preorder list of values enough to rebuild the tree? Find two different trees with the same preorder.",
         "Хватает ли списка значений в прямом порядке, чтобы восстановить дерево? Найдите два разных дерева с одинаковым порядком."),
        ("What extra information would make the sequence unambiguous?",
         "Какая дополнительная информация сделает последовательность однозначной?"),
        ("Decoding: in which order do you consume tokens, and how is this order tied to the way you wrote them?",
         "Декодирование: в каком порядке вы забираете токены и как он связан с тем, как вы их записывали?"),
    ],
    edge=[
        ("Negative and multi-digit values: without a separator `-4`,`0` and `-40` look the same.",
         "Отрицательные и многозначные числа: без разделителя `-4`,`0` и `-40` не отличить."),
        ("Empty tree: `serialize(None)` must be a valid string (`\"#\"`), not an empty one.",
         "Пустое дерево: `serialize(None)` должна вернуть корректную строку (`\"#\"`), а не пустую."),
        ("A chain of 100000 nodes: the recursive version overflows the call stack, the BFS one does not.",
         "Цепочка из 100000 узлов: рекурсивная версия переполнит стек вызовов, BFS-версия нет."),
        ("Do not use a digit or `-` as the null marker; a trailing separator or extra spaces break `int()`.",
         "Не берите цифру или `-` как маркер пустоты; лишний разделитель в конце или пробелы сломают `int()`."),
    ],
)


def test():
    import random

    def from_level(vals):
        if not vals or vals[0] is None:
            return None
        root = TreeNode(vals[0])
        queue, k, i = [root], 0, 1
        while k < len(queue) and i < len(vals):
            node = queue[k]
            k += 1
            if vals[i] is not None:
                node.left = TreeNode(vals[i])
                queue.append(node.left)
            i += 1
            if i < len(vals) and vals[i] is not None:
                node.right = TreeNode(vals[i])
                queue.append(node.right)
            i += 1
        return root

    def same(a, b):
        if a is None or b is None:
            return a is b
        return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

    t = from_level([1, 2, 3, None, None, -40, 5])
    assert serialize(t) == "1,2,#,#,3,-40,#,#,5,#,#"
    assert serialize_bfs(t) == "1,2,3,#,#,-40,5,#,#,#,#"
    assert serialize(None) == "#" and serialize_bfs(None) == "#"
    assert deserialize("#") is None and deserialize_bfs("#") is None

    rnd = random.Random(26)
    for _ in range(2000):
        n = rnd.randint(0, 25)
        ns = [TreeNode(rnd.choice([rnd.randint(-5, 5), rnd.randint(-100000, 100000), 0, -1, 10, 12345])) for _ in range(n)]
        for i in range(1, n):
            while True:
                p = ns[rnd.randrange(i)]
                side = rnd.choice(("left", "right"))
                if getattr(p, side) is None:
                    setattr(p, side, ns[i])
                    break
        root = ns[0] if ns else None
        for ser, de in ((serialize, deserialize), (serialize_bfs, deserialize_bfs)):
            s = ser(root)
            assert isinstance(s, str)
            back = de(s)
            assert same(root, back), (ser.__name__, s)
            assert ser(back) == s
    chain = None
    for v in range(600):
        chain = TreeNode(v, chain, None)
    assert same(chain, deserialize(serialize(chain)))
    assert same(chain, deserialize_bfs(serialize_bfs(chain)))
