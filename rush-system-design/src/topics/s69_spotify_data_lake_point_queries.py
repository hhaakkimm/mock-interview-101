"""In the wild: how Spotify serves single-key lookups from an exabyte Parquet data lake (RAP index)."""
from figs import *
from sdfigs import *


def _funnel_fig():
    """How many files one lookup has to consider after each step (log-like widths)."""
    rows = [("All files in a 90-day window", "90,000", 440, "w"), ("After bucketing by user", "90", 260, "g"),
            ("After Bloom filters", "~12", 150, "g"), ("With the RAP index", "exact rows", 90, "d")]
    o = []
    for i, (lab, n, w, f) in enumerate(rows):
        y = 8 + i * 48
        x = 20 + (440 - w) / 2
        o.append(rect(x, y, w, 36, f, rx=3))
        o.append(text(x + w / 2, y + 18, n, 13, bold=True))
        o.append(text(490, y + 18, lab, 11, anchor="start"))
        if i < 3:
            o.append(line(240, y + 37, 240, y + 47, arrow=True))
    return svg(640, 200, *o)


def _reads_fig():
    """Left: 5 dependent reads. Right: one index lookup, then 3 independent reads in parallel."""
    o = [text(120, 10, "Without an index", 13, bold=True), text(430, 10, "With the RAP index", 13, bold=True)]
    steps = ["1. read the footer", "2. read row-group info", "3. scan the key column", "4. read page index",
             "5. read the data page"]
    for i, s in enumerate(steps):
        y = 26 + i * 42
        o.append(rect(30, y, 180, 28, "w", rx=3))
        o.append(text(120, y + 14, s, 11))
        if i < 4:
            o.append(line(120, y + 29, 120, y + 41, arrow=True))
    o.append(text(120, 244, "each read waits for the one before", 11, italic=True))
    o.append(line(262, 22, 262, 250, dash=True, color="#777", sw=1))
    o.append(rect(320, 56, 220, 30, "g", rx=3))
    o.append(text(430, 71, "1. index lookup: user 42", 11))
    for i, lab in enumerate(("file A, rows 5-9", "file B, rows 2-4", "file C, rows 0-3")):
        x = 292 + i * 94
        o.append(rect(x, 142, 90, 40, "w", rx=3))
        o.append(text(x + 45, 156, "2. ranged read", 10))
        o.append(text(x + 45, 171, lab, 10))
        o.append(line(430, 87, x + 45, 140, arrow=True))
    o.append(text(430, 214, "three reads at the same time", 11, italic=True))
    return svg(580, 260, *o)


def _pages_fig():
    """Pages of a Parquet column. Black squares are rows of user 42. Before: scattered. After: one page."""
    o = [text(140, 10, "Before: rows spread out", 13, bold=True), text(440, 10, "After: sorted, page break per key", 13, bold=True)]
    before = [1, 0, 2, 3, 1, 2]  # position of the black row in each page
    for i, pos in enumerate(before):
        x = 20 + i * 44
        o.append(rect(x, 30, 40, 76, "w"))
        for r in range(4):
            o.append(rect(x + 6, 36 + r * 17, 28, 13, "k" if r == pos else "g", sw=0.8))
        o.append(text(x + 20, 120, "p%d" % (i + 1), 10))
    o.append(text(140, 146, "6 big pages read for 6 rows", 11, italic=True))
    o.append(line(300, 22, 300, 160, dash=True, color="#777", sw=1))
    for i, (n, cnt) in enumerate((("u41", 3), ("u42", 3), ("u43", 3), ("u44", 2))):
        x = 320 + i * 62
        o.append(rect(x, 30, 56, 76, "w"))
        for r in range(4):
            f = "w" if r >= cnt else ("k" if n == "u42" else "g")
            o.append(rect(x + 8, 36 + r * 17, 40, 13, f if r < cnt else "w", sw=0.8 if r < cnt else 0))
        o.append(text(x + 28, 120, n, 10))
    o.append(text(440, 146, "1 small page read, only user 42", 11, italic=True))
    return svg(580, 162, *o)


