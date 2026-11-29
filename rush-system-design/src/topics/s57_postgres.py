"""Key technologies: Postgres, framed as "is one Postgres enough for a growing social app?"."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Postgres", "Indexes", "Transactions", "Replication", "Partitioning"],
    title=("Postgres", "Postgres"),
    statement=(
        "You are the first backend engineer of a growing social app. It has users, posts, comments, follows, likes "
        "and direct messages. Today there are 2 million users and 50 million posts. A teammate says: \"Postgres "
        "will not scale. Let's use MongoDB for posts, Elasticsearch for search and Cassandra for likes.\"\n\n"
        "Decide: is one Postgres enough? Show how you would use it well (schema, indexes, transactions, "
        "replicas), when you would add a second system, and what you would do when it gets slow.",
        "Вы первый бэкенд-инженер растущего социального приложения. В нём есть пользователи, посты, комментарии, "
        "подписки, лайки и личные сообщения. Сейчас 2 миллиона пользователей и 50 миллионов постов. Коллега "
        "говорит: «Postgres не масштабируется. Давайте возьмём MongoDB для постов, Elasticsearch для поиска и "
        "Cassandra для лайков».\n\n"
        "Решите: хватит ли одного Postgres? Покажите, как использовать его правильно (схема, индексы, "
        "транзакции, реплики), когда добавить вторую систему и что делать, когда станет медленно.",
    ),
    examples="""\
Scale / Масштаб:
  2M users, 50M posts (~1 KB each) / 2 млн пользователей, 50 млн постов (~1 КБ)
  ~500 writes/s on average, ~2,000 at peak / ~500 записей/с в среднем, ~2 000 в пике
  ~5,000 reads/s at peak, profile page < 100 ms / ~5 000 чтений/с в пике, профиль < 100 мс""",
    clarify=[
        ("Which data must be strongly consistent? Creating a DM thread (thread + members + first message) must be "
         "all-or-nothing. A comment must always point to a real post.",
         "Какие данные должны быть строго согласованными? Создание диалога (диалог + участники + первое "
         "сообщение) - всё или ничего. Комментарий всегда должен вести на существующий пост."),
        ("Which data may be a little late? Like counters: a few seconds of delay is fine.",
         "Какие данные могут слегка опаздывать? Счётчики лайков: задержка в несколько секунд допустима."),
        ("Do we need search? Yes: search posts by words, and show posts near the user. No fancy ranking yet.",
         "Нужен ли поиск? Да: искать посты по словам и показывать посты рядом с пользователем. Сложного "
         "ранжирования пока нет."),
        ("Is it one region? Yes, one region, with a replica for failover. Multi-region writes are out of scope.",
         "Один ли регион? Да, один регион и реплика на случай отказа. Запись из нескольких регионов не "
         "рассматриваем."),
    ],
    requirements=dict(
        functional=[
            ("Store users, posts, comments, follows, likes and DMs with proper relations between them.",
             "Хранить пользователей, посты, комментарии, подписки, лайки и личные сообщения со связями между "
             "ними."),
            ("Show a profile: the recent posts of a user, plus follower and like counts.",
             "Показывать профиль: свежие посты пользователя, число подписчиков и лайков."),
            ("Search posts by words and by place.", "Искать посты по словам и по месту."),
        ],
        nonfunctional=[
            ("Multi-step operations are atomic, and relations are always valid (no orphan comments).",
             "Многошаговые операции атомарны, связи всегда корректны (нет комментариев-сирот)."),
            ("Reads are fast (profile under 100 ms) and the database survives the loss of a node.",
             "Чтение быстрое (профиль быстрее 100 мс), и база переживает потерю узла."),
        ],
        estimates=[
            ("Storage: 50M posts x 1 KB is about 50 GB, plus indexes maybe 100 GB. It fits on one server, and the "
             "hot part fits in RAM.",
             "Объём: 50 млн постов x 1 КБ - около 50 ГБ, с индексами, может быть, 100 ГБ. Это помещается на один "
             "сервер, а горячая часть помещается в память."),
            ("Writes: 2,000 per second at peak. One Postgres node does about 5,000 simple inserts per second per "
             "core, so a single node is fine.",
             "Запись: 2 000 в секунду в пике. Один узел Postgres делает около 5 000 простых вставок в секунду на "
             "ядро, так что одного узла достаточно."),
            ("Reads: 5,000 per second. An indexed lookup does tens of thousands per second per core. Replicas are "
             "for availability and growth, not because we are in trouble.",
             "Чтение: 5 000 в секунду. Поиск по индексу даёт десятки тысяч в секунду на ядро. Реплики нужны для "
             "доступности и роста, а не потому что нам тяжело."),
        ],
    ),
    data_model=dict(
        text=("Plain relational tables with foreign keys. The comments in the code say which index serves which "
              "query.",
              "Обычные реляционные таблицы с внешними ключами. Комментарии в коде говорят, какой индекс "
              "обслуживает какой запрос."),
        code="""\
