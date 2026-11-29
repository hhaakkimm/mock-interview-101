"""Key technologies: ZooKeeper, framed as coordination for a chat app that outgrew one server."""
from figs import *
from sdfigs import *


def _znode_tree():
    """ZNode tree of the chat app: grey dashed = ephemeral, white = persistent."""
    out = []

    def box(cx, cy, w, name, sub, eph=False):
        out.append(rect(cx - w / 2, cy - 21, w, 42, "g" if eph else "w", rx=3, dash=eph))
        out.append(text(cx, cy - 7, name, 11, bold=True))
        out.append(text(cx, cy + 8, sub, 10))

    root, mid, low = (280, 24), 88, 152
    kids = {"/servers": 110, "/config": 290, "/leader": 460}
    for name, x in kids.items():
        out.append(line(root[0], root[1] + 21, x, mid - 21))
    low_nodes = [("server1", "10.0.0.1:8080", 55, 110, True), ("server2", "10.0.0.2:8080", 160, 110, True),
                 ("max_msg_size", "1024", 290, 290, False),
                 ("node-001", "server 1", 405, 460, True), ("node-002", "server 2", 515, 460, True)]
    for name, sub, x, parent, eph in low_nodes:
        out.append(line(parent, mid + 21, x, low - 21))
    box(root[0], root[1], 110, "/chat-app", "persistent")
    for name, x in kids.items():
        box(x, mid, 90, name, "persistent")
    for name, sub, x, parent, eph in low_nodes:
        box(x, low, 96 if len(name) > 9 else 90, name, sub, eph)
    out.append(rect(4, 198, 16, 12, "g", dash=True))
    out.append(text(26, 204, "ephemeral (vanishes with its session)", 10, anchor="start"))
    out.append(rect(240, 198, 16, 12, "w"))
    out.append(text(262, 204, "persistent (stays until deleted)", 10, anchor="start"))
    return svg(560, 218, *out)


