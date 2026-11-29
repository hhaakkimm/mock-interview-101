"""System-design rush 06: Database Indexing (Fundamentals). Source: devplus 21-core-concepts/06-db-indexing."""
from figs import *
from sdfigs import *


def btree_fig():
    """Two-level B-tree (fan-out 3 for the picture). Search for key 50 is highlighted."""
    out = []
    cw = 52
    # root: two keys
    rx, ry = 280 - cw, 14
    for i, k in enumerate((30, 60)):
        out.append(rect(rx + i * cw, ry, cw, 30, "g"))
        out.append(text(rx + i * cw + cw / 2, ry + 15, k, 14))
    out.append(text(rx - 8, ry + 15, "root page", 11, anchor="end", italic=True, fill="#444"))
    leaves = [(100, (5, 10, 20), None), (280, (30, 40, 50), 2), (460, (60, 70, 90), None)]
    ly = 120
    for cx, keys, hit in leaves:
        x0 = cx - 78
        for i, k in enumerate(keys):
            m = "d" if hit == i else ("g" if hit is not None else "w")
            out.append(rect(x0 + i * cw, ly, cw, 30, m))
            out.append(text(x0 + i * cw + cw / 2, ly + 15, k, 14, fill="#fff" if m == "d" else "#000"))
    # root -> leaves
    out.append(line(rx, ry + 30, 100, ly - 1, arrow=True))
    out.append(line(280, ry + 30, 280, ly - 1, arrow=True))
    out.append(line(rx + 2 * cw, ry + 30, 460, ly - 1, arrow=True))
    out.append(text(150, 74, "< 30", 11, italic=True))
    out.append(text(300, 76, "30 .. 59", 11, italic=True, anchor="start"))
    out.append(text(410, 74, ">= 60", 11, italic=True))
    # leaf links
    for a, b in ((100, 280), (280, 460)):
        out.append(line(a + 78, ly + 15, b - 78, ly + 15, arrow=True, back=True, sw=1))
    out.append(text(4, 166, "leaf pages are linked: a range scan just walks right", 11, anchor="start", italic=True, fill="#444"))
    # to the table row
    out.append(line(280 + cw, ly + 30, 340, 196, arrow=True))
    out.append(rect(250, 196, 180, 28, "w", rx=3))
    out.append(text(340, 210, "table row of key 50", 12))
    return svg(560, 232, *out)


def inverted_fig():
    out = []
    docs = ["doc1: B-trees are fast and reliable", "doc2: Hash tables are fast but limited",
            "doc3: B-trees handle range queries well"]
    out.append(text(110, 12, "Documents", 12, bold=True))
    for i, d in enumerate(docs):
        out.append(rect(4, 26 + i * 40, 250, 30, "w", rx=3))
        out.append(text(129, 41 + i * 40, d, 11.5))
    out.append(text(425, 12, "Inverted index: word -> documents", 12, bold=True))
    rows = [("b-trees", "doc1, doc3"), ("fast", "doc1, doc2"), ("reliable", "doc1"), ("hash", "doc2"),
            ("range", "doc3")]
    for i, (w, ds) in enumerate(rows):
        y = 26 + i * 28
        out.append(rect(300, y, 100, 26, "g"))
        out.append(text(350, y + 13, w, 12, bold=True))
        out.append(rect(400, y, 150, 26, "w"))
        out.append(text(475, y + 13, ds, 12))
    out.append(line(258, 76, 296, 76, arrow=True))
    out.append(text(278, 66, "analyze", 10.5))
    out.append(text(425, 176, 'query "fast b-trees": doc1,doc3 AND doc1,doc2 = doc1', 11, italic=True))
    return svg(560, 190, *out)


