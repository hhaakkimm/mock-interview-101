"""Key technologies: Cassandra, framed as the message store of a chat app that outgrew one Postgres."""
import math
from figs import *
from sdfigs import *


def _parts():
    """Three partitions as rows of message cells, newest first."""
    rows = [("(chat 42, bucket 7)", ["905", "901", "897", "880"], "node A, B, C"),
            ("(chat 42, bucket 6)", ["790", "788", "761", "750"], "node D, E, F"),
            ("(chat 77, bucket 7)", ["903", "894", "850", "840"], "node B, C, D")]
    out = [text(2, 12, "partition key", 11, anchor="start", italic=True),
           text(190, 12, "rows, sorted by message_id DESC (clustering key)", 11, anchor="start", italic=True),
           text(468, 12, "stored on", 11, anchor="start", italic=True)]
    y = 28
    for lab, ids, nodes in rows:
        out.append(rect(2, y, 168, 34, "g"))
        out.append(text(86, y + 17, lab, 12, bold=True))
        for i, v in enumerate(ids):
            out.append(rect(190 + i * 62, y, 58, 34, "w"))
            out.append(text(190 + i * 62 + 29, y + 17, "m" + v, 12))
        out.append(text(190 + 4 * 62 + 4, y + 17, "...", 12, anchor="start"))
        out.append(text(468, y + 17, nodes, 10.5, anchor="start"))
        y += 46
    return svg(560, y, *out)


def _ring():
    """Hash ring with 6 nodes; a key lands before node A, copies on A, B, C (clockwise)."""
    cx, cy, R = 150, 130, 88
    out = [circle(cx, cy, R, "w", stroke="#666", sw=1.2, dash=True)]
    names = "ABCDEF"
    pos = {}
    for k, n in enumerate(names):
        a = math.radians(-90 + 60 * k)
        pos[n] = (cx + R * math.cos(a), cy + R * math.sin(a))
    for n, (x, y) in pos.items():
        rep = n in "ABC"
        out.append(circle(x, y, 17, "g" if rep else "w"))
        out.append(text(x, y, n, 14, bold=True))
    ka = math.radians(-120)
    kx, ky = cx + R * math.cos(ka), cy + R * math.sin(ka)
    out.append(rect(kx - 5, ky - 5, 10, 10, "k"))
    out.append(text(kx - 14, ky - 14, "key", 12, anchor="end", bold=True))
    out.append(path("M%s,%s A%s,%s 0 0 1 %s,%s" % (cx + (R - 26) * math.cos(ka), cy + (R - 26) * math.sin(ka),
                                                    R - 26, R - 26,
                                                    cx + (R - 26) * math.cos(math.radians(30)),
                                                    cy + (R - 26) * math.sin(math.radians(30))), arrow=True, sw=1.1))
    out.append(text(cx, cy - 6, "clockwise", 11, italic=True))
    notes = ["1. Hash the partition key:", "   hash(chat 42) lands here.",
             "2. Walk clockwise to the", "   first node: A is the owner.",
             "3. The next 2 nodes, B and C,", "   hold the other copies.",
             "4. Replication factor = 3,", "   so copies on A, B, C (grey)."]
    for i, s in enumerate(notes):
        out.append(text(300, 62 + i * 20, s, 12, anchor="start", mono=False))
    return svg(560, 260, *out)