TOPIC = dict(
    level="Hard",
    group="Key technologies",
    topics=["ZooKeeper", "Coordination", "Leader election", "Quorum"],
    title=("ZooKeeper", "ZooKeeper"),
    statement=(
        "Your chat app outgrew one server. Now 50 chat servers hold 5 million open connections (about 100,000 "
        "each), and the app sends about 100,000 messages per second. When Alice, connected to server 1, writes to "
        "Bob, connected to server 37, server 1 must know where Bob is.\n\n"
        "You also need to notice quickly when a server dies, elect exactly one server to send the daily digest, and "
        "change a feature flag on all servers without a restart. A teammate says: \"Let's use ZooKeeper.\" Explain "
        "what ZooKeeper gives you, how to use it without overloading it, and when you would not use it.",
        "Ваш чат перерос один сервер. Теперь 50 чат-серверов держат 5 млн открытых соединений (около 100 000 на "
        "сервер), а приложение отправляет около 100 000 сообщений в секунду. Когда Alice, подключённая к серверу "
        "1, пишет Bob, подключённому к серверу 37, серверу 1 нужно знать, где Bob.\n\n"
        "Ещё нужно быстро замечать, что сервер умер, выбрать ровно один сервер для ежедневной рассылки и менять "
        "флаг функции на всех серверах без перезапуска. Коллега говорит: \"Давайте возьмём ZooKeeper\". Объясните, "
        "что даёт ZooKeeper, как использовать его, не перегружая, и когда вы бы его не брали.",
    ),
    examples="""\
Scale / Масштаб:
  50 chat servers, 5M open connections / 50 чат-серверов, 5 млн соединений
  ~100,000 messages per second / ~100 000 сообщений в секунду
  dead server noticed in ~10 s / умерший сервер замечаем за ~10 с
  config change reaches all servers in seconds / смена конфига доходит до всех за секунды""",
    clarify=[
        ("What exactly needs coordination? Four things: find the server of a user, know which servers are alive, "
         "pick one leader for the digest job, and push config changes live.",
         "Что именно нужно координировать? Четыре вещи: найти сервер пользователя, знать, какие серверы живы, "
         "выбрать одного лидера для рассылки и менять конфиг на лету."),
        ("How fast must a dead server be noticed? Within about 10-15 seconds.",
         "Как быстро нужно заметить умерший сервер? Примерно за 10-15 секунд."),
        ("Do users move between servers? Yes, all the time (reconnects, deploys). 5 million users changing servers "
         "is a lot of changes.",
         "Перемещаются ли пользователи между серверами? Да, постоянно (переподключения, выкладки). 5 млн "
         "пользователей, меняющих сервер, - это много изменений."),
        ("Can views be slightly stale? A few seconds, yes. But never two leaders at the same time.",
         "Можно ли слегка устаревшее представление? Несколько секунд - да. Но никогда не два лидера одновременно."),
    ],
    requirements=dict(
        functional=[
            ("Find the chat server that holds a given user.",
             "Находить чат-сервер, на котором сидит пользователь."),
            ("Servers join and leave on their own. Dead servers disappear from the list automatically.",
             "Серверы сами входят и выходят. Умершие серверы автоматически пропадают из списка."),
            ("Elect exactly one leader for the daily digest, and a new one if it dies.",
             "Выбрать ровно одного лидера для ежедневной рассылки и нового, если он умрёт."),
            ("Change a config value once and have all servers see it within seconds.",
             "Изменить значение конфига один раз и чтобы все серверы увидели его за секунды."),
        ],
        nonfunctional=[
            ("The coordination service survives the failure of a minority of its own nodes.",
             "Сервис координации переживает отказ меньшинства собственных узлов."),
            ("Never two leaders (no split brain), even during network problems.",
             "Никогда два лидера (нет split brain), даже при проблемах сети."),
            ("No polling storms: servers do not ask again and again.",
             "Никаких бурь опросов: серверы не спрашивают снова и снова."),
        ],
        estimates=[
            ("Lookups: 100,000 messages per second. If each message asked the coordination service where Bob is, "
             "that would be 100,000 reads per second. ZooKeeper is built for small data and mostly reads, not for "
             "this.",
             "Запросы: 100 000 сообщений в секунду. Если каждое сообщение спрашивало бы у сервиса координации, "
             "где Bob, это было бы 100 000 чтений в секунду. ZooKeeper создан для небольших данных и в основном "
             "чтения, а не для этого."),
            ("Size: one entry per user is 5,000,000 entries kept in memory. One entry per server is 50. Think "
             "about which one belongs in a coordination service.",
             "Размер: по записи на пользователя - это 5 000 000 записей в памяти. По записи на сервер - 50. "
             "Подумайте, что из этого место в сервисе координации."),
            ("Ensemble: 5 ZooKeeper servers, a majority is 3, so 2 can fail. Session timeout 10 s means a dead "
             "chat server is noticed in about 10 s.",
             "Ансамбль: 5 серверов ZooKeeper, большинство - это 3, поэтому могут упасть 2. Таймаут сессии 10 с "
             "значит, что умерший чат-сервер замечают примерно за 10 с."),
        ],
    ),
    solutions=[
        dict(name=("Weak: a database table and servers that tell each other",
                   "Слабо: таблица в базе и серверы, которые сообщают друг другу"),
             text=("Keep a table `user_id -> server_id` in a database, and have every message look up the receiver. "
                   "Servers check each other with heartbeats (a heartbeat is a small \"I am alive\" message sent "
                   "again and again). Or skip the database and let servers broadcast changes to everyone.",
                   "Держим в базе таблицу `user_id -> server_id`, и каждое сообщение ищет получателя. Серверы "
                   "проверяют друг друга по heartbeat (heartbeat - маленькое сообщение \"я жив\", которое "
                   "отправляют снова и снова). Или обходимся без базы: серверы рассылают изменения всем."),
             points=[
                 ("The database is a single point of failure and takes 100,000 lookups per second. A cache fixes "
                  "load but goes stale: Bob moved to server 3, server 1 still sends to server 37, the message is "
                  "lost.",
                  "База - единая точка отказа и получает 100 000 запросов в секунду. Кэш снимает нагрузку, но "
                  "устаревает: Bob перешёл на сервер 3, сервер 1 всё ещё шлёт на сервер 37, сообщение потеряно."),
                 ("Nobody cleans up after a crash: a dead server cannot announce its death. Heartbeats give "
                  "split views (A thinks B is dead, C still talks to B), and a full mesh of broadcasts needs "
                  "50 x 49 / 2 = 1,225 connections.",
                  "После сбоя никто не наводит порядок: умерший сервер не может объявить о смерти. Heartbeat "
                  "даёт разные картины мира (A считает B мёртвым, а C с B общается), а полная сетка рассылок "
                  "требует 50 x 49 / 2 = 1 225 соединений."),
             ]),
        dict(name=("Workable but misused: ZooKeeper for everything",
                   "Рабочее, но неверное: ZooKeeper для всего"),
             text=("Use ZooKeeper as the shared source of truth. Every server creates a node for itself. Every user "
                   "connection creates a node `/users/bob = server37`. When a server crashes, ZooKeeper deletes "
                   "its nodes by itself. Every message reads `/users/bob`.",
                   "Используем ZooKeeper как общий источник правды. Каждый сервер создаёт узел для себя. Каждое "
                   "подключение пользователя создаёт узел `/users/bob = server37`. Когда сервер падает, ZooKeeper "
                   "сам удаляет его узлы. Каждое сообщение читает `/users/bob`."),
             points=[
                 ("The logic is right: one consistent view, automatic cleanup, no full mesh of connections.",
                  "Логика верная: одна согласованная картина, автоматическая очистка, нет полной сетки "
                  "соединений."),
                 ("But 5 million nodes live in ZooKeeper's memory, and every connect or disconnect is a write that "
                  "goes through one leader and needs a majority. 100,000 reads per second is far from its sweet "
                  "spot.",
                  "Но 5 млн узлов живут в памяти ZooKeeper, а каждое подключение или отключение - это запись через "
                  "одного лидера, которой нужно большинство. 100 000 чтений в секунду - далеко от его "
                  "комфортной зоны."),
             ]),
        dict(name=("Strong: ZooKeeper only for small, slow data, with a local copy",
                   "Сильно: ZooKeeper только для небольших медленных данных, с локальной копией"),
             text=("ZooKeeper holds only what is small and changes rarely: the live servers (50 ephemeral nodes), "
                   "the config (persistent nodes) and the leader (sequential ephemeral nodes). Users are not stored "
                   "there. Instead, every component computes the server of a user with consistent hashing: "
                   "`server_for(bob) = hash(bob)` over the list of live servers. Alice's server and the gateway use "
                   "the same function and the same list, so they agree without asking anybody.\n\n"
                   "Each chat server and the gateway read the server list once, keep a local copy and set a watch "
                   "(a request to be told when it changes). When a server joins or dies, ZooKeeper notifies them "
                   "and they update the copy. Messages never touch ZooKeeper.",
                   "ZooKeeper хранит только то, что мало и редко меняется: живые серверы (50 эфемерных узлов), "
                   "конфиг (постоянные узлы) и лидера (последовательные эфемерные узлы). Пользователей там нет. "
                   "Вместо этого каждый компонент вычисляет сервер пользователя через консистентное хеширование: "
                   "`server_for(bob) = hash(bob)` по списку живых серверов. Сервер Alice и шлюз используют ту же "
                   "функцию и тот же список, поэтому договариваются, никого не спрашивая.\n\n"
                   "Каждый чат-сервер и шлюз читают список серверов один раз, держат локальную копию и ставят "
                   "watch (просьбу сообщить, когда он изменится). Когда сервер входит или умирает, ZooKeeper "
                   "уведомляет их, и они обновляют копию. Сообщения ZooKeeper не трогают."),
             points=[
                 ("ZooKeeper sees a handful of writes per day (deploys, crashes) and 50 nodes. Tiny load, big "
                  "safety.",
                  "ZooKeeper видит горсть записей в день (выкладки, сбои) и 50 узлов. Крошечная нагрузка, большая "
                  "надёжность."),
                 ("A crash: the session times out after about 10 s, the ephemeral node vanishes, watchers fire "
                  "and everyone recomputes. Users of the dead server reconnect. Messages to it fail during the "
                  "10 s window, so retry.",
                  "Сбой: сессия истекает примерно через 10 с, эфемерный узел исчезает, срабатывают watch, все "
                  "пересчитывают. Пользователи умершего сервера переподключаются. В течение этих 10 с сообщения "
                  "ему не доходят, поэтому повторяйте отправку."),
             ]),
    ],
    deep_dives=[
        dict(title=("What does ZooKeeper give us? ZNodes, sessions and watches",
                    "Что даёт ZooKeeper? ZNode, сессии и watch"),
             text=("ZooKeeper looks like a tiny file system: a tree of paths, and every node of the tree is called a "
                   "znode. A znode holds a few bytes of data (limit 1 MB, usually far less). It is for small "
                   "coordination data, not for files. There are three kinds.\n\n"
                   "- Persistent: stays until someone deletes it. Use it for config: `/chat-app/config/max_msg_size`"
                   " = `1024`.\n"
                   "- Ephemeral: deleted automatically when the session of its creator ends. A session is a "
                   "client's connection. The client sends heartbeats, and if none arrive within the timeout (say "
                   "10 s), ZooKeeper declares the client dead. Use it for \"I am alive\": "
                   "`/chat-app/servers/server2`.\n"
                   "- Sequential: ZooKeeper adds a growing number to the name, such as `node-0000000001`, "
                   "`node-0000000002`. Use it for ordering, locks and election.\n\n"
                   "A watch means \"tell me once when this znode or its children change\". Servers keep a local "
                   "copy and refresh it when a watch fires, instead of polling.",
                   "ZooKeeper похож на крошечную файловую систему: дерево путей, и каждый узел дерева называется "
                   "znode. В znode лежит несколько байт данных (лимит 1 МБ, обычно намного меньше). Он нужен для "
                   "небольших данных координации, а не для файлов. Есть три вида.\n\n"
                   "- Persistent (постоянный): живёт, пока его не удалят. Подходит для конфига: "
                   "`/chat-app/config/max_msg_size` = `1024`.\n"
                   "- Ephemeral (эфемерный): удаляется автоматически, когда заканчивается сессия его создателя. "
                   "Сессия - это соединение клиента. Клиент шлёт heartbeat, и если они не приходят в течение "
                   "таймаута (скажем, 10 с), ZooKeeper объявляет клиента мёртвым. Подходит для \"я жив\": "
                   "`/chat-app/servers/server2`.\n"
                   "- Sequential (последовательный): ZooKeeper добавляет к имени растущее число, например "
                   "`node-0000000001`, `node-0000000002`. Подходит для порядка, блокировок и выборов.\n\n"
                   "Watch значит \"сообщи один раз, когда этот znode или его дети изменятся\". Серверы держат "
                   "локальную копию и обновляют её, когда срабатывает watch, вместо опроса."),
             points=[
                 ("A watch fires once. After it fires, read the new value and set the watch again. Changes can "
                  "happen in between, so always re-read.",
                  "Watch срабатывает один раз. После срабатывания прочитайте новое значение и поставьте watch "
                  "заново. Изменения могут произойти в промежутке, поэтому всегда перечитывайте."),
                 ("Session timeout is a trade-off: too short and a network hiccup kills healthy servers, too long "
                  "and real failures are noticed late.",
                  "Таймаут сессии - компромисс: слишком короткий убивает здоровые серверы при сетевом сбое, "
                  "слишком длинный замечает настоящие отказы поздно."),
             ]),
        dict(title=("How does ZooKeeper itself stay correct? Ensemble and quorum",
                    "Как сам ZooKeeper остаётся корректным? Ансамбль и кворум"),
             text=("ZooKeeper runs as an ensemble of 3, 5 or 7 servers. One is the leader and the others are "
                   "followers. All writes go to the leader. It sends the change to the followers, and the write "
                   "succeeds when a majority (a quorum) has saved it to disk. The protocol is called ZAB "
                   "(ZooKeeper Atomic Broadcast) and is close to Raft and Paxos. Reads are answered by any "
                   "server from memory. That is fast, but a follower can be slightly behind. Call `sync` before a "
                   "read if you need the freshest value.\n\n"
                   "Why odd sizes? With 5 servers a majority is 3, so 2 can fail. With 4 servers a majority is "
                   "also 3, so only 1 can fail. The fourth server buys nothing.",
                   "ZooKeeper работает как ансамбль из 3, 5 или 7 серверов. Один - лидер, остальные - "
                   "последователи. Все записи идут к лидеру. Он рассылает изменение последователям, и запись "
                   "считается успешной, когда большинство (кворум) сохранило её на диск. Протокол называется ZAB "
                   "(ZooKeeper Atomic Broadcast) и близок к Raft и Paxos. Чтения обслуживает любой сервер из "
                   "памяти. Это быстро, но последователь может немного отставать. Если нужно самое свежее "
                   "значение, вызовите `sync` перед чтением.\n\n"
                   "Почему нечётный размер? У 5 серверов большинство - 3, поэтому могут упасть 2. У 4 серверов "
                   "большинство тоже 3, поэтому может упасть только 1. Четвёртый сервер ничего не даёт."),
             points=[
                 ("Network split: only the side with a majority keeps accepting writes. The small side stops. "
                  "Stopped is better than two sides that disagree (split brain).",
                  "Разрыв сети: записи принимает только сторона с большинством. Маленькая сторона останавливается. "
                  "Остановка лучше, чем две стороны, которые не согласны друг с другом (split brain)."),
                 ("If the leader dies, followers elect a new one (the one with the most complete log). Writes "
                  "pause for a few seconds.",
                  "Если лидер умер, последователи выбирают нового (с самым полным журналом). Записи "
                  "приостанавливаются на несколько секунд."),
             ]),
        dict(title=("Leader election and locks, and the limits",
                    "Выбор лидера, блокировки и ограничения"),
             text=("Election recipe: every server creates a sequential ephemeral node under `/leader`. The lowest "
                   "number is the leader. Every other server watches only the node just before its own. If the "
                   "leader crashes, its node vanishes, the next server is notified and becomes the leader. Watching "
                   "only the predecessor avoids a herd: if all 50 servers watched the leader, all 50 would be "
                   "woken at once.\n\n"
                   "A lock is the same recipe: the lowest number holds the lock, deleting your node releases it, and "
                   "a crash releases it by itself.\n\n"
                   "Limits. All data sits in memory, writes go through one leader, and popular znodes with many "
                   "watchers become hot. It is also hard to run (JVM settings, a dedicated disk for the "
                   "transaction log). Kafka dropped ZooKeeper for its own built-in KRaft, and new systems often "
                   "pick etcd (used by Kubernetes), Consul or a cloud service.",
                   "Рецепт выбора: каждый сервер создаёт последовательный эфемерный узел в `/leader`. Наименьший "
                   "номер - лидер. Каждый остальной сервер следит только за узлом прямо перед своим. Если лидер "
                   "упал, его узел исчезает, следующий сервер получает уведомление и становится лидером. Слежка "
                   "только за предшественником избегает стада: если бы все 50 серверов следили за лидером, "
                   "разбудились бы все 50.\n\n"
                   "Блокировка - тот же рецепт: наименьший номер держит блокировку, удаление своего узла её "
                   "отпускает, а сбой отпускает её сам.\n\n"
                   "Ограничения. Все данные в памяти, записи идут через одного лидера, а популярные znode с "
                   "множеством watch становятся горячими. Его ещё и трудно эксплуатировать (настройки JVM, "
                   "отдельный диск под журнал транзакций). Kafka отказалась от ZooKeeper в пользу собственного "
                   "встроенного KRaft, а новые системы часто берут etcd (его использует Kubernetes), Consul или "
                   "облачный сервис."),
             points=[
                 ("ZooKeeper locks are safe and release themselves, but they are not for hundreds of lock "
                  "operations per second. Use a Redis lock for fast, short locks (seat holds). Use ZooKeeper "
                  "when correctness matters more than speed or locks live for hours.",
                  "Блокировки ZooKeeper надёжны и сами освобождаются, но не рассчитаны на сотни операций в "
                  "секунду. Для быстрых коротких блокировок (удержание места) берите Redis. ZooKeeper - когда "
                  "корректность важнее скорости или блокировки живут часами."),
                 ("A stalled leader (a long garbage-collection pause) may lose its session but still think it is "
                  "the leader. Protect the shared resource with a fencing token: the znode sequence number, which "
                  "the resource checks and which only grows.",
                  "Зависший лидер (долгая пауза сборщика мусора) может потерять сессию, но всё ещё считать себя "
                  "лидером. Защитите общий ресурс fencing token: порядковым номером znode, который ресурс "
                  "проверяет и который только растёт."),
             ]),
    ],
    hints=[
        ("If every message asked for Bob's location, how many lookups per second is that? Could Bob's server be "
         "computed without a lookup?",
         "Если бы каждое сообщение спрашивало, где Bob, сколько это запросов в секунду? Можно ли вычислить сервер "
         "Bob без запроса?"),
        ("A server crashes at night and cannot announce it. Who notices, and what should happen to its entries?",
         "Сервер падает ночью и не может об этом объявить. Кто заметит и что должно произойти с его записями?"),
        ("Two parts of the network disagree about who is alive. What rule prevents two leaders?",
         "Две части сети по-разному считают, кто жив. Какое правило не даёт появиться двум лидерам?"),
        ("How many failures does a 5-node coordination service survive? Why is 4 no better than 3?",
         "Сколько отказов переживает сервис координации из 5 узлов? Почему 4 не лучше, чем 3?"),
    ],
    rubric=[
        ("Junior: names the problems (find the server, detect a crash, shared config), proposes a registry with "
         "heartbeats, and sees that one database is a single point of failure.",
         "Начинающий: называет проблемы (найти сервер, заметить сбой, общий конфиг), предлагает реестр с heartbeat "
         "и видит, что одна база - единая точка отказа."),
        ("Mid-level: explains ephemeral znodes, watches with a local cache, and an ensemble with a quorum.",
         "Middle: объясняет эфемерные znode, watch с локальным кэшем и ансамбль с кворумом."),
        ("Senior: keeps ZooKeeper small (servers, not users), uses consistent hashing, leader election with "
         "sequential nodes, and discusses session timeouts and split brain.",
         "Senior: держит ZooKeeper маленьким (серверы, а не пользователи), использует консистентное хеширование, "
         "выбор лидера через последовательные узлы, обсуждает таймауты сессий и split brain."),
        ("Staff: argues when NOT to use it (etcd, Consul, cloud services, KRaft), covers hot znodes, fencing "
         "tokens, Redis vs ZooKeeper locks and operating cost.",
         "Staff: аргументирует, когда его НЕ брать (etcd, Consul, облако, KRaft), разбирает горячие znode, "
         "fencing token, Redis против ZooKeeper для блокировок и стоимость эксплуатации."),
    ],
    pitfalls=[
        ("Storing per-user or bulk data in ZooKeeper. It is for small, slow coordination data, and everything "
         "sits in memory.",
         "Хранить в ZooKeeper данные по пользователям или большие объёмы. Он для небольших медленных данных "
         "координации, и всё лежит в памяти."),
        ("Reading ZooKeeper on every request instead of keeping a local copy refreshed by watches.",
         "Читать ZooKeeper на каждый запрос вместо локальной копии, которую обновляют watch."),
        ("Taking ZooKeeper when you do not need it: static config (use files or cloud parameter stores), "
         "high-frequency locks (use Redis), big data (use a database).",
         "Брать ZooKeeper, когда он не нужен: статичный конфиг (файлы или облачные хранилища параметров), "
         "частые блокировки (Redis), большие данные (база)."),
        ("Forgetting that a watch fires once, using an even-sized ensemble, or picking a session timeout "
         "without thinking about false deaths.",
         "Забыть, что watch срабатывает один раз, брать ансамбль чётного размера или выбирать таймаут сессии, не "
         "думая о ложных смертях."),
    ],
    followups=[
        ("A leader freezes for 20 seconds, wakes up and still thinks it is the leader. How do you stop it from "
         "doing harm?",
         "Лидер замирает на 20 секунд, просыпается и всё ещё считает себя лидером. Как не дать ему навредить?"),
        ("In a distributed message queue, what would you store in ZooKeeper, and what would you keep out of it?",
         "Что бы вы хранили в ZooKeeper в распределённой очереди сообщений, а что туда не клали бы?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 1, "Client", "client"), "g": (1, 1, "Gateway"),
                       "s1": (2, 0, "Chat\nserver 1", "worker"), "s2": (2, 1, "Chat\nserver 2", "worker"),
                       "s3": (2, 2, "Chat\nserver 3", "worker"),
                       "z1": (3.2, 0, "ZK 1\n(leader)"), "z2": (3.2, 1, "ZK 2\n(follower)"),
                       "z3": (3.2, 2, "ZK 3\n(follower)")},
                      [("c", "g"), ("g", "s1", "hash"), ("g", "s2"), ("g", "s3"),
                       ("s1", "z1", "register\n+ watch", "both"), ("s2", "z2", "", "both"),
                       ("s3", "z3", "", "both")],
                      groups=[(3.2, 0, 1, 3, "")]),
             caption=("The strong design: chat servers register in ZooKeeper and watch it. The gateway picks a "
                      "server by hashing the user id over the live list. Messages never go to ZooKeeper.",
                      "Сильный вариант: чат-серверы регистрируются в ZooKeeper и следят за ним. Шлюз выбирает "
                      "сервер хешированием id пользователя по списку живых. Сообщения в ZooKeeper не ходят."),
             after=3),
        dict(svg=_znode_tree(),
             caption=("The znode tree of the chat app. Servers are ephemeral (they vanish when a server dies), "
                      "config is persistent, leader nodes are sequential and ephemeral.",
                      "Дерево znode чата. Серверы эфемерные (исчезают, когда сервер умирает), конфиг "
                      "постоянный, узлы лидера последовательные и эфемерные."),
             after="d1"),
        dict(svg=sequence(["Chat server", "Leader", "Follower A", "Follower B"],
                          [(0, 1, "create /users/bob"), (1, 2, "propose"), (1, 3, "propose"),
                           (2, 1, "ack: saved", "dash"), (1, 0, "OK (2 of 3 saved)", "dash"),
                           (3, 1, "ack (late)", "dash")]),
             caption=("A write goes through the leader. It answers as soon as a majority (2 of 3 nodes: itself and "
                      "one follower) has saved the change. The slower follower catches up.",
                      "Запись идёт через лидера. Он отвечает, как только большинство (2 из 3 узлов: он сам и один "
                      "последователь) сохранило изменение. Медленный последователь догоняет."),
             after="d2"),
        dict(svg=arch({"a": (0, 0, "node-01\nserver 1\nLEADER", "cache"), "b": (1.3, 0, "node-02\nserver 2"),
                       "c": (2.6, 0, "node-03\nserver 3")},
                      [("b", "a", "watches", "dash"), ("c", "b", "watches", "dash")], bh=54),
             caption=("Leader election: the lowest sequence number leads, and each server watches only the node "
                      "before its own. If server 1 dies, server 2 is notified and becomes the leader. (Real names "
                      "look like `node-0000000001`.)",
                      "Выбор лидера: лидирует наименьший номер, а каждый сервер следит только за узлом перед "
                      "своим. Если сервер 1 умрёт, сервер 2 получит уведомление и станет лидером. (Настоящие имена "
                      "выглядят как `node-0000000001`.)"),
             after="d3"),
    ],
)
