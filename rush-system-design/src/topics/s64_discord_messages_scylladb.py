"""In the wild: How Discord stores trillions of messages (source: devplus 25-in-the-wild/01-discord-messages-scylladb)."""
from figs import *
from sdfigs import *


def grid_table(rows, widths, ch=28, hl=()):
    """Plain table with per-column widths; rows[0] is the header; hl = row indexes to shade."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, cell in enumerate(row):
            out.append(rect(x, y, widths[c], ch, "g" if (r == 0 or r in hl) else "w"))
            out.append(text(x + widths[c] / 2, y + ch / 2, cell, 11, bold=(r == 0)))
            x += widths[c]
        y += ch
    return svg(sum(widths) + 4, len(rows) * ch + 4, *out)


TOPIC = dict(
    level="Medium",
    group="In the wild",
    topics=["Discord", "Cassandra / ScyllaDB", "Hot partitions", "Request coalescing", "Consistent hashing"],
    title=("How Discord Stores Trillions of Messages", "Как Discord хранит триллионы сообщений"),
    statement=(
        "You work on Discord, a chat app. People talk in channels (chat rooms inside a server). Every message ever "
        "sent is stored, and users can scroll back through years of history.\n\n"
        "Your message store has outgrown its database. It holds trillions of messages on 177 nodes. Writes are fine, "
        "but reads are slow and unstable: one popular channel can slow down unrelated channels, and the cluster "
        "needs constant manual care. Redesign the message storage so reads are fast and the cluster is easy to run.\n\n"
        "This is a real case. The solutions below follow what Discord did, from the first design to the final one.",
        "Вы работаете в Discord, это мессенджер. Люди общаются в каналах (чатах внутри сервера). Каждое когда-либо "
        "отправленное сообщение хранится, и пользователь может листать историю на годы назад.\n\n"
        "Хранилище сообщений переросло свою базу данных. В нём триллионы сообщений на 177 узлах. Запись работает "
        "нормально, а чтение медленное и нестабильное: один популярный канал тормозит чужие каналы, и кластер "
        "приходится постоянно обслуживать руками. Перепроектируйте хранилище так, чтобы чтение было быстрым, а "
        "кластером было легко управлять.\n\n"
        "Это реальный случай. Решения ниже повторяют то, что сделал Discord: от первого дизайна до итогового.",
    ),
    examples="""\
Scale / Масштаб (from the real case / из реального случая):
  trillions of messages, 177 Cassandra nodes / триллионы сообщений, 177 узлов Cassandra
  read p99 40-125 ms, unstable / p99 чтения 40-125 мс, нестабильно
  goal: steady p99 and fewer nodes / цель: стабильный p99 и меньше узлов""",
    clarify=[
        ("What do we store? Chat messages: channel id, message id, author, text. Edits, attachments and search are "
         "out of scope.",
         "Что храним? Сообщения чата: id канала, id сообщения, автор, текст. Правки, вложения и поиск - за рамками "
         "задачи."),
        ("What are the main queries? Read the newest messages of a channel, scroll back to older ones, and fetch one "
         "message (for example when someone jumps to a reply).",
         "Какие основные запросы? Прочитать самые новые сообщения канала, прокрутить к старым и достать одно "
         "сообщение (например, когда кто-то переходит к ответу)."),
        ("Reads or writes, which dominate? Writes are many, but reads are the problem: they pile up on a few popular "
         "channels, and most of them want the newest messages.",
         "Чего больше, чтений или записей? Записей много, но проблема в чтении: оно скапливается на нескольких "
         "популярных каналах, и почти все читают самые новые сообщения."),
        ("Can a read return slightly old data? Better not. A message that was just sent must show up for everyone "
         "right away. This matters later when we compare caching with other ideas.",
         "Может ли чтение вернуть чуть устаревшие данные? Лучше нет. Только что отправленное сообщение должно сразу "
         "появиться у всех. Это важно дальше, когда мы будем сравнивать кэш с другими идеями."),
    ],
    requirements=dict(
        functional=[
            ("Store a new message in a channel.", "Сохранить новое сообщение в канале."),
            ("Read a channel's messages, newest first, page by page, and go back in history.",
             "Читать сообщения канала от новых к старым, страница за страницей, и уходить в историю."),
            ("Fetch one message by its id.", "Получить одно сообщение по id."),
        ],
        nonfunctional=[
            ("Reads have a low and steady p99 latency (p99 = the time that 99 out of 100 requests beat).",
             "У чтения низкий и стабильный p99 (p99 - время, быстрее которого отвечают 99 запросов из 100)."),
            ("One popular channel must not slow down unrelated channels.",
             "Один популярный канал не должен замедлять чужие каналы."),
        ],
        estimates=[
            ("Our assumption: 2 trillion messages x about 200 bytes is 400 TB. With 3 copies it is about 1.2 PB. "
             "No single machine holds that, so we need a distributed database.",
             "Наше допущение: 2 трлн сообщений x около 200 байт - это 400 ТБ. С тремя копиями около 1,2 ПБ. Ни одна "
             "машина столько не вместит, поэтому нужна распределённая база."),
        ],
    ),
    api=dict(
        text=("Three calls cover the product. `message_id` is a number that grows with time (a snowflake id), so "
              "sorting by it means sorting by time.",
              "Продукт закрывают три запроса. `message_id` - число, которое растёт со временем (snowflake id), "
              "поэтому сортировка по нему - это сортировка по времени."),
        code="""\