posts
  id            PRIMARY KEY
  user_id       REFERENCES users(id)      -- a post has a real author
  content       TEXT
  metadata      JSONB                     -- hashtags, mentions, type
  location      geography(Point)          -- PostGIS
  search_vector tsvector                  -- for full-text search
  created_at

INDEX (user_id, created_at)              -- profile: latest posts of a user
INDEX GIN (search_vector)                -- words in posts
INDEX GIN (metadata)                     -- hashtags, mentions
INDEX GIST (location)                    -- posts near me

comments(post_id REFERENCES posts, user_id, text)   INDEX (post_id)
follows(follower_id, followee_id)                   PRIMARY KEY (both)
likes(post_id, user_id)                             PRIMARY KEY (both)""",
    ),
    solutions=[
        dict(name=("Weak: a different database for every need",
                   "Слабо: своя база под каждую задачу"),
             text=("Posts go to MongoDB, search to Elasticsearch, likes to Cassandra, users to a SQL database. "
                   "Each tool is good at its own job, and every box on the diagram looks \"web scale\".\n\n"
                   "But the app now has four data stores, and our numbers are small: 50 GB and 2,000 writes per "
                   "second. We pay for a scale we do not have.",
                   "Посты уходят в MongoDB, поиск в Elasticsearch, лайки в Cassandra, пользователи в SQL-базу. "
                   "Каждый инструмент силён в своём деле, и каждый блок на схеме выглядит «веб-масштабным».\n\n"
                   "Но теперь в приложении четыре хранилища, а наши цифры малы: 50 ГБ и 2 000 записей в "
                   "секунду. Мы платим за масштаб, которого у нас нет."),
             points=[
                 ("No transaction across stores: you cannot create a post and update the author's counter "
                  "atomically.",
                  "Нет транзакции между хранилищами: нельзя атомарно создать пост и обновить счётчик автора."),
                 ("Copies drift apart. Someone must keep Elasticsearch in sync with the posts, and that code "
                  "will break at night.",
                  "Копии расходятся. Кому-то надо держать Elasticsearch в синхроне с постами, и этот код "
                  "сломается ночью."),
                 ("More systems to run, monitor, back up and learn.",
                  "Больше систем, которые надо запускать, мониторить, бэкапить и изучать."),
             ]),
        dict(name=("Good: one Postgres, designed well", "Хорошо: один Postgres, спроектированный грамотно"),
             text=("Start with Postgres as the default. Keep every relation in one place, with foreign keys, so "
                   "the database itself rejects bad data. Use a transaction for every multi-step change.\n\n"
                   "Postgres already covers what we thought needed other tools: full-text search with a `GIN` "
                   "index, flexible attributes in a `JSONB` column, and geo queries with the PostGIS extension. "
                   "Add an index for each real query (see the schema above), not for each column.",
                   "Начинаем с Postgres как с выбора по умолчанию. Все связи лежат в одном месте, с внешними "
                   "ключами, поэтому плохие данные отвергает сама база. Каждое многошаговое изменение делаем в "
                   "транзакции.\n\n"
                   "Postgres уже умеет то, ради чего мы хотели другие инструменты: полнотекстовый поиск с "
                   "индексом `GIN`, гибкие атрибуты в колонке `JSONB` и геозапросы через расширение PostGIS. "
                   "Индекс заводим под каждый реальный запрос (см. схему выше), а не под каждую колонку."),
             points=[
                 ("Our numbers (50 GB, 2,000 writes/s, 5,000 reads/s) are well inside one node's limits.",
                  "Наши цифры (50 ГБ, 2 000 записей/с, 5 000 чтений/с) с запасом укладываются в возможности "
                  "одного узла."),
             ]),
        dict(name=("Strong: Postgres plus a clear growth path", "Сильно: Postgres и понятный путь роста"),
             text=("Keep one primary for writes and add two or three read replicas. Put a connection pooler "
                   "(PgBouncer) in front, because Postgres starts one OS process per connection and hundreds of "
                   "them waste memory. Read profiles from replicas, but read a user's own fresh edits from the "
                   "primary.\n\n"
                   "Then decide in advance what you do when it grows. In this order: bigger machine, batching "
                   "writes, moving unimportant writes (activity logs) to a queue, partitioning big tables by "
                   "time, and only at the end sharding by `user_id`. Add Elasticsearch only when you really need "
                   "typo tolerance, facets or search over hundreds of millions of documents.",
                   "Оставляем один первичный узел для записи и добавляем две-три реплики для чтения. Перед базой "
                   "ставим пулер соединений (PgBouncer): Postgres запускает отдельный процесс ОС на каждое "
                   "соединение, и сотни таких процессов зря едят память. Профили читаем с реплик, а свежие "
                   "правки самого пользователя читаем с первичного узла.\n\n"
                   "Затем заранее решаем, что делать при росте. В таком порядке: машина побольше, пакетная "
                   "запись, вынос неважных записей (логи активности) в очередь, партиционирование больших таблиц "
                   "по времени и только в конце шардирование по `user_id`. Elasticsearch добавляем лишь тогда, "
                   "когда реально нужны поиск с опечатками, фасеты или поиск по сотням миллионов документов."),
             points=[
                 ("Replicas give failover: if the primary dies, one replica is promoted to primary.",
                  "Реплики дают отказоустойчивость: если первичный узел умер, одну реплику повышают до "
                  "первичной."),
                 ("Trade-off: with asynchronous replication a replica lags a little, so a user may not see "
                  "their own change right away. This is called the read-your-writes problem.",
                  "Компромисс: при асинхронной репликации реплика немного отстаёт, и пользователь может не "
                  "увидеть свою правку сразу. Это называется проблемой read-your-writes."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do indexes make reads fast?", "Как индексы ускоряют чтение?"),
             text=("Without an index, Postgres reads every row of the table to find a user's posts. With 50M rows "
                   "that is a full scan. An index is a sorted copy of some columns that points to the rows. The "
                   "default type is a B-tree. It is good for exact matches, ranges and sorting.\n\n"
                   "Column order matters. The index `(user_id, created_at)` is sorted by user first, then by "
                   "time. So \"posts of user 42, newest first\" is one jump to user 42 and then a short walk "
                   "over neighbours.\n\n"
                   "Special indexes remove the need for other tools. `GIN` works like the index at the back of a "
                   "book: word -> list of rows, which gives full-text search and `JSONB` lookups. `GIST` with "
                   "PostGIS indexes places with bounding boxes. A covering index (`INCLUDE (title)`) stores "
                   "extra columns, so the query never touches the table. A partial index "
                   "(`WHERE status = 'active'`) indexes only the rows you query.",
                   "Без индекса Postgres читает каждую строку таблицы, чтобы найти посты пользователя. На 50 млн "
                   "строк это полный перебор. Индекс - это отсортированная копия части колонок, которая "
                   "указывает на строки. По умолчанию это B-дерево. Оно хорошо для точных совпадений, "
                   "диапазонов и сортировки.\n\n"
                   "Порядок колонок важен. Индекс `(user_id, created_at)` отсортирован сначала по "
                   "пользователю, потом по времени. Поэтому запрос «посты пользователя 42, новые сверху» - это "
                   "один переход к пользователю 42 и короткая прогулка по соседям.\n\n"
                   "Специальные индексы избавляют от других инструментов. `GIN` работает как указатель в конце "
                   "книги: слово -> список строк, отсюда полнотекстовый поиск и запросы по `JSONB`. `GIST` с "
                   "PostGIS индексирует места по ограничивающим прямоугольникам. Покрывающий индекс "
                   "(`INCLUDE (title)`) хранит дополнительные колонки, и запрос вообще не заходит в таблицу. "
                   "Частичный индекс (`WHERE status = 'active'`) индексирует только те строки, которые "
                   "запрашивают."),
             points=[
                 ("Every index slows writes and takes disk space, so \"index every column\" is a classic wrong "
                  "answer.",
                  "Каждый индекс замедляет запись и занимает место на диске, поэтому «проиндексируем все "
                  "колонки» - классический неверный ответ."),
                 ("Memory is king: keep the hot data and indexes in RAM. Speed drops sharply when the working "
                  "set is larger than RAM.",
                  "Память решает: держите горячие данные и индексы в RAM. Скорость резко падает, когда рабочий "
                  "набор больше памяти."),
             ]),
        dict(title=("Why are writes slower, and how do we scale them?",
                    "Почему запись медленнее и как её масштабировать?"),
             text=("A write does not go straight to the table file. Postgres changes the page in memory and "
                   "appends a short record to the write-ahead log (WAL). At `COMMIT` it flushes the WAL to disk "
                   "(a fast sequential write) and only then answers \"done\". The data files are updated later, "
                   "in batches. After a crash Postgres replays the WAL, so committed data is never lost.\n\n"
                   "So write speed is limited by the WAL flush, and every index adds more WAL records. Rough "
                   "numbers for one node: ~5,000 simple inserts per second per core, 1,000-2,000 updates that "
                   "touch indexes, hundreds of complex transactions.\n\n"
                   "If that is not enough, go step by step. Batch many rows into one transaction. Send "
                   "unimportant writes (analytics, \"last seen\") to a queue and insert them in batches. "
                   "Partition a huge table by month, so inserts touch one small partition and old months can sit "
                   "on cheap disks. Finally shard: pick the column you query by most (`user_id`), so one "
                   "user's data lives on one node.",
                   "Запись не идёт сразу в файл таблицы. Postgres меняет страницу в памяти и дописывает короткую "
                   "запись в журнал упреждающей записи (WAL). При `COMMIT` он сбрасывает WAL на диск (быстрая "
                   "последовательная запись) и только потом отвечает «готово». Файлы данных обновляются позже, "
                   "пачками. После сбоя Postgres проигрывает WAL, поэтому закоммиченные данные не теряются.\n\n"
                   "Значит, скорость записи ограничена сбросом WAL, а каждый индекс добавляет записей в WAL. "
                   "Грубые цифры для одного узла: ~5 000 простых вставок в секунду на ядро, 1 000-2 000 "
                   "обновлений с индексами, сотни сложных транзакций.\n\n"
                   "Если этого мало, идём по шагам. Объединяем много строк в одну транзакцию. Неважные записи "
                   "(аналитика, «был в сети») отправляем в очередь и вставляем пачками. Огромную таблицу "
                   "партиционируем по месяцам: вставки трогают одну небольшую партицию, а старые месяцы можно "
                   "держать на дешёвых дисках. И наконец шардируем: берём колонку, по которой чаще всего "
                   "запрашиваем (`user_id`), чтобы данные одного пользователя лежали на одном узле."),
             points=[
                 ("Postgres has no built-in sharding. You build it yourself or use a tool such as Citus.",
                  "В Postgres нет встроенного шардирования. Его делают вручную или берут инструмент вроде "
                  "Citus."),
                 ("Scale is rarely a reason to leave Postgres. Millions of writes per second is.",
                  "Масштаб редко повод уходить с Postgres. Миллионы записей в секунду - повод."),
             ]),
        dict(title=("What if two users change the same row at once?",
                    "Что, если два пользователя меняют одну строку одновременно?"),
             text=("Saying \"Postgres is ACID, so we are safe\" is not an answer. Example: an event has 1 seat "
                   "left. Two buyers both read `seats = 1`, both think \"I can buy\", both write. The default "
                   "level, Read Committed, allows this, because each transaction sees only committed data.\n\n"
                   "Fix 1, row lock: `SELECT ... FOR UPDATE` locks the row. The second buyer waits, then sees "
                   "`seats = 0`. Use it when you know which rows must change together.\n\n"
                   "Fix 2, `SERIALIZABLE` isolation: Postgres makes transactions behave as if they ran one by "
                   "one. If two conflict, it aborts one and your code must retry. Use it when the logic is too "
                   "complex to know what to lock.\n\n"
                   "Fix 3, optimistic check: read a `version`, then `UPDATE ... WHERE version = 5`. If 0 rows "
                   "changed, someone was faster, so retry. Good when conflicts are rare.",
                   "Фраза «Postgres - это ACID, значит всё безопасно» ответом не является. Пример: на событие "
                   "осталось 1 место. Два покупателя оба прочитали `seats = 1`, оба решили «я могу купить», "
                   "оба записали. Уровень по умолчанию, Read Committed, это допускает, потому что каждая "
                   "транзакция видит только закоммиченные данные.\n\n"
                   "Решение 1, блокировка строки: `SELECT ... FOR UPDATE` блокирует строку. Второй покупатель "
                   "ждёт, а потом видит `seats = 0`. Подходит, когда вы знаете, какие строки должны меняться "
                   "вместе.\n\n"
                   "Решение 2, изоляция `SERIALIZABLE`: Postgres делает так, будто транзакции идут по одной. "
                   "Если две конфликтуют, одну он отменяет, и ваш код должен повторить. Подходит, когда логика "
                   "слишком сложна, чтобы понять, что блокировать.\n\n"
                   "Решение 3, оптимистичная проверка: читаем `version`, затем `UPDATE ... WHERE version = 5`. "
                   "Если изменено 0 строк, кто-то успел раньше, повторяем. Хорошо, когда конфликты редки."),
             points=[
                 ("Row locks scale better when conflicts are rare, but you must think about deadlocks (always "
                  "lock rows in the same order).",
                  "Блокировки строк лучше масштабируются, когда конфликты редки, но надо думать о взаимных "
                  "блокировках (всегда блокируйте строки в одном порядке)."),
             ]),
    ],
    hints=[
        ("Do the numbers (50 GB, 2,000 writes/s) really need more than one database?",
         "Действительно ли эти цифры (50 ГБ, 2 000 записей/с) требуют больше одной базы?"),
        ("Elasticsearch, MongoDB, a geo database: which of their jobs can `GIN`, `JSONB` and PostGIS already do "
         "inside Postgres?",
         "Elasticsearch, MongoDB, геобаза: какие из их задач `GIN`, `JSONB` и PostGIS уже решают внутри "
         "Postgres?"),
        ("A user posts, then immediately opens their profile on a replica and the post is missing. Why, and how "
         "do you fix it?",
         "Пользователь опубликовал пост и сразу открыл профиль с реплики, а поста нет. Почему и как это "
         "исправить?"),
        ("Two requests buy the last seat at the same moment. Which line of SQL stops the double sale?",
         "Два запроса покупают последнее место в один момент. Какая строка SQL остановит двойную продажу?"),
    ],
    rubric=[
        ("Junior: relational schema with keys, knows what an index is and why a transaction helps.",
         "Начинающий: реляционная схема с ключами, знает, что такое индекс и чем помогает транзакция."),
        ("Mid-level: picks Postgres by default and justifies it with numbers, uses composite, `GIN` and "
         "partial indexes, adds read replicas.",
         "Middle: по умолчанию берёт Postgres и обосновывает цифрами, использует составные, `GIN` и частичные "
         "индексы, добавляет реплики чтения."),
        ("Senior: explains the WAL write path and its limits, handles concurrency with row locks or isolation "
         "levels, plans a growth path (pooler, partitioning, sharding).",
         "Senior: объясняет путь записи через WAL и его пределы, решает конкурентность блокировками строк или "
         "уровнями изоляции, планирует путь роста (пулер, партиционирование, шардирование)."),
        ("Staff: knows exactly when to leave Postgres (millions of writes/s, multi-region writes, pure "
         "key-value) and how to migrate with little risk.",
         "Staff: точно знает, когда уходить с Postgres (миллионы записей/с, запись из нескольких регионов, "
         "чистый key-value) и как мигрировать с малым риском."),
    ],
    pitfalls=[
        ("Saying \"NoSQL scales better\" without a number. Scale alone is rarely a reason to drop Postgres.",
         "Говорить «NoSQL масштабируется лучше» без цифр. Масштаб сам по себе редко повод отказаться от "
         "Postgres."),
        ("Saying \"we use Postgres because it is ACID\" and not explaining which lock or isolation level "
         "protects which operation.",
         "Говорить «берём Postgres, потому что он ACID» и не объяснять, какая блокировка или уровень изоляции "
         "защищает какую операцию."),
        ("Adding an index on every column, or forgetting the pooler and opening hundreds of connections.",
         "Ставить индекс на каждую колонку или забыть про пулер и открыть сотни соединений."),
        ("When NOT to use it: millions of writes per second, active-active writes in many regions, or plain "
         "key-value access (a cache or DynamoDB is simpler).",
         "Когда НЕ брать: миллионы записей в секунду, запись сразу в нескольких регионах или обычный "
         "key-value доступ (кэш или DynamoDB проще)."),
    ],
    followups=[
        ("The `posts` table reaches 2 billion rows. What do you do first, and what do you do last?",
         "Таблица `posts` выросла до 2 миллиардов строк. Что вы сделаете первым и что последним?"),
        ("How would you keep a like counter fast when one post is liked 10,000 times a second?",
         "Как сохранить быстрый счётчик лайков, когда один пост лайкают по 10 000 раз в секунду?"),
        ("Synchronous or asynchronous replication: what do you lose with each?",
         "Синхронная или асинхронная репликация: что вы теряете в каждом случае?"),
    ],
    figures=[
        dict(svg=arch({"a": (0, 0.8, "App servers", "worker"), "p": (1.3, 0.8, "PgBouncer\n(pooler)", "lb"),
                       "w": (2.8, 0, "Primary\n(all writes)", "db"), "r": (2.8, 1.6, "Replicas\n(reads)", "db")},
                      [("a", "p"), ("p", "w", "writes"), ("p", "r", "reads"), ("w", "r", "WAL stream", "dash")],
                      cw=135, bh=50),
             caption=("One primary takes the writes. Replicas copy its WAL and serve reads. The pooler keeps the "
                      "number of real connections small.",
                      "Один первичный узел принимает записи. Реплики копируют его WAL и отдают чтения. Пулер "
                      "держит число настоящих соединений небольшим."),
             after=3),
        dict(svg=table([["user_id", "created_at", "post id"],
                        ["7", "Jan 03", "91"], ["7", "Jan 09", "130"],
                        ["42", "Jan 01", "55"], ["42", "Jan 05", "78"], ["42", "Jan 12", "104"],
                        ["42", "Jan 20", "150"], ["90", "Jan 02", "61"]],
                       marks={(r, c): "g" for r in (3, 4, 5, 6) for c in range(3)}, cw=110, ch=26),
             caption=("The index (user_id, created_at) keeps rows sorted. All posts of user 42 (grey) sit next to "
                      "each other, already in time order.",
                      "Индекс (user_id, created_at) хранит строки отсортированными. Все посты пользователя 42 "
                      "(серые) лежат рядом и уже по порядку времени."),
             after="d1"),
        dict(svg=arch({"a": (0, 0.8, "Your\nINSERT", "client"), "b": (1.5, 0, "Buffer cache\n(memory)", "cache"),
                       "l": (1.5, 1.6, "WAL\n(disk, in order)", "db"), "d": (3.0, 0, "Data files\n(disk)", "db")},
                      [("a", "b", "1. change page"), ("a", "l", "2. log it,\nflush at COMMIT"),
                       ("b", "d", "3. later,\nin batches", "dash")], cw=150, rh=80, bh=50),
             caption=("The write path. The commit waits only for the sequential WAL flush. Data files are updated "
                      "later.",
                      "Путь записи. Коммит ждёт только последовательный сброс WAL. Файлы данных обновляются "
                      "позже."),
             after="d2"),
        dict(svg=sequence(["Buyer A", "Buyer B", "Row: event 7"],
                          [(0, 2, "FOR UPDATE: lock"), (1, 2, "FOR UPDATE: wait"), (0, 2, "seats = 0, COMMIT"),
                           (2, 1, "lock freed", "dash"), (1, 1, "re-read: seats = 0, stop")], cw=170),
             caption=("A row lock: buyer B waits until A commits, then sees the new value and does not oversell.",
                      "Блокировка строки: покупатель B ждёт, пока A закоммитит, затем видит новое значение и не "
                      "продаёт лишнего."),
             after="d3"),
    ],
)