TOPIC = dict(
    level="Medium",
    group="Fundamentals",
    topics=["Indexes", "B-tree", "LSM tree", "Geospatial", "Full-text search"],
    title=("Database Indexing", "Индексы в базах данных"),
    statement=(
        "You work on a social app. The `posts` table has 200 million rows, about 200 bytes each (roughly 40 GB in "
        "total). The columns are `id`, `user_id`, `content`, `likes` and `created_at`.\n\n"
        "The profile page runs this query:\n\n"
        "`SELECT * FROM posts WHERE user_id = 123 ORDER BY created_at DESC LIMIT 20`\n\n"
        "Today it takes many seconds. Explain why it is slow, add the right index and say what that index costs. "
        "Then answer two product requests: search posts by a word inside the text, and find restaurants within "
        "5 km of the user.",
        "Вы работаете над соцсетью. В таблице `posts` 200 миллионов строк, около 200 байт каждая (примерно 40 ГБ "
        "всего). Колонки: `id`, `user_id`, `content`, `likes` и `created_at`.\n\n"
        "Страница профиля выполняет такой запрос:\n\n"
        "`SELECT * FROM posts WHERE user_id = 123 ORDER BY created_at DESC LIMIT 20`\n\n"
        "Сейчас он работает много секунд. Объясните, почему он медленный, добавьте подходящий индекс и скажите, "
        "чего этот индекс стоит. Потом ответьте на два запроса от продукта: поиск постов по слову внутри текста и "
        "поиск ресторанов в радиусе 5 км от пользователя.",
    ),
    examples="""\
Scale / Масштаб:
  200M rows x ~200 bytes = ~40 GB / 200 млн строк x ~200 байт = ~40 ГБ
  disk page 8 KB -> ~5M pages / страница диска 8 КБ -> ~5 млн страниц
  ~50 reads per 1 new post, ~2,000 inserts/s at peak / ~50 чтений на 1 новый пост, ~2 000 вставок/с в пике
  goal: profile query < 10 ms / цель: запрос профиля < 10 мс""",
    clarify=[
        ("Which query matters most? The profile feed: the last 20 posts of one user. It runs about 50 times for "
         "every new post that is written.",
         "Какой запрос самый важный? Лента профиля: последние 20 постов одного пользователя. Он выполняется "
         "примерно в 50 раз чаще, чем пишутся новые посты."),
        ("Which database? A relational one (for example PostgreSQL) on one primary server. 40 GB fits on one "
         "machine, so sharding is not the topic here.",
         "Какая база? Реляционная (например, PostgreSQL) на одном основном сервере. 40 ГБ помещаются на одну "
         "машину, так что шардирование здесь не обсуждаем."),
        ("Do rows change? Posts are almost never edited, but the `likes` counter changes all the time.",
         "Меняются ли строки? Посты почти не редактируют, а вот счётчик `likes` меняется постоянно."),
        ("Are the word search and the near-me search part of the same table? Treat them as follow-up requests and "
         "answer with the index type that fits each one.",
         "Поиск по слову и поиск рядом - это та же таблица? Считайте их дополнительными запросами и ответьте тем "
         "типом индекса, который подходит для каждого."),
    ],
    requirements=dict(
        nonfunctional=[
            ("The profile query finishes in under 10 ms (p99).",
             "Запрос профиля укладывается в 10 мс (p99)."),
            ("Inserts stay fast: about 2,000 per second at peak.",
             "Вставки остаются быстрыми: около 2 000 в секунду в пике."),
            ("Extra disk for indexes is acceptable, but not unlimited.",
             "Дополнительное место на диске под индексы допустимо, но не безгранично."),
        ],
        estimates=[
            ("Table size: 200M rows x 200 bytes = 40 GB, which is about 5M pages of 8 KB. A full scan reads all of "
             "them. Even at 2 GB per second of sequential reading that is about 20 seconds.",
             "Размер таблицы: 200 млн строк x 200 байт = 40 ГБ, то есть около 5 млн страниц по 8 КБ. Полный "
             "перебор читает их все. Даже при 2 ГБ в секунду последовательного чтения это около 20 секунд."),
            ("B-tree height: one 8 KB page holds about 400 keys. 400^3 = 64 million and 400^4 = 25.6 billion, so "
             "200M rows need 4 levels. The top levels stay in memory, so a lookup costs about 1-2 disk reads.",
             "Высота B-дерева: на странице 8 КБ помещается около 400 ключей. 400^3 = 64 млн, 400^4 = 25,6 млрд, "
             "поэтому для 200 млн строк нужно 4 уровня. Верхние уровни лежат в памяти, так что поиск стоит "
             "примерно 1-2 чтения с диска."),
            ("Index size: one entry (user_id 8 B + created_at 8 B + row pointer 8 B = 24 B) x 200M = about 5 GB.",
             "Размер индекса: одна запись (user_id 8 Б + created_at 8 Б + указатель на строку 8 Б = 24 Б) x 200 млн "
             "= около 5 ГБ."),
            ("Write cost: every insert also updates every index. A table with 3 indexes does 4 writes per insert "
             "(1 table + 3 indexes).",
             "Цена записи: каждая вставка обновляет и каждый индекс. Таблица с 3 индексами делает 4 записи на одну "
             "вставку (1 таблица + 3 индекса)."),
        ],
    ),
    data_model=dict(
        text=("One table. The primary key already creates a B-tree on `id`. The profile query needs one more index.",
              "Одна таблица. Первичный ключ уже создаёт B-дерево по `id`. Для запроса профиля нужен ещё один индекс."),
        code="""\
posts
  id          PRIMARY KEY            -- B-tree on id is created automatically
  user_id
  content
  likes
  created_at

CREATE INDEX idx_user_time ON posts (user_id, created_at DESC);""",
    ),
    solutions=[
        dict(name=("Weak: no index, scan the whole table", "Слабо: без индекса, перебор всей таблицы"),
             text=("The table is stored as a heap file: pages of rows in no special order, like a notebook where "
                   "you write entries as they come. To find the posts of user 123, the database loads every page "
                   "from disk into memory, checks every row, then sorts the matches by time.\n\n"
                   "The answer is correct, just very slow.",
                   "Таблица хранится как heap-файл: страницы со строками в произвольном порядке, как блокнот, куда "
                   "записи вносят по мере появления. Чтобы найти посты пользователя 123, база загружает с диска "
                   "в память каждую страницу, проверяет каждую строку, а потом сортирует найденное по времени.\n\n"
                   "Ответ верный, но очень медленный."),
             points=[
                 ("5M pages means tens of seconds. The cost is the same for a user with 3 posts and for a user "
                  "with 3,000.",
                  "5 млн страниц - это десятки секунд. Цена одна и та же для пользователя с 3 постами и с 3 000."),
                 ("It grows with the table: twice as many rows means twice as slow.",
                  "Цена растёт вместе с таблицей: строк вдвое больше - запрос вдвое медленнее."),
                 ("Disk is slow even when it is an SSD: reading from memory takes about 0.0001 ms, from an SSD "
                  "about 0.1 ms, and random reads are slower than sequential ones.",
                  "Диск медленный даже если это SSD: чтение из памяти занимает около 0,0001 мс, с SSD около "
                  "0,1 мс, а случайные чтения медленнее последовательных."),
             ]),
        dict(name=("Good: a B-tree index on `user_id`", "Хорошо: B-дерево по `user_id`"),
             text=("An index is a second, smaller structure kept in sorted order, with pointers to table rows. Think "
                   "of the index at the back of a book: you do not read every page to find a word.\n\n"
                   "With a B-tree on `user_id` the database finds user 123 in about 4 page reads and gets pointers "
                   "to all their rows. But it still has to fetch every post of that user and sort them by time. "
                   "That is fine for a user with 50 posts. For a heavy user with 50,000 posts it reads 50,000 rows "
                   "to show 20.",
                   "Индекс - это вторая, меньшая структура в отсортированном виде, с указателями на строки "
                   "таблицы. Представьте алфавитный указатель в конце книги: чтобы найти слово, не нужно читать "
                   "все страницы.\n\n"
                   "С B-деревом по `user_id` база находит пользователя 123 примерно за 4 чтения страниц и получает "
                   "указатели на все его строки. Но ей всё равно надо достать каждый пост этого пользователя и "
                   "отсортировать по времени. Для пользователя с 50 постами это нормально. Для активного "
                   "пользователя с 50 000 постов придётся прочитать 50 000 строк ради 20."),
             points=[
                 ("A big win already: from 5M pages to a handful for a typical user.",
                  "Уже большой выигрыш: от 5 млн страниц до нескольких для обычного пользователя."),
                 ("It does not help `ORDER BY created_at`, so the sort still happens after reading all rows.",
                  "Не помогает с `ORDER BY created_at`, сортировка по-прежнему идёт после чтения всех строк."),
                 ("Two separate indexes (`user_id` and `created_at`) do not fix it. The database picks one and "
                  "filters or merges with the other. The index on time alone is a strip across all users.",
                  "Два отдельных индекса (по `user_id` и по `created_at`) это не лечат. База выбирает один и "
                  "фильтрует или сливает результат с другим. Индекс только по времени - это полоса через всех "
                  "пользователей."),
             ]),
        dict(name=("Strong: a composite index on (user_id, created_at)",
                   "Сильно: составной индекс по (user_id, created_at)"),
             text=("A composite index sorts entries by `user_id` first and by `created_at` second. All posts of one "
                   "user sit side by side and are already in time order.\n\n"
                   "The database goes to the last entry of user 123 and reads 20 entries backwards. There is no "
                   "sort and no extra rows. The cost is about 4 page reads to find the place, 1-2 more for the "
                   "entries and 20 row fetches. That is a few milliseconds, even for the heaviest user.",
                   "Составной индекс сортирует записи сначала по `user_id`, потом по `created_at`. Все посты одного "
                   "пользователя лежат рядом и уже по порядку времени.\n\n"
                   "База идёт к последней записи пользователя 123 и читает 20 записей назад. Сортировки нет, "
                   "лишних строк нет. Цена: около 4 чтений страниц, чтобы найти место, ещё 1-2 для записей и 20 "
                   "обращений к строкам. Это несколько миллисекунд, даже для самого активного пользователя."),
             points=[
                 ("Column order matters. The index serves queries that filter on a prefix: `user_id`, or "
                  "`user_id` + `created_at`. A query that filters only on `created_at` cannot use it.",
                  "Порядок колонок важен. Индекс обслуживает запросы по префиксу: `user_id` или `user_id` + "
                  "`created_at`. Запрос только по `created_at` им воспользоваться не может."),
                 ("It costs about 5 GB of disk and one extra write for every insert.",
                  "Цена: около 5 ГБ диска и одна дополнительная запись на каждую вставку."),
                 ("Optional: `INCLUDE (likes)` makes it a covering index, so the query is answered from the index "
                  "alone. But `likes` changes all the time, so the index is rewritten often. Use it only if you "
                  "measured a need.",
                  "По желанию: `INCLUDE (likes)` делает его покрывающим, и запрос отвечает из одного индекса. Но "
                  "`likes` меняется постоянно, и индекс будет часто перезаписываться. Берите его, только если "
                  "измерили, что нужно."),
             ]),
    ],
    deep_dives=[
        dict(title=("How does a B-tree work, and what does an index cost?",
                    "Как устроено B-дерево и чего стоит индекс?"),
             text=("A B-tree is a tree where each node is one disk page holding hundreds of sorted keys. The keys "
                   "split the range: for example, \"less than 30\", \"30 to 59\", \"60 and more\". Each range points "
                   "to a child page. The leaves hold the keys with pointers to table rows, and the leaves are "
                   "linked, so a range scan just walks to the right.\n\n"
                   "All leaves are at the same depth, and the tree stays balanced after inserts and deletes. With "
                   "about 400 keys per page, 3 levels hold 64 million entries and 4 levels hold 25.6 billion. "
                   "So for 200M rows we read about 4 pages, and the upper ones are already in memory.\n\n"
                   "The price: an index takes disk space, sometimes nearly as much as the data. Every INSERT, every "
                   "UPDATE of an indexed column and every DELETE must also update every index. So index the queries "
                   "you really run, and drop indexes that nobody uses. Skip indexes on tiny tables (a few hundred "
                   "rows) and on write-heavy tables that are rarely read, like a log.",
                   "B-дерево - это дерево, где каждый узел - одна страница диска с сотнями отсортированных ключей. "
                   "Ключи делят диапазон на части, например: \"меньше 30\", \"от 30 до 59\", \"60 и больше\". "
                   "Каждая часть ведёт на дочернюю страницу. В листьях лежат ключи с указателями на строки "
                   "таблицы, а листья связаны между собой, поэтому перебор диапазона - просто движение вправо.\n\n"
                   "Все листья на одной глубине, и дерево остаётся сбалансированным после вставок и удалений. При "
                   "400 ключах на странице 3 уровня вмещают 64 млн записей, а 4 уровня - 25,6 млрд. Значит, для "
                   "200 млн строк мы читаем около 4 страниц, и верхние уже в памяти.\n\n"
                   "Цена: индекс занимает место на диске, иногда почти столько же, сколько сами данные. Каждый "
                   "INSERT, каждый UPDATE индексируемой колонки и каждый DELETE обновляет и каждый индекс. Поэтому "
                   "индексируйте запросы, которые реально выполняются, и удаляйте индексы, которыми никто не "
                   "пользуется. Не нужны индексы на крошечных таблицах (несколько сотен строк) и на таблицах, куда "
                   "много пишут и мало читают, например на логе."),
             points=[
                 ("A B-tree handles equality (`=`), ranges (`>`, `BETWEEN`), prefix match (`LIKE 'abc%'`) and "
                  "`ORDER BY`. That is why PostgreSQL, MySQL and MongoDB use it by default. When in doubt, pick a "
                  "B-tree.",
                  "B-дерево справляется с равенством (`=`), диапазонами (`>`, `BETWEEN`), префиксом "
                  "(`LIKE 'abc%'`) и `ORDER BY`. Поэтому PostgreSQL, MySQL и MongoDB берут его по умолчанию. "
                  "Сомневаетесь - выбирайте B-дерево."),
                 ("A PRIMARY KEY or UNIQUE constraint creates a B-tree for you.",
                  "PRIMARY KEY или UNIQUE создают B-дерево автоматически."),
                 ("Check with `EXPLAIN` that the database really uses the index.",
                  "Проверяйте через `EXPLAIN`, что база действительно использует индекс."),
             ]),
        dict(title=("What if writes dominate? B-tree, LSM tree and hash index",
                    "А если пишут больше, чем читают? B-дерево, LSM-дерево и хеш-индекс"),
             text=("Imagine a metrics system with 100,000 writes per second. For every write a B-tree must find the "
                   "right page, read it, change it and write it back. That is random disk access, and at this rate "
                   "it becomes the bottleneck.\n\n"
                   "An LSM tree (log-structured merge tree) turns many small random writes into a few big "
                   "sequential ones. A write goes to two places: a sorted buffer in memory (the memtable) and an "
                   "append-only log on disk (the write-ahead log, so nothing is lost after a crash). When the "
                   "memtable is full, it is saved to disk in one go as an immutable sorted file (an SSTable). In the "
                   "background, compaction merges old files and removes deleted and duplicate entries.\n\n"
                   "The cost moves to reads: a key may sit in the memtable or in any of many files. Bloom filters "
                   "(a tiny structure that says \"definitely not in this file\") and sparse indexes let us skip "
                   "most files. Cassandra and RocksDB are built on LSM trees.\n\n"
                   "A hash index is a hash table on disk. It is very fast for exact match but useless for ranges "
                   "and sorting. A B-tree is almost as fast for equality, so hash indexes are rare outside "
                   "in-memory stores such as Redis.",
                   "Представьте систему метрик со 100 000 записей в секунду. Для каждой записи B-дерево должно найти "
                   "нужную страницу, прочитать её, изменить и записать обратно. Это случайный доступ к диску, и на "
                   "такой скорости он становится узким местом.\n\n"
                   "LSM-дерево (log-structured merge tree) превращает много мелких случайных записей в несколько "
                   "больших последовательных. Запись идёт в два места: в отсортированный буфер в памяти (memtable) "
                   "и в журнал на диске, куда только дописывают (write-ahead log, чтобы ничего не потерять после "
                   "сбоя). Когда memtable заполнен, он за один раз сохраняется на диск как неизменяемый "
                   "отсортированный файл (SSTable). В фоне compaction сливает старые файлы и убирает удалённые и "
                   "дублирующиеся записи.\n\n"
                   "Цена переезжает на чтение: ключ может лежать в memtable или в любом из многих файлов. "
                   "Фильтры Блума (крошечная структура, которая говорит \"точно нет в этом файле\") и разреженные "
                   "индексы позволяют пропустить почти все файлы. На LSM-деревьях построены Cassandra и RocksDB.\n\n"
                   "Хеш-индекс - это хеш-таблица на диске. Он очень быстр для точного совпадения, но бесполезен для "
                   "диапазонов и сортировки. B-дерево почти так же быстро для равенства, поэтому хеш-индексы редки "
                   "вне in-memory хранилищ вроде Redis."),
             points=[
                 ("Rule of thumb: user-facing reads and mixed load use a B-tree. Heavy ingestion (metrics, logs, "
                  "events) fits an LSM tree.",
                  "Правило: чтения для пользователей и смешанная нагрузка - B-дерево. Поток записей (метрики, "
                  "логи, события) подходит для LSM-дерева."),
                 ("In an LSM store the whole table is sorted by the primary key. Lookups by that key are very "
                  "fast; secondary indexes are harder.",
                  "В LSM-хранилище вся таблица отсортирована по первичному ключу. Поиск по нему очень быстрый, а "
                  "вторичные индексы сложнее."),
                 ("Do not oversell hash indexes in an interview. They are rare in production.",
                  "Не раздувайте тему хеш-индексов на интервью. В продакшене они редки."),
             ]),
        dict(title=("Search by word and search near me", "Поиск по слову и поиск рядом"),
             text=("Search by word. `WHERE content LIKE '%database%'` cannot use a B-tree, because we do not know "
                   "how the text starts. We need an inverted index. A normal index says \"document -> words\". An "
                   "inverted one says \"word -> list of documents\", like the index at the back of a textbook. "
                   "Search engines such as Elasticsearch first cut the text into tokens, make them lowercase, drop "
                   "stop words (\"the\", \"and\") and reduce words to a root (stemming), so \"Databases\" finds "
                   "\"database\". The cost is a lot of disk space, and one changed document updates every word in "
                   "it.\n\n"
                   "Search near me. A B-tree on latitude plus a B-tree on longitude does not work: each one returns "
                   "a long strip around the globe, and the database must intersect two huge sets to get a small "
                   "circle. We need an index that understands 2D. Geohash turns (lat, lon) into a short string such "
                   "as `9q8yy`: the world is cut into cells again and again, and every extra character is a "
                   "smaller cell. Nearby places usually share the same prefix, so an ordinary B-tree on that string "
                   "finds them with a prefix range scan. Search the cell and its neighbours, because two close "
                   "points can sit on different sides of a cell border. Redis `GEOSEARCH` works this way.\n\n"
                   "Quadtrees and R-trees are tree-based alternatives. R-trees (PostGIS, MySQL) are the standard in "
                   "databases and can also store shapes, such as delivery zones.",
                   "Поиск по слову. `WHERE content LIKE '%database%'` не может использовать B-дерево, потому что мы "
                   "не знаем, как начинается текст. Нужен инвертированный индекс. Обычный индекс говорит "
                   "\"документ -> слова\". Инвертированный говорит \"слово -> список документов\", как "
                   "предметный указатель в конце учебника. Поисковики вроде Elasticsearch сначала режут текст на "
                   "токены, приводят к нижнему регистру, выкидывают стоп-слова (\"и\", \"в\") и сводят слова к "
                   "корню (stemming), так что \"Databases\" находит \"database\". Цена: много места на диске, а "
                   "один изменённый документ обновляет записи по каждому своему слову.\n\n"
                   "Поиск рядом. B-дерево по широте плюс B-дерево по долготе не работают: каждое возвращает длинную "
                   "полосу вокруг земного шара, и базе придётся пересекать два огромных множества, чтобы получить "
                   "маленький круг. Нужен индекс, который понимает 2D. Geohash превращает (широта, долгота) в "
                   "короткую строку вроде `9q8yy`: мир режется на ячейки снова и снова, и каждый лишний символ - "
                   "ячейка поменьше. Близкие места обычно имеют общий префикс, поэтому обычное B-дерево по этой "
                   "строке находит их перебором диапазона по префиксу. Ищите в своей ячейке и в соседних, потому "
                   "что две близкие точки могут оказаться по разные стороны границы ячеек. Так работает Redis "
                   "`GEOSEARCH`.\n\n"
                   "Квадродеревья и R-деревья - альтернативы на основе деревьев. R-деревья (PostGIS, MySQL) стали "
                   "стандартом в базах и умеют хранить ещё и фигуры, например зоны доставки."),
             points=[
                 ("In an interview, explain why the plain index fails, then name one fix. You do not need all three "
                  "spatial structures.",
                  "На интервью объясните, почему обычный индекс не подходит, и назовите одно решение. Все три "
                  "пространственные структуры знать не обязательно."),
                 ("Full-text search is the signal to say \"inverted index\" (Elasticsearch, Lucene).",
                  "Полнотекстовый поиск - сигнал сказать \"инвертированный индекс\" (Elasticsearch, Lucene)."),
             ]),
    ],
    hints=[
        ("Without an index, how many pages must the database read to find user 123? Roughly how long does it take?",
         "Сколько страниц должна прочитать база, чтобы найти пользователя 123 без индекса? Сколько это примерно "
         "времени?"),
        ("If we index only `user_id`, what work is still left for the query? Think about 50,000 posts and "
         "`LIMIT 20`.",
         "Если проиндексировать только `user_id`, какая работа всё ещё остаётся запросу? Подумайте про 50 000 "
         "постов и `LIMIT 20`."),
        ("In an index on (user_id, created_at), in what order are the entries stored? Would the same index help a "
         "query that filters only by `created_at`?",
         "В каком порядке хранятся записи в индексе по (user_id, created_at)? Поможет ли тот же индекс запросу "
         "только по `created_at`?"),
        ("What do you pay for every new index, and when would you not add one?",
         "Чем вы платите за каждый новый индекс и когда его не стоит добавлять?"),
    ],
    rubric=[
        ("Junior: explains that an index avoids a full scan and adds an index on `user_id`.",
         "Начинающий: объясняет, что индекс избавляет от полного перебора, и добавляет индекс по `user_id`."),
        ("Mid-level: builds the composite (user_id, created_at), explains why column order matters and knows that "
         "indexes cost disk space and write speed.",
         "Middle: строит составной (user_id, created_at), объясняет, почему важен порядок колонок, и знает, что "
         "индексы стоят места на диске и скорости записи."),
        ("Senior: explains the B-tree and estimates its height and size from the numbers, compares it with LSM "
         "and hash indexes, avoids over-indexing and reads query plans.",
         "Senior: объясняет B-дерево и оценивает его высоту и размер по цифрам, сравнивает с LSM и хеш-индексами, "
         "не индексирует лишнего и читает планы запросов."),
        ("Staff: picks the index type by workload (inverted for text, geohash or R-tree for location, LSM for "
         "ingestion) and plans online index builds and unused-index cleanup.",
         "Staff: выбирает тип индекса по нагрузке (инвертированный для текста, geohash или R-дерево для "
         "координат, LSM для потока записей) и планирует построение индексов без остановки и чистку "
         "неиспользуемых."),
    ],
    pitfalls=[
        ("Indexing every column \"just in case\". Writes get slower and the disk fills up.",
         "Индексировать каждую колонку \"на всякий случай\". Запись замедляется, диск заполняется."),
        ("Putting the columns of a composite index in the wrong order, so the main query cannot use it.",
         "Поставить колонки составного индекса в неправильном порядке, и главный запрос не может его "
         "использовать."),
        ("Expecting a B-tree to help with `LIKE '%word%'` or with two separate indexes on latitude and longitude.",
         "Ждать, что B-дерево поможет с `LIKE '%word%'` или что хватит двух отдельных индексов по широте и долготе."),
        ("Never checking `EXPLAIN`. On a tiny table the database may ignore the index, and some queries cannot "
         "use it at all.",
         "Никогда не смотреть `EXPLAIN`. На крошечной таблице база может проигнорировать индекс, а некоторые "
         "запросы им вообще не воспользуются."),
    ],
    followups=[
        ("How would you add this index to a live 40 GB table without blocking writes?",
         "Как добавить этот индекс на живую таблицу в 40 ГБ, не блокируя запись?"),
        ("A user has 50 million posts. How would you page through them without `OFFSET`?",
         "У пользователя 50 миллионов постов. Как листать их без `OFFSET`?"),
        ("How would you find posts of user 123 that contain the word \"sale\"?",
         "Как найти посты пользователя 123, содержащие слово \"sale\"?"),
    ],
    figures=[
        dict(svg=table([["user_id", "created_at", "row"], [122, "Mar 02", "p81"], [122, "Mar 20", "p16"],
                        [123, "Jan 04", "p07"], [123, "Feb 11", "p52"], [123, "Mar 08", "p90"],
                        [123, "Mar 15", "p33"], [124, "Jan 19", "p64"]],
                       marks={(3, 0): "g", (3, 1): "g", (3, 2): "g", (4, 0): "g", (4, 1): "g", (4, 2): "g",
                              (5, 0): "g", (5, 1): "g", (5, 2): "g", (6, 0): "g", (6, 1): "g", (6, 2): "g"},
                       cw=110, ch=28),
             caption=("Index (user_id, created_at) is sorted by user, then by time. Posts of user 123 sit "
                      "together (grey). For the 20 newest, we jump to the end of that block and read backwards. "
                      "(Only 4 posts are drawn here.)",
                      "Индекс (user_id, created_at) отсортирован по пользователю, потом по времени. Посты "
                      "пользователя 123 лежат рядом (серые). Для 20 новых мы прыгаем в конец этого блока и читаем "
                      "назад. (Здесь нарисовано всего 4 поста.)"),
             after=3),
        dict(svg=btree_fig(),
             caption=("A B-tree, simplified to 3 keys per page. Search for 50: the root says \"30 to 59\", so go to "
                      "the middle leaf, find 50 and follow its pointer to the table row. Real pages hold about "
                      "400 keys, so 4 levels cover 200M rows.",
                      "B-дерево, упрощённое до 3 ключей на страницу. Ищем 50: корень говорит \"от 30 до 59\", идём "
                      "в средний лист, находим 50 и по указателю попадаем в строку таблицы. В настоящих "
                      "страницах около 400 ключей, поэтому 4 уровней хватает на 200 млн строк."),
             after="d1"),
        dict(svg=arch({"w": (0, 0.5, "Write", "client"), "wal": (1.5, 0, "Log on disk\n(append only)"),
                       "m": (1.5, 1, "Memtable\n(RAM, sorted)", "cache"),
                       "s": (1.5, 2, "SSTable files\n(sorted, on disk)", "db"),
                       "c": (1.5, 3, "Fewer, bigger\nfiles", "db")},
                      [("w", "wal", "1. append"), ("w", "m", "2. insert"), ("m", "s", "flush when full"),
                       ("s", "c", "compaction (background)")], cw=130, rh=96, bh=54),
             caption=("Write path of an LSM tree: append to a log, insert into memory, flush to a sorted file, "
                      "merge files later. Reads check the memtable first, then files from newest to oldest, "
                      "skipping files with Bloom filters.",
                      "Путь записи LSM-дерева: дописать в журнал, вставить в память, сбросить в отсортированный "
                      "файл, позже слить файлы. Чтение смотрит сначала memtable, потом файлы от новых к старым, "
                      "пропуская файлы через фильтры Блума."),
             after="d2"),
        dict(svg=inverted_fig(),
             caption=("An inverted index maps each word to the documents that contain it. A query with two words "
                      "is an intersection of two short lists.",
                      "Инвертированный индекс сопоставляет каждому слову документы, где оно встречается. Запрос "
                      "из двух слов - это пересечение двух коротких списков."),
             after="d3"),
    ],
)
