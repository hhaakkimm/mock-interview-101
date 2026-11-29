"""Fundamentals: consistent hashing, framed as a cache cluster that melts when one node is added."""
import math
from figs import *
from sdfigs import *


def _grid(rows, widths, rh=34, size=11):
    """Text table with custom column widths; first row is the header (grey, bold)."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            out.append(rect(x, y, widths[c], rh, "g" if r == 0 else "w"))
            ls = s.split("\n")
            for k, t in enumerate(ls):
                out.append(text(x + widths[c] / 2, y + rh / 2 + (k - (len(ls) - 1) / 2) * (size + 2), t, size,
                                bold=(r == 0)))
            x += widths[c]
        y += rh
    return svg(sum(widths) + 4, y + 2, *out)


def _ring(points, keys=(), arcs=(), notes=(), W=560, H=260, cx=130, cy=130, R=92):
    """Hash ring with positions 0..99, clockwise from the top.
    points [(pos, label, dashed)], keys [(pos, label)], arcs [(a, b)] thick arc from a to b, notes [str] at the right."""
    def xy(pos, r):
        t = pos / 100 * 2 * math.pi - math.pi / 2
        return cx + r * math.cos(t), cy + r * math.sin(t)

    o = [circle(cx, cy, R, "w")]
    for a, b in arcs:
        (x1, y1), (x2, y2) = xy(a, R), xy(b, R)
        large = 1 if (b - a) % 100 > 50 else 0
        o.append(path("M%.1f,%.1f A%s,%s 0 %d 1 %.1f,%.1f" % (x1, y1, R, R, large, x2, y2), sw=7, color="#888"))
    o.append(text(cx, cy - 8, "hash ring", 12, italic=True))
    o.append(text(cx, cy + 8, "0 ... 99", 12, italic=True))
    for pos, lab in keys:
        x, y = xy(pos, R)
        o.append(rect(x - 6, y - 6, 12, 12, "k"))
        tx, ty = xy(pos, R - 24)
        o.append(text(tx, ty, lab, 11, bold=True))
    for pos, lab, dashed in points:
        x, y = xy(pos, R)
        o.append(circle(x, y, 13, "w", dash=dashed, sw=1.6))
        o.append(text(x, y, lab, 12, bold=True))
        tx, ty = xy(pos, R + 27)
        o.append(text(tx, ty, str(pos), 11, fill="#444"))
    for i, s in enumerate(notes):
        o.append(text(290, 40 + i * 22, s, 12, anchor="start", bold=(i == 0)))
    return svg(W, H, *o)


TOPIC = dict(
    level="Hard",
    group="Fundamentals",
    topics=["Consistent hashing", "Sharding", "Distributed cache", "Virtual nodes"],
    title=("Consistent Hashing", "Консистентное хеширование"),
    statement=(
        "You run a cache of 4 servers. To find the server for a key, the client computes `hash(key) % 4`. This "
        "gives a number from 0 to 3, and that is the server.\n\n"
        "Traffic grows, so on Friday you add a 5th server and change the code to `hash(key) % 5`. Right after the "
        "deploy, the cache hit ratio falls from 95% to about 19%, the database receives a wave of reads it was "
        "never built for, and the site slows to a crawl.\n\n"
        "Explain why this happened. Then design a way to find the server for a key so that adding or removing a "
        "server moves only a small part of the keys.",
        "У вас кэш из 4 серверов. Чтобы найти сервер для ключа, клиент считает `hash(key) % 4`. Получается число "
        "от 0 до 3, и это номер сервера.\n\n"
        "Трафик растёт, поэтому в пятницу вы добавляете 5-й сервер и меняете код на `hash(key) % 5`. Сразу "
        "после деплоя доля попаданий в кэш падает с 95% до примерно 19%, на базу обрушивается волна чтений, "
        "под которую она не рассчитана, и сайт еле ползёт.\n\n"
        "Объясните, почему так вышло. Затем придумайте способ находить сервер для ключа так, чтобы при "
        "добавлении или удалении сервера переезжала лишь небольшая часть ключей.",
    ),
    examples="""\
