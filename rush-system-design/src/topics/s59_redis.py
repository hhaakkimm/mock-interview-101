"""Key technologies: Redis, framed as an online ticket sale where Postgres is overloaded."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Redis", "Cache", "Distributed lock", "Leaderboard", "Rate limiting", "Hot key"],
    title=("Redis", "Redis"),
    statement=(
        "You run an online ticket shop. At noon a big concert goes on sale and 500,000 people arrive within one "
        "minute. Your PostgreSQL database is the source of truth, but it can serve only about 5,000 reads per "
        "second, and the event pages alone cause 100,000 reads per second.\n\n"
        "You also need: (1) when someone picks a seat, hold it for 5 minutes so nobody else can take it, (2) a live "
        "\"top buyers\" leaderboard, (3) an API limit of 100 requests per minute per user.\n\n"
        "Decide where Redis fits, what you store in it, and what you must never trust it with.",
        "Вы держите онлайн-магазин билетов. В полдень начинается продажа билетов на большой концерт, и за одну "
        "минуту приходят 500 000 человек. База PostgreSQL - источник истины, но она отдаёт только около 5 000 "
        "чтений в секунду, а одни страницы событий создают 100 000 чтений в секунду.\n\n"
        "Ещё нужно: (1) когда человек выбрал место, удержать его на 5 минут, чтобы никто другой его не занял, "
        "(2) живая таблица лидеров «топ покупателей», (3) ограничение API: 100 запросов в минуту на "
        "пользователя.\n\n"
        "Решите, где здесь место Redis, что вы в нём храните и чему в нём доверять нельзя.",
    ),
    examples="""\
Scale / Масштаб:
  500K users in 1 minute, 100,000 page reads/s / 500 тыс. пользователей за минуту, 100 000 чтений страниц/с
  Postgres: ~5,000 reads/s / Postgres: ~5 000 чтений/с
  10,000 events, 50,000 seats on sale / 10 000 событий, 50 000 мест в продаже""",
    clarify=[
        ("How fresh must an event page be? Up to 30 seconds old is fine. The seat map on the booking step must be "
         "exact, and that check goes to the database.",
         "Насколько свежей должна быть страница события? Допустимо отставание до 30 секунд. Карта мест на шаге "
         "бронирования должна быть точной, и эта проверка идёт в базу."),
        ("What happens if we lose the data in Redis? For pages, counters and the leaderboard, nothing bad: they "
         "are rebuilt. Orders and payments are never stored only in Redis.",
         "Что будет, если данные в Redis пропадут? Для страниц, счётчиков и таблицы лидеров ничего страшного: "
         "они пересоздаются. Заказы и платежи никогда не хранятся только в Redis."),
        ("Must the seat hold be perfect? A double hold must not turn into a double sale. The final order check "
         "happens in the database anyway.",
         "Должно ли удержание места быть идеальным? Двойное удержание не должно превращаться в двойную продажу. "
         "Финальная проверка заказа всё равно идёт в базе."),
        ("Is the leaderboard exact? Top 100 plus \"my rank\", updated within a few seconds.",
         "Точна ли таблица лидеров? Топ-100 и «моё место», обновление в течение нескольких секунд."),
    ],
    requirements=dict(
        functional=[
            ("Serve event pages very fast.", "Отдавать страницы событий очень быстро."),
            ("Hold a seat for 5 minutes, then release it automatically.",
             "Удерживать место 5 минут, затем освобождать автоматически."),
            ("Show the top 100 buyers and the rank of the current user.",
             "Показывать топ-100 покупателей и место текущего пользователя."),
            ("Limit each user to 100 requests per minute.",
             "Ограничивать каждого пользователя 100 запросами в минуту."),
        ],
        nonfunctional=[
            ("Page reads in under 50 ms at 100,000 per second.",
             "Чтение страницы быстрее 50 мс при 100 000 в секунду."),
            ("No two people hold the same seat at the same time.",
             "Два человека не удерживают одно место одновременно."),
            ("A Redis crash loses no order. It only makes things slower for a moment.",
             "Сбой Redis не теряет ни одного заказа. Он только ненадолго замедляет работу."),
        ],
        estimates=[
            ("Cache size: 10,000 events x 5 KB is 50 MB. Seat holds: 50,000 x 100 bytes is 5 MB. Everything "
             "fits in memory with a lot of room.",
             "Размер кэша: 10 000 событий x 5 КБ - 50 МБ. Удержания мест: 50 000 x 100 байт - 5 МБ. Всё "
             "помещается в память с большим запасом."),
            ("Database load: with a 99% cache hit rate, 1% of 100,000 is 1,000 reads per second. That is below "
             "the 5,000 limit.",
             "Нагрузка на базу: при 99% попаданий в кэш 1% от 100 000 - это 1 000 чтений в секунду. Это ниже "
             "предела в 5 000."),
            ("Redis speed: one node does roughly 100,000 operations per second with sub-millisecond latency, so "
             "we need replicas or a cluster for headroom.",
             "Скорость Redis: один узел делает примерно 100 000 операций в секунду с задержкой меньше "
             "миллисекунды, поэтому для запаса нужны реплики или кластер."),
        ],
    ),
    data_model=dict(
        text=("In Redis you design keys, not tables. The way you name keys decides how the data is spread over "
              "nodes later.",
              "В Redis вы проектируете ключи, а не таблицы. То, как вы называете ключи, потом определяет, как "
              "данные раскладываются по узлам."),
        code="""\