POST /channels/{channel_id}/messages          { "content": "hello" }
GET  /channels/{channel_id}/messages?before={message_id}&limit=50
GET  /channels/{channel_id}/messages/{message_id}""",
    ),
    data_model=dict(
        text=("The real Discord table (Cassandra query language). `channel_id` plus `bucket` is the partition key: it "
              "decides which nodes store the row. `message_id` is the clustering key: it sorts rows inside one "
              "partition, newest first. A bucket is a window of time, so a partition never grows forever.",
              "Реальная таблица Discord (язык запросов Cassandra). `channel_id` вместе с `bucket` - ключ партиции: он "
              "определяет, какие узлы хранят строку. `message_id` - ключ кластеризации: он сортирует строки внутри "
              "партиции, новые первыми. Bucket - окно времени, поэтому партиция не растёт бесконечно."),
        code="""\
CREATE TABLE messages (
  channel_id bigint,
  bucket     int,          -- time window / окно времени
  message_id bigint,
  author_id  bigint,
  content    text,
  PRIMARY KEY ((channel_id, bucket), message_id)
) WITH CLUSTERING ORDER BY (message_id DESC);""",
    ),
    solutions=[
        dict(name=("Weak: one partition per channel", "Слабо: одна партиция на канал"),
             text=("Generic first idea, not what Discord did. Use a wide-column database such as Cassandra (it spreads "
                   "rows over many nodes by the partition key). Make `channel_id` the partition key and `message_id` "
                   "the sort key. One channel's history sits in one place, already sorted. Reading the newest page is "
                   "one cheap lookup.\n\n"
                   "It is simple, but a partition only ever grows.",
                   "Общая первая идея, так Discord не делал. Берём базу широких колонок вроде Cassandra (она "
                   "раскладывает строки по узлам по ключу партиции). Ключ партиции - `channel_id`, ключ сортировки - "
                   "`message_id`. История канала лежит в одном месте и уже отсортирована. Чтение свежей страницы - "
                   "один дешёвый запрос.\n\n"
                   "Просто, но партиция только растёт."),
             points=[
                 ("A busy channel collects millions of messages in one partition. It becomes huge, slow to read "
                  "and slow to repair or move between nodes.",
                  "Оживлённый канал копит миллионы сообщений в одной партиции. Она становится огромной, медленно "
                  "читается и медленно чинится или переезжает между узлами."),
             ]),
        dict(name=("Good: channel plus time bucket on Cassandra (Discord, 2017-2022)",
                   "Хорошо: канал плюс окно времени в Cassandra (Discord, 2017-2022)"),
             text=("This is what Discord really ran. Split each channel into time buckets, for example one bucket per "
                   "10 days (our example size). The partition key is `(channel_id, bucket)`. Now no partition grows "
                   "without limit, and writes spread well. Each partition is stored on 3 replicas.\n\n"
                   "The schema was good. By early 2022 the cluster had 177 nodes, and the pain came from elsewhere.",
                   "Именно это Discord и запустил. Каждый канал режем на окна времени, например одно окно на 10 "
                   "дней (размер для примера). Ключ партиции - `(channel_id, bucket)`. Теперь ни одна партиция не "
                   "растёт без предела, а запись хорошо распределяется. Каждая партиция лежит на 3 репликах.\n\n"
                   "Схема была хорошей. К началу 2022 года в кластере было 177 узлов, а боль пришла с другой "
                   "стороны."),
             points=[
                 ("Hot partitions. Most live reads want a channel's newest bucket, and channels differ hugely in "
                  "popularity. A busy channel sends thousands of reads to one partition, so to the same 3 nodes.",
                  "Горячие партиции. Почти все живые чтения хотят самое новое окно канала, а каналы очень "
                  "различаются по популярности. Оживлённый канал шлёт тысячи чтений в одну партицию, то есть на те "
                  "же 3 узла."),
                 ("Neighbours suffer. Those nodes also store thousands of quiet channels. Discord read and wrote at "
                  "quorum (a query waits for 2 of the 3 replicas), so one overloaded node slows every query that "
                  "needs it.",
                  "Страдают соседи. На этих узлах лежат ещё тысячи тихих каналов. Discord читал и писал с кворумом "
                  "(запрос ждёт 2 из 3 реплик), поэтому один перегруженный узел тормозит все запросы, которым он "
                  "нужен."),
                 ("Compaction debt and JVM pauses made the cluster fragile and costly to run (see deep dive 3).",
                  "Долг по компактации и паузы JVM делали кластер хрупким и дорогим в обслуживании (см. deep dive 3)."),
             ]),
        dict(name=("Strong: ScyllaDB plus Rust data services with request coalescing (Discord's fix)",
                   "Сильно: ScyllaDB и Rust-сервисы данных с объединением запросов (решение Discord)"),
             text=("Discord saw two different problems and fixed each one on its own.\n\n"
                   "1) Replace Cassandra with ScyllaDB. It is a rewrite in C++ with the same data model and query "
                   "language, so the schema stays. No JVM means no garbage-collection pauses, and its design makes "
                   "each read cheaper and repairs faster.\n\n"
                   "2) Put a fleet of data services (written in Rust) between the API and the database. Requests for "
                   "the same channel go to the same service instance, and identical reads that overlap in time are "
                   "merged into one database query.\n\n"
                   "A faster database makes each read cheaper. The data services make fewer reads happen at all.",
                   "Discord увидел две разные проблемы и решил каждую отдельно.\n\n"
                   "1) Заменить Cassandra на ScyllaDB. Это переписанная на C++ база с той же моделью данных и "
                   "языком запросов, поэтому схема остаётся. Нет JVM - нет пауз сборщика мусора, а устройство базы "
                   "делает каждое чтение дешевле и ремонт быстрее.\n\n"
                   "2) Поставить между API и базой парк сервисов данных (написаны на Rust). Запросы по одному "
                   "каналу идут на один и тот же экземпляр сервиса, а одинаковые чтения, которые пересеклись по "
                   "времени, склеиваются в один запрос к базе.\n\n"
                   "Быстрая база делает каждое чтение дешевле. Сервисы данных делают так, чтобы чтений было меньше."),
             points=[
                 ("Result from the source: 72 nodes instead of 177, and p99 reads dropped from 40-125 ms to a "
                  "steady 15 ms.",
                  "Результат из источника: 72 узла вместо 177, а p99 чтения упал с 40-125 мс до стабильных 15 мс."),
                 ("The data services shipped first, while Cassandra was still the main store. They already cut "
                  "hot-partition incidents and bought time to finish the ScyllaDB migration.",
                  "Сервисы данных выкатили первыми, когда основным хранилищем ещё была Cassandra. Они уже снизили "
                  "число инцидентов с горячими партициями и дали время закончить переезд на ScyllaDB."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why channel plus bucket, and why hot partitions stay",
                    "Почему канал плюс окно времени и почему горячие партиции остаются"),
             text=("Two goals pull in different directions. Writes want data spread over many partitions. The main "
                   "read (one channel, in order) wants a channel's recent messages together, in one place.\n\n"
                   "The bucket is the compromise. Inside one bucket the messages of a channel stay together and "
                   "sorted, so the newest page is one lookup. Across buckets the data spreads over the cluster and "
                   "no partition is unbounded.\n\n"
                   "But the partition is hot because the data is popular, not because we picked too few buckets. "
                   "More splitting could spread the load, but it would make the main query (read a channel in "
                   "order) more complicated. So the real fix is to reduce how many reads arrive.",
                   "Две цели тянут в разные стороны. Записи нужно, чтобы данные были разбросаны по многим "
                   "партициям. Главному чтению (один канал по порядку) нужно, чтобы свежие сообщения канала лежали "
                   "вместе в одном месте.\n\n"
                   "Bucket - компромисс. Внутри одного окна сообщения канала лежат вместе и отсортированы, поэтому "
                   "свежая страница - один запрос. Между окнами данные расходятся по кластеру, и ни одна партиция "
                   "не безгранична.\n\n"
                   "Но партиция горячая, потому что данные популярны, а не потому, что мы взяли мало окон. Если "
                   "резать ещё мельче, нагрузка разойдётся, но главный запрос (читать канал по порядку) "
                   "усложнится. Поэтому настоящее решение - уменьшить число приходящих чтений."),
             points=[
                 ("Real Discord detail: the newest bucket gets most live reads. Older buckets are mostly cold.",
                  "Деталь из реального Discord: самое новое окно получает почти все живые чтения. Старые окна в "
                  "основном холодные."),
             ]),
        dict(title=("Request coalescing and consistent hashing", "Объединение запросов и консистентное хеширование"),
             text=("Picture an @everyone announcement. Thousands of members open the channel at almost the same "
                   "moment. Without coalescing, each request asks the database for the same message.\n\n"
                   "With coalescing, the first request starts the database query. Any identical request that "
                   "arrives while that query is still running joins it instead of starting a new one. When the "
                   "row comes back, the service sends it to everyone who waits.\n\n"
                   "It only works if identical requests meet in one process. So Discord uses consistent hashing "
                   "with `channel_id` as the routing key: requests for one channel always go to the same "
                   "instance, even when instances are added or removed.\n\n"
                   "Why not a plain cache? A cache also serves requests that come after the first query ended, "
                   "but it brings expiry and invalidation. Coalescing never serves an old result. It only lets "
                   "overlapping requests share work that is already running. Discord gave up some hit rate for "
                   "much simpler consistency.",
                   "Представьте объявление @everyone. Тысячи участников открывают канал почти одновременно. Без "
                   "объединения каждый запрос просит у базы одно и то же сообщение.\n\n"
                   "С объединением первый запрос запускает запрос к базе. Любой такой же запрос, который пришёл, "
                   "пока тот ещё выполняется, присоединяется к нему, а не запускает новый. Когда строка вернулась, "
                   "сервис отдаёт её всем ожидающим.\n\n"
                   "Это работает, только если одинаковые запросы встречаются в одном процессе. Поэтому Discord "
                   "использует консистентное хеширование с `channel_id` как ключом маршрутизации: запросы по одному "
                   "каналу всегда идут на один экземпляр, даже когда экземпляры добавляют или убирают.\n\n"
                   "Почему не обычный кэш? Кэш отвечает и тем, кто пришёл после окончания первого запроса, но "
                   "приносит устаревание и инвалидацию. Объединение никогда не отдаёт старый результат. Оно лишь "
                   "даёт пересёкшимся запросам разделить уже идущую работу. Discord отдал часть hit rate ради "
                   "намного более простой согласованности."),
             points=[
                 ("Trade-off: one more service to run, and one more network hop on every read.",
                  "Компромисс: ещё один сервис в эксплуатации и ещё один сетевой переход на каждом чтении."),
             ]),
        dict(title=("Why leave Cassandra: compaction and the JVM", "Зачем уходить с Cassandra: компактация и JVM"),
             text=("Cassandra makes writes cheap. A new message goes to a commit log and to an in-memory table "
                   "(memtable). When it fills, it is flushed to disk as an immutable file (SSTable). Files are never "
                   "changed in place, so one row can sit in several files, and a read must check them all.\n\n"
                   "A background job called compaction merges files so reads stay fast. Discord's cluster kept "
                   "falling behind on it. More files made reads slower, slow reads used the CPU that compaction "
                   "needed, and the backlog grew. Running compaction harder does not help, because it competes "
                   "with live traffic.\n\n"
                   "Engineers did the 'gossip dance': pull a node out, let it compact, bring it back, repeat for the next one. Cassandra also runs on the JVM, and its "
                   "garbage collector pauses the program from time to time. These pauses were latency spikes, and "
                   "the worst forced reboots.\n\n"
                   "ScyllaDB keeps the data model but is written in C++, so there is no GC. It also runs one "
                   "shard per CPU core: each core serves its own slice of data, which uses machines better and "
                   "speeds up repairs.",
                   "Cassandra делает запись дешёвой. Новое сообщение попадает в журнал фиксации (commit log) и в "
                   "таблицу в памяти (memtable). Когда она заполняется, её сбрасывают на диск как неизменяемый "
                   "файл (SSTable). Файлы никогда не правят на месте, поэтому одна строка может лежать в нескольких "
                   "файлах, и чтение должно проверить все.\n\n"
                   "Фоновая задача, компактация, сливает файлы, чтобы чтение оставалось быстрым. Кластер Discord "
                   "постоянно от неё отставал. Больше файлов - чтение медленнее, медленное чтение съедает CPU, "
                   "нужный компактации, и долг растёт. Запускать компактацию сильнее бесполезно, ведь она "
                   "конкурирует с живым трафиком.\n\n"
                   "Инженеры делали 'gossip dance': выводили узел из работы, давали ему сделать компактацию, "
                   "возвращали, ждали, пока он догонит, и повторяли со следующим. Кроме того, Cassandra работает на "
                   "JVM, а её сборщик мусора время от времени приостанавливает программу. Эти паузы были скачками "
                   "задержки, а худшие заставляли перезагружать узлы.\n\n"
                   "ScyllaDB сохраняет модель данных, но написана на C++, поэтому GC нет. К тому же она работает "
                   "по схеме один шард на ядро CPU: каждое ядро обслуживает свой кусок данных, что лучше "
                   "использует машины и ускоряет ремонт."),
             points=[
                 ("Because the query language and schema are the same, the move is a migration of data, not a "
                  "rewrite of the app.",
                  "Язык запросов и схема те же, поэтому переезд - это миграция данных, а не переписывание "
                  "приложения."),
             ]),
    ],
    hints=[
        ("Why does the partition key include a time bucket? What happens to a busy channel without it?",
         "Зачем в ключ партиции добавлено окно времени? Что будет с оживлённым каналом без него?"),
        ("Would more buckets fix a hot partition? Ask whether the data is big or just popular.",
         "Помогут ли ещё более мелкие окна от горячей партиции? Спросите себя: данные большие или просто "
         "популярные?"),
        ("Thousands of users ask for the same message at the same second. How many database reads do you really "
         "need?",
         "Тысячи пользователей просят одно сообщение в одну секунду. Сколько чтений из базы на самом деле нужно?"),
        ("For identical requests to meet in one place, how do you choose the server for a request?",
         "Чтобы одинаковые запросы встретились в одном месте, как выбирать сервер для запроса?"),
    ],
    rubric=[
        ("Junior: picks a partitioned database, sorts messages by id, and understands that one partition for a whole "
         "channel gets too big.",
         "Начинающий: выбирает партиционированную базу, сортирует сообщения по id и понимает, что одна партиция "
         "на весь канал станет слишком большой."),
        ("Mid-level: designs `(channel_id, bucket)` with `message_id` clustering and explains why reads of a "
         "popular channel still overload 3 replicas.",
         "Middle: проектирует `(channel_id, bucket)` с кластеризацией по `message_id` и объясняет, почему чтения "
         "популярного канала всё равно перегружают 3 реплики."),
        ("Senior: separates the two problems (slow database vs too many reads) and proposes both a database change "
         "and a read-reduction layer, with request coalescing.",
         "Senior: разделяет две проблемы (медленная база и слишком много чтений) и предлагает и смену базы, и "
         "слой, уменьшающий чтение, с объединением запросов."),
        ("Staff: compares coalescing with caching, routes by `channel_id` with consistent hashing, and plans a "
         "safe migration where the data services ship first.",
         "Staff: сравнивает объединение с кэшем, маршрутизирует по `channel_id` консистентным хешированием и "
         "планирует безопасную миграцию, где сервисы данных выкатываются первыми."),
    ],
    pitfalls=[
        ("Thinking a faster database fixes hot partitions. It makes each read cheaper but cannot stop the reads "
         "from arriving.",
         "Думать, что быстрая база лечит горячие партиции. Она делает каждое чтение дешевле, но не мешает "
         "чтениям приходить."),
        ("Adding a cache without saying how it is invalidated. A new message must not be hidden by old cached "
         "data.",
         "Добавить кэш и не сказать, как он инвалидируется. Новое сообщение не должно прятаться за старыми "
         "данными в кэше."),
        ("Coalescing without routing: if identical requests land on different servers, they never meet.",
         "Объединять запросы без маршрутизации: если одинаковые запросы попадают на разные серверы, они не "
         "встретятся."),
        ("Letting a partition grow forever (no bucket), or running compaction harder when it is already behind.",
         "Дать партиции расти вечно (без окна) или запускать компактацию сильнее, когда она и так отстаёт."),
    ],
    followups=[
        ("What if the coalescing data service crashes in the middle of a query? What do the waiting callers "
         "get?",
         "Что если сервис данных падает посреди запроса? Что получают ждущие вызовы?"),
        ("How would you move trillions of messages to a new database while the app keeps running?",
         "Как переехать с триллионами сообщений на новую базу, пока приложение продолжает работать?"),
    ],
    figures=[
        dict(svg=grid_table([("Partition key", "Rows inside (message_id, newest first)", "Stored on"),
                             ("(channel 42, bucket 3)", "9071   9068   9060   ...", "3 replicas"),
                             ("(channel 42, bucket 2)", "8800   8795   8790   ...", "3 other replicas"),
                             ("(channel 77, bucket 3)", "9066   9059   9051   ...", "3 other replicas")],
                            [150, 220, 120], hl=(1,)),
             caption=("Discord's layout: one channel is cut into time buckets. The newest bucket (shaded) gets most "
                      "of the reads.",
                      "Схема Discord: канал порезан на окна времени. Самое новое окно (серое) получает большую часть "
                      "чтений."),
             after="d1"),
        dict(svg=arch({"hot": (0, 0, "Thousands of\nreaders of one\nchannel", "client"),
                       "q": (0, 2, "Reader of a\nquiet channel", "client"),
                       "r1": (2, 0, "Replica 1"), "r2": (2, 1, "Replica 2"), "r3": (2, 2, "Replica 3")},
                      [("hot", "r1", "same\npartition"), ("hot", "r2"), ("q", "r3", "needs this\nnode too", "dash")]),
             caption=("Why a hot partition hurts neighbours: the overloaded replicas also hold quiet channels, and "
                      "quorum reads must wait for them.",
                      "Почему горячая партиция вредит соседям: перегруженные реплики хранят и тихие каналы, а "
                      "чтения с кворумом вынуждены их ждать."),
             after=2),
        dict(svg=arch({"u": (0, 0, "Users", "client"), "api": (1, 0, "API\n(business logic)"),
                       "ds": (2, 0, "Rust data\nservices", "worker"), "db": (2, 1.3, "ScyllaDB", "db")},
                      [("u", "api"), ("api", "ds", "route by\nchannel_id"), ("ds", "db", "one query\nper key", "both")],
                      cw=200, bw=90),
             caption=("Discord's final design: the API hands database access to data services. Requests for one "
                      "channel always meet in the same instance.",
                      "Итоговая схема Discord: API передаёт доступ к базе сервисам данных. Запросы по одному каналу "
                      "всегда встречаются в одном экземпляре."),
             after=3),
        dict(svg=sequence(["Reader 1", "Reader 2", "Reader 3", "Data service", "ScyllaDB"],
                          [(0, 3, "get msg 77"), (3, 4, "query msg 77"), (1, 3, "get msg 77"),
                           (2, 3, "get msg 77"), (4, 3, "row", "dash"), (3, 0, "row", "dash"),
                           (3, 1, "same row", "dash"), (3, 2, "same row", "dash")], cw=112, rowh=28),
             caption=("Request coalescing: three readers ask for message 77, but ScyllaDB sees one query.",
                      "Объединение запросов: три читателя просят сообщение 77, а ScyllaDB видит один запрос."),
             after="d2"),
    ],
)