Scale / Масштаб:
  4 cache nodes, going to 5 / 4 узла кэша, добавляем 5-й
  100M keys, ~5,000 reads per second / 100 млн ключей, ~5 000 чтений в секунду
  hit ratio 95% before / hit ratio 95% до изменения
  database is safe up to ~500 reads/s / база выдерживает до ~500 чтений в секунду""",
    clarify=[
        ("Does a cache node keep its data when it is restarted? No. A new or restarted node starts empty, so "
         "keys that move to it are misses until they are loaded again.",
         "Сохраняет ли узел кэша данные после перезапуска? Нет. Новый или перезапущенный узел стартует пустым, "
         "поэтому ключи, которые переехали на него, дают промахи, пока их не загрузят заново."),
        ("Do nodes come and go often? Yes: we add capacity before sales, and a node can die at any time.",
         "Часто ли узлы приходят и уходят? Да: мы добавляем мощность перед распродажами, а узел может умереть "
         "в любой момент."),
        ("Are all nodes the same size? Mostly, but later we may buy a bigger machine that should take more keys.",
         "Все ли узлы одинакового размера? В основном да, но потом мы можем купить машину побольше, и ей нужно "
         "отдавать больше ключей."),
        ("Who decides the node for a key? The client library, with no central lookup service on the hot path. "
         "Every client must reach the same answer.",
         "Кто выбирает узел для ключа? Клиентская библиотека, без центрального сервиса поиска на горячем пути. "
         "Каждый клиент обязан прийти к одному и тому же ответу."),
    ],
    requirements=dict(
        nonfunctional=[
            ("The same key always goes to the same node, for every client.",
             "Один и тот же ключ всегда идёт на один и тот же узел, у любого клиента."),
            ("Adding or removing one node moves only a small share of keys (ideally 1 / N).",
             "Добавление или удаление одного узла сдвигает лишь небольшую долю ключей (в идеале 1 / N)."),
            ("Keys spread evenly, so no node is much busier than the others.",
             "Ключи распределены равномерно, и ни один узел не загружен заметно сильнее остальных."),
            ("Finding the node is fast: no network call, a few microseconds.",
             "Поиск узла быстрый: без сетевого вызова, за несколько микросекунд."),
        ],
        estimates=[
            ("With `% N` going from N to N + 1 nodes, only 1 key in N + 1 keeps its node. For 4 -> 5 that is 20% "
             "staying and 80% (80M of 100M keys) moving.",
             "При `% N` и переходе с N на N + 1 узел свой узел сохраняет лишь 1 ключ из N + 1. Для 4 -> 5 это 20% "
             "остаются и 80% (80 млн из 100 млн ключей) переезжают."),
            ("Reads to the database: hit ratio drops to 0.95 x 0.20 = 19%, so 81% of 5,000 = about 4,050 reads "
             "per second, against 250 before. That is 8 times what the database survives (500).",
             "Чтения в базу: hit ratio падает до 0,95 x 0,20 = 19%, то есть 81% от 5 000 - около 4 050 чтений в "
             "секунду против 250 раньше. Это в 8 раз больше того, что выдерживает база (500)."),
            ("The ideal for 4 -> 5 is that only 1 / 5 = 20% of keys move, and all of them go to the new node. "
             "With 100 nodes the ideal is 1%, but `% N` would still move 99%.",
             "Идеал для 4 -> 5: переезжает всего 1 / 5 = 20% ключей, и все они идут на новый узел. Для 100 узлов "
             "идеал - 1%, а `% N` всё равно сдвинул бы 99%."),
        ],
    ),
    solutions=[
        dict(name=("Weak: hash(key) % N", "Слабо: hash(key) % N"),
             text=("Hash the key, divide by the number of nodes, take the remainder. It is one line of code, it "
                   "spreads keys evenly, and it needs no extra data.\n\n"
                   "The problem is that N is inside the formula. When N changes, the answer changes for almost "
                   "every key, not only for the keys that should move. A key with `hash = 10` lived on node 2 "
                   "(`10 % 4`). After the change it lives on node 0 (`10 % 5`). Its old copy is now in the wrong "
                   "place and is never read.",
                   "Хешируем ключ, делим на число узлов, берём остаток. Это одна строка кода, ключи распределяются "
                   "равномерно, и никаких дополнительных данных не нужно.\n\n"
                   "Проблема в том, что N входит в формулу. Когда N меняется, ответ меняется почти для всех ключей, "
                   "а не только для тех, которым надо переехать. Ключ с `hash = 10` жил на узле 2 (`10 % 4`). "
                   "После изменения он живёт на узле 0 (`10 % 5`). Его старая копия теперь не на своём месте и "
                   "никогда не читается."),
             points=[
                 ("Adding a node moves 80% of keys (4 -> 5). Removing a dead node does the same.",
                  "Добавление узла сдвигает 80% ключей (4 -> 5). Удаление упавшего узла делает то же самое."),
                 ("A cache must be refilled from the database, so a mass move becomes a wave of database reads.",
                  "Кэш приходится заново наполнять из базы, поэтому массовый переезд превращается в волну чтений из "
                  "базы."),
                 ("It is fine only if the number of nodes never changes.",
                  "Подходит, только если число узлов никогда не меняется."),
             ]),
        dict(name=("Good: a hash ring", "Хорошо: кольцо хешей"),
             text=("Stop dividing by N. Draw a circle of hash values, for example 0 to 2^32 - 1, where the end "
                   "meets the start. Hash every node name and put the node on the circle at that point. To place a "
                   "key, hash it, find its point, and walk clockwise until you meet a node. That node owns the "
                   "key.\n\n"
                   "A node now owns the stretch of circle just before it. Add a node, and it takes over a piece of "
                   "the stretch of the next node clockwise and nothing else. Remove a node, and its keys go to the "
                   "next node clockwise. Everything else stays put.",
                   "Перестаём делить на N. Рисуем круг значений хеша, например от 0 до 2^32 - 1, где конец "
                   "смыкается с началом. Хешируем имя каждого узла и ставим узел на круг в эту точку. Чтобы найти "
                   "место ключа, хешируем его, находим его точку и идём по часовой стрелке, пока не встретим узел. "
                   "Этот узел и владеет ключом.\n\n"
                   "Теперь узел владеет участком круга перед ним. Добавили узел - он забирает кусок участка "
                   "следующего за ним по часовой узла и ничего больше. Убрали узел - его ключи уходят на следующий "
                   "по часовой узел. Всё остальное остаётся на месте."),
             points=[
                 ("Only about 1 / N of the keys move when a node joins or leaves.",
                  "При входе или выходе узла переезжает всего около 1 / N ключей."),
                 ("Lookup: keep the node points in a sorted list and binary search for the first point at or after "
                  "the key's hash. That is O(log N) and needs no network call.",
                  "Поиск: храним точки узлов в отсортированном списке и бинарным поиском ищем первую точку, "
                  "которая не меньше хеша ключа. Это O(log N) и никаких сетевых вызовов."),
                 ("With only one point per node the circle is cut into uneven pieces. One node may own 40% and "
                  "another 10%. When a node dies, one neighbour inherits all its keys and may be overloaded.",
                  "Если у узла одна точка, круг режется на неравные куски. Один узел может владеть 40%, другой "
                  "10%. Когда узел умирает, все его ключи достаются одному соседу, и тот может не потянуть."),
             ]),
        dict(name=("Strong: virtual nodes and replication", "Сильно: виртуальные узлы и репликация"),
             text=("Give every real node many points on the circle, not one. These are virtual nodes (vnodes): you "
                   "hash `A-1`, `A-2`, `A-3` ... `A-100` and put all of them on the ring. Now the pieces are tiny and "
                   "mixed, so each node owns many small slices all around the circle.\n\n"
                   "Load is nearly even. A new node takes small slices from every old node. A dead node's slices "
                   "pass to many different neighbours, not one. A bigger machine just gets more vnodes.\n\n"
                   "For fault tolerance, store each key on the next 3 different nodes clockwise (replication "
                   "factor 3). If one node dies, the other two copies still answer.",
                   "Даём каждому реальному узлу много точек на круге, а не одну. Это виртуальные узлы (vnodes): "
                   "хешируем `A-1`, `A-2`, `A-3` ... `A-100` и ставим все на кольцо. Теперь куски крошечные и "
                   "перемешаны, и каждый узел владеет множеством маленьких долей по всему кругу.\n\n"
                   "Нагрузка почти ровная. Новый узел берёт небольшие доли у каждого старого. Доли упавшего "
                   "узла достаются многим разным соседям, а не одному. Машине побольше просто выдают больше "
                   "vnodes.\n\n"
                   "Для отказоустойчивости храним каждый ключ на следующих 3 разных узлах по часовой стрелке "
                   "(коэффициент репликации 3). Если один узел умер, ответят две другие копии."),
             points=[
                 ("This is what Cassandra and DynamoDB do, in some form.",
                  "Так, в том или ином виде, работают Cassandra и DynamoDB."),
                 ("Cost: a bigger ring to store and keep in sync on every client (100 vnodes x 50 nodes = 5,000 "
                  "points, still tiny).",
                  "Цена: кольцо побольше, которое каждый клиент хранит и синхронизирует (100 vnodes x 50 узлов = "
                  "5 000 точек, это всё равно мелочь)."),
             ]),
    ],
    deep_dives=[
        dict(title=("How exactly does the ring move keys?", "Как именно кольцо переносит ключи?"),
             text=("Use a tiny ring with positions 0 to 99. Four nodes sit at A = 10, B = 35, C = 60, D = 85. A "
                   "key at position 66 walks clockwise and meets D (85), so D owns every key in the stretch "
                   "61 to 85.\n\n"
                   "Now add node E at position 72. E takes the keys from 61 to 72 and no others. Those keys were "
                   "on D and now go to E. That is 12 positions out of 100, so about 12% of all keys, and nothing "
                   "moves between A, B, C or D. Compare with `% N`, where 80% moved.\n\n"
                   "Remove E again, and the same 12% simply fall back to D. A real ring has 2^32 positions, but "
                   "the idea is identical.",
                   "Возьмём крошечное кольцо с позициями от 0 до 99. Четыре узла стоят в точках A = 10, B = 35, "
                   "C = 60, D = 85. Ключ в позиции 66 идёт по часовой и встречает D (85), поэтому D владеет всеми "
                   "ключами на участке от 61 до 85.\n\n"
                   "Теперь добавим узел E в позицию 72. E забирает ключи с 61 по 72 и никакие другие. Эти ключи "
                   "были на D, а теперь идут на E. Это 12 позиций из 100, то есть около 12% всех ключей, и ничего "
                   "не переезжает между A, B, C и D. Сравните с `% N`, где переехало 80%.\n\n"
                   "Уберём E снова, и те же 12% просто вернутся на D. У настоящего кольца 2^32 позиций, но идея "
                   "та же."),
             points=[
                 ("The new node starts empty, so those 12% are cache misses at first. Still, that is a small "
                  "wave of reads instead of 80%.",
                  "Новый узел стартует пустым, поэтому эти 12% сначала дают промахи. Но это небольшая волна "
                  "чтений, а не 80%."),
                 ("All clients must use the same hash function and the same list of nodes. Use a stable one such "
                  "as MurmurHash, not a language's built-in hash, which may differ between processes.",
                  "Все клиенты должны использовать одну и ту же хеш-функцию и один и тот же список узлов. Берите "
                  "стабильную, например MurmurHash, а не встроенный хеш языка, который может отличаться между "
                  "процессами."),
             ]),
        dict(title=("Why do we need virtual nodes?", "Зачем нужны виртуальные узлы?"),
             text=("Random points are not evenly spread. Throw 4 points on a circle and the gaps will differ a "
                   "lot, so one node may hold 40% of the keys. If that node dies, its whole 40% lands on the next "
                   "node, which then holds 40% + its own share and may fall over too.\n\n"
                   "With many points per node, the law of averages works for us. As a rule of thumb, with `k` points "
                   "per node the load of each node stays within about 1 / sqrt(k) of the average. With 100 vnodes "
                   "that is about 10%.\n\n"
                   "Vnodes also fix a death: node B owns slices next to A, C, D, and so on, so its keys are shared "
                   "among all survivors, each taking only a small extra part.",
                   "Случайные точки неравномерны. Бросьте на круг 4 точки, и промежутки будут сильно разными, "
                   "поэтому один узел может держать 40% ключей. Если он умрёт, все его 40% лягут на следующий "
                   "узел, у которого станет 40% + его доля, и он тоже может упасть.\n\n"
                   "Когда точек у узла много, на нашу сторону работает закон средних. Эмпирически, при `k` точках "
                   "на узел нагрузка каждого узла отклоняется от средней примерно на 1 / sqrt(k). При 100 vnodes "
                   "это около 10%.\n\n"
                   "Vnodes ещё и смягчают отказ: у узла B доли лежат рядом с A, C, D и так далее, поэтому его "
                   "ключи делятся между всеми выжившими, и каждый берёт лишь небольшую добавку."),
             points=[
                 ("More vnodes give a more even load but a bigger ring and slower changes. 100 to 256 per node is "
                  "common.",
                  "Больше vnodes - ровнее нагрузка, но больше кольцо и медленнее изменения. Обычно берут от 100 "
                  "до 256 на узел."),
                 ("Different machine sizes: give a machine with 2x memory 2x the vnodes.",
                  "Разные по размеру машины: машине с вдвое большей памятью дайте вдвое больше vnodes."),
             ]),
        dict(title=("What does the ring not solve? Replication, hot keys, fixed slots",
                    "Что кольцо не решает? Репликация, горячие ключи, фиксированные слоты"),
             text=("Hot keys. The ring spreads keys evenly, not traffic. One celebrity key can still overload its "
                   "node. Fix: replicate hot keys and balance reads across the copies, or add a random suffix "
                   "(`star#0` ... `star#9`) so the copies live on 10 different nodes.\n\n"
                   "Data movement. The ring says where a key should be. It does not copy terabytes for you. "
                   "With replication factor 3, a dead node does not lose data, because two more copies exist, "
                   "and the cluster can re-copy slowly in the background. Real moves only happen when you plan to "
                   "add or replace a node.\n\n"
                   "Fixed slots. Redis Cluster does not use a ring. It cuts the key space into 16,384 slots "
                   "(`CRC16(key) mod 16384`) and gives ranges of slots to nodes. Moving a slot moves a known, "
                   "fixed set of keys. It is simpler to reason about, but a person or a tool must assign slots.",
                   "Горячие ключи. Кольцо равномерно распределяет ключи, а не трафик. Один ключ знаменитости всё "
                   "равно может перегрузить свой узел. Решение: реплицировать горячие ключи и балансировать чтения "
                   "между копиями или добавить случайный суффикс (`star#0` ... `star#9`), чтобы копии жили на 10 "
                   "разных узлах.\n\n"
                   "Перенос данных. Кольцо говорит, где ключ должен лежать. Терабайты оно за вас не копирует. "
                   "При коэффициенте репликации 3 умерший узел не приводит к потере данных, потому что есть ещё две "
                   "копии, а кластер может не спеша досоздать недостающую в фоне. Реальные переезды случаются, "
                   "только когда вы сами решили добавить или заменить узел.\n\n"
                   "Фиксированные слоты. Redis Cluster кольцо не использует. Он режет пространство ключей на "
                   "16 384 слота (`CRC16(key) mod 16384`) и раздаёт диапазоны слотов узлам. Перенос слота "
                   "переносит известный, фиксированный набор ключей. Так проще рассуждать, но слоты должен "
                   "раздавать человек или инструмент."),
             points=[
                 ("When to bring this up: in a \"design a distributed cache / database / message broker\" interview. "
                  "For a normal app on DynamoDB or Cassandra, just say \"it uses consistent hashing underneath\".",
                  "Когда это упоминать: на интервью \"спроектируйте распределённый кэш, базу или брокер "
                  "сообщений\". Для обычного приложения на DynamoDB или Cassandra достаточно сказать \"внутри "
                  "консистентное хеширование\"."),
             ]),
    ],
    hints=[
        ("Take hash values 0 to 19. For each one, compare `h % 4` and `h % 5`. How many are equal?",
         "Возьмите значения хеша от 0 до 19. Для каждого сравните `h % 4` и `h % 5`. Сколько совпало?"),
        ("What if the answer did not depend on the number of nodes at all? Where could nodes and keys live "
         "instead?",
         "А если ответ вообще не зависит от числа узлов? Где ещё могут жить узлы и ключи?"),
        ("On a ring, the new node E lands between C and D. Whose keys does it take, and whose keys does it leave "
         "alone?",
         "На кольце новый узел E встал между C и D. Чьи ключи он забирает и чьи не трогает?"),
        ("Node D dies. Who gets all of D's keys on a plain ring? How can the load be shared among all survivors?",
         "Узел D умер. Кому достаются все ключи D на простом кольце? Как разделить нагрузку между всеми "
         "выжившими?"),
    ],
    rubric=[
        ("Junior: explains `hash % N` and sees that changing N changes the node of most keys.",
         "Начинающий: объясняет `hash % N` и видит, что при смене N у большинства ключей меняется узел."),
        ("Mid-level: describes the ring and \"walk clockwise\", and says that only about 1 / N keys move.",
         "Middle: описывает кольцо и \"идти по часовой\" и говорит, что переезжает лишь около 1 / N ключей."),
        ("Senior: adds virtual nodes and explains why they even the load, uses a sorted list with binary search, "
         "and adds replication.",
         "Senior: добавляет виртуальные узлы и объясняет, почему они выравнивают нагрузку, использует отсортированный "
         "список с бинарным поиском и добавляет репликацию."),
        ("Staff: separates key skew from traffic skew (hot keys), compares the ring with fixed slots (Redis "
         "Cluster), and plans rebalancing.",
         "Staff: отделяет неравномерность ключей от неравномерности трафика (горячие ключи), сравнивает кольцо с "
         "фиксированными слотами (Redis Cluster) и планирует ребалансировку."),
    ],
    pitfalls=[
        ("Forgetting virtual nodes, so one neighbour inherits a dead node's whole load.",
         "Забыть про виртуальные узлы, из-за чего один сосед наследует всю нагрузку умершего узла."),
        ("Thinking the ring balances traffic. It balances keys; a hot key still needs replication or salting.",
         "Думать, что кольцо балансирует трафик. Оно балансирует ключи, а горячему ключу всё равно нужны "
         "репликация или суффиксы."),
        ("Claiming that no data moves at all. Some does, and a new node starts empty.",
         "Утверждать, что данные не переезжают вовсе. Часть переезжает, а новый узел стартует пустым."),
        ("Using a per-process hash (like Python's built-in `hash`) so two clients disagree on the node.",
         "Использовать хеш, зависящий от процесса (как встроенный `hash` в Python), из-за чего два клиента "
         "расходятся во мнении об узле."),
    ],
    followups=[
        ("How would clients learn about a new node, and what if two clients have different lists for a minute?",
         "Как клиенты узнают о новом узле и что будет, если у двух клиентов минуту разные списки?"),
        ("How would you warm up a new node so that it does not start with 100% misses?",
         "Как прогреть новый узел, чтобы он не стартовал со 100% промахов?"),
        ("When would you pick fixed slots over a ring?",
         "Когда вы выберете фиксированные слоты, а не кольцо?"),
    ],
    figures=[
        dict(svg=table([["h"] + [str(i) for i in range(20)],
                        ["h % 4"] + [str(i % 4) for i in range(20)],
                        ["h % 5"] + [str(i % 5) for i in range(20)]],
                       marks={(r, c + 1): "d" for c in range(4) for r in (1, 2)}, cw=26, ch=28)
,
             caption=("20 hash values: the node under `% 4` and under `% 5`. Only the 4 dark columns (h = 0 to 3) keep "
                      "their node, the other 16 move (80%).",
                      "20 значений хеша: узел при `% 4` и при `% 5`. Свой узел сохраняют только 4 тёмных столбца "
                      "(h = 0...3), остальные 16 переезжают (80%)."),
             after="question"),
        dict(svg=_ring([(10, "A", False), (35, "B", False), (60, "C", False), (85, "D", False), (72, "E", True)],
                       keys=[(66, "k")], arcs=[(60, 72)],
                       notes=["Add node E at 72", "Key k = 66 walked clockwise to D (85).",
                              "Now it meets E (72) first, so it moves.",
                              "Keys 61..72 move from D to E:", "12 of 100 = 12% of all keys.",
                              "Nothing moves between A, B, C, D."]),
             caption=("A ring with 4 nodes and a new node E (dashed). The thick arc is the only part of the key space "
                      "that changes owner.",
                      "Кольцо с 4 узлами и новым узлом E (пунктир). Толстая дуга - единственная часть пространства "
                      "ключей, которая меняет владельца."),
             after=2),
        dict(svg=_ring([(4, "A", False), (13, "B", False), (22, "C", False), (30, "D", False), (41, "A", False),
                        (49, "B", False), (58, "D", False), (66, "C", False), (74, "D", False), (82, "B", False),
                        (90, "A", False), (96, "C", False)],
                       notes=["Virtual nodes: 3 points per node", "A, B, C, D are mixed around the ring.",
                              "If B dies, its 3 slices pass to", "C, D and A: three different nodes,",
                              "not one neighbour.", "More points per node = a more even load."]),
             caption=("Each real node has several points on the ring. Slices of the same node are spread around the "
                      "circle.",
                      "У каждого реального узла несколько точек на кольце. Доли одного узла разбросаны по кругу."),
             after="d2"),
        dict(svg=_grid([["Slots (of 16,384)", "Node"],
                        ["0 - 5,460", "node 1"],
                        ["5,461 - 10,922", "node 2"],
                        ["10,923 - 16,383", "node 3"]],
                       [190, 120], rh=32),
             caption=("Fixed hash slots (Redis Cluster): slot = `CRC16(key) mod 16384`, and a node owns a range of "
                      "slots. Rebalancing means moving whole slots.",
                      "Фиксированные слоты (Redis Cluster): слот = `CRC16(key) mod 16384`, узел владеет диапазоном "
                      "слотов. Ребалансировка - это перенос слотов целиком."),
             after="d3"),
    ],
)
