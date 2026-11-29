"""Key technologies: time-series databases, framed as a monitoring system with 50,000 points per second."""
from figs import *
from sdfigs import *


def _delta_table():
    """Timestamps and values stored as differences (compression idea)."""
    rows = [["", "p1", "p2", "p3", "p4", "p5"],
            ["time", "1000", "1010", "1020", "1030", "1040"],
            ["delta", "-", "10", "10", "10", "10"],
            ["delta of delta", "-", "-", "0", "0", "0"],
            ["CPU %", "45.2", "45.3", "45.1", "45.4", "45.0"],
            ["value delta", "-", "+0.1", "-0.2", "+0.3", "-0.4"]]
    out = []
    widths = [110, 64, 64, 64, 64, 64]
    y = 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            hdr = r == 0 or c == 0
            fill = "g" if hdr else ("#bdbdbd" if (r in (3,) and c >= 3) else "w")
            out.append(rect(x, y, widths[c], 28, fill))
            out.append(text(x + widths[c] / 2, y + 14, s, 12, bold=hdr))
            x += widths[c]
        y += 28
    return svg(sum(widths) + 4, y + 4, *out)


def _partitions():
    """Seven daily partitions: old ones dropped, middle ones skipped, today scanned."""
    out = []
    labels = ["Day 1\n(8 days old)", "Day 2", "Day 3", "Day 4", "Day 5", "Day 6", "Day 7\n(today)"]
    notes = ["dropped", "skip", "skip", "skip", "skip", "skip", "SCAN"]
    for i, (lab, note) in enumerate(zip(labels, notes)):
        x = 4 + i * 76
        fill = "#bdbdbd" if note == "SCAN" else ("w" if note == "skip" else "g")
        out.append(rect(x, 34, 68, 46, fill, dash=(note == "dropped")))
        for k, s in enumerate(lab.split("\n")):
            out.append(text(x + 34, 57 + (k - (len(lab.split("\n")) - 1) / 2) * 14, s, 12))
        out.append(text(x + 34, 96, note, 12, bold=(note == "SCAN"), italic=(note != "SCAN")))
    out.append(text(270, 12, 'Query: "CPU of host-42, last hour"   |   retention: keep 7 days', 12, bold=True))
    return svg(540, 112, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Time-series databases", "LSM tree", "Compression", "Cardinality"],
    title=("Time-Series Databases", "Базы данных временных рядов"),
    statement=(
        "You build monitoring for a cloud provider with 100,000 servers. Every server sends 5 numbers (CPU, memory, "
        "disk, network in, network out) every 10 seconds. That is 50,000 new data points per second, about 4.3 "
        "billion per day. Engineers open dashboards for the last hour, set alerts, and debug problems from the last "
        "week.\n\n"
        "A colleague says: \"Just put it in a Postgres table.\" Explain why this hurts, what a time-series database "
        "does differently inside, and when plain Postgres is still the better choice.",
        "Вы делаете мониторинг для облачного провайдера со 100 000 серверов. Каждый сервер раз в 10 секунд шлёт 5 "
        "чисел (процессор, память, диск, сеть на вход, сеть на выход). Это 50 000 новых точек данных в секунду, "
        "около 4,3 млрд в день. Инженеры открывают графики за последний час, настраивают алерты и разбирают "
        "проблемы за последнюю неделю.\n\n"
        "Коллега говорит: \"Просто положите это в таблицу Postgres\". Объясните, почему это больно, что "
        "по-другому делает база данных временных рядов внутри и когда обычный Postgres всё же лучше.",
    ),
    examples="""\
Scale / Масштаб:
  100,000 servers x 5 metrics, every 10 s / 100 000 серверов x 5 метрик, раз в 10 с
  50,000 points per second, 4.3B per day / 50 000 точек в секунду, 4,3 млрд в день
  raw data kept 7 days, then coarser / сырые данные 7 дней, дальше крупнее
  dashboard query < 1 s / запрос для графика < 1 с""",
    clarify=[
        ("How long do we keep raw data? 7 days at full 10-second precision. Older data may be coarser, for example "
         "5-minute averages for 30 days.",
         "Как долго хранить сырые данные? 7 дней с полной точностью в 10 секунд. Старые данные могут быть "
         "крупнее, например средние за 5 минут в течение 30 дней."),
        ("What do queries look like? Mostly \"average CPU of host-42 over the last hour\" and \"average CPU of all "
         "prod servers in us-west\". A point is never edited after it is written.",
         "Какие бывают запросы? В основном \"средний CPU сервера host-42 за последний час\" и \"средний CPU всех "
         "prod-серверов в us-west\". Точку после записи никто не меняет."),
        ("Can data be a bit late or lost? A few seconds of delay is fine. Data we already confirmed must not be "
         "lost.",
         "Можно ли опоздание или потерю данных? Несколько секунд задержки - нормально. Данные, которые мы уже "
         "подтвердили, терять нельзя."),
        ("What do we filter by? A few labels with few values: `host`, `region`, `env`. Never by user id or request "
         "id.",
         "По чему фильтруем? По нескольким меткам с небольшим числом значений: `host`, `region`, `env`. Никогда "
         "по id пользователя или запроса."),
    ],
    requirements=dict(
        functional=[
            ("Write data points: metric name, labels (tags), value, timestamp.",
             "Записывать точки данных: имя метрики, метки (теги), значение, время."),
            ("Query a time range, filter by tags and aggregate (avg, max) per time bucket.",
             "Запрашивать диапазон времени, фильтровать по тегам и агрегировать (avg, max) по интервалам."),
            ("Keep raw data 7 days, coarser data 30 days, then delete it automatically.",
             "Хранить сырые данные 7 дней, крупные 30 дней, потом удалять автоматически."),
        ],
        nonfunctional=[
            ("Sustain 50,000 writes per second, with bursts several times higher.",
             "Выдерживать 50 000 записей в секунду, с пиками в несколько раз выше."),
            ("A dashboard query for the last hour answers in under 1 second.",
             "Запрос для графика за последний час отвечает быстрее 1 секунды."),
            ("Storage stays small and cheap. Ingestion keeps working when other systems fail.",
             "Хранилище остаётся маленьким и дешёвым. Приём данных работает, даже когда падают другие системы."),
        ],
        estimates=[
            ("Rate: 100,000 servers x 5 metrics / 10 s = 50,000 points per second. 50,000 x 86,400 s is about 4.3 "
             "billion per day, about 30 billion per week.",
             "Поток: 100 000 серверов x 5 метрик / 10 с = 50 000 точек в секунду. 50 000 x 86 400 с - около 4,3 млрд "
             "в день и около 30 млрд в неделю."),
            ("Postgres row: host and metric names are repeated in every row, so a point takes about 70 bytes, "
             "while the real data (time + number) is only 16 bytes. 4.3B x 70 B is about 300 GB per day.",
             "Строка Postgres: имена хоста и метрики повторяются в каждой строке, поэтому точка занимает около 70 "
             "байт, хотя настоящие данные (время + число) - всего 16 байт. 4,3 млрд x 70 Б - около 300 ГБ в день."),
            ("Time-series database: about 2 bytes per point after compression, so about 9 GB per day. That is 30 "
             "times smaller.",
             "База временных рядов: около 2 байт на точку после сжатия, то есть около 9 ГБ в день. Это в 30 раз "
             "меньше."),
            ("Series: one metric of one host is one series (for example `cpu` of `host-42`). 100,000 x 5 = 500,000 "
             "series. Keep this number in mind for later.",
             "Серии: одна метрика одного сервера - это одна серия (например, `cpu` сервера `host-42`). 100 000 x 5 "
             "= 500 000 серий. Запомните это число, оно ещё понадобится."),
        ],
    ),
    data_model=dict(
        text=("A point has four parts. The measurement is like a table name. Tags are labels we filter by, and they "
              "are indexed. The field is the measured number and it is not indexed. Then the time. One unique "
              "measurement + tags combination is one series.",
              "У точки четыре части. Measurement - это как имя таблицы. Tags - метки, по которым мы фильтруем, они "
              "проиндексированы. Field - измеренное число, оно не индексируется. И время. Одна уникальная "
              "комбинация measurement + tags - это одна серия."),
        code="""\
cpu_usage,host=server-1,region=us-west,env=prod  value=45.2  1700000000
|measurement| |------------ tags (indexed) ----|  |field|     |time|

series = measurement + tags  ->  500,000 series in our system""",
    ),
    solutions=[
        dict(name=("Weak: one Postgres table with indexes", "Слабо: одна таблица Postgres с индексами"),
             text=("Create `metrics(timestamp, host, metric_name, value)` with indexes on host and time. Every agent "
                   "runs one `INSERT` per point.\n\n"
                   "It works for 100 servers. At 100,000 servers it falls over.",
                   "Создаём `metrics(timestamp, host, metric_name, value)` с индексами по серверу и времени. Каждый "
                   "агент делает один `INSERT` на точку.\n\n"
                   "Для 100 серверов это работает. Для 100 000 - рушится."),
             points=[
                 ("Every insert changes the table and all its indexes. Those pages sit all over the disk, so the "
                  "database does random I/O (jumping around the disk). 50,000 of these per second crush one "
                  "instance.",
                  "Каждая вставка меняет таблицу и все индексы. Эти страницы лежат по всему диску, поэтому база "
                  "делает random I/O (прыгает по диску). 50 000 таких операций в секунду убивают один сервер."),
                 ("Storage is wasteful: about 70 bytes per point instead of 16, so about 300 GB per day.",
                  "Хранение расточительно: около 70 байт на точку вместо 16, то есть около 300 ГБ в день."),
                 ("With 30 billion rows per week even an index is slow: one hour of host-42 sits in scattered rows. "
                  "Deleting old rows with `DELETE` is slow and leaves holes.",
                  "При 30 млрд строк в неделю даже индекс тормозит: час данных host-42 лежит в разбросанных "
                  "строках. Удаление старого через `DELETE` медленное и оставляет дыры."),
             ]),
        dict(name=("Good: stretch Postgres with batches and time partitions",
                   "Хорошо: растянуть Postgres батчами и партициями по времени"),
             text=("Before adding a new database, stretch the one you have. Send points in batches (one `COPY` of "
                   "1,000 rows instead of 1,000 inserts). Split the table into one partition per day. A partition "
                   "is a smaller table that holds one slice of the data, so queries open only the slices they "
                   "need. Keep just a time index per partition. A job writes 5-minute averages into a second "
                   "table.\n\n"
                   "This is the right answer for a smaller system, up to a few thousand points per second.",
                   "Прежде чем брать новую базу, растяните ту, что есть. Отправляйте точки пачками (один `COPY` на "
                   "1 000 строк вместо 1 000 вставок). Режьте таблицу на партиции по дням. Партиция - это "
                   "маленькая таблица с одним куском данных, и запрос открывает только нужные куски. Оставьте по "
                   "одному индексу по времени на партицию. Отдельная задача пишет средние за 5 минут во вторую "
                   "таблицу.\n\n"
                   "Это правильный ответ для системы поменьше, до нескольких тысяч точек в секунду."),
             points=[
                 ("Writes go to today's small partition, and retention is `DROP` of a whole old partition instead "
                  "of a slow `DELETE`.",
                  "Запись идёт в маленькую партицию текущего дня, а срок хранения - это `DROP` целой старой "
                  "партиции вместо медленного `DELETE`."),
                 ("Still weak spots: full rows repeated, no value compression, partitions and rollups are your own "
                  "code, and one node has no room for bursts above 50,000 per second.",
                  "Остаются слабые места: строки целиком, значения не сжимаются, партиции и агрегаты - ваш "
                  "собственный код, и у одного узла нет запаса на пики выше 50 000 в секунду."),
                 ("TimescaleDB is exactly this idea packaged as a Postgres extension (automatic partitions called "
                  "chunks, compression, rollups). A good middle step that keeps SQL.",
                  "TimescaleDB - это именно эта идея в виде расширения Postgres (автоматические партиции - "
                  "chunks, сжатие, агрегаты). Хороший промежуточный шаг, который сохраняет SQL."),
             ]),
        dict(name=("Strong: a time-series database behind a buffer, with rollups",
                   "Сильно: база временных рядов за буфером, с агрегатами"),
             text=("Use a database built for this shape of data (InfluxDB, TimescaleDB, Prometheus). It writes "
                   "append-only, splits data into time partitions, compresses every series and indexes tags. In "
                   "front, put a queue such as Kafka: if the database is slow or a burst arrives, agents do not "
                   "lose data.\n\n"
                   "In the background the database makes rollups (a rollup is one average per 5 minutes stored "
                   "instead of thirty 10-second points) and drops raw data after 7 days.",
                   "Берём базу, созданную под такие данные (InfluxDB, TimescaleDB, Prometheus). Она пишет "
                   "только в конец, режет данные на партиции по времени, сжимает каждую серию и индексирует теги. "
                   "Перед ней ставим очередь вроде Kafka: если база тормозит или пришёл всплеск, агенты не теряют "
                   "данные.\n\n"
                   "В фоне база строит агрегаты (rollup - это одно среднее за 5 минут вместо тридцати точек по 10 "
                   "секунд) и удаляет сырые данные через 7 дней."),
             points=[
                 ("50,000 points per second is just sequential appends, easy for one node. If it grows, shard by "
                  "series.",
                  "50 000 точек в секунду - это просто последовательная дозапись, для одного узла легко. Если "
                  "вырастет, шардируем по сериям."),
                 ("About 2 bytes per point, so about 9 GB per day instead of 300 GB.",
                  "Около 2 байт на точку, то есть около 9 ГБ в день вместо 300 ГБ."),
                 ("Trade-off: the speed depends on assumptions (few tag values, regular data, no updates). Break "
                  "them and the advantage is gone.",
                  "Компромисс: скорость держится на допущениях (мало значений тегов, регулярные данные, нет "
                  "правок). Нарушите их - и преимущество пропадёт."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why are writes so fast? Append-only and LSM trees",
                    "Почему запись такая быстрая? Append-only и LSM-деревья"),
             text=("A normal database edits a row in place: find it on disk, read it, change it, write it back. That "
                   "is random I/O. Metrics are never edited, so we can simply append. An LSM tree (log-structured "
                   "merge tree) does it in four steps.\n\n"
                   "- WAL (write-ahead log): append the point to a log file first, so a crash loses nothing.\n"
                   "- Memtable: also put it into a sorted structure in RAM.\n"
                   "- Flush: when the memtable is full, write it to disk as one sorted, never-changing file "
                   "(SSTable). One sequential write.\n"
                   "- Compaction: in the background, merge small files into bigger sorted ones.\n\n"
                   "A write touches only RAM and the end of a file. An SSD can do hundreds of thousands of such "
                   "writes per second.",
                   "Обычная база правит строку на месте: найти на диске, прочитать, изменить, записать обратно. Это "
                   "random I/O. Метрики никто не правит, поэтому можно просто дописывать. LSM-дерево "
                   "(log-structured merge tree) делает это за четыре шага.\n\n"
                   "- WAL (журнал предзаписи): сначала дописываем точку в файл журнала, чтобы сбой ничего не "
                   "потерял.\n"
                   "- Memtable: параллельно кладём её в отсортированную структуру в памяти.\n"
                   "- Flush: когда memtable заполнилась, пишем её на диск одним отсортированным неизменяемым "
                   "файлом (SSTable). Одна последовательная запись.\n"
                   "- Compaction: в фоне сливаем мелкие файлы в более крупные отсортированные.\n\n"
                   "Запись касается только памяти и конца файла. SSD выдерживает сотни тысяч таких записей в "
                   "секунду."),
             points=[
                 ("The price: a read may have to check several files, and compaction rewrites the same data "
                  "several times (write amplification).",
                  "Цена: чтение может заглянуть в несколько файлов, а компактация переписывает одни и те же "
                  "данные по нескольку раз (write amplification)."),
                 ("A Bloom filter per file answers \"definitely not here\" or \"maybe here\" without touching the "
                  "disk. About 10 bits per key give a 1% false \"maybe\", so dozens of file reads become one or "
                  "two.",
                  "Фильтр Блума на каждый файл отвечает \"точно нет\" или \"возможно есть\", не трогая диск. Около "
                  "10 бит на ключ дают 1% ложных \"возможно\", и десятки чтений файлов превращаются в одно-два."),
                 ("If the server crashes, the memtable is lost from RAM, but it is rebuilt by replaying the WAL.",
                  "Если сервер упал, memtable пропадает из памяти, но восстанавливается проигрыванием WAL."),
             ]),
        dict(title=("Why is it small and why are queries fast?",
                    "Почему данные такие маленькие, а запросы быстрые?"),
             text=("Compression. Neighbouring points of one series look alike, so we store the difference. "
                   "Timestamps arrive every 10 seconds: the delta is always 10 and the delta of the delta is 0. "
                   "Zeros take almost no bits, so millions of timestamps cost almost nothing. For values we store "
                   "the change from the previous value (for floats, an XOR trick that leaves mostly zero bits). "
                   "Facebook's Gorilla paper reports about 1.4 bytes per value.\n\n"
                   "Layout. Data is split into time partitions, for example one per day. Writes go to \"today\". A "
                   "query for the last hour opens only today. Retention means deleting old files. Inside a "
                   "partition the points of one series are stored together. In RAM sits a tag index (an inverted "
                   "index, like a search engine): `region=us-west` maps to a list of series.",
                   "Сжатие. Соседние точки одной серии похожи, поэтому храним разницу. Время приходит каждые 10 "
                   "секунд: дельта всегда 10, а дельта дельты - 0. Нули занимают почти ноль бит, поэтому миллионы "
                   "меток времени стоят почти ничего. Для значений храним изменение относительно предыдущего (для "
                   "float - трюк с XOR, после которого почти все биты нулевые). В статье Facebook про Gorilla "
                   "получается около 1,4 байта на значение.\n\n"
                   "Раскладка. Данные режутся на партиции по времени, например по дню. Запись идёт в \"сегодня\". "
                   "Запрос за последний час открывает только сегодня. Срок хранения - это удаление старых файлов. "
                   "Внутри партиции точки одной серии лежат рядом. В памяти живёт индекс тегов (инвертированный "
                   "индекс, как в поисковике): `region=us-west` ведёт к списку серий."),
             points=[
                 ("Query \"avg CPU of prod servers in us-west\": take the series list of `region=us-west`, "
                  "intersect it with `env=prod`, read only those blocks, skip the rest.",
                  "Запрос \"средний CPU prod-серверов в us-west\": берём список серий для `region=us-west`, "
                  "пересекаем с `env=prod`, читаем только эти блоки, остальные пропускаем."),
                 ("Block metadata (min and max time or value) lets the engine skip whole blocks without reading "
                  "them.",
                  "Метаданные блоков (минимум и максимум времени или значения) позволяют пропускать целые блоки, "
                  "не читая их."),
                 ("Rollups: 5-minute averages are 30 times less data than 10-second points, so a \"last month\" "
                  "chart reads the rollup, not raw data.",
                  "Агрегаты: средние за 5 минут - это в 30 раз меньше данных, чем точки по 10 секунд, поэтому "
                  "график \"за месяц\" читает агрегат, а не сырые данные."),
             ]),
        dict(title=("Where does it break? Cardinality and the wrong use",
                    "Где ломается? Кардинальность и неправильное применение"),
             text=("Cardinality is the number of different series. The database keeps an index entry in RAM for "
                   "every series. We have 100,000 hosts x 5 metrics = 500,000 series. That is fine.\n\n"
                   "Now someone adds a tag `user_id` with 10 million values. The number of possible series jumps to "
                   "500,000 x 10,000,000 = 5 trillion. RAM runs out and queries crawl.\n\n"
                   "The rule: tags are labels with few values that you filter by (host, region, env). Values with "
                   "huge variety (user id, request id) go into fields, which are not indexed, or into another "
                   "system such as logs.",
                   "Кардинальность - это число разных серий. База держит в памяти запись индекса на каждую серию. У "
                   "нас 100 000 серверов x 5 метрик = 500 000 серий. Это нормально.\n\n"
                   "Теперь кто-то добавляет тег `user_id` с 10 млн значений. Число возможных серий прыгает до 500 "
                   "000 x 10 000 000 = 5 трлн. Память заканчивается, запросы ползут.\n\n"
                   "Правило: теги - это метки с небольшим числом значений, по которым фильтруют (host, region, "
                   "env). Значения с огромным разбросом (id пользователя, id запроса) кладут в поля (fields), "
                   "которые не индексируются, или в другую систему, например в логи."),
             points=[
                 ("Having timestamps does not make data a time series problem. Top-K over millions of series "
                  "needs sorting across series, which a time-series database is not built for.",
                  "Наличие времени не делает задачу задачей про временные ряды. Top-K по миллионам серий требует "
                  "сортировки между сериями, а база временных рядов под это не создана."),
                 ("No updates, no joins, no transactions. \"Orders by date\" belongs in Postgres.",
                  "Нет правок, соединений и транзакций. \"Заказы по дате\" - это место для Postgres."),
                 ("Negotiate in the interview: \"10-second data for a year is huge. Can we keep it a week, then "
                  "5-minute averages for a month?\"",
                  "Договаривайтесь на интервью: \"Данные по 10 секунд за год - это огромно. Можно хранить неделю, "
                  "а потом средние за 5 минут на месяц?\""),
             ]),
    ],
    hints=[
        ("How many points per second and per day? How many bytes does one Postgres row take, compared to the 16 "
         "bytes of real data?",
         "Сколько точек в секунду и в день? Сколько байт занимает строка Postgres по сравнению с 16 байтами "
         "настоящих данных?"),
        ("Does a point ever change after it is written? What does that let you do with the disk?",
         "Меняется ли точка после записи? Что это позволяет сделать с диском?"),
        ("Points 45.2, 45.3, 45.1 are almost the same. How can you store them in fewer bytes?",
         "Точки 45.2, 45.3, 45.1 почти одинаковые. Как хранить их меньшим числом байт?"),
        ("A teammate adds `user_id` as a tag. What happens to the number of series and to memory?",
         "Коллега добавил `user_id` как тег. Что произойдёт с числом серий и с памятью?"),
    ],
    rubric=[
        ("Junior: computes 50,000 per second and 4.3 billion per day, sees that one indexed Postgres table will be "
         "slow, suggests batching, partitions or a special database.",
         "Начинающий: считает 50 000 в секунду и 4,3 млрд в день, видит, что одна таблица Postgres с индексами "
         "будет тормозить, предлагает пачки, партиции или специальную базу."),
        ("Mid-level: explains append-only writes and LSM trees, time partitions with retention by dropping files, "
         "and rollups.",
         "Middle: объясняет запись только в конец и LSM-деревья, партиции по времени с удалением старого файлами "
         "и агрегаты."),
        ("Senior: explains compression (delta of delta, XOR), the tag index and Bloom filters, tags vs fields, "
         "cardinality, and a queue in front.",
         "Senior: объясняет сжатие (дельта дельты, XOR), индекс тегов и фильтры Блума, теги против полей, "
         "кардинальность и очередь перед базой."),
        ("Staff: argues when NOT to use it (stretch Postgres or Timescale first), negotiates retention and "
         "resolution, plans sharding by series and monitoring of the monitor.",
         "Staff: аргументирует, когда её НЕ брать (сначала растянуть Postgres или Timescale), договаривается о "
         "сроках и детализации, планирует шардирование по сериям и мониторинг самого мониторинга."),
    ],
    pitfalls=[
        ("Reaching for a time-series database only because data has timestamps (Top-K, orders, anything with "
         "joins or updates).",
         "Брать базу временных рядов только потому, что у данных есть время (Top-K, заказы, всё, где нужны "
         "соединения или правки)."),
        ("Putting user id or request id into tags: the number of series explodes and RAM runs out.",
         "Класть id пользователя или запроса в теги: число серий взрывается, память кончается."),
        ("Keeping 10-second resolution for a year instead of rollups.",
         "Хранить детализацию 10 секунд целый год вместо агрегатов."),
        ("Averaging averages: the mean of 5-minute means is wrong when buckets have different counts. Store sum "
         "and count (and min and max) in rollups.",
         "Усреднять средние: среднее от средних за 5 минут неверно, если в интервалах разное число точек. В "
         "агрегатах храните сумму и количество (а также min и max)."),
    ],
    followups=[
        ("How do you alert when a server stops sending data? No points means no error to catch.",
         "Как сделать алерт, когда сервер перестал слать данные? Нет точек - нет и ошибки, которую можно "
         "поймать."),
        ("One node cannot take the load any more. How do you shard?",
         "Один узел больше не тянет нагрузку. Как шардировать?"),
        ("How would you store the 99th percentile of latency in a rollup?",
         "Как хранить 99-й перцентиль задержки в агрегате?"),
    ],
    figures=[
        dict(svg=arch({"a": (0, 1, "100,000\nagents", "client"), "k": (1, 1, "Queue\n(Kafka)"),
                       "w": (2, 1, "Ingest\nworkers", "worker"), "t": (3, 1, "TSDB", "db"),
                       "q": (3, 2, "Dashboards\n+ alerts", "client")},
                      [("a", "k", "50K/s"), ("k", "w"), ("w", "t", "", "both"), ("q", "t", "query")], cw=140),
             caption=("The strong design: agents write into a queue, workers append into the time-series database (TSDB), "
                      "dashboards and alerts read from it.",
                      "Сильный вариант: агенты пишут в очередь, воркеры дописывают в базу временных рядов (TSDB), "
                      "графики и алерты читают из неё."),
             after=3),
        dict(svg=arch({"w": (0, 0.5, "New\npoint", "client"), "l": (1.3, 0, "WAL (log)"),
                       "m": (1.3, 1, "Memtable\n(RAM, sorted)", "cache"), "s": (2.6, 1, "SSTable", "blob"),
                       "c": (2.6, 0, "Compaction\n(merge)", "worker")},
                      [("w", "l", "1"), ("w", "m", "2"), ("m", "s", "3 flush"), ("s", "c", "4", "both")]),
             caption=("The LSM write path: log first, then RAM, then a sorted file on disk. Compaction merges files "
                      "in the background.",
                      "Путь записи в LSM: сначала журнал, потом память, потом отсортированный файл на диске. "
                      "Компактация сливает файлы в фоне."),
             after="d1"),
        dict(svg=_delta_table(),
             caption=("Delta of delta turns regular timestamps into zeros. Value deltas are small numbers that "
                      "need fewer bits.",
                      "Дельта дельты превращает регулярные метки времени в нули. Дельты значений - маленькие "
                      "числа, которым нужно меньше бит."),
             after="d2"),
        dict(svg=_partitions(),
             caption=("Time partitions: the last-hour query scans only today, and retention just drops the oldest "
                      "partitions.",
                      "Партиции по времени: запрос за последний час сканирует только сегодня, а срок хранения "
                      "сводится к удалению старых партиций."),
             after="d2"),
    ],
)