event:{id}              STRING  cached page (JSON), TTL 30 s
hold:{event}:{seat}     STRING  random token of the owner, SET NX EX 300
top:buyers              ZSET    member = user_id, score = tickets bought
rate:{user}:{minute}    STRING  request counter, EXPIRE 60""",
    ),
    solutions=[
        dict(name=("Weak: Redis as the only database", "Слабо: Redis как единственная база"),
             text=("Redis is very fast, so move everything into it: events, seats, even orders. The pages become "
                   "instant and the database problem disappears.\n\n"
                   "But Redis keeps data in memory. Its disk modes are not a real guarantee, and its replication "
                   "is asynchronous, so a crash can lose the last acknowledged writes. It also has no joins and "
                   "no ad-hoc queries, and memory is the most expensive place to keep data.",
                   "Redis очень быстрый, поэтому переносим в него всё: события, места и даже заказы. Страницы "
                   "становятся мгновенными, и проблема базы исчезает.\n\n"
                   "Но Redis хранит данные в памяти. Его режимы записи на диск - не настоящая гарантия, а "
                   "репликация асинхронная, поэтому при сбое могут пропасть последние подтверждённые записи. "
                   "Кроме того, в нём нет join-ов и произвольных запросов, а память - самое дорогое место для "
                   "хранения данных."),
             points=[
                 ("A lost order is a lost sale and an angry customer. Never make Redis the system of record.",
                  "Потерянный заказ - это потерянная продажа и недовольный клиент. Никогда не делайте Redis "
                  "системой хранения истины."),
             ]),
        dict(name=("Good: Redis as a cache in front of Postgres", "Хорошо: Redis как кэш перед Postgres"),
             text=("Keep Postgres as the truth. Put a Redis cache in front of it with the cache-aside rule: read "
                   "the key, on a miss read Postgres and write the answer into Redis with a TTL (time to live: "
                   "the key disappears by itself after 30 seconds).\n\n"
                   "A TTL fixes stale data, but not full memory. Set an eviction policy such as `allkeys-lru` "
                   "(throw away the least recently used keys when memory is full), otherwise Redis starts "
                   "rejecting writes. With a 99% hit rate the database sees only 1,000 reads per second.",
                   "Postgres остаётся источником истины. Перед ним ставим кэш Redis по правилу cache-aside: "
                   "читаем ключ, при промахе читаем Postgres и кладём ответ в Redis с TTL (time to live: ключ "
                   "сам исчезает через 30 секунд).\n\n"
                   "TTL решает проблему устаревших данных, но не переполнение памяти. Задайте политику "
                   "вытеснения, например `allkeys-lru` (выбрасывать давно не использованные ключи, когда память "
                   "кончилась), иначе Redis начнёт отклонять записи. При 99% попаданий база видит всего 1 000 "
                   "чтений в секунду."),
             points=[
                 ("Solves the 100,000 reads per second problem and the pages become fast.",
                  "Решает проблему 100 000 чтений в секунду, страницы становятся быстрыми."),
                 ("Open: seat holds, leaderboard and rate limits still hit Postgres, and one very popular "
                  "event can overload one Redis node (hot key).",
                  "Остаётся открытым: удержание мест, таблица лидеров и лимиты всё ещё бьют по Postgres, а одно "
                  "очень популярное событие может перегрузить один узел Redis (hot key)."),
             ]),
        dict(name=("Strong: the right Redis structure for each job, truth stays in Postgres",
                   "Сильно: нужная структура Redis под каждую задачу, истина остаётся в Postgres"),
             text=("Use what Redis is good at, one job at a time. Pages: cache as above. Leaderboard: a sorted "
                   "set (`ZADD`, `ZREVRANGE`, `ZRANK`), which keeps members ordered by score. Rate limit: `INCR` "
                   "a counter per user per minute. Seat hold: `SET key token NX EX 300` (create only if absent, "
                   "expire in 300 s).\n\n"
                   "Every Redis command runs alone on one thread, so each of these is atomic. The rule of the "
                   "design: anything in Redis can be lost and rebuilt, and the order is written to Postgres at "
                   "payment time, with a database check that the seat is still free.",
                   "Используем то, в чём Redis силён, по одной задаче. Страницы: кэш, как выше. Таблица лидеров: "
                   "отсортированное множество (`ZADD`, `ZREVRANGE`, `ZRANK`), которое держит участников "
                   "упорядоченными по оценке. Лимит запросов: `INCR` счётчика на пользователя на минуту. "
                   "Удержание места: `SET key token NX EX 300` (создать, только если ключа нет, и истечь через "
                   "300 с).\n\n"
                   "Каждая команда Redis выполняется одна на одном потоке, поэтому каждая из этих операций "
                   "атомарна. Правило дизайна: всё, что в Redis, можно потерять и пересобрать, а заказ "
                   "записывается в Postgres при оплате, с проверкой в базе, что место всё ещё свободно."),
             points=[
                 ("Seat hold is an efficiency tool: it keeps people from fighting over seats. The database "
                  "check at payment is the real correctness guard.",
                  "Удержание места - инструмент эффективности: люди не дерутся за места. Реальная защита "
                  "корректности - проверка в базе при оплате."),
                 ("For live \"seat taken\" pushes to browsers, `PUBLISH`/`SUBSCRIBE` works, but it forgets: a "
                  "client that is offline misses the message.",
                  "Для живых уведомлений «место занято» в браузере подходит `PUBLISH`/`SUBSCRIBE`, но он "
                  "забывает: клиент, который был офлайн, пропустит сообщение."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why is Redis fast, and what does it cost?", "Почему Redis быстрый и чем за это платим?"),
             text=("Redis keeps all data in memory and executes commands one at a time on one thread. That makes "
                   "it fast (microseconds per command), and it means no locks inside, so `INCR` or a Lua script "
                   "is atomic. The cost: memory is expensive and limited, and data can be lost.\n\n"
                   "Scaling out: a cluster splits all keys into 16,384 hash slots. Each node owns some slots. "
                   "The client computes `slot = CRC16(key) mod 16384` and talks straight to the right node. "
                   "There is no router that merges answers. A command that touches keys on two nodes returns an "
                   "error. So you scale Redis by how you design keys. A hash tag in braces, like `{user:7}:cart` "
                   "and `{user:7}:likes`, forces both keys into one slot.\n\n"
                   "Replication is asynchronous. A primary can confirm a write, die, and the promoted replica "
                   "never saw it. That is why Redis is not the system of record.",
                   "Redis держит все данные в памяти и выполняет команды по одной на одном потоке. Поэтому он "
                   "быстрый (микросекунды на команду) и внутри нет блокировок, так что `INCR` или Lua-скрипт "
                   "атомарны. Цена: память дорогая и ограниченная, а данные можно потерять.\n\n"
                   "Масштабирование: кластер делит все ключи на 16 384 хеш-слота. Каждый узел владеет частью "
                   "слотов. Клиент считает `slot = CRC16(key) mod 16384` и обращается прямо к нужному узлу. "
                   "Роутера, который склеивает ответы, нет. Команда с ключами на двух узлах вернёт ошибку. "
                   "Поэтому Redis масштабируют тем, как проектируют ключи. Хеш-тег в фигурных скобках, например "
                   "`{user:7}:cart` и `{user:7}:likes`, заставляет оба ключа попасть в один слот.\n\n"
                   "Репликация асинхронная. Первичный узел может подтвердить запись, умереть, а повышенная "
                   "реплика эту запись не видела. Поэтому Redis - не система хранения истины."),
             points=[
                 ("Rule of thumb: one node about 100,000 operations per second. If you need more, shard by "
                  "key.",
                  "Ориентир: один узел около 100 000 операций в секунду. Если нужно больше, шардируйте по "
                  "ключу."),
             ]),
        dict(title=("How do we build a lock, a leaderboard and a rate limiter?",
                    "Как построить блокировку, таблицу лидеров и ограничитель запросов?"),
             text=("Lock: `SET hold:7:A12 my-token NX EX 300`. `NX` means \"only if the key does not exist\", so "
                   "only one caller wins. `EX 300` makes a crashed owner release the lock by itself. To "
                   "release, do not just `DEL`: your lock may have expired and now belong to someone else. A "
                   "small Lua script checks \"if the value is my token, delete\" as one atomic step.\n\n"
                   "Leaderboard: `ZADD top:buyers 12 user:5` sets a score, `ZREVRANGE top:buyers 0 99` returns "
                   "the top 100, `ZREVRANK` returns one user's rank. All run in `O(log N)`.\n\n"
                   "Rate limit (fixed window): `INCR rate:user:5:minute`. If the result is 1, also call `EXPIRE "
                   "60`. If it is above 100, answer 429. For a smooth window, keep request timestamps in a "
                   "sorted set and drop old ones in a Lua script.",
                   "Блокировка: `SET hold:7:A12 my-token NX EX 300`. `NX` значит «только если ключа нет», "
                   "поэтому выигрывает только один. `EX 300` заставляет упавшего владельца отпустить "
                   "блокировку само. Чтобы освободить, нельзя просто `DEL`: ваша блокировка могла истечь и "
                   "уже принадлежать другому. Небольшой Lua-скрипт выполняет «если значение - мой токен, "
                   "удалить» одним атомарным шагом.\n\n"
                   "Таблица лидеров: `ZADD top:buyers 12 user:5` задаёт оценку, `ZREVRANGE top:buyers 0 99` "
                   "возвращает топ-100, `ZREVRANK` - место одного пользователя. Всё работает за `O(log N)`.\n\n"
                   "Ограничитель запросов (фиксированное окно): `INCR rate:user:5:minute`. Если результат 1, "
                   "дополнительно вызываем `EXPIRE 60`. Если больше 100, отвечаем 429. Для плавного окна "
                   "храните метки времени запросов в отсортированном множестве и убирайте старые в "
                   "Lua-скрипте."),
             points=[
                 ("A Redis lock can fail: after a failover the new primary may not know the lock. Treat it as "
                  "a convenience. Keep the real guard in the database (`SELECT ... FOR UPDATE` or a conditional "
                  "`UPDATE`).",
                  "Блокировка в Redis может отказать: после переключения новый первичный узел может не знать о "
                  "ней. Считайте её удобством. Настоящую защиту держите в базе (`SELECT ... FOR UPDATE` или "
                  "условный `UPDATE`)."),
                 ("Set `EXPIRE` only when `INCR` returns 1. Calling it on every request keeps pushing the "
                  "deadline forward.",
                  "Ставьте `EXPIRE` только когда `INCR` вернул 1. Если вызывать его на каждом запросе, срок "
                  "всё время сдвигается вперёд."),
             ]),
        dict(title=("What is the hot key problem?", "Что такое проблема hot key?"),
             text=("A cluster spreads keys evenly, but traffic is not even. Suppose the concert page "
                   "`event:123` gets 80,000 of the 100,000 reads per second. All of them hit the one node that "
                   "owns that slot. That node falls over while the other nodes sit idle.\n\n"
                   "Fixes, with trade-offs:\n\n"
                   "Local cache: each app server keeps the hottest pages in its own memory for a few seconds. "
                   "Most reads never reach Redis, but data can be a few seconds stale.\n\n"
                   "Key copies: store the page under `event:123:1` ... `event:123:10`. They hash to different "
                   "slots and nodes, and readers pick a random suffix. Every write must update all copies.\n\n"
                   "Read replicas: more readers per slot, but only if clients are set to read from replicas, and "
                   "they do not help a key that is hot for writes.",
                   "Кластер раскладывает ключи равномерно, но трафик неравномерен. Допустим, страница концерта "
                   "`event:123` получает 80 000 из 100 000 чтений в секунду. Все они идут на один узел, "
                   "которому принадлежит этот слот. Он падает, а остальные узлы простаивают.\n\n"
                   "Решения с компромиссами:\n\n"
                   "Локальный кэш: каждый сервер приложения держит самые горячие страницы в своей памяти "
                   "несколько секунд. Большинство чтений до Redis не доходит, но данные могут устаревать на "
                   "несколько секунд.\n\n"
                   "Копии ключа: храним страницу под `event:123:1` ... `event:123:10`. Они попадают в разные "
                   "слоты и узлы, а читатели выбирают случайный суффикс. Каждая запись должна обновлять все "
                   "копии.\n\n"
                   "Реплики для чтения: больше читателей на слот, но только если клиенты настроены читать с "
                   "реплик, и они не помогают ключу, горячему на запись."),
             points=[
                 ("In an interview, spot the hot key yourself and offer a fix before you are asked.",
                  "На интервью заметьте hot key сами и предложите решение, не дожидаясь вопроса."),
             ]),
    ],
    hints=[
        ("Is a 100,000 reads per second problem solved by a faster database or by not asking the database?",
         "Проблема 100 000 чтений в секунду решается более быстрой базой или тем, чтобы не спрашивать базу?"),
        ("If Redis restarts empty right now, which of our four jobs lose data that cannot be rebuilt?",
         "Если Redis сейчас перезапустится пустым, в каких из наших четырёх задач потеряются данные, которые "
         "нельзя пересобрать?"),
        ("Two buyers click the same seat at the same millisecond. Which single Redis command lets only one "
         "win?",
         "Два покупателя нажали на одно место в одну миллисекунду. Какая одна команда Redis пропустит только "
         "одного?"),
        ("One concert page gets 80% of all reads. What does that do to a 10-node cluster?",
         "Одна страница концерта получает 80% всех чтений. Что это делает с кластером из 10 узлов?"),
    ],
    rubric=[
        ("Junior: knows Redis is an in-memory key-value store and uses it as a cache with a TTL.",
         "Начинающий: знает, что Redis - это key-value хранилище в памяти, и использует его как кэш с TTL."),
        ("Mid-level: picks the right structure for each job (sorted set, `INCR`, `SET NX EX`) and sets an "
         "eviction policy.",
         "Middle: выбирает нужную структуру под задачу (sorted set, `INCR`, `SET NX EX`) и задаёт политику "
         "вытеснения."),
        ("Senior: explains the single thread and atomicity, async replication and data loss, cluster slots and "
         "hash tags, and the hot key fixes.",
         "Senior: объясняет один поток и атомарность, асинхронную репликацию и потерю данных, слоты кластера и "
         "хеш-теги, а также способы лечить hot key."),
        ("Staff: draws a clear line between what may be lost and what may not, knows why Redlock is still not a "
         "correctness guarantee, and chooses Streams, Kafka or a database where Redis does not fit.",
         "Staff: проводит чёткую границу между тем, что можно потерять, и тем, что нельзя, знает, почему "
         "Redlock всё равно не гарантия корректности, и выбирает Streams, Kafka или базу там, где Redis не "
         "подходит."),
    ],
    pitfalls=[
        ("Making Redis the system of record for orders, payments or anything that must not be lost.",
         "Сделать Redis системой хранения истины для заказов, платежей и всего, что нельзя терять."),
        ("Releasing a lock with a plain `DEL`, or trusting a Redis lock for data correctness.",
         "Освобождать блокировку простым `DEL` или полагаться на блокировку в Redis ради корректности данных."),
        ("Forgetting an eviction policy (Redis then rejects writes) or putting a huge dataset in RAM that "
         "should live on disk.",
         "Забыть про политику вытеснения (тогда Redis отклоняет записи) или класть в память огромный набор "
         "данных, которому место на диске."),
        ("When NOT to use it: as the main database, for data too big for RAM, for complex queries and joins, "
         "or when you need long durable message history (use Kafka).",
         "Когда НЕ брать: как основную базу, для данных, не помещающихся в память, для сложных запросов и "
         "join-ов или когда нужна долгая надёжная история сообщений (берите Kafka)."),
    ],
    followups=[
        ("The cache is empty after a restart and 100,000 requests/s arrive at once. What do you do?",
         "После перезапуска кэш пуст, и сразу приходят 100 000 запросов в секунду. Что вы делаете?"),
        ("How would you build a sliding-window rate limiter and keep it atomic?",
         "Как построить ограничитель со скользящим окном и сохранить его атомарным?"),
        ("When would you use Redis Streams instead of Pub/Sub, and when Kafka instead of Streams?",
         "Когда вы возьмёте Redis Streams вместо Pub/Sub, а когда Kafka вместо Streams?"),
    ],
    figures=[
        dict(svg=arch({"a": (0, 0.8, "App servers", "worker"),
                       "r": (1.7, 0, "Redis\npages, holds,\nleaderboard, counters", "cache"),
                       "d": (1.7, 1.6, "Postgres\norders (the truth)", "db")},
                      [("a", "r", "fast, may forget", "both"), ("a", "d", "slow, never forgets", "both")],
                      cw=190, bw=150, bh=60),
             caption=("Each store does what it is good at: Redis for speed, Postgres for facts that must survive.",
                      "Каждое хранилище делает то, в чём сильно: Redis - скорость, Postgres - факты, которые "
                      "должны сохраниться."),
             after=3),
        dict(svg=arch({"c": (0, 1, "Client", "client"), "a": (1.8, 0, "Node A\nslots 0-5460", "cache"),
                       "b": (1.8, 1, "Node B\nslots 5461-10922", "cache"),
                       "d": (1.8, 2, "Node C\nslots 10923-16383", "cache")},
                      [("c", "b", "slot 7000: B"), ("c", "a", "", "dash"), ("c", "d", "", "dash")], cw=210, bw=130),
             caption=("Cluster: the client computes the slot of a key and talks straight to the node that owns "
                      "it. Other nodes are not asked.",
                      "Кластер: клиент считает слот ключа и обращается прямо к узлу-владельцу. Остальных не "
                      "спрашивают."),
             after="d1"),
        dict(svg=sequence(["Worker A", "Redis", "Worker B"],
                          [(0, 1, "SET lock NX EX 30"), (1, 0, "OK: A owns it", "dash"),
                           (2, 1, "SET lock NX EX 30"), (1, 2, "nil: busy", "dash"),
                           (0, 1, "Lua: my token? DEL"), (1, 0, "deleted", "dash"),
                           (2, 1, "SET lock NX EX 30"), (1, 2, "OK: B owns it", "dash")], cw=180),
             caption=("A lock in Redis: only one `SET NX` wins. The owner releases it with a token check.",
                      "Блокировка в Redis: выигрывает только один `SET NX`. Владелец отпускает её с проверкой "
                      "токена."),
             after="d2"),
        dict(svg=arch({"a": (0, 1, "App servers", "worker"), "n1": (1.7, 0, "Node 1\nevent:123:1", "cache"),
                       "n2": (1.7, 1, "Node 2\nevent:123:2", "cache"), "n3": (1.7, 2, "Node 3\nevent:123:3", "cache")},
                      [("a", "n1", "random suffix"), ("a", "n2"), ("a", "n3")], cw=170),
             caption=("Key copies: the same page under three keys on three nodes. Each reader picks one at "
                      "random, so the load is shared.",
                      "Копии ключа: одна страница под тремя ключами на трёх узлах. Каждый читатель выбирает "
                      "случайный, поэтому нагрузка делится."),
             after="d3"),
    ],
)
