"""Design a Distributed Cache. Follows the shape of s18_bitly.py."""
import math

from figs import *
from sdfigs import *

G = dict(cw=146, bw=90, bh=52)


def lru_fig():
    """Hash table (key -> node) on top of a doubly linked list, newest on the left."""
    out = [text(6, 14, "hash table: key -> node", 11, anchor="start", italic=True, fill="#444"),
           text(6, 118, "linked list (head and tail are dummy markers): newest -> oldest", 11, anchor="start", italic=True, fill="#444")]
    xs = {"head": 30, "C": 140, "B": 250, "tail": 360}
    for k, x in xs.items():
        edge = k in ("head", "tail")
        out.append(rect(x, 134, 70, 30, "g" if edge else "w", rx=4))
        out.append(text(x + 35, 149, {"head": "head", "tail": "tail"}.get(k, "node " + k), 11))
    for a, b in (("head", "C"), ("C", "B"), ("B", "tail")):
        out.append(line(xs[a] + 70, 149, xs[b], 149, arrow=True, back=True))
    for k in ("C", "B"):
        out.append(rect(xs[k] + 15, 28, 40, 26, "w", rx=3))
        out.append(text(xs[k] + 35, 41, k, 12, bold=True))
        out.append(line(xs[k] + 35, 54, xs[k] + 35, 132, arrow=True, dash=True))
    out.append(text(65, 178, "most recent", 11, fill="#444"))
    out.append(text(395, 178, "evict from here", 11, fill="#444"))
    out.append(text(500, 41, "A was evicted", 11, anchor="end", italic=True, fill="#444"))
    return svg(520, 192, *out)


def ring_fig():
    """Hash ring: keys go clockwise to the first node; adding node D moves only k1."""
    cx, cy, r = 150, 118, 84

    def pos(a, rr=r):
        t = math.radians(a)
        return cx + rr * math.sin(t), cy - rr * math.cos(t)

    out = [circle(cx, cy, r, "none", sw=1.6)]
    for name, a, dash in (("A", 30, False), ("B", 150, False), ("C", 270, False), ("D", 105, True)):
        x, y = pos(a)
        out.append(circle(x, y, 14, "w" if dash else "g", dash=dash))
        out.append(text(x, y, name, 13, bold=True))
    for name, a in (("k1", 70), ("k2", 200), ("k3", 330)):
        x, y = pos(a)
        out.append(circle(x, y, 4, "k"))
        lx, ly = pos(a, r + 20)
        out.append(text(lx, ly, name, 12))
    out.append(text(150, 12, "hash space (a circle)", 11, italic=True, fill="#444"))
    rows = ["Each key goes clockwise to the first node:",
            "  k1 -> B,   k2 -> C,   k3 -> A",
            "",
            "Add node D (dashed) between k1 and B:",
            "  only k1 moves (B -> D).",
            "  k2 and k3 stay where they are."]
    for i, s in enumerate(rows):
        out.append(text(290, 60 + i * 20, s, 12, anchor="start"))
    return svg(540, 232, *out)


TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Caching", "Sharding", "Consistent hashing", "Replication"],
    title=("Design a Distributed Cache", "Распределённый кэш"),
    statement=(
        "Design a distributed cache: a service that keeps key-value pairs in memory on many machines. Clients can "
        "set a value, get it back and delete it. Each pair can have an expiration time. When the cache is full, it "
        "throws out the entries that were used least recently (an LRU policy).\n\n"
        "Think of Redis or Memcached. First build one machine that works, then spread it over a cluster.",
        "Спроектируйте распределённый кэш: сервис, который хранит пары ключ-значение в памяти на многих машинах. "
        "Клиент может записать значение, прочитать его и удалить. У каждой пары может быть срок жизни. Когда кэш "
        "заполнен, он выбрасывает записи, которые использовались давнее всего (политика LRU).\n\n"
        "Думайте о Redis или Memcached. Сначала сделайте одну работающую машину, потом растяните её на кластер.",
    ),
    examples="""\
Scale / Масштаб:
  1 TB of data / 1 ТБ данных
  100K requests per second at peak / 100 тыс. запросов в секунду в пике
  get and set < 10 ms / get и set < 10 мс
  high availability, eventual consistency is fine / высокая доступность, согласованность в конечном счёте""",
    clarify=[
        ("Which operations do we need? `set`, `get`, `delete`, plus an optional time to live (TTL) per key.",
         "Какие операции нужны? `set`, `get`, `delete` и необязательное время жизни (TTL) для ключа."),
        ("Which eviction policy? LRU (least recently used goes first). Others exist (LFU, FIFO), but we use LRU.",
         "Какая политика вытеснения? LRU (первым уходит тот, кем давнее всего пользовались). Есть и другие (LFU, "
         "FIFO), но мы берём LRU."),
        ("Do we need durability, transactions or complex queries? No. If a cache node restarts, the data may be "
         "gone. That is acceptable for a cache.",
         "Нужны ли надёжное сохранение, транзакции и сложные запросы? Нет. Если узел кэша перезапустится, "
         "данные могут пропасть. Для кэша это допустимо."),
        ("Consistency or availability? Availability and low latency. A replica may briefly return a slightly old "
         "value.",
         "Консистентность или доступность? Доступность и малая задержка. Реплика может ненадолго вернуть слегка "
         "устаревшее значение."),
    ],
    requirements=dict(
        functional=[
            ("Set, get and delete key-value pairs.", "Записывать, читать и удалять пары ключ-значение."),
            ("Set an expiration time (TTL) for a key.", "Задавать срок жизни (TTL) для ключа."),
            ("Evict entries by the LRU policy when the cache is full.",
             "Вытеснять записи по политике LRU, когда кэш заполнен."),
        ],
        nonfunctional=[
            ("High availability. Eventual consistency is fine.",
             "Высокая доступность. Согласованность в конечном счёте допустима."),
            ("Get and set take less than 10 ms.", "Get и set занимают меньше 10 мс."),
            ("The cluster holds 1 TB of data and serves 100K requests per second.",
             "Кластер хранит 1 ТБ данных и обслуживает 100 тыс. запросов в секунду."),
        ],
        estimates=[
            ("Throughput: if one node handles about 20K requests per second, 100K / 20K = 5 nodes. With a buffer for "
             "spikes and failures, about 8.",
             "Пропускная способность: если один узел выдерживает около 20 тыс. запросов в секунду, нужно "
             "100 тыс. / 20 тыс. = 5 узлов. С запасом на всплески и отказы - около 8."),
            ("Memory: a 32 GB machine can use about 24 GB for data. 1024 GB / 24 GB = about 43 nodes, so plan for "
             "about 50. Memory decides the size, not throughput. Rough numbers: benchmark in real life.",
             "Память: машина с 32 ГБ может отдать под данные около 24 ГБ. 1024 ГБ / 24 ГБ = около 43 узлов, "
             "поэтому закладываем около 50. Размер задаёт память, а не пропускная способность. Цифры грубые, "
             "в реальности нужно измерять."),
        ],
    ),
    api=dict(
        text=("Three operations. Keep this section short in an interview: the interesting part comes later.",
              "Три операции. На интервью этот раздел нужно пройти быстро: самое интересное дальше."),
        code="""\
POST   /{key}   { "value": "...", "ttl_seconds": 60 }   // ttl is optional
GET    /{key}   -> { "value": "..." }                    // 404 if missing or expired
DELETE /{key}""",
    ),
    data_model=dict(
        text=("On each node there are only two structures: a hash table to find a node by key, and a doubly linked "
              "list to remember the order of use.",
              "На каждом узле всего две структуры: хеш-таблица, чтобы найти запись по ключу, и двусвязный список, "
              "чтобы помнить порядок использования."),
        code="""\
Node:  key, value, expires_at (nullable), prev, next
data:  hash table   key -> Node          // O(1) lookup
list:  doubly linked list, head = most recently used, tail = least recently used""",
    ),
    solutions=[
        dict(name=("Weak: one server, a plain hash table", "Слабо: один сервер, простая хеш-таблица"),
             text=("A cache is at heart a hash table (`dict` in Python, `HashMap` in Java). `set`, `get` and "
                   "`delete` are O(1), meaning the time does not grow with the number of keys. One server wraps "
                   "this table in an API.\n\n"
                   "That meets the first requirement, but nothing else.",
                   "Кэш по сути - это хеш-таблица (`dict` в Python, `HashMap` в Java). `set`, `get` и `delete` "
                   "работают за O(1), то есть время не растёт с числом ключей. Один сервер оборачивает эту "
                   "таблицу в API.\n\n"
                   "Первое требование выполнено, остальные - нет."),
             points=[
                 ("No expiry and no eviction: memory only grows until the server crashes.",
                  "Нет ни срока жизни, ни вытеснения: память только растёт, пока сервер не упадёт."),
                 ("One machine cannot hold 1 TB, and if it dies the whole cache is gone.",
                  "Одна машина не вместит 1 ТБ, а если она упадёт, пропадёт весь кэш."),
             ]),
        dict(name=("Good: hash table + linked list for LRU, TTL and a janitor",
                   "Хорошо: хеш-таблица + список для LRU, TTL и уборщик"),
             text=("Store a Node (key, value, `expires_at`) in the hash table, and also link all nodes in a doubly "
                   "linked list ordered by recent use. On `get` or `set`, move the node to the front of the list. "
                   "When the cache is full, delete the node at the back (the least recently used) from both "
                   "structures. Every step is O(1).\n\n"
                   "Example with capacity 2: add A, add B (list: B, A), add C: it is full, so A goes (list: C, B).\n\n"
                   "TTL: a `get` that finds an expired node deletes it and returns \"not found\". But keys nobody "
                   "asks for would stay forever, so a background janitor scans for expired nodes from time to "
                   "time.",
                   "Кладём в хеш-таблицу Node (ключ, значение, `expires_at`) и одновременно связываем все узлы "
                   "двусвязным списком в порядке недавнего использования. При `get` или `set` узел переносится в "
                   "начало списка. Когда кэш полон, узел из конца (давнее всего использованный) удаляется из "
                   "обеих структур. Каждый шаг - O(1).\n\n"
                   "Пример при ёмкости 2: добавляем A, добавляем B (список: B, A), добавляем C: места нет, A "
                   "уходит (список: C, B).\n\n"
                   "TTL: `get`, который находит просроченный узел, удаляет его и отвечает \"не найдено\". Но ключи, "
                   "которые никто не просит, остались бы навсегда, поэтому фоновый уборщик время от времени "
                   "ищет просроченные узлы."),
             points=[
                 ("Why both structures? A hash table alone cannot tell which entry is oldest. A list alone is slow "
                  "to search. Together both operations are O(1).",
                  "Зачем обе структуры? Хеш-таблица одна не знает, какая запись старее. Один список медленно "
                  "ищет. Вместе обе операции O(1)."),
                 ("Still one machine: it needs a lock for threads, cannot hold 1 TB and is a single point of "
                  "failure.",
                  "Всё ещё одна машина: нужна блокировка для потоков, 1 ТБ не поместится, и это единая точка "
                  "отказа."),
             ]),
        dict(name=("Strong: ~50 nodes, consistent hashing, asynchronous replicas",
                   "Сильно: ~50 узлов, консистентное хеширование, асинхронные реплики"),
             text=("Run the single-node cache on about 50 machines. Each machine owns a part of the keys (a shard). "
                   "The client library hashes the key with consistent hashing, so it knows which node to ask and "
                   "needs no central router.\n\n"
                   "Each shard has a primary node and a few replicas (copies). A write goes to the primary, which "
                   "answers at once and sends the change to the replicas in the background (asynchronous "
                   "replication). If the primary dies, a replica takes over. Reads can go to replicas.\n\n"
                   "Hot keys (a few keys with huge traffic) get special care, shown in the deep dives.",
                   "Запускаем однопроцессный кэш на примерно 50 машинах. Каждая машина владеет частью ключей "
                   "(шардом). Клиентская библиотека хеширует ключ консистентным хешированием, поэтому знает, к "
                   "какому узлу обращаться, и центральный маршрутизатор не нужен.\n\n"
                   "У каждого шарда есть главный узел (primary) и несколько реплик (копий). Запись идёт на primary, "
                   "он отвечает сразу, а изменение отправляет репликам в фоне (асинхронная репликация). Если "
                   "primary упал, его место занимает реплика. Читать можно с реплик.\n\n"
                   "Горячие ключи (несколько ключей с огромным трафиком) требуют особой заботы, см. deep dives."),
             points=[
                 ("Availability and low latency come first, so a replica may be a bit stale. That is the agreed "
                  "trade-off.",
                  "На первом месте доступность и малая задержка, поэтому реплика может немного отставать. Это "
                  "согласованный компромисс."),
                 ("When a primary fails, writes that were not yet copied can be lost. For a cache this is "
                  "acceptable.",
                  "Если primary падает, записи, которые не успели скопироваться, могут пропасть. Для кэша это "
                  "допустимо."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we keep the cache available when nodes fail?",
                    "Как сохранить кэш доступным, когда узлы падают?"),
             text=("We keep copies of each shard on other nodes. The question is how to keep copies in sync.\n\n"
                   "Synchronous replication: the primary answers only after all replicas confirm. Copies always "
                   "agree, but writes are slow, and one slow or dead replica blocks writes. Bad for us.\n\n"
                   "Asynchronous replication: the primary answers after its own write and sends the change on. Fast "
                   "and available. The cost: replicas lag, and we need a way to promote a replica when the primary "
                   "dies. Redis does this by default.\n\n"
                   "Peer-to-peer (gossip): every node is equal and accepts writes, and nodes tell random peers "
                   "about changes. No single point of failure, but conflicts between concurrent writes need a "
                   "rule, and it is harder to build.\n\n"
                   "For our requirements, asynchronous replication is the balanced answer. Peer-to-peer is the "
                   "choice for maximum scale.",
                   "Копии каждого шарда хранятся на других узлах. Вопрос в том, как держать копии согласованными.\n\n"
                   "Синхронная репликация: primary отвечает, только когда подтвердили все реплики. Копии всегда "
                   "совпадают, но запись медленная, а одна медленная или упавшая реплика блокирует запись. Нам "
                   "не подходит.\n\n"
                   "Асинхронная репликация: primary отвечает после собственной записи и пересылает изменение "
                   "дальше. Быстро и доступно. Цена: реплики отстают, и нужен способ назначить реплику главной, "
                   "когда primary падает. Так по умолчанию работает Redis.\n\n"
                   "Peer-to-peer (gossip): все узлы равны и принимают записи, а изменения рассказывают случайным "
                   "соседям. Нет единой точки отказа, но для конфликтов одновременных записей нужно правило, и "
                   "построить это сложнее.\n\n"
                   "Для наших требований сбалансированный ответ - асинхронная репликация. Peer-to-peer - выбор "
                   "для максимального масштаба."),
             points=[
             ]),
        dict(title=("How do we split keys across nodes evenly, and add nodes without chaos?",
                    "Как равномерно разложить ключи по узлам и добавлять узлы без хаоса?"),
             text=("Sharding means splitting the data so each node holds a part. The simple way is "
                   "`hash(key) % N`. It breaks when N changes. Going from 4 to 5 nodes changes the result for about "
                   "80% of keys, so most of the cache moves and most requests become misses.\n\n"
                   "Consistent hashing fixes this. Put the nodes on a circle (the hash space). Hash each key to a "
                   "point on the circle and walk clockwise to the first node: that node owns the key. When a node "
                   "is added or removed, only the keys between it and its neighbour move, about 1/N of all keys "
                   "(20% when going from 4 to 5 nodes).\n\n"
                   "Real systems give each machine many points on the circle (virtual nodes) so the load stays "
                   "even.",
                   "Шардирование - это разделение данных так, чтобы каждый узел хранил часть. Простой способ - "
                   "`hash(key) % N`. Он ломается, когда меняется N. При переходе с 4 на 5 узлов результат "
                   "меняется примерно для 80% ключей, то есть переезжает почти весь кэш и большинство запросов "
                   "превращаются в промахи.\n\n"
                   "Консистентное хеширование это исправляет. Расставляем узлы по кругу (пространство хешей). "
                   "Ключ хешируем в точку круга и идём по часовой стрелке до первого узла: он и владеет ключом. "
                   "Когда узел добавляется или удаляется, переезжают только ключи между ним и соседом, около 1/N "
                   "всех ключей (20% при переходе с 4 на 5 узлов).\n\n"
                   "В реальных системах каждой машине дают много точек на круге (виртуальные узлы), чтобы "
                   "нагрузка оставалась равномерной."),
             points=[
                 ("The client holds the ring, so there is no central router and no extra network hop. Keep "
                  "connections open in a pool, instead of opening one per request.",
                  "Клиент хранит кольцо, поэтому нет центрального маршрутизатора и лишнего сетевого прыжка. "
                  "Держите соединения открытыми в пуле, а не открывайте новое на каждый запрос."),
             ]),
        dict(title=("What if one key is very hot?", "Что, если один ключ очень горячий?"),
             text=("A hot key is one key with huge traffic (a viral post, a flash sale item). All its requests land "
                   "on one node, however evenly the keys are split.\n\n"
                   "Hot reads. Bigger machines for everyone is wasteful. A separate cache tier for hot keys needs "
                   "monitoring and promote/demote logic. Better: copy only the hot key. Store `user:123#1`, "
                   "`user:123#2`, `user:123#3`. Consistent hashing puts them on different nodes. Readers pick a "
                   "random copy, and a write updates all copies. With 100,000 reads per second and 4 copies, each "
                   "node serves about 25,000. This is good for read-heavy keys, bad for keys that are also "
                   "written a lot.\n\n"
                   "Hot writes (a counter of video views). Write batching: the client collects updates for 50-100 "
                   "ms and sends one combined update, so 10,000 updates per second become a few. Or key "
                   "sharding: split the counter into 10 sub-keys, write to a random one (about 1,000 writes per "
                   "second each), and sum them when reading.",
                   "Горячий ключ - это ключ с огромным трафиком (вирусный пост, товар на распродаже). Все его "
                   "запросы попадают на один узел, как бы равномерно ни были разложены ключи.\n\n"
                   "Горячие чтения. Машины побольше для всех - расточительно. Отдельный слой кэша для горячих "
                   "ключей требует мониторинга и логики повышения и понижения. Лучше копировать только горячий "
                   "ключ. Храним `user:123#1`, `user:123#2`, `user:123#3`. Консистентное хеширование раскладывает "
                   "их по разным узлам. Читатели выбирают случайную копию, а запись обновляет все копии. При "
                   "100 000 чтений в секунду и 4 копиях каждый узел отдаёт около 25 000. Это хорошо для ключей, "
                   "которые в основном читают, и плохо для ключей, которые ещё и часто пишут.\n\n"
                   "Горячие записи (счётчик просмотров видео). Пакетирование записей: клиент собирает обновления "
                   "50-100 мс и отправляет одно объединённое, так что 10 000 обновлений в секунду превращаются в "
                   "несколько. Или шардирование ключа: делим счётчик на 10 подключей, пишем в случайный (около "
                   "1 000 записей в секунду на каждый), а при чтении складываем."),
             points=[
             ]),
    ],
    hints=[
        ("Which data structure gives O(1) lookup? Which one gives O(1) \"move to the front\"? Can you use both?",
         "Какая структура даёт поиск за O(1)? Какая даёт \"переместить в начало\" за O(1)? Можно ли взять обе?"),
        ("Will 1 TB fit on one machine? How many 32 GB machines do you need, and how many for 100K requests per "
         "second?",
         "Поместится ли 1 ТБ на одной машине? Сколько нужно машин по 32 ГБ и сколько для 100 тыс. запросов в "
         "секунду?"),
        ("With `hash(key) % N`, what happens to the keys when N goes from 4 to 5?",
         "Что происходит с ключами при `hash(key) % N`, когда N меняется с 4 на 5?"),
        ("One key gets 100,000 reads per second. Which node suffers, and how can you spread the load?",
         "Один ключ получает 100 000 чтений в секунду. Какой узел страдает и как распределить нагрузку?"),
    ],
    rubric=[
        ("Junior: hash table API, understands TTL and why we need to evict. Needs help with O(1) LRU.",
         "Начинающий: API на хеш-таблице, понимает TTL и зачем нужно вытеснение. Для LRU за O(1) нужна помощь."),
        ("Mid-level: hash table + doubly linked list for O(1) LRU, janitor for TTL, and the need for replication "
         "and sharding.",
         "Middle: хеш-таблица + двусвязный список для LRU за O(1), уборщик для TTL, понимает необходимость "
         "репликации и шардирования."),
        ("Senior: computes the node count (50 by memory), explains consistent hashing, compares replication types "
         "and handles hot reads and writes.",
         "Senior: считает число узлов (50 по памяти), объясняет консистентное хеширование, сравнивает виды "
         "репликации и умеет работать с горячими чтениями и записями."),
        ("Staff: rarely asked at this level. Would add virtual nodes, failure detection and operations.",
         "Staff: на этом уровне вопрос задают редко. Добавил бы виртуальные узлы, обнаружение отказов и "
         "эксплуатацию."),
    ],
    pitfalls=[
        ("Using only a hash table, or only a list, and then having O(n) LRU updates.",
         "Брать только хеш-таблицу или только список и получить LRU с обновлением за O(n)."),
        ("Sizing the cluster by throughput only, when memory (1 TB) is what decides.",
         "Считать размер кластера только по пропускной способности, когда решает память (1 ТБ)."),
        ("Sharding with `hash(key) % N` and not noticing that adding a node reshuffles most keys.",
         "Шардировать через `hash(key) % N` и не заметить, что добавление узла перемешивает почти все ключи."),
    ],
    followups=[
        ("How would you support other policies, such as LFU?",
         "Как поддержать другие политики, например LFU?"),
        ("What if we also need durability after a restart?",
         "Что, если нам нужна ещё и сохранность данных после перезапуска?"),
        ("How would you detect that a node is down and promote a replica?",
         "Как бы вы определили, что узел упал, и сделали главной реплику?"),
    ],
    figures=[
        dict(svg=lru_fig(),
             caption=("LRU in O(1): the hash table finds a node by key, and the doubly linked list keeps the order. "
                      "Touched nodes move to the front, eviction takes the tail.",
                      "LRU за O(1): хеш-таблица находит узел по ключу, а двусвязный список хранит порядок. Тронутые "
                      "узлы идут в начало, вытеснение берёт хвост."),
             after=2),
        dict(svg=arch({"c": (0, 1, "Client\n(knows the ring)", "client"),
                       "a": (1, 0, "Node A\nprimary"), "b": (1, 1, "Node B\nprimary"), "d": (1, 2, "Node C\nprimary"),
                       "ra": (2, 0, "Node A\nreplica", "cache"), "rb": (2, 1, "Node B\nreplica", "cache"),
                       "rc": (2, 2, "Node C\nreplica", "cache")},
                      [("c", "a"), ("c", "b"), ("c", "d"), ("a", "ra", "async", "dash"), ("b", "rb", "async", "dash"),
                       ("d", "rc", "async", "dash")], **G),
             caption=("The cluster (3 of about 50 shards drawn): the client picks the shard with consistent hashing, "
                      "and each primary copies changes to its replica in the background.",
                      "Кластер (нарисованы 3 из примерно 50 шардов): клиент выбирает шард консистентным "
                      "хешированием, а каждый primary в фоне копирует изменения на свою реплику."),
             after=3),
        dict(svg=ring_fig(),
             caption=("Consistent hashing: a key belongs to the first node clockwise. Adding node D moves only k1.",
                      "Консистентное хеширование: ключ принадлежит первому узлу по часовой стрелке. Добавление узла D "
                      "переносит только k1."),
             after="d2"),
        dict(svg=arch({"r": (0, 1, "Readers", "client"), "a": (1, 0, "Node A\nuser:123#1"),
                       "b": (1, 1, "Node B\nuser:123#2"), "d": (1, 2, "Node C\nuser:123#3"),
                       "w": (2, 1, "Writer", "client")},
                      [("r", "a", "1/3"), ("r", "b", "1/3"), ("r", "d", "1/3"), ("w", "a", "", "dash"),
                       ("w", "b", "update all", "dash"), ("w", "d", "", "dash")], **G),
             caption=("Hot read key with 3 copies: each reader picks one copy at random, so a node serves a third of "
                      "the reads. A write updates all copies.",
                      "Горячий ключ для чтения с 3 копиями: каждый читатель выбирает случайную копию, поэтому узел "
                      "обслуживает треть чтений. Запись обновляет все копии."),
             after="d3"),
    ],
)