def _levels():
    rows = [("Level", "Replicas that must answer (of 3)", "What you get"),
            ("ONE", "1", "fastest, may read old data"),
            ("QUORUM", "2 (a majority)", "write 2 + read 2 > 3, sees latest"),
            ("LOCAL_QUORUM", "2 in the local data center", "same, without cross-region delay"),
            ("ALL", "3", "strongest, fails if any node is down")]
    widths = [110, 190, 250]
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            out.append(rect(x, y, widths[c], 30, "g" if r == 0 else "w"))
            out.append(text(x + widths[c] / 2, y + 15, s, 11.5, bold=(r == 0)))
            x += widths[c]
        y += 30
    return svg(sum(widths) + 4, y + 2, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Cassandra", "Partition key", "Wide-column", "Tunable consistency"],
    title=("Cassandra", "Cassandra"),
    statement=(
        "You build the backend of a chat app. 10 million people use it every day and each sends about 50 "
        "messages, so there are 500 million new messages per day, and they must be kept forever. The app does two "
        "main things: save a message, and show the latest 50 messages of a chat (then let the user scroll back).\n\n"
        "One teammate says: \"One big PostgreSQL is enough.\" Another says: \"Use Cassandra.\" Decide which is "
        "better here, and explain how you would lay out the data.",
        "Вы делаете бэкенд чат-приложения. Им пользуются 10 миллионов человек в день, и каждый отправляет около "
        "50 сообщений, то есть в день появляется 500 миллионов новых сообщений, и хранить их нужно вечно. "
        "Приложение делает две главные вещи: сохраняет сообщение и показывает последние 50 сообщений чата (а "
        "потом даёт пролистать назад).\n\n"
        "Один коллега говорит: \"Хватит одного большого PostgreSQL\". Другой: \"Берём Cassandra\". Решите, что "
        "лучше здесь, и объясните, как разложить данные.",
    ),
    examples="""\
Scale / Масштаб:
  10M daily users x 50 messages = 500M messages per day / 10 млн пользователей x 50 сообщений = 500 млн сообщений в день
  peak ~20,000 writes per second / пик ~20 000 записей в секунду
  message ~200 bytes, kept forever / сообщение ~200 байт, хранится вечно
  read the last 50 messages of a chat, < 20 ms / прочитать последние 50 сообщений чата, < 20 мс""",
    clarify=[
        ("What do users read? Almost always the newest 50 messages of one chat, then older pages. No search "
         "and no joins in this database.",
         "Что читают пользователи? Почти всегда 50 самых новых сообщений одного чата, потом более старые "
         "страницы. Поиска и join-ов в этой базе не нужно."),
        ("Is it a problem if a message appears on another device a moment late? No. But a message must "
         "never be lost, and sending must work even when a server is down.",
         "Страшно ли, если сообщение появится на другом устройстве с небольшой задержкой? Нет. Но сообщение "
         "нельзя терять, а отправка должна работать, даже когда сервер упал."),
        ("Are messages edited or deleted? Rarely. The data is mostly append-only.",
         "Сообщения редактируют или удаляют? Редко. Данные в основном только добавляются."),
        ("How big can one chat get? Most chats are tiny, but a public channel can reach 10,000 messages a day.",
         "Насколько большим бывает один чат? Большинство чатов крошечные, но публичный канал может набирать "
         "10 000 сообщений в день."),
    ],
    requirements=dict(
        functional=[
            ("Save a message into a chat.", "Сохранить сообщение в чат."),
            ("Read the latest N messages of a chat and page back to older ones.",
             "Прочитать последние N сообщений чата и листать назад к старым."),
            ("Delete a message (rare).", "Удалить сообщение (редко)."),
        ],
        nonfunctional=[
            ("About 20,000 writes per second at peak, reads are served in under 20 ms.",
             "Около 20 000 записей в секунду в пике, чтение быстрее 20 мс."),
            ("Highly available: survive the loss of a node or a whole availability zone.",
             "Высокая доступность: переживаем потерю узла и даже целой зоны доступности."),
            ("Eventual consistency is fine, losing data is not.",
             "Согласованность в конечном счёте допустима, потеря данных - нет."),
            ("Grows without limit, so it must scale by adding machines.",
             "Растёт без ограничений, поэтому должна масштабироваться добавлением машин."),
        ],
        estimates=[
            ("Writes: 500M per day / 86,400 s is about 5,800 per second on average. Peaks are 3-4 times higher, "
             "so about 20,000 per second.",
             "Записи: 500 млн в день / 86 400 с - примерно 5 800 в секунду в среднем. Пики в 3-4 раза выше, "
             "то есть около 20 000 в секунду."),
            ("Storage: 500M x 200 bytes = 100 GB per day, about 36 TB per year. With 3 copies that is about "
             "110 TB per year.",
             "Хранилище: 500 млн x 200 байт = 100 ГБ в день, около 36 ТБ в год. С тремя копиями это около "
             "110 ТБ в год."),
            ("Nodes: if one node holds about 2 TB, we add roughly 55 nodes per year of growth. That is normal "
             "for Cassandra and impossible for one Postgres machine.",
             "Узлы: если один узел хранит около 2 ТБ, то каждый год роста добавляет примерно 55 узлов. Для "
             "Cassandra это нормально, а для одной машины с Postgres невозможно."),
        ],
    ),
    data_model=dict(
        text=("In Cassandra we design the table around the query, not around the entities. Our query is "
              "\"latest messages of a chat\", so the chat is the partition key (it decides which nodes store "
              "the row) and the message id is the clustering key (it decides the sort order inside the "
              "partition). We add a `bucket` to the partition key, a number that stands for a 10-day period, "
              "so that no partition grows forever.",
              "В Cassandra таблицу проектируют под запрос, а не под сущности. Наш запрос - \"последние сообщения "
              "чата\", поэтому чат - это ключ партиции (он решает, на каких узлах лежит строка), а id "
              "сообщения - ключ кластеризации (он задаёт порядок внутри партиции). В ключ партиции добавляем "
              "`bucket` - число, обозначающее период в 10 дней, чтобы ни одна партиция не росла бесконечно."),
        code="""\
CREATE TABLE messages (
  chat_id    bigint,
  bucket     int,       -- days since a fixed date / 10
  message_id bigint,    -- time-sortable unique id (Snowflake-style)
  author_id  bigint,
  content    text,
  PRIMARY KEY ((chat_id, bucket), message_id)
) WITH CLUSTERING ORDER BY (message_id DESC);

-- latest 50 messages of a chat
SELECT * FROM messages WHERE chat_id = 42 AND bucket = 7 LIMIT 50;""",
    ),
    solutions=[
        dict(name=("Weak: one big PostgreSQL", "Слабо: один большой PostgreSQL"),
             text=("A single `messages` table with an index on `(chat_id, id)`. It is familiar and it works "
                   "well for the first months. Postgres is a great default, and for a small app it is the right "
                   "answer.\n\n"
                   "At our scale it breaks. 20,000 inserts per second with an index to maintain is at the limit "
                   "of one machine, and 36 TB of new data per year will fill any single disk.",
                   "Одна таблица `messages` с индексом по `(chat_id, id)`. Это привычно и первые месяцы "
                   "работает хорошо. Postgres - отличный выбор по умолчанию, и для маленького приложения это "
                   "верный ответ.\n\n"
                   "В нашем масштабе схема ломается. 20 000 вставок в секунду с поддержкой индекса - это предел "
                   "одной машины, а 36 ТБ новых данных в год заполнят любой одиночный диск."),
             points=[
                 ("To go beyond one machine you must shard by hand: choose shards, route queries, move data "
                  "when you add servers, build failover. Cassandra does all of this itself.",
                  "Чтобы выйти за одну машину, придётся шардировать вручную: выбрать шарды, маршрутизировать "
                  "запросы, переносить данные при добавлении серверов, строить failover. Cassandra делает всё это "
                  "сама."),
                 ("A primary with replicas has one writer. If it fails, writes stop until a failover finishes, "
                  "which hurts availability.",
                  "У основной базы с репликами один писатель. Если он упал, запись стоит, пока не закончится "
                  "failover, а это бьёт по доступности."),
             ]),
        dict(name=("Workable: Cassandra, partition by chat only",
                   "Рабочий вариант: Cassandra, партиция только по чату"),
             text=("Use Cassandra with `PRIMARY KEY (chat_id, message_id)`. All messages of one chat are in one "
                   "partition, sorted newest first, so \"latest 50\" reads one partition on one node. Writes are "
                   "spread across the cluster by chat, and adding nodes adds capacity.\n\n"
                   "The tool is right but the key is not. A partition only ever grows. A busy channel with 10,000 "
                   "messages a day reaches gigabytes in a year.",
                   "Берём Cassandra с `PRIMARY KEY (chat_id, message_id)`. Все сообщения одного чата лежат в "
                   "одной партиции, отсортированные от новых к старым, поэтому \"последние 50\" - это чтение "
                   "одной партиции на одном узле. Записи распределяются по кластеру по чатам, а новые узлы "
                   "добавляют ёмкость.\n\n"
                   "Инструмент верный, а ключ нет. Партиция только растёт. Оживлённый канал с 10 000 сообщений "
                   "в день за год дорастёт до гигабайтов."),
             points=[
                 ("Huge partitions are slow to read, slow to compact and make one node a hot spot. A rough "
                  "rule: keep a partition under about 100 MB.",
                  "Огромные партиции медленно читаются, медленно уплотняются и превращают один узел в горячую "
                  "точку. Грубое правило: держите партицию меньше примерно 100 МБ."),
                 ("A partition that can grow without limit is the classic Cassandra design mistake.",
                  "Партиция, которая может расти без предела, - классическая ошибка проектирования в Cassandra."),
             ]),
        dict(name=("Strong: bucketed partitions, 3 copies, QUORUM",
                   "Сильно: партиции с bucket, 3 копии, QUORUM"),
             text=("Put `(chat_id, bucket)` into the partition key, as in the table above. A bucket is 10 days of "
                   "one chat, so even a busy channel stays near 20 MB per partition (10,000 x 200 bytes x 10 "
                   "days). Quiet chats just have a few small partitions.\n\n"
                   "To read the latest 50, query the current bucket. If it returns fewer than 50 rows, query the "
                   "previous bucket too.\n\n"
                   "Set the replication factor to 3 (three copies of every row on three nodes) across "
                   "availability zones, and use `LOCAL_QUORUM` for reads and writes. Messages carry a unique "
                   "time-sortable id, so a retried write overwrites the same row and creates no duplicate.",
                   "Кладём `(chat_id, bucket)` в ключ партиции, как в таблице выше. Bucket - это 10 дней одного "
                   "чата, поэтому даже оживлённый канал остаётся около 20 МБ на партицию (10 000 x 200 байт x "
                   "10 дней). У тихих чатов просто несколько маленьких партиций.\n\n"
                   "Чтобы прочитать последние 50, запрашиваем текущий bucket. Если вернулось меньше 50 строк, "
                   "запрашиваем ещё и предыдущий.\n\n"
                   "Ставим фактор репликации 3 (три копии каждой строки на трёх узлах) по зонам доступности и "
                   "используем `LOCAL_QUORUM` для чтения и записи. У сообщений уникальный id, отсортированный по "
                   "времени, поэтому повторная запись перезапишет ту же строку и дубликата не создаст."),
             points=[
                 ("Reads touch one partition (sometimes two), so they stay fast and never scatter across the "
                  "cluster.",
                  "Чтение трогает одну партицию (иногда две), поэтому остаётся быстрым и не разлетается по "
                  "кластеру."),
                 ("Trade-off: no joins, no ad hoc queries. Anything else (search by text, unread counts) needs "
                  "its own table or another system.",
                  "Компромисс: нет join-ов и произвольных запросов. Всё остальное (поиск по тексту, счётчики "
                  "непрочитанного) требует отдельной таблицы или другой системы."),
             ]),
    ],
    deep_dives=[
        dict(title=("How does Cassandra spread and copy data?",
                    "Как Cassandra раскладывает и копирует данные?"),
             text=("Cassandra uses consistent hashing. Imagine a circle (a ring) of numbers. Every node owns "
                   "some points on it. To store a row, Cassandra hashes the partition key to a number and walks "
                   "clockwise to the first node. That node is the owner, and the next nodes on the ring hold "
                   "the other copies (the replication factor decides how many).\n\n"
                   "Why a ring and not `hash % number_of_nodes`? With the modulo, adding one node changes the "
                   "answer for almost every key and nearly all data must move. With the ring, a new node takes "
                   "over only a slice from its neighbour.\n\n"
                   "Each physical machine owns many small points on the ring (vnodes), so the load is even and "
                   "stronger machines can take more. Any node can receive a request and act as its "
                   "coordinator: it finds the right replicas and forwards the work. There is no master, so no "
                   "single point of failure.",
                   "Cassandra использует консистентное хеширование. Представьте круг (кольцо) из чисел. Каждый "
                   "узел владеет несколькими точками на нём. Чтобы сохранить строку, Cassandra хеширует ключ "
                   "партиции в число и идёт по часовой стрелке до первого узла. Он становится владельцем, а "
                   "следующие узлы на кольце хранят остальные копии (сколько их, решает фактор репликации).\n\n"
                   "Почему кольцо, а не `hash % число_узлов`? С остатком от деления добавление одного узла "
                   "меняет ответ почти для каждого ключа, и переезжают почти все данные. С кольцом новый узел "
                   "забирает только кусок у соседа.\n\n"
                   "Каждая физическая машина владеет множеством мелких точек на кольце (vnodes), поэтому "
                   "нагрузка ровная, а более мощные машины могут взять больше. Любой узел может принять запрос "
                   "и стать его координатором: он находит нужные реплики и передаёт им работу. Мастера нет, "
                   "значит нет единой точки отказа."),
             points=[
                 ("Nodes learn about each other with gossip: every second they swap news about who is alive.",
                  "Узлы узнают друг о друге через gossip: раз в секунду они обмениваются новостями о том, кто "
                  "жив."),
                 ("`NetworkTopologyStrategy` puts copies in different racks and data centers, so one outage "
                  "does not remove all of them.",
                  "`NetworkTopologyStrategy` раскладывает копии по разным стойкам и дата-центрам, чтобы одна "
                  "авария не забрала их все."),
             ]),
        dict(title=("Why are writes so fast, and what does a read cost?",
                    "Почему запись такая быстрая и чего стоит чтение?"),
             text=("Cassandra never updates a file in place. A write does two cheap things: append a line to the "
                   "commit log (a file on disk, so nothing is lost if the node crashes), and put the row into "
                   "the memtable (a sorted structure in memory). Done, the client gets an answer. When the "
                   "memtable is full it is flushed to disk as an SSTable, an immutable sorted file.\n\n"
                   "A read must look in the memtable and then in several SSTables, newest first. A bloom filter "
                   "(a tiny in-memory structure that says \"this key is definitely not in this file\") lets it "
                   "skip most files.\n\n"
                   "A delete does not remove data: it writes a tombstone, a marker that says \"deleted\". A "
                   "background job called compaction merges SSTables and finally drops old versions and "
                   "tombstones.",
                   "Cassandra никогда не меняет файл на месте. Запись делает две дешёвые вещи: дописывает строку "
                   "в commit log (файл на диске, поэтому при падении узла ничего не теряется) и кладёт строку в "
                   "memtable (отсортированную структуру в памяти). Всё, клиент получает ответ. Когда memtable "
                   "заполняется, её сбрасывают на диск как SSTable - неизменяемый отсортированный файл.\n\n"
                   "Чтение должно заглянуть в memtable, а потом в несколько SSTable, от новых к старым. Фильтр "
                   "Блума (крошечная структура в памяти, которая говорит \"этого ключа в файле точно нет\") "
                   "позволяет пропустить большинство файлов.\n\n"
                   "Удаление не стирает данные: оно записывает tombstone - метку \"удалено\". Фоновая задача "
                   "compaction сливает SSTable и в итоге выбрасывает старые версии и tombstone."),
             points=[
                 ("Cassandra trades read speed for write speed. This design (an LSM tree) is why it takes "
                  "high write rates.",
                  "Cassandra меняет скорость чтения на скорость записи. Эта схема (LSM-дерево) и позволяет "
                  "выдерживать высокий поток записей."),
                 ("Many tombstones slow reads down. Do not use Cassandra as a queue, where you write and delete "
                  "all the time.",
                  "Много tombstone замедляют чтение. Не используйте Cassandra как очередь, где постоянно "
                  "пишут и удаляют."),
             ]),
        dict(title=("How do we choose consistency?", "Как выбрать уровень согласованности?"),
             text=("With 3 copies, every read and write can say how many replicas must answer. This is called "
                   "tunable consistency. `ONE` waits for 1 replica: fast, but a read may hit an old copy. "
                   "`QUORUM` waits for a majority, 2 of 3.\n\n"
                   "The rule: if writes wait for W replicas, reads wait for R, and `W + R > 3`, every read "
                   "overlaps with the latest write on at least one replica. With `QUORUM` for both, 2 + 2 > 3, "
                   "so a read always sees the newest message. One node can be down and everything still works.\n\n"
                   "Cassandra has no transactions across rows or tables and no joins. It is built for "
                   "availability and scale, not for strict consistency. If a replica was down during a write, "
                   "the coordinator keeps a hint and replays it later (hinted handoff), and reads can repair "
                   "stale copies (read repair).",
                   "При 3 копиях каждое чтение и каждая запись могут указать, сколько реплик должны ответить. "
                   "Это называется настраиваемой согласованностью. `ONE` ждёт 1 реплику: быстро, но чтение "
                   "может попасть на старую копию. `QUORUM` ждёт большинство, то есть 2 из 3.\n\n"
                   "Правило: если запись ждёт W реплик, чтение ждёт R, и `W + R > 3`, то каждое чтение "
                   "пересекается с последней записью хотя бы на одной реплике. С `QUORUM` и там и там 2 + 2 > 3, "
                   "поэтому чтение всегда видит самое новое сообщение. Один узел может лежать, и всё продолжит "
                   "работать.\n\n"
                   "В Cassandra нет транзакций между строками и таблицами и нет join-ов. Она создана для "
                   "доступности и масштаба, а не для строгой согласованности. Если реплика лежала во время "
                   "записи, координатор хранит подсказку и позже доставляет её (hinted handoff), а чтения могут "
                   "чинить устаревшие копии (read repair)."),
             points=[
                 ("For chat, `LOCAL_QUORUM` is a good default. For a view that may be a bit stale, `ONE` is "
                  "faster and cheaper.",
                  "Для чата хороший вариант по умолчанию - `LOCAL_QUORUM`. Для данных, которые могут чуть "
                  "устареть, `ONE` быстрее и дешевле."),
                 ("For money or stock counts you need strict consistency and transactions, so choose another "
                  "database.",
                  "Для денег и остатков на складе нужны строгая согласованность и транзакции, поэтому выбирайте "
                  "другую базу."),
             ]),
    ],
    hints=[
        ("Calculate writes per second and storage per year. Does one machine, and one primary, survive that?",
         "Посчитайте записи в секунду и объём хранилища в год. Выдержит ли это одна машина и один primary?"),
        ("What is the one query the app runs all the time? Build the table around it.",
         "Какой один запрос приложение выполняет постоянно? Постройте таблицу вокруг него."),
        ("What happens to a partition keyed only by chat id when a chat lives for three years?",
         "Что происходит с партицией, ключом которой служит только id чата, когда чат живёт три года?"),
        ("With 3 copies, how many must answer a write and a read so that a read always sees the last write?",
         "При 3 копиях, сколько из них должны ответить на запись и на чтение, чтобы чтение всегда видело "
         "последнюю запись?"),
    ],
    rubric=[
        ("Junior: knows Cassandra scales out and picks a partition key. Does not just say \"it is faster\".",
         "Начинающий: знает, что Cassandra масштабируется вширь, и выбирает ключ партиции. Не ограничивается "
         "словами \"она быстрее\"."),
        ("Mid-level: designs the table from the query, uses a clustering key for ordering, explains "
         "replication factor 3 and QUORUM.",
         "Middle: проектирует таблицу от запроса, использует ключ кластеризации для порядка, объясняет "
         "фактор репликации 3 и QUORUM."),
        ("Senior: spots the unbounded partition and adds a bucket, explains the ring, LSM write path, "
         "tombstones and why there are no joins.",
         "Senior: замечает неограниченную партицию и добавляет bucket, объясняет кольцо, путь записи в "
         "LSM, tombstone и почему нет join-ов."),
        ("Staff: multi-region replication, hot partitions and bucket sizing, denormalized tables for other "
         "queries, and a clear case for choosing something else.",
         "Staff: репликация между регионами, горячие партиции и размер bucket, денормализованные таблицы для "
         "других запросов и чёткие аргументы за выбор другой базы."),
    ],
    pitfalls=[
        ("When NOT to use it: you need joins, transactions, ad hoc queries or strict consistency (payments, "
         "inventory). Or the data fits on one Postgres machine.",
         "Когда НЕ использовать: нужны join-ы, транзакции, произвольные запросы или строгая согласованность "
         "(платежи, остатки). Или данные помещаются на одну машину с Postgres."),
        ("Modeling like a relational database: normalized tables, then filtering on non-key columns. In "
         "Cassandra, you design one table per query and copy data (denormalize).",
         "Моделировать как в реляционной базе: нормализованные таблицы, а потом фильтрация по неключевым "
         "колонкам. В Cassandra делают по таблице на запрос и копируют данные (денормализуют)."),
        ("A partition that grows forever, or a hot partition that takes all the traffic (one celebrity, one "
         "giant channel).",
         "Партиция, растущая вечно, или горячая партиция, принимающая весь трафик (одна знаменитость, один "
         "гигантский канал)."),
        ("Using it as a queue or deleting a lot: tombstones pile up and reads get slow.",
         "Использовать как очередь или много удалять: tombstone накапливаются, и чтение замедляется."),
    ],
    followups=[
        ("How would you support search inside messages? (Hint: Cassandra does not do it well.)",
         "Как поддержать поиск по сообщениям? (Подсказка: Cassandra делает это плохо.)"),
        ("A public channel gets 1 million messages a day. What do you change in the table?",
         "Публичный канал получает 1 миллион сообщений в день. Что вы поменяете в таблице?"),
        ("How would you keep the chat working if a whole region goes down?",
         "Как сохранить работу чата, если целиком падает регион?"),
    ],
    figures=[
        dict(svg=_parts(),
             caption=("Bucketed design: each (chat, bucket) is one partition. Rows inside it are sorted newest "
                      "first, and each partition is stored on 3 nodes.",
                      "Дизайн с bucket: каждая пара (чат, bucket) - одна партиция. Строки внутри отсортированы "
                      "от новых к старым, и каждая партиция лежит на 3 узлах."),
             after=3),
        dict(svg=_ring(),
             caption=("The hash ring: the key lands next to node A, so A owns it and the next two nodes clockwise "
                      "hold the other copies.",
                      "Кольцо хеширования: ключ попадает рядом с узлом A, значит A его владелец, а два следующих "
                      "по часовой стрелке узла хранят остальные копии."),
             after="d1"),
        dict(svg=arch({"c": (0, 0.5, "Write", "client"), "l": (1.4, 0, "Commit log\n(file, append)"),
                       "m": (1.4, 1, "Memtable\n(memory, sorted)", "cache"),
                       "s": (2.8, 1, "SSTables\n(immutable files)", "db")},
                      [("c", "l", "1. append"), ("c", "m", "2. insert"), ("m", "s", "3. flush\nwhen full")],
                      cw=150, rh=80, bh=52),
             caption=("The write path: append to the commit log, update the memtable, flush to an SSTable "
                      "later. No file is rewritten.",
                      "Путь записи: дописать в commit log, обновить memtable, позже сбросить в SSTable. Ни один "
                      "файл не переписывается."),
             after="d2"),
        dict(svg=_levels(),
             caption=("Consistency levels with 3 copies. `QUORUM` on reads and writes gives 2 + 2 > 3.",
                      "Уровни согласованности при 3 копиях. `QUORUM` на чтении и записи даёт 2 + 2 > 3."),
             after="d3"),
    ],
)
