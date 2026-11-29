"""Design Top-K (trending items) (hard). Stream aggregation, windows, heaps, count-min sketch. Pairs are (EN, RU)."""
from figs import *
from sdfigs import *


def windows_fig():
    """Tumbling vs sliding window on a time line. Axis: 9:00 .. 11:00, 220 px per hour, now = 10:06."""
    x0, pxh = 40, 220
    X = lambda h: x0 + (h - 9) * pxh
    now = 10 + 6 / 60
    o = [line(20, 112, 500, 112, arrow=True)]
    for h in (9, 10, 11):
        o += [line(X(h), 107, X(h), 117), text(X(h), 128, "%d:00" % h, 11, fill="#555")]
    o += [line(X(now), 8, X(now), 112, dash=True, sw=1, color="#555"), text(X(now) + 4, 8, "now = 10:06", 11, anchor="start")]
    o += [rect(X(9), 24, X(10) - X(9), 26, "g", rx=3), text((X(9) + X(10)) / 2, 37, "tumbling: 9:00 - 10:00", 11),
          rect(X(9.1), 62, X(now) - X(9.1), 26, "w", rx=3), text((X(9.1) + X(now)) / 2, 75, "sliding: 9:06 - 10:06", 11)]
    return svg(520, 140, *o)


TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Top-K", "Stream processing", "Count-min sketch", "Scaling writes"],
    title=("Design Top-K (Trending Items)", "Топ-K популярных элементов"),
    statement=(
        "A video site records a huge stream of views: every event is just a video id. Design a system that can "
        "answer, at any moment, \"which are the K most viewed videos?\" for the last hour, the last day, the last "
        "month and all time.\n\n"
        "The answer must be exact, and it must come back in tens of milliseconds.",
        "У видеосервиса есть огромный поток просмотров: каждое событие - просто id видео. Спроектируйте систему, "
        "которая в любой момент отвечает на вопрос \"какие K видео посмотрели больше всего?\" за последний час, "
        "последние сутки, последний месяц и за всё время.\n\n"
        "Ответ должен быть точным и приходить за десятки миллисекунд.",
    ),
    examples="""\
Scale / Масштаб:
  70B views per day / 70 млрд просмотров в день
  ~1M new videos per day / ~1 млн новых видео в день
  K up to 1000, windows: hour, day, month, all time / K до 1000, окна: час, сутки, месяц, всё время
  results in tens of ms, data at most 1 min late / ответ за десятки мс, данные отстают не больше минуты""",
    clarify=[
        ("What does \"last hour\" mean? We propose tumbling windows: the last full hour on the clock (at 10:06 "
         "that is 9:00 to 10:00). A sliding window (9:06 to 10:06) is harder, so we mention it later.",
         "Что значит \"последний час\"? Предлагаем tumbling-окна: последний целый час по часам (в 10:06 это "
         "9:00-10:00). Sliding-окно (9:06-10:06) сложнее, о нём скажем позже."),
        ("Which windows and how big is K? Hour, day, month and all time, looking back from now. K is at most "
         "1000. Arbitrary date ranges are out of scope.",
         "Какие окна и каков K? Час, сутки, месяц и всё время, считая от текущего момента. K не больше 1000. "
         "Произвольные диапазоны дат - за рамками."),
        ("Exact or approximate? Start with exact. Approximation is an optimisation we can offer at the end.",
         "Точно или приблизительно? Начнём с точного. Приближённый подсчёт - оптимизация, которую можно "
         "предложить в конце."),
        ("How fresh must results be? A view may show up in the ranking up to 1 minute late. This gives us room "
         "for caching and precomputation.",
         "Насколько свежим должен быть результат? Просмотр может появиться в рейтинге с опозданием до минуты. "
         "Это даёт место для кэша и предрасчёта."),
    ],
    requirements=dict(
        functional=[
            ("Return the top K videos by views for all time (K at most 1000).",
             "Вернуть топ-K видео по просмотрам за всё время (K не больше 1000)."),
            ("Return the top K for tumbling windows of 1 hour, 1 day and 1 month.",
             "Вернуть топ-K для tumbling-окон в 1 час, 1 сутки и 1 месяц."),
        ],
        nonfunctional=[
            ("A view is counted at most 1 minute after it happens.",
             "Просмотр учитывается не позже чем через минуту."),
            ("Results are precise, not approximate.", "Результаты точные, не приблизительные."),
            ("A query answers in tens of milliseconds.", "Запрос отвечает за десятки миллисекунд."),
            ("Handle a massive number of views per second and billions of videos.",
             "Выдерживать огромное число просмотров в секунду и миллиарды видео."),
        ],
        estimates=[
            ("Write rate: 70B views per day / 100,000 seconds (we round a day to 100K seconds to keep the math "
             "easy) = 700,000 views per second. A good SQL node takes about 10,000 writes per second, so a "
             "single database is out of the question.",
             "Скорость записи: 70 млрд просмотров в день / 100 000 секунд (округляем сутки до 100 тысяч секунд, "
             "чтобы считать проще) = 700 000 просмотров в секунду. Хороший SQL-узел тянет около 10 000 записей "
             "в секунду, так что одна база не подходит."),
            ("Number of videos: about 1M new videos a day x 365 x 10 years = 3.6B, call it 4B.",
             "Число видео: около 1 млн новых в день x 365 x 10 лет = 3,6 млрд, округлим до 4 млрд."),
            ("A plain table of (id, count): 4B x (8 + 8 bytes) = 64 GB. Remember this number: every full copy "
             "of the counters costs at least 64 GB.",
             "Простая таблица (id, счётчик): 4 млрд x (8 + 8 байт) = 64 ГБ. Запомните число: любая полная копия "
             "счётчиков стоит минимум 64 ГБ."),
            ("Sharding alone: 700K / 10K = 70 database shards. Summing views in a stream first can cut writes "
             "by 2x to 100x, leaving only 5 to 10 shards.",
             "Только шардирование: 700 тыс. / 10 тыс. = 70 шардов базы. Если сначала суммировать просмотры в "
             "потоке, записей станет в 2-100 раз меньше, и хватит 5-10 шардов."),
        ],
    ),
    api=dict(
        text=("One read endpoint. K is capped at 1000, so no pagination is needed. The views themselves are not "
              "sent through an API: another system publishes every view into a Kafka topic (a durable log of "
              "events that many consumers can read), and we only consume it.",
              "Один запрос на чтение. K ограничен 1000, поэтому пагинация не нужна. Сами просмотры идут не "
              "через API: другая система публикует каждый просмотр в топик Kafka (надёжный журнал событий, "
              "который могут читать многие потребители), а мы его только читаем."),
        code="""\
GET /views/top-k?window=hour|day|month|all&k=100
-> [ { "videoId": "v123", "views": 98234 }, ... ]

Kafka topic ViewEvent (partitioned by videoId)
-> { "videoId": "v123", "eventTime": "2026-01-05T10:06:55Z" }""",
    ),
    data_model=dict(
        text=("Start with hourly counters. Later we add one table per window, so a top-K query becomes a simple "
              "read of an index.",
              "Начинаем с почасовых счётчиков. Позже добавим по таблице на каждое окно, и запрос топ-K станет "
              "простым чтением индекса."),
        code="""\
VideoViews           (hour grain)
  videoId, hour_ts, views            PK (videoId, hour_ts)

VideoViewsLastHour / LastDay / LastMonth / AllTime
  videoId PK, views                  INDEX on views DESC

cache key:  top-k:{window}:{truncated_ts}
cache value: the list of top K videos for that window""",
    ),
    solutions=[
        dict(name=("Weak: one counter table, query on demand", "Слабо: одна таблица счётчиков, запрос по требованию"),
             text=("A consumer reads each view from Kafka and does `views = views + 1` for that video in one "
                   "Postgres table. For all time, an index on `views` makes `ORDER BY views DESC LIMIT k` fast.\n\n"
                   "For windows we add an hour column. One row per video per hour. A window query becomes "
                   "`SUM(views) ... GROUP BY videoId ORDER BY ... LIMIT k` over many rows.",
                   "Потребитель читает каждый просмотр из Kafka и делает `views = views + 1` для видео в одной "
                   "таблице Postgres. Для \"всего времени\" индекс по `views` делает "
                   "`ORDER BY views DESC LIMIT k` быстрым.\n\n"
                   "Для окон добавляем столбец с часом: одна строка на видео на час. Запрос окна превращается в "
                   "`SUM(views) ... GROUP BY videoId ORDER BY ... LIMIT k` по многим строкам."),
             points=[
                 ("700,000 writes per second to one database. Every write also updates the index on `views`.",
                  "700 000 записей в секунду в одну базу. Каждая запись ещё и обновляет индекс по `views`."),
                 ("A window query scans billions of rows. It takes minutes, not milliseconds.",
                  "Запрос окна сканирует миллиарды строк. Это минуты, а не миллисекунды."),
                 ("Every client request runs that heavy query again.",
                  "Каждый запрос клиента заново выполняет этот тяжёлый запрос."),
             ]),
        dict(name=("Good: shards, stream batching, cache filled by a cron job",
                   "Хорошо: шарды, пакетная запись из потока, кэш от cron-задачи"),
             text=("Three fixes. First, shard by `videoId`: the Kafka topic is already partitioned that way, so "
                   "each consumer writes to its own shard. Second, put Flink (a stream processor: it reads "
                   "events and sums them over time windows) between Kafka and the database. It adds up all the "
                   "views of one video within an hour and writes one row per video per hour, instead of one "
                   "write per view. Third, a cron job (a task that runs on a timer) computes the top K for "
                   "each window and stores it in a cache such as Redis. The Top-K service only reads the "
                   "cache.\n\n"
                   "To merge shards: ask each shard for its own top K and merge the lists. This is always "
                   "correct (see the second deep dive).",
                   "Три исправления. Во-первых, шардируем по `videoId`: топик Kafka уже разбит так, поэтому "
                   "каждый потребитель пишет в свой шард. Во-вторых, между Kafka и базой ставим Flink "
                   "(потоковый обработчик: читает события и суммирует их по временным окнам). Он складывает все "
                   "просмотры одного видео за час и пишет одну строку на видео в час, а не одну запись на "
                   "просмотр. В-третьих, cron-задача (задача по таймеру) считает топ-K по каждому окну и "
                   "кладёт в кэш, например Redis. Сервис Top-K только читает кэш.\n\n"
                   "Чтобы объединить шарды: просим у каждого шарда его топ-K и сливаем списки. Это всегда "
                   "верно (см. второй разбор)."),
             points=[
                 ("Reads are now served from memory in well under 10 ms.",
                  "Чтения теперь отдаются из памяти существенно быстрее 10 мс."),
                 ("Window queries still scan many hourly rows when the cron job recomputes them.",
                  "Запросы окон всё ещё сканируют много почасовых строк, когда их пересчитывает cron."),
                 ("A month needs 24 x 30 = 720 rows per video. This is slow and loads the database.",
                  "Месяц - это 24 x 30 = 720 строк на видео. Это медленно и нагружает базу."),
             ]),
        dict(name=("Strong: windows kept in the stream job, results pushed to the cache",
                   "Сильно: окна живут в потоковой задаче, результаты отправляются в кэш"),
             text=("Drop the SQL database from the counting path. The Flink job keeps the counters itself, for "
                   "each window, in its managed state (checkpointed to disk, with RocksDB for big state). It "
                   "keeps the top K in a heap (a structure that holds only the K largest items cheaply). Every "
                   "minute it writes the finished lists straight into the cache.\n\n"
                   "If a worker dies, Flink rewinds Kafka to the last checkpoint and continues, so nothing is "
                   "lost. The Top-K service reads only the cache.\n\n"
                   "If the interviewer allows approximate answers, replace exact counters with a count-min "
                   "sketch (fourth deep dive) and memory drops from tens of gigabytes to a few megabytes.",
                   "Убираем SQL-базу из пути подсчёта. Задача Flink сама хранит счётчики по каждому окну в своём "
                   "управляемом состоянии (чекпоинты на диск, для большого состояния - RocksDB). Топ-K она "
                   "держит в куче (heap - структура, которая дёшево хранит только K самых больших элементов). "
                   "Каждую минуту она записывает готовые списки прямо в кэш.\n\n"
                   "Если рабочий узел упал, Flink перематывает Kafka на последний чекпоинт и продолжает, ничего "
                   "не теряя. Сервис Top-K читает только кэш.\n\n"
                   "Если интервьюер разрешает приближённые ответы, точные счётчики заменяем на count-min "
                   "sketch (четвёртый разбор), и память падает с десятков гигабайт до нескольких мегабайт."),
             points=[
                 ("One system does counting, windowing and ranking. Fewer moving parts than Kafka + Flink + "
                  "SQL + cron.",
                  "Одна система делает подсчёт, окна и ранжирование. Меньше частей, чем Kafka + Flink + SQL + "
                  "cron."),
                 ("Trade-off: state lives inside the job, so you need good checkpointing and monitoring of lag.",
                  "Компромисс: состояние живёт внутри задачи, поэтому нужны хорошие чекпоинты и мониторинг "
                  "отставания."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we answer queries in tens of milliseconds?",
                    "Как отвечать на запросы за десятки миллисекунд?"),
             text=("Our requirements allow results to be 1 minute old. That is a gift: do the heavy work ahead "
                   "of time and serve a ready answer.\n\n"
                   "Plain cache: the Top-K service computes an answer on a miss and stores it with a TTL (a time "
                   "to live: the entry disappears after it). Key: `top-k:hour:2026-01-05T10`. A hit takes under "
                   "a millisecond. The weak spot is the expiry moment: many requests miss at once, all run the "
                   "slow query together and all break the latency goal (a cache stampede).\n\n"
                   "Better: a cron job (or the Flink job) recomputes each window on a schedule and writes the "
                   "answer before the old one expires. Requests never touch the database. Keep entries for a "
                   "couple of hours, so if the job is late we serve slightly stale data instead of nothing.",
                   "Наши требования допускают, что результат отстаёт на минуту. Это подарок: тяжёлую работу "
                   "делаем заранее, а отдаём готовый ответ.\n\n"
                   "Простой кэш: сервис Top-K считает ответ при промахе и сохраняет его с TTL (time to live - "
                   "время жизни, после него запись исчезает). Ключ: `top-k:hour:2026-01-05T10`. Попадание "
                   "занимает меньше миллисекунды. Слабое место - момент истечения: много запросов промахиваются "
                   "разом, все вместе гонят медленный запрос и все нарушают цель по задержке (cache stampede, "
                   "\"давка\" на кэш).\n\n"
                   "Лучше: cron-задача (или задача Flink) пересчитывает каждое окно по расписанию и записывает "
                   "ответ до того, как истечёт старый. Запросы вообще не трогают базу. Храните записи пару "
                   "часов: если задача опоздала, мы отдадим чуть устаревшие данные, а не пустоту."),
             points=[
                 ("Also coalesce requests: while one request recomputes a key, other requests for the same key "
                  "wait for it.",
                  "Ещё склеивайте запросы: пока один пересчитывает ключ, остальные запросы за тем же ключом "
                  "ждут его."),
                 ("Watch for a failed cron job: alert if the newest cache entry gets too old.",
                  "Следите за упавшим cron: поднимайте тревогу, если самая свежая запись в кэше слишком старая."),
             ]),
        dict(title=("How do we handle 700K writes per second?", "Как выдержать 700 тысяч записей в секунду?"),
             text=("Use two big tools in turn.\n\n"
                   "Sharding. Shard the database like the Kafka topic, by `videoId`. A video lives on exactly "
                   "one shard, so its counter is always updated in one place. A query takes the top K from "
                   "every shard and merges them. This gives the right answer: if a video is in the global top "
                   "K, it is certainly in the top K of its own shard, because fewer than K videos in "
                   "the whole system beat it, so fewer than K beat it on its own shard too.\n\n"
                   "Batching. A few videos get most of the views. In one minute, one hit video may have a "
                   "million views. Instead of a million writes, Flink counts them in memory and writes the "
                   "total once per window. Flink needs to handle late events: with a watermark (a rule that "
                   "says \"we wait up to 30 seconds for stragglers, then close the window\") we stay under the "
                   "1 minute limit. Writes become a lump every hour, which databases love, and the total drops "
                   "by 2x to 100x.",
                   "Используем два больших инструмента по очереди.\n\n"
                   "Шардирование. Шардируем базу так же, как топик Kafka, по `videoId`. Видео живёт ровно на "
                   "одном шарде, поэтому его счётчик всегда обновляется в одном месте. Запрос берёт топ-K с "
                   "каждого шарда и сливает их. Это даёт верный ответ: если видео входит в общий топ-K, оно "
                   "точно входит в топ-K своего шарда, ведь его обгоняют меньше K видео во всей системе, "
                   "значит, и на его шарде его обгоняют меньше K.\n\n"
                   "Пакетная запись. Несколько видео получают большую часть просмотров. За минуту у одного "
                   "хита может быть миллион просмотров. Вместо миллиона записей Flink считает их в памяти и "
                   "пишет итог раз за окно. Flink должен справляться с опоздавшими событиями: watermark "
                   "(правило \"ждём отставших до 30 секунд, потом закрываем окно\") держит нас в пределах "
                   "минуты. Записи превращаются в \"всплеск\" раз в час, что базы любят, а их общее число "
                   "падает в 2-100 раз."),
             points=[
                 ("Kafka keeps events, so if a Flink worker crashes it resumes from the last saved offset, "
                  "without losing or double counting.",
                  "Kafka хранит события, поэтому упавший рабочий узел Flink продолжает с последнего "
                  "сохранённого смещения, ничего не теряя и не считая дважды."),
                 ("Batching moves the load to the hour boundary. Spread the writes over shards to avoid a "
                  "spike.",
                  "Пакетная запись переносит нагрузку на границу часа. Распределяйте записи по шардам, чтобы "
                  "не было всплеска."),
             ]),
        dict(title=("How do we make the window queries cheap?", "Как сделать запросы по окнам дешёвыми?"),
             text=("The slow part of \"top K for a month\" is summing 720 hourly rows for every video. Options "
                   "from weak to strong:\n\n"
                   "Coarser grain: also keep daily and monthly tables. A month query then sums 30 daily rows "
                   "instead of 720 hourly ones. Better, but the roll-up jobs add load.\n\n"
                   "One table per window: `VideoViewsLastHour`, `LastDay`, `LastMonth`, each with an index on "
                   "`views`. Top K is then just `ORDER BY views DESC LIMIT k`. The cost moves to writes: every "
                   "hour we update 4 tables instead of 1. That is fine.\n\n"
                   "All inside Flink: windows live in the job state and no SQL is needed (the strong design).\n\n"
                   "Sliding windows (9:06 to 10:06 instead of 9:00 to 10:00) are harder. Every minute you must "
                   "add the new minute and subtract the minute that just left. Flink's native sliding windows "
                   "with a 1-minute slide would multiply memory by 60 x 24 x 30 = 43,200 for the month window. "
                   "A mature answer: sliding for the last hour, tumbling for day and month. Nobody expects the "
                   "monthly list to change every minute.",
                   "Медленная часть \"топ-K за месяц\" - суммирование 720 почасовых строк по каждому видео. "
                   "Варианты от слабого к сильному:\n\n"
                   "Более крупная гранулярность: храним ещё дневные и месячные таблицы. Запрос месяца тогда "
                   "суммирует 30 дневных строк вместо 720 почасовых. Лучше, но задачи сворачивания добавляют "
                   "нагрузку.\n\n"
                   "Таблица на каждое окно: `VideoViewsLastHour`, `LastDay`, `LastMonth`, у каждой индекс по "
                   "`views`. Тогда топ-K - это просто `ORDER BY views DESC LIMIT k`. Цена переезжает в запись: "
                   "каждый час мы обновляем 4 таблицы вместо одной. Это нормально.\n\n"
                   "Всё внутри Flink: окна живут в состоянии задачи, SQL не нужен (сильное решение).\n\n"
                   "Sliding-окна (9:06-10:06 вместо 9:00-10:00) сложнее. Каждую минуту надо добавить новую "
                   "минуту и вычесть ту, что только что вышла. Родные sliding-окна Flink с шагом в 1 минуту "
                   "умножили бы память в 60 x 24 x 30 = 43 200 раз для месячного окна. Зрелый ответ: sliding "
                   "для последнего часа, tumbling для суток и месяца. Никто не ждёт, что месячный список "
                   "меняется каждую минуту."),
             points=[
                 ("Say out loud that tumbling windows were your choice and ask the interviewer if they object.",
                  "Скажите вслух, что tumbling-окна - ваш выбор, и спросите, не возражает ли интервьюер."),
             ]),
        dict(title=("Can we use approximation to save memory?", "Можно ли сэкономить память приближением?"),
             text=("A count-min sketch (CMS) estimates how many times each item was seen, using very little "
                   "memory. Picture a small grid of counters with a few rows. Each row has its own hash "
                   "function (a function that turns an id into a column number).\n\n"
                   "- Add a view: for every row, hash the video id to a column and add 1 there.\n"
                   "- Estimate a video: look at its cell in every row and take the smallest value.\n\n"
                   "Other videos can land in the same cell and inflate a counter, so a cell is never too low. "
                   "That is why the minimum is the best guess: the estimate is never below the truth and "
                   "usually close to it.\n\n"
                   "A sketch cannot list its items, so we pair it with a heap of the best K ids. After each "
                   "view: add to the sketch, read the estimate, offer it to the heap of size K. Keep one "
                   "sketch and heap per window. This works for tumbling windows and fits in Flink state. For "
                   "sliding windows it fails, because you cannot cleanly remove old views.",
                   "Count-min sketch (CMS) оценивает, сколько раз встретился каждый элемент, и занимает очень "
                   "мало памяти. Представьте небольшую сетку счётчиков из нескольких строк. У каждой строки "
                   "своя хеш-функция (функция, которая превращает id в номер столбца).\n\n"
                   "- Добавить просмотр: для каждой строки хешируем id видео в столбец и прибавляем там 1.\n"
                   "- Оценить видео: смотрим его ячейку в каждой строке и берём наименьшее значение.\n\n"
                   "Другие видео могут попасть в ту же ячейку и завысить счётчик, поэтому ячейка никогда не "
                   "бывает занижена. Потому минимум - лучшая догадка: оценка не ниже правды и обычно близка "
                   "к ней.\n\n"
                   "Sketch не умеет перечислять элементы, поэтому ставим рядом кучу из лучших K id. После "
                   "каждого просмотра: добавляем в sketch, читаем оценку, предлагаем её куче размера K. На "
                   "каждое окно один sketch и одна куча. Это работает для tumbling-окон и умещается в "
                   "состоянии Flink. Для sliding-окон не подходит: старые просмотры нельзя аккуратно удалить."),
             points=[
                 ("If the sketch lives in Redis, a crash between \"update sketch\" and \"update heap\" can leave "
                  "them out of sync. Keeping both in Flink state with checkpoints is safer.",
                  "Если sketch лежит в Redis, сбой между \"обновить sketch\" и \"обновить кучу\" может их "
                  "рассинхронизировать. Безопаснее держать оба в состоянии Flink с чекпоинтами."),
                 ("Only offer this if exact answers are not required. Our requirement says exact, so it is a "
                  "stretch topic.",
                  "Предлагайте это, только если точность не обязательна. У нас требование точности, так что "
                  "это дополнительная тема."),
             ]),
    ],
    hints=[
        ("Do the arithmetic: how many views per second, and how many writes can one database take?",
         "Посчитайте: сколько просмотров в секунду и сколько записей выдерживает одна база?"),
        ("A few videos get most views. Can you add up their views before writing to the database?",
         "Несколько видео получают большую часть просмотров. Можно ли сложить их просмотры до записи в базу?"),
        ("If each shard gives its own top K, why is the merged list the correct global top K?",
         "Если каждый шард даёт свой топ-K, почему слитый список - верный общий топ-K?"),
        ("The result may be 1 minute old. How can you use that to avoid running the heavy query per request?",
         "Результат может быть минутной давности. Как использовать это, чтобы не гонять тяжёлый запрос на "
         "каждый запрос?"),
    ],
    rubric=[
        ("Junior: counters per video, an index on the count, `ORDER BY ... LIMIT k`, and an idea of a cache.",
         "Начинающий: счётчики по видео, индекс по числу просмотров, `ORDER BY ... LIMIT k` и идея кэша."),
        ("Mid-level: does the write-rate math, shards by video id, merges top K from shards and precomputes "
         "results.",
         "Middle: считает скорость записи, шардирует по id видео, сливает топ-K шардов и заранее считает "
         "результаты."),
        ("Senior: batches views with a stream processor and watermarks, builds per-window tables or job state, "
         "and handles cache expiry.",
         "Senior: пакетирует просмотры потоковым обработчиком с watermark, строит таблицы по окнам или "
         "состояние задачи и решает проблему истечения кэша."),
        ("Staff: compares tumbling and sliding windows with memory numbers, offers a count-min sketch with a "
         "heap and explains its failure and recovery.",
         "Staff: сравнивает tumbling и sliding окна с цифрами по памяти, предлагает count-min sketch с кучей "
         "и объясняет его сбои и восстановление."),
    ],
    pitfalls=[
        ("Writing one database row per view at 700K per second.",
         "Писать одну строку в базу на каждый просмотр при 700 тысячах в секунду."),
        ("Running a window query over billions of rows on every API request.",
         "Выполнять запрос окна по миллиардам строк на каждый запрос к API."),
        ("Forgetting that late events exist, so counts near window borders are wrong.",
         "Забыть про опоздавшие события: счётчики у границ окон получаются неверными."),
        ("Merging shard results incorrectly, for example asking each shard for fewer than K items.",
         "Неправильно сливать результаты шардов, например просить у каждого шарда меньше K элементов."),
    ],
    followups=[
        ("How would you support arbitrary ranges such as \"top 10 videos of June 2024\"?",
         "Как бы вы поддержали произвольные диапазоны, например \"топ-10 видео июня 2024\"?"),
        ("How would you keep the ranking correct if the same user can generate many views (bots, refreshes)?",
         "Как сохранить рейтинг честным, если один пользователь может создавать много просмотров (боты, "
         "обновления страницы)?"),
        ("How would you rank by trending speed (growth) rather than total views?",
         "Как бы вы ранжировали по скорости роста, а не по общему числу просмотров?"),
    ],
    figures=[
        dict(svg=arch({"k": (0, 0, "Kafka topic\nViewEvent"), "w": (1, 0, "View\nconsumer", "worker"),
                       "d": (2, 0, "Postgres\nvideo counters", "box"),
                       "t": (2, 1.3, "Top-K\nservice", "worker"), "c": (3, 1.3, "Client", "client")},
                      [("k", "w"), ("w", "d", "", "both"), ("d", "t", "", "both"), ("t", "c")], cw=150),
             caption=("The first working design: every view is one write, every query goes to the database.",
                      "Первый рабочий вариант: каждый просмотр - одна запись, каждый запрос идёт в базу."),
             after=1),
        dict(svg=arch({"k": (0, 1, "Kafka topic\n(by videoId)"), "f": (1, 1, "Flink\nsum per hour", "worker"),
                       "s1": (2, 0, "Shard 1", "db"), "s2": (2, 1, "Shard 2", "db"), "s3": (2, 2, "Shard 3", "db"),
                       "cr": (3, 1, "Cron\nmerge top K", "worker"), "c": (3, 3.3, "Cache\n(Redis)", "cache"),
                       "t": (2, 3.3, "Top-K\nservice", "worker"), "cl": (1, 3.3, "Client", "client")},
                      [("k", "f"), ("f", "s1"), ("f", "s2"), ("f", "s3"), ("s1", "cr", "", "dash"),
                       ("s2", "cr", "", "dash"), ("s3", "cr", "", "dash"), ("cr", "c"), ("c", "t", "", "both"),
                       ("t", "cl")], cw=150),
             caption=("Shards fed by a batching stream job. A cron job merges the top K of every shard into the "
                      "cache and the service only reads the cache.",
                      "Шарды, которые питает пакетная потоковая задача. Cron сливает топ-K каждого шарда в кэш, "
                      "а сервис читает только кэш."),
             after=2),
        dict(svg=arch({"k": (0, 0, "Kafka topic\n(by videoId)"),
                       "f": (1, 0, "Flink job\nstate + heap\nper window", "worker"),
                       "c": (2, 0, "Cache\n(Redis)", "cache"), "t": (2, 1.3, "Top-K\nservice", "worker"),
                       "cl": (1, 1.3, "Client", "client")},
                      [("k", "f"), ("f", "c", "every\nminute"), ("c", "t", "", "both"), ("t", "cl")], cw=175, bh=52),
             caption=("Everything in the stream job: counters and heaps live in its checkpointed state and ready "
                      "lists are pushed to the cache.",
                      "Всё в потоковой задаче: счётчики и кучи лежат в её состоянии с чекпоинтами, а готовые "
                      "списки отправляются в кэш."),
             after=3),
        dict(svg=windows_fig(),
             caption=("At 10:06 the tumbling \"last hour\" is 9:00 - 10:00 and does not change until 11:00. The "
                      "sliding one is 9:06 - 10:06 and moves every minute.",
                      "В 10:06 tumbling-окно \"последний час\" - это 9:00-10:00, и оно не меняется до 11:00. "
                      "Sliding-окно - 9:06-10:06, и оно сдвигается каждую минуту."),
             after="d3"),
        dict(svg=grid([[3, 1, 4, 0, 2, 1], [2, 0, 1, 5, 1, 2], [1, 3, 0, 2, 4, 1]], cell=40,
                      marks={(0, 2): "g", (1, 0): "g", (2, 3): "g"}),
             caption=("A count-min sketch with 3 rows and 6 columns. The grey cells are where one video hashes. "
                      "Their values are 4, 2 and 2, so the estimate is the minimum, 2.",
                      "Count-min sketch из 3 строк и 6 столбцов. Серые ячейки - куда хешируется одно видео. Их "
                      "значения 4, 2 и 2, поэтому оценка - минимум, то есть 2."),
             after="d4"),
    ],
)