TOPIC = dict(
    level="Hard",
    group="In the wild",
    topics=["Data lake", "Indexing", "Parquet", "Bloom filter", "Point queries"],
    title=("Spotify Data Lake Point Queries", "Точечные запросы к data lake в Spotify"),
    statement=(
        "You work at Spotify. Every song a user plays becomes an event. All events are kept for years in a data "
        "lake: huge files in cheap object storage (such as Google Cloud Storage), in a format called Parquet. "
        "Analysts and machine-learning jobs scan these files in bulk, and that works well.\n\n"
        "Now a product feature, or an AI agent, asks one small question while a page is loading: \"what did "
        "user 42 listen to this summer?\" That is a point query: a few rows out of billions. The lake is built "
        "for scans, so it is terrible at this.\n\n"
        "The usual fix is to copy the data into a fast database such as Bigtable or DynamoDB. But that is a "
        "second copy, priced per gigabyte, so teams ration what they put online. Design a way to answer point "
        "queries straight from the lake files, without a second copy. This is a real case, and the text marks "
        "what Spotify did.",
        "Вы работаете в Spotify. Каждое проигранное пользователем произведение становится событием. Все "
        "события годами хранятся в data lake: огромные файлы в дешёвом объектном хранилище (например, Google "
        "Cloud Storage) в формате Parquet. Аналитики и ML-задачи сканируют эти файлы целиком, и это "
        "работает хорошо.\n\n"
        "Теперь функция продукта или AI-агент задаёт маленький вопрос, пока страница ещё грузится: \"что "
        "слушал пользователь 42 этим летом?\" Это точечный запрос (point query): несколько строк из "
        "миллиардов. Lake рассчитан на сканирование, поэтому с этим он справляется ужасно.\n\n"
        "Обычное решение - скопировать данные в быструю базу вроде Bigtable или DynamoDB. Но это вторая "
        "копия с оплатой за гигабайт, поэтому команды экономят и кладут онлайн не всё. Спроектируйте способ "
        "отвечать на точечные запросы прямо из файлов lake, без второй копии. Это реальный случай, и в тексте "
        "отмечено, что сделал Spotify."),
    examples="""\
Scale / Масштаб:
  exabytes of data in object storage / экзабайты данных в объектном хранилище
  ~1,000 Parquet files per day / ~1 000 Parquet-файлов в день
  90-day window = 90,000 candidate files / окно 90 дней = 90 000 файлов-кандидатов
  Example / Пример: all plays of user 42 over a summer / все прослушивания пользователя 42 за лето""",
    clarify=[
        ("Is a second copy allowed? No. That is the point: one copy of the data, read by BigQuery for reports "
         "and by the online lookup.",
         "Можно ли вторую копию? Нет, в этом и смысл: одна копия данных, которую читает BigQuery для отчётов и "
         "онлайн-поиск."),
        ("Can we change how files are written? Yes, but the files must stay standard Parquet, so every other "
         "reader keeps working, and we cannot rewrite the pipelines.",
         "Можно ли менять способ записи файлов? Да, но файлы должны остаться стандартным Parquet, чтобы все "
         "остальные читатели работали, а конвейеры переписывать нельзя."),
        ("How fast is \"online\"? Fast enough for a page that is loading, so roughly a storage read, not a "
         "distributed query. Spotify published no latency number, so agree on a target with the "
         "interviewer.",
         "Насколько быстро значит \"онлайн\"? Достаточно для загружающейся страницы, то есть примерно как одно "
         "чтение из хранилища, а не распределённый запрос. Spotify не опубликовал цифр задержки, поэтому "
         "согласуйте цель с интервьюером."),
        ("Is there one lookup key? Mostly yes, like `user_id`. Sometimes a second key is needed, like "
         "`seller_id` instead of `buyer_id`.",
         "Ключ поиска один? В основном да, например `user_id`. Иногда нужен второй ключ, например "
         "`seller_id` вместо `buyer_id`."),
    ],
    requirements=dict(
        functional=[
            ("Look up all rows for one key (for example `user_id`) in a date range, directly from the lake "
             "files.",
             "Найти все строки одного ключа (например, `user_id`) за период прямо в файлах lake."),
            ("Support a second lookup key later, without rewriting the data.",
             "Позже поддержать второй ключ поиска без переписывания данных."),
        ],
        nonfunctional=[
            ("Latency close to one storage read, not a distributed analytical job.",
             "Задержка близка к одному чтению из хранилища, а не к распределённой аналитической задаче."),
            ("No second copy of the data, and no rewrite of existing pipelines.",
             "Никакой второй копии данных и никакой переделки существующих конвейеров."),
            ("The index must be cheap to maintain: append new data without rebuilding everything.",
             "Индекс должен быть дешёвым в поддержке: новые данные добавляются без полной перестройки."),
        ],
        estimates=[
            ("A day lands in about 1,000 files. A 90-day question touches 90 x 1,000 = 90,000 candidate files, "
             "which is gigabytes to terabytes. Impossible online.",
             "День даёт около 1 000 файлов. Вопрос за 90 дней затрагивает 90 x 1 000 = 90 000 файлов-"
             "кандидатов, то есть гигабайты или терабайты. Онлайн это невозможно."),
            ("A Parquet page can be about 4 MB, while the wanted row is about 100 bytes. We read 40,000 times "
             "more than we need.",
             "Страница Parquet может быть около 4 МБ, а нужная строка - около 100 байт. Мы читаем в 40 000 раз "
             "больше, чем нужно."),
            ("A GCS request takes 30-100 ms. So the storage itself is not the problem: the work around the "
             "read is.",
             "Запрос к GCS занимает 30-100 мс. Значит, проблема не в самом хранилище, а в работе вокруг "
             "чтения."),
        ],
    ),
    data_model=dict(
        text=("Two things matter. The folder layout of the data files, and the entries of the external index "
              "(Spotify calls it RAP, Random Access Parquet). The index is a multimap: one key has a list of "
              "entries, because one user appears in many files.",
              "Важны две вещи: раскладка папок с файлами данных и записи внешнего индекса (Spotify называет его "
              "RAP, Random Access Parquet). Индекс - это multimap: у одного ключа список записей, потому что "
              "один пользователь встречается во многих файлах."),
        code="""\
data files    date=2026-07-14/bucket=0427/part-00031.parquet
              (bucket = hash(user_id) % 1000)

RAP index     key -> list of entries
  key         can be compound: (user_id, date)
  file        a small number (ordinal), not the full path
  rows        row numbers inside that file
  count       optional: lets a reader paginate""",
    ),
    solutions=[
        dict(name=("Weak: query the lake with BigQuery or Trino", "Слабо: запрашивать lake через BigQuery или Trino"),
             text=("The files are already there, so just run `SELECT ... WHERE user_id = 42` in a query "
                   "engine. It reads files where they sit.\n\n"
                   "Parquet stores data column by column, cut into row groups and pages, with a footer that "
                   "says where things are. That layout is great for \"average listening time by country\": "
                   "read two columns, skip the rest. It does nothing for one person's rows, which are "
                   "scattered over many files.",
                   "Файлы уже лежат, значит, просто запускаем `SELECT ... WHERE user_id = 42` в "
                   "движке запросов. Он читает файлы на месте.\n\n"
                   "Parquet хранит данные по колонкам, нарезанным на row groups и страницы, и в конце файла "
                   "есть footer с картой. Такая раскладка отлична для вопроса \"среднее время прослушивания "
                   "по странам\": читаем две колонки, остальное пропускаем. Для строк одного человека, "
                   "разбросанных по многим файлам, она ничего не даёт."),
             points=[
                 ("You drag whole pages off storage to get a few hundred bytes.",
                  "Вы тащите с хранилища целые страницы ради нескольких сотен байт."),
                 ("You also pay for a full distributed query plan, even for a single row.",
                  "Вы также платите за полный план распределённого запроса даже ради одной строки."),
             ]),
        dict(name=("Good: copy the hot data into Bigtable or DynamoDB (the usual fix)",
                   "Хорошо: скопировать нужные данные в Bigtable или DynamoDB (обычное решение)"),
             text=("A pipeline copies whatever must be fast into a lookup database keyed by user. Lookups "
                   "become fast and simple. This is what most mature companies have a few clicks away, and "
                   "what online features did here. It is generic practice, not Spotify's new idea.\n\n"
                   "The price: a second copy that is billed per gigabyte, plus a pipeline to keep it fresh. "
                   "Teams get budgets or goals to shrink it, so they ration what is worth serving online. "
                   "Everything else stays in the lake: still there, but too slow to serve a page.",
                   "Конвейер копирует всё, что должно быть быстрым, в базу для поиска по ключу пользователя. "
                   "Поиск становится быстрым и простым. Это то, что в зрелых компаниях включается парой "
                   "кликов и то, что делали онлайн-функции. Это общая практика, а не новая идея Spotify.\n\n"
                   "Цена: вторая копия с оплатой за гигабайт и конвейер, который держит её свежей. У команд "
                   "появляются бюджеты или цели её уменьшить, и они выбирают, что стоит отдавать онлайн. Всё "
                   "остальное остаётся в lake: оно есть, но слишком медленное для страницы."),
             points=[
                 ("Cost grows with every extra gigabyte, so the full history never gets online.",
                  "Стоимость растёт с каждым гигабайтом, поэтому полная история никогда не попадает онлайн."),
                 ("AI agents ask far more questions than people, so the rationing hurts more every year.",
                  "AI-агенты задают куда больше вопросов, чем люди, поэтому нехватка бьёт всё сильнее."),
             ]),
        dict(name=("Strong: one copy, prune the files, add an external index (Spotify's RAP)",
                   "Сильно: одна копия, отсечение файлов и внешний индекс (RAP от Spotify)"),
             text=("Keep the single copy in the lake and make it searchable in three layers. First, shrink "
                   "the candidate files with folder layout and Bloom filters: 90,000 files become about 12. "
                   "Second, add an index that sits outside the files and says exactly which file and rows "
                   "hold a key. Third, change how new files are written so each read is tiny.\n\n"
                   "The same files that BigQuery scans for a weekly report now answer one person's question "
                   "at roughly the cost of a storage read. No second copy, no rewritten pipeline.",
                   "Оставляем единственную копию в lake и делаем её searchable в три слоя. Первый: сокращаем "
                   "файлы-кандидаты раскладкой папок и Bloom-фильтрами, 90 000 файлов превращаются примерно в "
                   "12. Второй: добавляем индекс вне файлов, который точно говорит, в каком файле и в каких "
                   "строках лежит ключ. Третий: меняем способ записи новых файлов, чтобы каждое чтение было "
                   "крошечным.\n\n"
                   "Те же файлы, которые BigQuery сканирует для недельного отчёта, теперь отвечают на вопрос "
                   "об одном человеке примерно по цене чтения из хранилища. Никакой второй копии и "
                   "переписанных конвейеров."),
             points=[
                 ("It bolts onto the existing infrastructure instead of migrating it. Real companies adapt "
                  "around their big bets this way.",
                  "Оно надстраивается над существующей инфраструктурой, а не мигрирует её. Так реальные "
                  "компании приспосабливаются вокруг своих больших решений."),
                 ("Caveat: the source describes the architecture only. It gives no production latency and no "
                  "adoption numbers, so treat the cost claim with some skepticism.",
                  "Оговорка: источник описывает только архитектуру. В нём нет задержки в проде и цифр "
                  "внедрения, поэтому к заявлению об экономии стоит относиться со скепсисом."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we cut 90,000 files down to about 12?",
                    "Как сократить 90 000 файлов примерно до 12?"),
             text=("Two well-known tricks, both used here. Each only removes files that cannot contain the "
                   "key. Neither tells you where the key is.\n\n"
                   "Bucketing. Within each day, write the file into a folder chosen by the key: "
                   "`bucket = hash(user_id) % 1000`. The hash is deterministic, so user 42 always lands in "
                   "`bucket=0427`, and the other 999 buckets are ruled out without opening anything. That is "
                   "one candidate file per day, so 90,000 becomes 90.\n\n"
                   "Bloom filters. A Bloom filter is a small structure that can say \"this key is definitely "
                   "not in this file\", but never \"it is definitely there\" (a \"maybe\" can be wrong). "
                   "Spotify caches one per file's user-ID column in a metadata store. It removes the days "
                   "when the user was not active, so 90 becomes about 12.",
                   "Два известных приёма, оба использованы здесь. Каждый лишь убирает файлы, в которых ключа "
                   "быть не может. Ни один не говорит, где ключ лежит.\n\n"
                   "Bucketing. Внутри каждого дня файл пишется в папку, выбранную по ключу: `bucket = "
                   "hash(user_id) % 1000`. Хеш детерминированный, поэтому пользователь 42 всегда попадает в "
                   "`bucket=0427`, а остальные 999 бакетов отбрасываются, ничего не открывая. Это один файл-"
                   "кандидат на день, то есть 90 000 превращаются в 90.\n\n"
                   "Bloom-фильтры. Bloom-фильтр - компактная структура, которая может сказать \"этого ключа в "
                   "файле точно нет\", но никогда \"он точно есть\" (\"возможно\" может оказаться ошибкой). "
                   "Spotify кэширует по одному на колонку user-ID каждого файла в хранилище метаданных. Он "
                   "убирает дни, когда пользователь не был активен, и 90 превращаются примерно в 12."),
             points=[
                 ("Still stuck: for each remaining file we must read the footer, then the row-group info, "
                  "then the key column, then the page index, then the page. Each step waits for the "
                  "previous one.",
                  "Всё ещё тупик: в каждом оставшемся файле нужно прочитать footer, потом информацию о row "
                  "group, потом колонку ключа, потом индекс страниц, потом страницу. Каждый шаг ждёт "
                  "предыдущего."),
             ]),
        dict(title=("What is the RAP index and why is it fast?", "Что такое индекс RAP и почему он быстрый?"),
             text=("RAP lives on disk next to the data files, but entirely outside them. A builder job reads "
                   "the footers and key columns of existing Parquet files and writes a map: key to exact "
                   "location. It never touches the original files. Each pipeline run appends a new "
                   "index fragment and old fragments are never changed, so the index grows incrementally.\n\n"
                   "It is a multimap: a key maps to a list of entries (file, row numbers, optional count). "
                   "Indexing a terabyte gives gigabytes of index. A huge index is split by hashing keys into "
                   "buckets, like the data.\n\n"
                   "The key difference from pruning: the index is definitive. It does not narrow a search, it "
                   "replaces it. With cached file metadata, row numbers become byte ranges, and the reader "
                   "issues a few ranged reads in parallel because none depends on another. Twelve files "
                   "walked link by link become one index hit and one round of reads.",
                   "RAP лежит на диске рядом с файлами данных, но полностью вне их. Задача-строитель читает "
                   "footer и колонки ключей существующих Parquet-файлов и пишет карту: ключ - точное место. "
                   "Исходные файлы она не трогает. Каждый запуск конвейера добавляет новый фрагмент индекса, а "
                   "старые не меняются, поэтому индекс растёт инкрементально.\n\n"
                   "Это multimap: ключу соответствует список записей (файл, номера строк, необязательный "
                   "счётчик). Индекс терабайта данных занимает гигабайты. Огромный индекс делят хешированием "
                   "ключей на бакеты, как и данные.\n\n"
                   "Главное отличие от отсечения: индекс определённый. Он не сужает поиск, а заменяет его. С "
                   "закэшированными метаданными файлов номера строк превращаются в диапазоны байтов, и "
                   "читатель отправляет несколько запросов диапазонов параллельно, потому что они не зависят "
                   "друг от друга. Двенадцать файлов, пройденных звено за звеном, превращаются в одно "
                   "обращение к индексу и один раунд чтений."),
             points=[
                 ("Limit: a page is the smallest unit you can read, up to about 4 MB. Even with the index "
                  "you fetch the whole page for a 100-byte row, unless the files are written differently.",
                  "Предел: страница - минимальная единица чтения, до 4 МБ. Даже с индексом вы получаете "
                  "всю страницу ради строки в 100 байт, если файлы не записаны иначе."),
             ]),
        dict(title=("How do we make the read itself tiny?", "Как сделать само чтение крошечным?"),
             text=("This is the write side, and Spotify changed it too. The files stay standard Parquet.\n\n"
                   "Put one key's rows together. Sort by key, which many pipelines do already, and start a "
                   "new page whenever the key changes. A page that was a 4 MB slab with your 100 bytes plus "
                   "thousands of other users' rows now holds only that key. The cost is about 20 bytes of "
                   "header per boundary, which is nothing.\n\n"
                   "Skip the read completely. The index builder already walks every row, so it can copy small "
                   "values (or precomputed totals such as event count or total play time) into the index "
                   "entry. This is a covering index, the same idea as in databases: the answer is in the "
                   "index. Then each matching file costs one small ranged read, or nothing.\n\n"
                   "A second key, such as `seller_id`, is just another index over the same files. No rewrite. "
                   "But the files are still bucketed by the first key, so the second lookup scatters over "
                   "more files and is never as cheap.",
                   "Это сторона записи, и Spotify изменил и её. Файлы остаются стандартным Parquet.\n\n"
                   "Складываем строки одного ключа вместе. Сортируем по ключу, что многие конвейеры уже "
                   "делают, и начинаем новую страницу при смене ключа. Страница, которая раньше была плитой "
                   "в 4 МБ с вашими 100 байтами и тысячами строк других пользователей, теперь содержит "
                   "только этот ключ. Цена - около 20 байт заголовка на границу, то есть ничто.\n\n"
                   "Пропускаем чтение совсем. Строитель индекса и так проходит все строки, поэтому может "
                   "скопировать малые значения (или предпосчитанные итоги, например число событий или "
                   "суммарное время прослушивания) прямо в запись индекса. Это covering index, та же идея, что "
                   "в базах данных: ответ лежит в индексе. Тогда каждый подходящий файл стоит одного "
                   "небольшого чтения диапазона или вообще ничего.\n\n"
                   "Второй ключ, например `seller_id`, - это просто ещё один индекс над теми же файлами. "
                   "Переписывать ничего не надо. Но файлы по-прежнему разложены по бакетам первого ключа, "
                   "поэтому второй поиск разбросан по большему числу файлов и никогда не будет таким же "
                   "дешёвым."),
             points=[
                 ("Reminder: your system's speed is set by atomic units like pages and blocks. You cannot "
                  "read 100 bytes from disk, only the unit that holds them.",
                  "Напоминание: скорость системы задают атомарные единицы вроде страниц и блоков. Нельзя "
                  "прочитать с диска 100 байт, только единицу, которая их содержит."),
             ]),
    ],
    hints=[
        ("Why is a layout that is fast for \"average by country\" slow for \"one user's rows\"?",
         "Почему раскладка, быстрая для \"среднего по странам\", медленная для \"строк одного пользователя\"?"),
        ("How can the file path itself tell you which files cannot hold user 42?",
         "Как сам путь файла может сказать, какие файлы не могут содержать пользователя 42?"),
        ("What does an index need to store so the reader can jump straight to the rows?",
         "Что должен хранить индекс, чтобы читатель сразу прыгал к нужным строкам?"),
        ("Even with exact row numbers, what is the smallest thing you can read, and how can the writer help?",
         "Даже при точных номерах строк, что самое маленькое вы можете прочитать и чем может помочь запись?"),
    ],
    rubric=[
        ("Junior: explains why scans are good and lookups are bad on a lake, and proposes copying to a "
         "key-value store.",
         "Начинающий: объясняет, почему сканы хороши, а точечные запросы плохи на lake, и предлагает "
         "копирование в key-value хранилище."),
        ("Mid-level: reasons from the numbers (90,000 files) and prunes with hash buckets and Bloom "
         "filters.",
         "Middle: рассуждает от цифр (90 000 файлов) и отсекает файлы хеш-бакетами и Bloom-фильтрами."),
        ("Senior: designs an external index (key to file and rows), notes it is definitive, and uses parallel "
         "ranged reads.",
         "Senior: проектирует внешний индекс (ключ - файл и строки), отмечает его определённость и "
         "использует параллельное чтение диапазонов."),
        ("Staff: also shrinks the read (sorted files, page per key, covering index), handles a second key, "
         "and says what the source does not prove.",
         "Staff: ещё и уменьшает чтение (сортировка, страница на ключ, covering index), решает вопрос "
         "второго ключа и говорит, чего источник не доказывает."),
    ],
    pitfalls=[
        ("Blaming object storage for slowness. A GCS read takes 30-100 ms; the cost is the work around it.",
         "Винить объектное хранилище в медленности. Чтение GCS занимает 30-100 мс, а стоит дорого работа "
         "вокруг него."),
        ("Mixing up pruning and indexing. A Bloom filter says \"not here\" or \"maybe\". Only the index says "
         "\"exactly here\".",
         "Путать отсечение и индексирование. Bloom-фильтр говорит \"здесь нет\" или \"возможно\". Только "
         "индекс говорит \"точно здесь\"."),
        ("Forgetting that a page is the smallest read, so the exact row number still costs a whole page.",
         "Забыть, что страница - минимальная единица чтения, и точный номер строки всё равно стоит целой "
         "страницы."),
        ("Promising that a secondary key is as cheap as the primary one.",
         "Обещать, что вторичный ключ так же дёшев, как первичный."),
    ],
    followups=[
        ("How would the index stay correct when old files are compacted or deleted?",
         "Как индекс останется корректным, когда старые файлы сжимаются или удаляются?"),
        ("How would you cache the index and file metadata, and when would you invalidate it?",
         "Как бы вы кэшировали индекс и метаданные файлов и когда инвалидировали?"),
        ("When would you still choose Bigtable or DynamoDB instead?",
         "Когда вы всё же выбрали бы Bigtable или DynamoDB?"),
    ],
    figures=[
        dict(svg=arch({"l": (0, 0.8, "Data lake\n(GCS files)", "blob"), "c": (1.6, 0.8, "Copy\npipeline"),
                       "b": (3.1, 0.8, "Bigtable /\nDynamoDB", "db"), "o": (3.1, 2.1, "Online\nfeature", "client")},
                      [("l", "c"), ("c", "b", "copy"), ("o", "b", "lookup")], bh=54),
             caption=("The usual fix: a second copy in a lookup database. Fast, but billed per gigabyte, so it is "
                      "rationed.",
                      "Обычное решение: вторая копия в базе для поиска. Быстро, но оплата за гигабайт, поэтому "
                      "её приходится экономить."),
             after=2),
        dict(svg=_funnel_fig(),
             caption=("Files to consider for one user over 90 days. Bucketing and Bloom filters only narrow the "
                      "search. The index replaces it.",
                      "Файлы, которые нужно рассмотреть для одного пользователя за 90 дней. Бакеты и Bloom-"
                      "фильтры лишь сужают поиск. Индекс его заменяет."),
             after="d1"),
        dict(svg=_reads_fig(),
             caption=("Five dependent reads against one index lookup and three independent reads that run in "
                      "parallel.",
                      "Пять зависимых чтений против одного обращения к индексу и трёх независимых чтений, "
                      "которые идут параллельно."),
             after="d2"),
        dict(svg=_pages_fig(),
             caption=("Black squares are the rows of user 42. Sorting plus a page break per key puts them in "
                      "one small page.",
                      "Чёрные квадраты - строки пользователя 42. Сортировка и новая страница на каждый ключ "
                      "собирают их в одной маленькой странице."),
             after="d3"),
    ],
)
