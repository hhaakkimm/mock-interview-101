"""System-design rush 08: Numbers to Know / estimation (Fundamentals). Source: devplus 21-core-concepts/08-numbers-to-know."""
import math
from figs import *
from sdfigs import *


def gtable(rows, widths, size=11.5, header=True, first_bold=False, pad=9, left=()):
    """Text table. rows: list of lists of str ("\\n" = new line). First row grey/bold when header."""
    lh = size + 3
    hs = [max(len(str(c).split("\n")) for c in r) * lh + pad for r in rows]
    out, y = [], 2
    for ri, r in enumerate(rows):
        x = 2
        for ci, c in enumerate(r):
            h0 = header and ri == 0
            fill = "g" if h0 or (first_bold and ci == 0) else "w"
            out.append(rect(x, y, widths[ci], hs[ri], fill))
            ls = str(c).split("\n")
            y0 = y + hs[ri] / 2 - (len(ls) - 1) * lh / 2
            for k, s in enumerate(ls):
                if ci in left and not h0:
                    out.append(text(x + 8, y0 + k * lh, s, size, anchor="start"))
                else:
                    out.append(text(x + widths[ci] / 2, y0 + k * lh, s, size, bold=h0 or (first_bold and ci == 0)))
            x += widths[ci]
        y += hs[ri]
    return svg(sum(widths) + 4, y + 2, *out)


def latency_fig():
    """Horizontal bars on a log scale (0.0001 ms .. 100 ms)."""
    items = [("Read from memory", "0.0001 ms", 0.0001), ("Cache read, same AZ", "< 1 ms", 0.5),
             ("Network between AZs", "1-2 ms", 1.5), ("Indexed DB read (cached)", "1-5 ms", 3),
             ("DB write commit", "5-15 ms", 10), ("DB read from disk", "5-30 ms", 20),
             ("Network between continents", "50-150 ms", 100)]
    x0, per, rh = 190, 50, 28
    out = []
    for i, (lab, val, ms) in enumerate(items):
        y = 6 + i * rh
        ln = max(4, math.log10(ms / 0.0001) * per)
        out.append(text(x0 - 8, y + 11, lab, 11.5, anchor="end"))
        out.append(rect(x0, y, ln, 22, "g"))
        out.append(text(x0 + ln + 6, y + 11, val, 11.5, anchor="start", bold=True))
    out.append(line(x0, 6 + len(items) * rh, x0 + 6 * per + 50, 6 + len(items) * rh, arrow=True, sw=1))
    out.append(text(x0 + 3 * per, 6 + len(items) * rh + 14, "time, log scale: each step to the right is 10 times slower", 11,
                    italic=True, fill="#444"))
    return svg(560, 6 + len(items) * rh + 28, *out)


TOPIC = dict(
    level="Easy",
    group="Fundamentals",
    topics=["Estimation", "Capacity planning", "Scale triggers", "Latency numbers"],
    title=("Numbers to Know (Estimation)", "Цифры, которые нужно знать (оценки)"),
    statement=(
        "You are asked to design a photo-sharing app. Before drawing any boxes, the interviewer asks for a "
        "back-of-the-envelope estimate, a quick rough calculation.\n\n"
        "20 million people use the app every day. On average a user uploads 0.5 photos per day and opens the feed "
        "10 times per day. A photo is 2 MB. Its metadata row (owner, caption, time, link to the file) is 1 KB. Each "
        "feed shows 20 photos as 50 KB thumbnails. We keep data for 5 years.\n\n"
        "Estimate requests per second, storage and bandwidth. Then use the numbers to decide: do we need to shard "
        "the database? A cache? A message queue? A CDN?",
        "Вас просят спроектировать приложение для обмена фотографиями. Прежде чем рисовать блоки, интервьюер просит "
        "оценку \"на салфетке\" - быстрый грубый расчёт.\n\n"
        "Приложением пользуются 20 миллионов человек в день. В среднем пользователь загружает 0,5 фото в день и "
        "открывает ленту 10 раз в день. Фото весит 2 МБ. Строка с метаданными (владелец, подпись, время, ссылка на "
        "файл) - 1 КБ. Каждая лента показывает 20 фото в виде миниатюр по 50 КБ. Данные храним 5 лет.\n\n"
        "Оцените запросы в секунду, объём хранилища и трафик. Затем по цифрам решите: нужно ли шардировать базу? "
        "Нужен ли кэш? Очередь сообщений? CDN?",
    ),
    examples="""\
Scale / Масштаб:
  20M daily users / 20 млн пользователей в день
  0.5 uploads + 10 feed opens per user per day / 0,5 загрузки + 10 открытий ленты на пользователя в день
  photo 2 MB, metadata 1 KB, thumbnail 50 KB x 20 per feed / фото 2 МБ, метаданные 1 КБ, миниатюра 50 КБ x 20 на ленту
  peak = 5 x average, keep 5 years / пик = 5 x среднее, хранение 5 лет""",
    clarify=[
        ("How big is the peak compared with the average? Assume 5 times the average.",
         "Насколько пик больше среднего? Считайте, что в 5 раз."),
        ("What goes where? Metadata rows go to the database. Photos and thumbnails go to object storage (like S3).",
         "Что где лежит? Строки с метаданными - в базе. Фото и миниатюры - в объектном хранилище (вроде S3)."),
        ("Must the feed be fresh to the second? No, a few seconds old is fine.",
         "Должна ли лента быть свежей до секунды? Нет, отставание на несколько секунд допустимо."),
        ("Do we count dollars? No. We only want orders of magnitude and a design that is not wasteful.",
         "Считаем ли доллары? Нет. Нужны только порядки величин и дизайн без лишней расточительности."),
    ],
    requirements=dict(
        nonfunctional=[
            ("The output is a short list of numbers (QPS, storage, bandwidth) and a decision for each component, "
             "with a reason.",
             "Результат - короткий список цифр (QPS, хранилище, трафик) и решение по каждому компоненту с "
             "обоснованием."),
            ("Assumptions are said aloud, so the interviewer can correct them.",
             "Допущения проговариваются вслух, чтобы интервьюер мог их поправить."),
        ],
        estimates=[
            ("Shortcut: a day has 86,400 seconds, so dividing by 100,000 gives a quick approximation. 10M per day is "
             "about 100 per second (exactly 116).",
             "Приём: в сутках 86 400 секунд, поэтому деление на 100 000 даёт быструю прикидку. 10 млн в день - "
             "около 100 в секунду (точно 116)."),
            ("Uploads: 20M x 0.5 = 10M photos per day, about 116 per second, about 600 per second at peak (x5).",
             "Загрузки: 20 млн x 0,5 = 10 млн фото в день, около 116 в секунду, в пике около 600 (x5)."),
            ("Feed opens: 20M x 10 = 200M per day, about 2,300 per second, about 12,000 per second at peak.",
             "Открытия ленты: 20 млн x 10 = 200 млн в день, около 2 300 в секунду, в пике около 12 000."),
            ("Metadata: 10M x 1 KB = 10 GB per day, 3.65 TB per year, about 18 TB in 5 years.",
             "Метаданные: 10 млн x 1 КБ = 10 ГБ в день, 3,65 ТБ в год, около 18 ТБ за 5 лет."),
            ("Photos: 10M x 2 MB = 20 TB per day, 7.3 PB per year, about 36 PB in 5 years. That is object "
             "storage territory.",
             "Фото: 10 млн x 2 МБ = 20 ТБ в день, 7,3 ПБ в год, около 36 ПБ за 5 лет. Это территория объектного "
             "хранилища."),
            ("Feed traffic at peak: 12,000 feeds per second x 20 thumbnails x 50 KB = 12 GB/s, about 96 Gbps. "
             "One server network card does 25 Gbps.",
             "Трафик лент в пике: 12 000 лент в секунду x 20 миниатюр x 50 КБ = 12 ГБ/с, около 96 Гбит/с. Одна "
             "сетевая карта сервера даёт 25 Гбит/с."),
            ("Hot metadata: the last 7 days = 70M rows x 1 KB = 70 GB.",
             "Горячие метаданные: последние 7 дней = 70 млн строк x 1 КБ = 70 ГБ."),
        ],
    ),
    solutions=[
        dict(name=("Weak: guess with outdated numbers", "Слабо: гадать по устаревшим цифрам"),
             text=("The candidate starts from rules learned years ago: \"a database over 100 GB must be split\", "
                   "\"Redis holds at most 32 GB\", \"5,000 writes per second need a queue\". The design that "
                   "follows has 64 database shards, a sharded Redis cluster and Kafka in front of every write.\n\n"
                   "Nothing here is checked against the numbers of this problem.",
                   "Кандидат начинает с правил, выученных много лет назад: \"база больше 100 ГБ должна быть "
                   "разрезана\", \"в Redis помещается максимум 32 ГБ\", \"5 000 записей в секунду требуют "
                   "очереди\". Дизайн получается с 64 шардами базы, шардированным кластером Redis и Kafka перед "
                   "каждой записью.\n\n"
                   "Ни одно решение не проверено цифрами этой задачи."),
             points=[
                 ("Hardware moved on: one database holds tens of terabytes and one cache holds up to about 1 TB.",
                  "Железо ушло вперёд: одна база держит десятки терабайт, один кэш - до примерно 1 ТБ."),
                 ("Result: a system 10 times more complex than needed, with many more ways to fail.",
                  "Итог: система в 10 раз сложнее, чем нужно, и с гораздо большим числом способов сломаться."),
             ]),
        dict(name=("Good: do the math for every resource", "Хорошо: посчитать каждый ресурс"),
             text=("Go resource by resource. For each one: (1) turn \"per day\" into \"per second\", (2) multiply by "
                   "the peak factor, (3) storage = items x size x retention, (4) bandwidth = requests per second x "
                   "bytes per request, (5) compare the result with what one machine can do.\n\n"
                   "Here that gives 600 uploads and 12,000 feed opens per second at peak, 18 TB of metadata, 36 PB "
                   "of photos and 96 Gbps of thumbnail traffic.",
                   "Идём по ресурсам. Для каждого: (1) переводим \"в день\" в \"в секунду\", (2) умножаем на "
                   "коэффициент пика, (3) хранилище = число объектов x размер x срок хранения, (4) трафик = запросы "
                   "в секунду x байты на запрос, (5) сравниваем результат с тем, что умеет одна машина.\n\n"
                   "Здесь получается 600 загрузок и 12 000 открытий ленты в секунду в пике, 18 ТБ метаданных, 36 ПБ "
                   "фото и 96 Гбит/с трафика миниатюр."),
             points=[
                 ("Numbers are rounded on purpose. We need the order of magnitude, not the third digit.",
                  "Числа округляются нарочно. Нужен порядок величины, а не третья цифра."),
                 ("Separate what goes into the database (1 KB rows) from what goes into object storage (2 MB "
                  "photos). Mixing them gives a wrong answer by a factor of 2,000.",
                  "Разделяйте то, что идёт в базу (строки по 1 КБ), и то, что идёт в объектное хранилище (фото "
                  "по 2 МБ). Если их смешать, ошибка будет в 2 000 раз."),
             ]),
        dict(name=("Strong: compare with limits, decide, name the next trigger",
                   "Сильно: сравнить с пределами, принять решение, назвать следующий порог"),
             text=("Put each result next to the limit of the component and decide.\n\n"
                   "Database: 18 TB is under the single-instance limit of about 64 TiB, and 600 writes per second "
                   "is far below 10-20k. No sharding. Use one primary with replicas for availability. Cache: the "
                   "hot set is 70 GB and fits one node, but an indexed lookup already takes a few milliseconds, so "
                   "the cache is optional. Queue: 600 jobs per second is tiny, so use it only to make thumbnails "
                   "in the background. Storage and CDN: 36 PB and 96 Gbps rule out serving photos from our own "
                   "servers, so use object storage plus a CDN. App servers: 12,000 requests per second means a "
                   "few servers, at least 3 for availability.\n\n"
                   "Then say what changes at 10 times the load, and which limit breaks first.",
                   "Ставим каждый результат рядом с пределом компонента и решаем.\n\n"
                   "База: 18 ТБ - меньше предела одного экземпляра в около 64 ТиБ, а 600 записей в секунду - далеко "
                   "от 10-20 тысяч. Шардирования нет. Берём один основной сервер с репликами для доступности. Кэш: "
                   "горячий набор 70 ГБ помещается на один узел, но поиск по индексу и так занимает несколько "
                   "миллисекунд, поэтому кэш необязателен. Очередь: 600 задач в секунду - мелочь, используем её "
                   "только для фоновых миниатюр. Хранилище и CDN: 36 ПБ и 96 Гбит/с исключают отдачу фото с наших "
                   "серверов, поэтому берём объектное хранилище и CDN. Серверы приложения: 12 000 запросов в "
                   "секунду - это несколько серверов, минимум 3 для доступности.\n\n"
                   "Потом скажите, что изменится при нагрузке в 10 раз больше и какой предел сломается первым."),
             points=[
                 ("At 10x: writes 6,000 per second (still under 10k, but getting close), reads 120,000 per second "
                  "(now cache and replicas are needed), metadata 180 TB (now sharding or a distributed database).",
                  "При 10x: записи 6 000 в секунду (ещё меньше 10 тыс., но уже близко), чтения 120 000 в секунду "
                  "(теперь нужны кэш и реплики), метаданные 180 ТБ (теперь шардирование или распределённая база)."),
                 ("Replication for availability is not sharding. A primary with replicas is still \"one "
                  "database\" for capacity planning.",
                  "Репликация ради доступности - это не шардирование. Основной сервер с репликами для расчёта "
                  "ёмкости - всё ещё \"одна база\"."),
             ]),
    ],
    deep_dives=[
        dict(title=("Latency numbers: what is fast, what is slow", "Цифры задержек: что быстро, что медленно"),
             text=("Reading from memory takes about 100 nanoseconds, 0.0001 ms. A network call inside one data "
                   "center is under 1 ms. Between two availability zones (separate buildings in one region) it is "
                   "1-2 ms. An indexed read from a database is 1-5 ms when the data is cached and 5-30 ms when it "
                   "comes from disk. A write commit costs 5-15 ms. Between continents expect 50-150 ms, and "
                   "physics will not let you do better.\n\n"
                   "Two lessons. First, candidates often overestimate the SSD. A simple lookup by key with an "
                   "index is already a few milliseconds, so adding a cache just for speed is not always justified. "
                   "Second, distance is the biggest number in the list. One hop across an ocean costs more than "
                   "a hundred reads inside a data center.",
                   "Чтение из памяти занимает около 100 наносекунд, то есть 0,0001 мс. Сетевой вызов внутри одного "
                   "дата-центра - меньше 1 мс. Между двумя зонами доступности (отдельные здания в одном регионе) "
                   "- 1-2 мс. Чтение из базы по индексу - 1-5 мс, если данные в кэше, и 5-30 мс, если с диска. "
                   "Подтверждение записи стоит 5-15 мс. Между континентами ждите 50-150 мс, и физика не даст "
                   "сделать лучше.\n\n"
                   "Два вывода. Во-первых, кандидаты часто переоценивают задержку SSD. Простой поиск по ключу с "
                   "индексом - это уже несколько миллисекунд, поэтому кэш ради одной скорости оправдан не всегда. "
                   "Во-вторых, расстояние - самая большая цифра в списке. Один прыжок через океан стоит дороже, "
                   "чем сотня чтений внутри дата-центра."),
             points=[
                 ("Still cache expensive queries (joins, aggregates). The advice only covers a simple indexed "
                  "lookup.",
                  "Дорогие запросы (соединения, агрегаты) всё равно кэшируйте. Совет касается только простого "
                  "поиска по индексу."),
                 ("Servers have a lot of memory, so local in-memory caches are a cheap first step.",
                  "На серверах много памяти, поэтому локальный кэш в памяти - дешёвый первый шаг."),
             ]),
        dict(title=("Limits of each component and when to scale",
                    "Пределы каждого компонента и когда масштабироваться"),
             text=("Modern machines are big. A cloud server can have 512 GB to several TB of RAM, tens of "
                   "terabytes of local SSD and a 25 Gbps network card. So a lot of systems that once needed a "
                   "cluster now fit on one box.\n\n"
                   "A cache node holds up to about 1 TB and does 100k+ operations per second. A single database "
                   "primary holds up to about 64 TiB, serves about 50k read transactions per second, and takes "
                   "10-20k writes per second. An app server keeps 100k+ connections open, and the first thing "
                   "to run out is CPU, not memory. A message queue broker moves up to about 1 million messages per "
                   "second with a few milliseconds of delay.\n\n"
                   "Scale when you get near the limit, not before: the database when writes pass 10k per second, "
                   "data nears 50 TiB or backups take hours; the cache when memory is above 80% or hit rate falls "
                   "below 80%; app servers when CPU is above 70%; the queue near 800k messages per second.",
                   "Современные машины большие. У облачного сервера может быть от 512 ГБ до нескольких ТБ ОЗУ, "
                   "десятки терабайт локального SSD и сетевая карта на 25 Гбит/с. Поэтому многие системы, которым "
                   "раньше нужен был кластер, теперь помещаются на одну машину.\n\n"
                   "Узел кэша держит до примерно 1 ТБ и выполняет 100 тыс. и больше операций в секунду. Один "
                   "основной сервер базы хранит до примерно 64 ТиБ, обслуживает около 50 тыс. транзакций чтения в "
                   "секунду и принимает 10-20 тыс. записей в секунду. Сервер приложения держит открытыми 100 тыс. "
                   "и больше соединений, и первым заканчивается CPU, а не память. Брокер очереди пропускает до "
                   "примерно 1 млн сообщений в секунду с задержкой в несколько миллисекунд.\n\n"
                   "Масштабируйтесь, когда подошли к пределу, а не раньше: базу - когда записи превысили 10 тыс. "
                   "в секунду, данные подходят к 50 ТиБ или бэкап идёт часами; кэш - когда память занята больше "
                   "чем на 80% или доля попаданий упала ниже 80%; серверы приложения - когда CPU выше 70%; очередь - "
                   "около 800 тыс. сообщений в секунду."),
             points=[
                 ("These are typical values for well-tuned systems, not hard laws. Say \"about\" and move on.",
                  "Это типичные значения для хорошо настроенных систем, а не законы. Говорите \"около\" и "
                  "двигайтесь дальше."),
                 ("Cheap mistakes to avoid: sharding at 500 GB, a queue at 5k writes per second, a cache "
                  "cluster for 100 GB.",
                  "Дорогие ошибки, которых нужно избегать: шардирование на 500 ГБ, очередь на 5 тыс. записей в "
                  "секунду, кластер кэша для 100 ГБ."),
             ]),
        dict(title=("The classic estimation mistakes", "Классические ошибки в оценках"),
             text=("Premature sharding is number one. Take a Yelp-like service: 10 million businesses x 1 KB = "
                   "10 GB. That is tiny, yet candidates start choosing a shard key. Another case: a leaderboard "
                   "with 100,000 contests x 100,000 users x 40 bytes = 400 GB. It fits in one large cache.\n\n"
                   "Second, overestimating latency, as in the previous dive: adding a cache for a lookup that "
                   "already takes a couple of milliseconds.\n\n"
                   "Third, over-engineering the write path. With 5,000 writes per second, candidates add a queue "
                   "\"to buffer\" them, but a tuned Postgres takes 20k+ simple writes per second. What really limits "
                   "writes is complex multi-table transactions, too many indexes and heavy reads at the same time. "
                   "A queue is justified by guaranteed delivery, spikes above the database limit or decoupling "
                   "services, not by 5k writes per second.\n\n"
                   "Last, cost: in an interview a rough \"is this wasteful?\" is enough. Nobody expects a price "
                   "table. But 100 machines where 1 would do is a red flag.",
                   "Ошибка номер один - преждевременное шардирование. Возьмём сервис вроде Yelp: 10 миллионов "
                   "заведений x 1 КБ = 10 ГБ. Это крошечный объём, а кандидаты уже выбирают ключ шардирования. Ещё "
                   "случай: таблица лидеров со 100 000 соревнований x 100 000 пользователей x 40 байт = 400 ГБ. Она "
                   "помещается в один большой кэш.\n\n"
                   "Вторая ошибка - переоценка задержек, как в предыдущем разделе: добавлять кэш для запроса, "
                   "который и так занимает пару миллисекунд.\n\n"
                   "Третья - переусложнённый путь записи. При 5 000 записей в секунду кандидаты добавляют очередь "
                   "\"для буфера\", хотя настроенный Postgres принимает 20 тыс. и больше простых записей в "
                   "секунду. На запись по-настоящему влияют сложные транзакции по нескольким таблицам, слишком "
                   "много индексов и тяжёлые чтения в то же время. Очередь оправдана гарантированной доставкой, "
                   "всплесками выше предела базы или развязкой сервисов, а не 5 тыс. записей в секунду.\n\n"
                   "И наконец, деньги: на интервью достаточно грубого \"не слишком ли расточительно?\". Таблицу цен "
                   "никто не ждёт. Но 100 машин там, где хватило бы одной, - тревожный знак."),
             points=[
                 ("A good habit: before adding any component, say which number it protects against.",
                  "Хорошая привычка: прежде чем добавить компонент, скажите, от какой цифры он защищает."),
                 ("Slow down and do the math first. It takes one minute and saves ten minutes of wrong design.",
                  "Не торопитесь и сначала посчитайте. Это минута, которая экономит десять минут неверного дизайна."),
             ]),
    ],
    hints=[
        ("How many seconds are in a day? Can you round it to make the division easy?",
         "Сколько секунд в сутках? Можно ли округлить, чтобы делить было проще?"),
        ("Which numbers go to the database and which to object storage? How far apart are they in size?",
         "Какие цифры идут в базу, а какие в объектное хранилище? Насколько они различаются по размеру?"),
        ("Put 18 TB and 600 writes per second next to the limits of one database. What do you see?",
         "Поставьте 18 ТБ и 600 записей в секунду рядом с пределами одной базы. Что вы видите?"),
        ("Which number tells you that photos cannot be served from your own servers?",
         "Какая цифра говорит, что фото нельзя отдавать с собственных серверов?"),
    ],
    rubric=[
        ("Junior: converts per-day numbers to per-second and computes storage as items x size.",
         "Начинающий: переводит цифры в день в цифры в секунду и считает хранилище как число объектов x размер."),
        ("Mid-level: separates metadata from files, applies a peak factor and computes bandwidth.",
         "Middle: разделяет метаданные и файлы, применяет коэффициент пика и считает трафик."),
        ("Senior: compares each result with the limit of a component and decides: no sharding, a CDN is a must, "
         "the queue is only for background jobs.",
         "Senior: сравнивает каждый результат с пределом компонента и решает: шардирования нет, CDN обязателен, "
         "очередь только для фоновых задач."),
        ("Staff: names the first limit to break at 10x, knows modern hardware sizes, and keeps the design as "
         "simple as the numbers allow.",
         "Staff: называет, какой предел сломается первым при 10x, знает размеры современного железа и держит дизайн "
         "настолько простым, насколько позволяют цифры."),
    ],
    pitfalls=[
        ("Quoting numbers from 2015: \"a database must be split at 100 GB\".",
         "Цитировать цифры 2015 года: \"базу надо резать на 100 ГБ\"."),
        ("Mixing up bytes and bits (12 GB/s is 96 Gbps), or MB and GB, and being wrong by a factor of 8 or 1,000.",
         "Путать байты и биты (12 ГБ/с - это 96 Гбит/с) или МБ и ГБ и ошибаться в 8 или 1 000 раз."),
        ("Forgetting the peak and designing for the average.",
         "Забыть про пик и проектировать под среднее."),
        ("Adding a cache, a queue or shards without naming the number that requires them.",
         "Добавлять кэш, очередь или шарды, не назвав цифру, которая их требует."),
    ],
    followups=[
        ("The product adds 30-second videos of 30 MB each. Redo the storage and bandwidth numbers.",
         "Продукт добавляет 30-секундные видео по 30 МБ. Пересчитайте хранилище и трафик."),
        ("Traffic grows 10 times. Which limit do you hit first and what do you do?",
         "Трафик вырос в 10 раз. В какой предел вы упрётесь первым и что сделаете?"),
        ("How would the numbers change if all users were in one country and one time zone?",
         "Как изменятся цифры, если все пользователи в одной стране и одном часовом поясе?"),
    ],
    figures=[
        dict(svg=gtable([["Rule of thumb", "Example"],
                         ["1 day = 86,400 s, divide by ~100,000", "10M per day = ~100 per second"],
                         ["Peak = 3-10 x average (here 5 x)", "116/s average = ~600/s peak"],
                         ["1 KB x 1M = 1 GB;  1 KB x 1B = 1 TB", "10M x 1 KB = 10 GB per day"],
                         ["Bytes to bits: multiply by 8", "12 GB/s = 96 Gbps"],
                         ["Round hard, keep the order of magnitude", "2,315/s is about 2,000/s"]],
                        [290, 260], left=(0, 1)),
             caption=("Estimation shortcuts we use in this problem.",
                      "Приёмы быстрой оценки, которые мы применяем в этой задаче."),
             after="question"),
        dict(svg=gtable([["Resource", "Calculation", "Result"],
                         ["Uploads, peak", "20M x 0.5 = 10M/day;  10M / 86,400 = 116/s;  x5", "~600 per second"],
                         ["Feed opens, peak", "20M x 10 = 200M/day;  200M / 86,400 = 2,315/s;  x5", "~12,000 per second"],
                         ["Metadata, 5 years", "10M x 1 KB x 365 x 5", "~18 TB"],
                         ["Photos, 5 years", "10M x 2 MB x 365 x 5", "~36 PB"],
                         ["Feed traffic, peak", "12,000 x 20 thumbs x 50 KB", "12 GB/s = ~96 Gbps"],
                         ["Hot metadata", "7 days x 10M x 1 KB", "~70 GB"]],
                        [120, 290, 150], first_bold=True, left=(1,)),
             caption=("The worked estimate. Every row is one resource, one calculation and one rounded result.",
                      "Расчёт целиком. Каждая строка - один ресурс, одно вычисление и один округлённый результат."),
             after=2),
        dict(svg=arch({"c": (0, 1.4, "Users", "client"), "cdn": (1, 0, "CDN\nthumbnails", "cache"),
                       "lb": (1, 1.4, "Load\nbalancer", "lb"), "app": (2, 1.4, "App servers\n(3 or more)", "worker"),
                       "s3": (3, 0, "Object store\n(photos)", "blob"), "db": (3, 1.4, "Postgres +\nreplicas", "db"),
                       "k": (3, 2.7, "Cache\n(optional, 70 GB)", "cache"),
                       "q": (2, 2.7, "Queue +\nthumbnail jobs", "worker")},
                      [("c", "cdn", "thumbnails"), ("c", "lb", "API"), ("lb", "app"), ("app", "db"),
                       ("app", "k", "", "dash"), ("app", "q"), ("cdn", "s3", "origin"), ("app", "s3")],
                      cw=135, rh=72, bw=92, bh=50),
             caption=("What the numbers say we need: no sharding, no big cache cluster. Object storage and a CDN "
                      "carry the heavy bytes, one database with replicas holds the metadata, a queue does only "
                      "background thumbnails.",
                      "Что говорят цифры: шардирование и большой кластер кэша не нужны. Объектное хранилище и CDN "
                      "везут тяжёлые байты, одна база с репликами хранит метаданные, очередь занимается только "
                      "фоновыми миниатюрами."),
             after=3),
        dict(svg=latency_fig(),
             caption=("Typical latencies on a log scale. Memory is a million times faster than crossing an ocean.",
                      "Типичные задержки в логарифмическом масштабе. Память в миллион раз быстрее, чем пересечь "
                      "океан."),
             after="d1"),
        dict(svg=gtable([["Component", "Typical limits of one node", "Scale it when"],
                         ["Cache", "up to ~1 TB RAM\n100k+ ops/s, under 1 ms", "memory > 80%\nhit rate < 80%"],
                         ["Database", "up to ~64 TiB\n~50k reads/s, 10-20k writes/s", "writes > 10k/s, data near\n50 TiB, backups take hours"],
                         ["App server", "100k+ connections\n8-64 cores", "CPU > 70%\nlatency above the SLA"],
                         ["Message queue", "~1M messages/s per broker\n1-5 ms, up to 50 TB", "near 800k messages/s\nconsumer lag keeps growing"]],
                        [110, 230, 210], first_bold=True),
             caption=("Cheat sheet: limits of one node and the signs that it is time to scale.",
                      "Шпаргалка: пределы одного узла и признаки, что пора масштабироваться."),
             after="d2"),
    ],
)
