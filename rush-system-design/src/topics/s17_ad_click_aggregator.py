"""Classic design rush: Ad Click Aggregator (source: devplus 24-breakdowns/01-ad-click-aggregator)."""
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
    level="Hard",
    group="Classic designs",
    topics=["Ad click aggregator", "Stream processing", "Scaling writes", "Idempotency", "OLAP"],
    title=("Design an Ad Click Aggregator", "Агрегатор кликов по рекламе"),
    statement=(
        "Design a system that collects and counts clicks on ads. Ads are shown on a website or in an app, like "
        "on Facebook. When a user clicks an ad, they are sent to the advertiser's site. Advertisers open a "
        "dashboard to see how their ads perform: how many clicks per minute, per hour, per day.\n\n"
        "Money depends on these numbers, so a lost or double-counted click is a real problem.",
        "Спроектируйте систему, которая собирает и считает клики по рекламе. Реклама показывается на сайте или в "
        "приложении, как в Facebook. Когда пользователь кликает по объявлению, он попадает на сайт рекламодателя. "
        "Рекламодатели открывают панель и смотрят, как работают их объявления: сколько кликов в минуту, в час, "
        "в день.\n\n"
        "От этих цифр зависят деньги, поэтому потерянный или посчитанный дважды клик - настоящая проблема.",
    ),
    examples="""\
Scale / Масштаб:
  10M active ads / 10 млн активных объявлений
  peak 10K clicks/s, average ~1K/s / пик 10 тыс. кликов/с, в среднем ~1 тыс./с
  ~100M clicks per day / ~100 млн кликов в день
  metrics at 1-minute granularity / метрики с шагом в 1 минуту
  dashboard query < 1 s / запрос панели < 1 с""",
    clarify=[
        ("What do advertisers need? Click counts per ad over time, with a smallest step of 1 minute. Targeting, "
         "ad serving and conversion tracking are out of scope.",
         "Что нужно рекламодателям? Число кликов по объявлению во времени с минимальным шагом в 1 минуту. "
         "Таргетинг, показ рекламы и отслеживание конверсий - за рамками задачи."),
        ("How fresh must the numbers be? As fresh as possible. Seconds is great, a few minutes is acceptable.",
         "Насколько свежими должны быть цифры? Как можно свежее. Секунды - отлично, несколько минут допустимы."),
        ("Can we lose clicks? No. A lost click is lost money, so the data must be accurate and fault tolerant.",
         "Можно ли терять клики? Нет. Потерянный клик - потерянные деньги, поэтому данные должны быть точными "
         "и отказоустойчивыми."),
        ("What if the same user clicks twice? Count it once per ad impression (one showing of an ad to one user). "
         "Full fraud detection is out of scope.",
         "Что если пользователь кликнул дважды? Считаем один раз на показ объявления (одно отображение "
         "рекламы одному пользователю). Полноценный антифрод - за рамками задачи."),
    ],
    requirements=dict(
        functional=[
            ("A user clicks an ad and is redirected to the advertiser's site.",
             "Пользователь кликает по объявлению и перенаправляется на сайт рекламодателя."),
            ("An advertiser queries click metrics over time, with a smallest step of 1 minute.",
             "Рекламодатель запрашивает метрики кликов во времени с минимальным шагом в 1 минуту."),
        ],
        nonfunctional=[
            ("Scale to a peak of 10,000 clicks per second.",
             "Масштабирование до пика в 10 000 кликов в секунду."),
            ("Dashboard queries answer in under 1 second.",
             "Запросы панели отвечают меньше чем за 1 секунду."),
            ("No click is lost (fault tolerant, accurate).",
             "Ни один клик не теряется (отказоустойчивость, точность)."),
            ("Data is as real-time as possible.", "Данные максимально близки к реальному времени."),
            ("Each click is counted once, even if it is sent twice (idempotent).",
             "Каждый клик считается один раз, даже если его прислали дважды (идемпотентность)."),
        ],
        estimates=[
            ("Traffic: the peak is 10,000 clicks per second. Peak is about 10x the average, so the average is "
             "1,000 per second, or 1,000 x 86,400 = about 100 million clicks per day.",
             "Трафик: пик - 10 000 кликов в секунду. Пик примерно в 10 раз выше среднего, значит, в среднем "
             "1 000 в секунду, то есть 1 000 x 86 400 = около 100 миллионов кликов в день."),
            ("Raw storage: one event is about 100 bytes, so 100M x 100 B = 10 GB per day, about 3.6 TB per year. "
             "Writes dominate: 10,000 per second at peak, while advertisers read rarely.",
             "Хранение сырых данных: событие около 100 байт, значит, 100 млн x 100 Б = 10 ГБ в день, около "
             "3,6 ТБ в год. Доминирует запись: 10 000 в секунду в пике, а рекламодатели читают редко."),
            ("Aggregates: one row per (ad, minute) holds the count. That is at most 100M rows per day at about "
             "20 bytes, about 2 GB per day, and in practice much less. Tiny compared with raw events.",
             "Агрегаты: одна строка на (объявление, минута) хранит счётчик. Это не больше 100 млн строк в "
             "день по 20 байт, около 2 ГБ в день, а на практике заметно меньше. Мелочь по сравнению с сырыми "
             "событиями."),
            ("A batch every 5 minutes is 10,000 x 300 s = 3M events, about 300 MB. A Kinesis shard takes "
             "1,000 records per second, so 10 shards at peak, and we plan 20.",
             "Пакет раз в 5 минут - это 10 000 x 300 с = 3 млн событий, около 300 МБ. Один шард Kinesis "
             "принимает 1 000 записей в секунду, значит, в пике нужно 10 шардов, и мы закладываем 20."),
        ],
    ),
    api=dict(
        text=("The click request must pass through our server, so that we see every click. The server counts it "
              "and answers with a redirect. `302` is a temporary redirect: the browser goes to the new address "
              "but does not remember it.",
              "Запрос клика должен проходить через наш сервер, чтобы мы видели каждый клик. Сервер считает его и "
              "отвечает редиректом. `302` - временный редирект: браузер идёт по новому адресу, но не запоминает "
              "его."),
        code="""\
GET /click?impression_id=imp_8c1f&sig=9ab3...
-> 302 Found, Location: https://advertiser.com/landing
   (the click is recorded before the redirect / клик записывается до редиректа)

GET /metrics?ad_id=123&from=2026-01-01T10:00&to=2026-01-01T11:00&step=minute
-> [ { "ts": "2026-01-01T10:00", "clicks": 87 },
     { "ts": "2026-01-01T10:01", "clicks": 91 }, ... ]""",
    ),
    data_model=dict(
        text=("Three stores with three jobs. Raw events are the source of truth. The aggregates answer dashboard "
              "queries. A small cache remembers impressions that were already clicked.",
              "Три хранилища с тремя задачами. Сырые события - источник правды. Агрегаты отвечают на запросы "
              "панели. Небольшой кэш помнит показы, по которым клик уже был."),
        code="""\
click_events   (raw, append-only, partition key = ad_id)
  impression_id, ad_id, user_id, ts
click_stats    (OLAP, one row per ad per minute)
  ad_id, minute_ts, clicks        PRIMARY KEY (ad_id, minute_ts)
seen_impressions  (Redis)
  impression_id -> 1   (for dedup / для проверки дублей)""",
    ),
    solutions=[
        dict(name=("Weak: store raw clicks, count at query time", "Слабо: хранить сырые клики и считать при запросе"),
             text=("The click service writes every click as a row into one database. When an advertiser opens "
                   "the dashboard, we run `SELECT minute, COUNT(*) ... WHERE ad_id = 123 GROUP BY minute` over "
                   "the raw rows.\n\n"
                   "It is correct and takes ten minutes to build. At our scale it falls apart. 10,000 inserts per "
                   "second overload the database, and the `GROUP BY` over millions of rows is far slower than 1 "
                   "second.",
                   "Сервис кликов пишет каждый клик строкой в одну базу. Когда рекламодатель открывает панель, "
                   "мы запускаем `SELECT minute, COUNT(*) ... WHERE ad_id = 123 GROUP BY minute` по сырым "
                   "строкам.\n\n"
                   "Это правильно и делается за десять минут. На нашем масштабе всё разваливается. 10 000 "
                   "вставок в секунду перегружают базу, а `GROUP BY` по миллионам строк намного медленнее "
                   "1 секунды."),
             points=[
                 ("Writes and heavy reads fight in one database.",
                  "Записи и тяжёлые чтения борются друг с другом в одной базе."),
                 ("Query time grows with the number of clicks, so the 1-second goal is impossible.",
                  "Время запроса растёт с числом кликов, поэтому цель в 1 секунду недостижима."),
                 ("No buffer: a spike of clicks can lose data.",
                  "Буфера нет: всплеск кликов может привести к потере данных."),
             ]),
        dict(name=("Good: raw events plus a batch job into an OLAP database",
                   "Хорошо: сырые события и пакетная задача в OLAP-базу"),
             text=("Separate writing from answering. The click service appends raw events to an event store built "
                   "for writes (Cassandra writes to an append-only log first, so it is fast). Every 5 minutes a "
                   "batch job (Apache Spark) reads the new events, counts clicks per ad per minute and writes "
                   "the totals into an OLAP database (Online Analytical Processing: a column-store such as "
                   "ClickHouse, Redshift or BigQuery that is very fast at `SUM` and `COUNT` over many rows).\n\n"
                   "Dashboard queries now read a few small pre-computed rows, so they answer in milliseconds.",
                   "Разделяем запись и ответы. Сервис кликов добавляет сырые события в хранилище событий, "
                   "рассчитанное на запись (Cassandra сначала пишет в журнал только на добавление, поэтому "
                   "быстрая). Раз в 5 минут пакетная задача (Apache Spark) читает новые события, считает клики "
                   "по объявлению за минуту и записывает итоги в OLAP-базу (Online Analytical Processing: "
                   "колоночное хранилище вроде ClickHouse, Redshift или BigQuery, очень быстрое на `SUM` и "
                   "`COUNT` по многим строкам).\n\n"
                   "Запросы панели теперь читают несколько маленьких готовых строк и отвечают за миллисекунды."),
             points=[
                 ("Fast queries and fast writes, each in a store built for the job.",
                  "Быстрые запросы и быстрая запись, каждое в хранилище, созданном для этой задачи."),
                 ("Delay: advertisers see data that is 5+ minutes old.",
                  "Задержка: рекламодатели видят данные, которым 5+ минут."),
                 ("A spike hits the event store directly, and there is no buffer in front of it.",
                  "Всплеск бьёт прямо в хранилище событий, и перед ним нет буфера."),
             ]),
        dict(name=("Strong: stream processing with Kafka and Flink",
                   "Сильно: потоковая обработка на Kafka и Flink"),
             text=("Replace the batch with a stream. The click service writes each click into a stream, a "
                   "durable log such as Kafka or Kinesis. A stream processor (Apache Flink) reads it all the "
                   "time and keeps a running counter per (ad, minute) in memory. When the minute is over, "
                   "it writes the total to the OLAP database. It can also flush the current partial minute every "
                   "few seconds, so the dashboard is only seconds behind.\n\n"
                   "Flink groups by event time (when the click happened), not by processing time (when we "
                   "received it). It waits a short moment (a watermark) for late events before it closes a "
                   "minute, so a click that arrives out of order still lands in the right minute.\n\n"
                   "The stream is also a buffer: it absorbs a spike, and its copy of the data lets us replay. "
                   "We additionally copy the raw events to cheap storage (S3) for later checks.",
                   "Заменяем пакетную задачу потоком. Сервис кликов пишет каждый клик в поток, надёжный журнал "
                   "вроде Kafka или Kinesis. Потоковый обработчик (Apache Flink) читает его постоянно и держит "
                   "в памяти текущий счётчик на (объявление, минута). Когда минута заканчивается, он записывает "
                   "итог в OLAP-базу. Он также может сбрасывать неполную текущую минуту каждые несколько секунд, "
                   "и тогда панель отстаёт всего на секунды.\n\n"
                   "Flink группирует по времени события (когда клик случился), а не по времени обработки (когда "
                   "мы его получили). Перед закрытием минуты он ждёт немного (watermark) опоздавшие события, "
                   "поэтому клик, пришедший не по порядку, всё равно попадёт в правильную минуту.\n\n"
                   "Поток ещё и буфер: он поглощает всплеск, а его копия данных позволяет перечитать события. "
                   "Дополнительно копируем сырые события в дешёвое хранилище (S3) для последующих проверок."),
             points=[
                 ("Data is seconds old, spikes are buffered, and everything scales horizontally.",
                  "Данным секунды, всплески буферизуются, всё масштабируется горизонтально."),
                 ("A plain Kafka consumer with an in-memory count is a fair answer for mid-level, but Flink "
                  "gives windows, late events and recovery that are painful to build yourself.",
                  "Обычный консьюмер Kafka со счётчиком в памяти - достойный ответ для middle, но Flink даёт "
                  "окна, опоздавшие события и восстановление, которые больно писать самому."),
                 ("Price: more moving parts to run and to monitor. Hot ads, lost data and duplicates still "
                  "need answers (deep dives).",
                  "Цена: больше частей для эксплуатации и мониторинга. Горячие объявления, потеря данных и "
                  "дубли всё ещё требуют ответов (deep dives)."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we scale to 10,000 clicks per second? What about hot ads?",
                    "Как масштабироваться до 10 000 кликов в секунду? Что с горячими объявлениями?"),
             text=("Go through the path of one click and scale each stop.\n\n"
                   "Click service: it keeps no state, so add instances behind a load balancer. Stream: Kafka and "
                   "Kinesis scale by shards (parallel lanes). Kinesis takes 1,000 records per second per shard, so "
                   "we use about 20. Partition the stream by `ad_id`: all clicks of one ad land in the same "
                   "shard, so one Flink task can count them alone. Flink: one task per shard, add tasks to "
                   "scale. OLAP: managed warehouses (BigQuery, Snowflake) scale by themselves. With ClickHouse, "
                   "shard by `advertiser_id`, so a dashboard of all ads of one advertiser reads one node.\n\n"
                   "Then the hot shard problem. Nike launches an ad with a famous athlete and one ad gets "
                   "most of the clicks, all in one shard. That shard drowns while the others are idle. Fix: "
                   "for hot ads only (known by spend or recent volume), add a random suffix to the key: "
                   "`ad123:0` ... `ad123:9`. Clicks spread over 10 shards. Flink counts each part, then removes "
                   "the suffix and adds the part into the OLAP row of `ad123` (an upsert that sums), so the "
                   "dashboard never sees the pieces.",
                   "Пройдите путь одного клика и масштабируйте каждую остановку.\n\n"
                   "Сервис кликов: состояния нет, поэтому добавляем экземпляры за балансировщиком. Поток: Kafka "
                   "и Kinesis масштабируются шардами (параллельными полосами). Kinesis принимает 1 000 записей в "
                   "секунду на шард, поэтому берём около 20. Партиционируем поток по `ad_id`: все клики одного "
                   "объявления попадают в один шард, и один таск Flink может посчитать их в одиночку. Flink: "
                   "один таск на шард, для масштабирования добавляем таски. OLAP: управляемые хранилища "
                   "(BigQuery, Snowflake) масштабируются сами. С ClickHouse шардируем по `advertiser_id`, "
                   "чтобы панель всех объявлений одного рекламодателя читала один узел.\n\n"
                   "Теперь проблема горячего шарда. Nike запускает объявление со знаменитым спортсменом, и "
                   "одно объявление получает большую часть кликов, все в один шард. Этот шард тонет, пока "
                   "остальные простаивают. Решение: только для горячих объявлений (их знаем по бюджету или "
                   "недавнему объёму) добавляем к ключу случайный суффикс: `ad123:0` ... `ad123:9`. Клики "
                   "распределяются по 10 шардам. Flink считает каждую часть, затем убирает суффикс и "
                   "добавляет часть в строку OLAP для `ad123` (upsert с суммированием), поэтому панель частей "
                   "никогда не видит."),
             points=[
                 ("Without the suffix trick, `ad_id` is a good key on average and a bad key for one viral ad.",
                  "Без трюка с суффиксом `ad_id` - хороший ключ в среднем и плохой для одного вирусного "
                  "объявления."),
                 ("Same idea as hot-key splitting in the Scaling Writes rush.",
                  "Та же идея, что разбиение горячего ключа в rush \"Масштабирование записи\"."),
             ]),
        dict(title=("How do we never lose a click, and how do we correct mistakes?",
                    "Как не потерять ни одного клика и как исправлять ошибки?"),
             text=("The stream is already durable: Kafka copies data to several brokers, Kinesis to several "
                   "zones. Keep the data for 7 days. If Flink dies, a new Flink starts and re-reads the "
                   "events from the stream. A restarted Flink loses at most the minute it had in memory, "
                   "and we simply replay from a known time. Flink also has checkpoints (it saves its state "
                   "to S3 now and then). They help for long windows like a week. Our windows are 1 minute, "
                   "so replay is enough, and skipping checkpoints is a sign of judgement.\n\n"
                   "Still, things go wrong: a bad deploy, a bug, out-of-order events. Because money is at "
                   "stake, add reconciliation. Dump the raw events from the stream into S3. Once a night, a "
                   "batch job (Spark) recounts the day from the raw events and corrects the OLAP numbers. "
                   "This is called a Lambda architecture: a speed layer (Flink) gives fast, almost "
                   "right numbers, and a batch layer (Spark) gives slow, exact numbers, which win in the "
                   "end.",
                   "Поток уже надёжный: Kafka копирует данные на несколько брокеров, Kinesis - в несколько "
                   "зон. Храните данные 7 дней. Если Flink умер, стартует новый и перечитывает события из "
                   "потока. Перезапущенный Flink теряет максимум ту минуту, что была у него в памяти, а мы "
                   "просто воспроизводим события с известного времени. У Flink ещё есть чекпоинты (он время "
                   "от времени сохраняет состояние в S3). Они помогают для длинных окон вроде недели. Наши "
                   "окна по 1 минуте, поэтому хватает воспроизведения, а отказ от чекпоинтов говорит о "
                   "здравом смысле.\n\n"
                   "Всё же что-то идёт не так: плохой деплой, баг, события не по порядку. Раз на кону деньги, "
                   "добавьте сверку (reconciliation). Сливайте сырые события из потока в S3. Раз за ночь "
                   "пакетная задача (Spark) пересчитывает день по сырым событиям и исправляет числа в OLAP. "
                   "Это называется Lambda-архитектура: скоростной слой (Flink) даёт быстрые, почти верные "
                   "числа, а пакетный слой (Spark) даёт медленные, точные, и они в итоге побеждают."),
             points=[
                 ("Raw events are the source of truth. Aggregates can always be rebuilt from them.",
                  "Сырые события - источник правды. Агрегаты всегда можно пересобрать из них."),
                 ("Correctness and low latency pull in opposite directions. The two layers give both.",
                  "Точность и низкая задержка тянут в разные стороны. Два слоя дают и то и другое."),
             ]),
        dict(title=("How do we count a click only once?", "Как посчитать клик ровно один раз?"),
             text=("A user (or a bot) can click many times or retry a request. We want one click per ad "
                   "impression.\n\n"
                   "First idea: dedupe by `user_id + ad_id`. It needs a login and it is wrong for "
                   "retargeting, where we show the same ad to the same person again on purpose. Each showing "
                   "should be countable.\n\n"
                   "Better: the ad placement service creates a unique impression id for every showing. It "
                   "sends the id to the browser with the ad, and the browser sends it back with the "
                   "click. To dedupe, the click service asks a cache (Redis): have we seen this id? If yes, "
                   "ignore. If no, write the click to the stream and then remember the id. We dedupe before the "
                   "stream, because Flink windows cannot see duplicates across two minutes.\n\n"
                   "A bot can invent fresh ids. So the placement service signs the id together with the ad id "
                   "using HMAC, a hash with a secret key. The click service checks the signature and "
                   "drops forged ids.",
                   "Пользователь (или бот) может кликнуть много раз или повторить запрос. Нам нужен один клик "
                   "на показ объявления.\n\n"
                   "Первая идея: дедупликация по `user_id + ad_id`. Нужен вход в аккаунт, и это неверно для "
                   "ретаргетинга, где мы специально показываем то же объявление тому же человеку снова. Каждый "
                   "показ должен считаться.\n\n"
                   "Лучше: сервис размещения рекламы создаёт уникальный id показа для каждого отображения. Он "
                   "отправляет id в браузер вместе с объявлением, а браузер возвращает его вместе с кликом. "
                   "Для дедупликации сервис кликов спрашивает кэш (Redis): видели ли мы этот id? Если да, "
                   "игнорируем. Если нет, пишем клик в поток и затем запоминаем id. Дедуплицируем до потока, "
                   "потому что окна Flink не видят дубли на стыке двух минут.\n\n"
                   "Бот может выдумывать новые id. Поэтому сервис размещения подписывает id вместе с id "
                   "объявления с помощью HMAC, хеша с секретным ключом. Сервис кликов проверяет подпись и "
                   "отбрасывает поддельные id."),
             points=[
                 ("Cache size: 100M ids x 16 bytes = 1.6 GB. Tiny. Use Redis with a replica and persistence.",
                  "Размер кэша: 100 млн id x 16 байт = 1,6 ГБ. Мелочь. Берите Redis с репликой и "
                  "персистентностью."),
                 ("Write to the stream first, then to the cache. If the cache write fails, the worst case is a rare "
                  "duplicate, which the nightly reconciliation catches. A lost click could never be recovered.",
                  "Сначала пишите в поток, потом в кэш. Если запись в кэш не удалась, худший случай - редкий "
                  "дубль, который поймает ночная сверка. Потерянный клик не вернуть никак."),
             ]),
    ],
    hints=[
        ("How many clicks per day is 1,000 per second? Is a `COUNT(*)` over that many rows fast?",
         "Сколько кликов в день при 1 000 в секунду? Быстр ли `COUNT(*)` по стольким строкам?"),
        ("Do advertisers need raw clicks, or counts per ad per minute? Could you compute them earlier?",
         "Нужны ли рекламодателям сырые клики или числа по объявлению за минуту? Можно ли посчитать их заранее?"),
        ("A batch every 5 minutes means data is 5 minutes old. What could process clicks continuously?",
         "Пакет раз в 5 минут означает данные возрастом 5 минут. Что могло бы обрабатывать клики непрерывно?"),
        ("One ad gets most of the clicks, all in one shard. What do you change in the partition key?",
         "Одно объявление получает большую часть кликов, все в один шард. Что вы измените в ключе партиционирования?"),
        ("A bot sends the same click 1,000 times. What unique thing can the server check?",
         "Бот шлёт один и тот же клик 1 000 раз. Что уникальное может проверить сервер?"),
    ],
    rubric=[
        ("Junior: draws click service, a database and a dashboard. Sees that aggregating raw data at query time "
         "is slow.",
         "Начинающий: рисует сервис кликов, базу и панель. Видит, что агрегация сырых данных при запросе "
         "медленная."),
        ("Mid-level: pre-aggregates, with a batch job (Spark) into an OLAP database. Explains why `302` and "
         "why events are stored separately from stats.",
         "Middle: заранее агрегирует пакетной задачей (Spark) в OLAP-базу. Объясняет, почему `302` и почему "
         "события хранятся отдельно от статистики."),
        ("Senior: moves to a stream (Kafka + Flink), explains event time and windows, sharding by `ad_id`, hot "
         "ads with a suffix, and dedup with an impression id before the stream.",
         "Senior: переходит на поток (Kafka + Flink), объясняет время события и окна, шардирование по `ad_id`, "
         "горячие объявления с суффиксом и дедупликацию по id показа до потока."),
        ("Staff: replay instead of needless checkpoints, a Lambda-style nightly reconciliation from S3, signed "
         "impression ids (HMAC), rollup tables for long ranges and a clear view of accuracy vs latency.",
         "Staff: воспроизведение вместо лишних чекпоинтов, ночная сверка в стиле Lambda из S3, подписанные "
         "id показов (HMAC), таблицы-свёртки для длинных периодов и ясное понимание точности и задержки."),
    ],
    pitfalls=[
        ("Letting the browser go straight to the advertiser's URL and sending the click report in parallel. Users "
         "and extensions can skip our tracking.",
         "Давать браузеру идти сразу на адрес рекламодателя и отправлять отчёт о клике параллельно. "
         "Пользователи и расширения могут обойти наш учёт."),
        ("Counting with `GROUP BY` over raw rows in the same database that takes the writes.",
         "Считать через `GROUP BY` по сырым строкам в той же базе, которая принимает записи."),
        ("Using `ad_id` as a partition key and forgetting the one viral ad.",
         "Использовать `ad_id` как ключ партиционирования и забыть про одно вирусное объявление."),
        ("Deduplicating inside a one-minute Flink window, so a duplicate on the other side of the minute "
         "boundary still counts.",
         "Дедуплицировать внутри минутного окна Flink, из-за чего дубль по другую сторону границы минуты "
         "всё равно считается."),
    ],
    followups=[
        ("An advertiser wants a dashboard for the last 2 years. How do you keep it fast?",
         "Рекламодатель хочет панель за последние 2 года. Как сохранить её быстрой?"),
        ("How would you detect bot clicks without changing the counting pipeline?",
         "Как бы вы нашли клики ботов, не меняя конвейер подсчёта?"),
        ("Advertisers now want clicks split by country and device. What changes?",
         "Теперь рекламодатели хотят клики с разбивкой по странам и устройствам. Что изменится?"),
    ],
    figures=[
        dict(svg=arch({"u": (0, 0, "User's\nbrowser", "client"), "c": (1.4, 0, "Click\nservice"),
                       "a": (2.8, 0, "Advertiser's\nsite", "ext"), "s": (1.4, 1.5, "Click log", "blob"),
                       "d": (2.8, 1.5, "Advertiser\ndashboard", "client")},
                      [("u", "c", "1. click"), ("c", "s", "2. record", "dash"), ("c", "a", "3. 302", "dash"),
                       ("s", "d", "4. metrics", "dash")], cw=140),
             caption=("The data flow: a click is recorded first, then the user is redirected. Advertisers read "
                      "metrics later.",
                      "Поток данных: клик сначала записывается, потом пользователь перенаправляется. "
                      "Рекламодатели читают метрики позже."),
             after="question"),
        dict(svg=arch({"u": (0, 0, "Browser", "client"), "c": (1.2, 0, "Click\nservice"), "e": (2.4, 0, "Event store", "db"),
                       "j": (3.6, 0, "Spark\nevery 5 min", "worker"), "o": (3.6, 1.3, "OLAP DB", "db"),
                       "a": (2.4, 1.3, "Dashboard", "client")},
                      [("u", "c"), ("c", "e", "raw", "dash"), ("e", "j", "read"), ("j", "o", "totals"),
                       ("a", "o", "query")], cw=118, bw=92),
             caption=("Batch design: raw events pile up, and a job turns them into per-minute totals every 5 "
                      "minutes.",
                      "Пакетный вариант: сырые события копятся, а задача раз в 5 минут превращает их в "
                      "итоги по минутам."),
             after=2),
        dict(svg=arch({"u": (0, 0, "Browser", "client"), "c": (1.2, 0, "Click\nservice"), "k": (2.4, 0, "Stream\n(Kafka)"),
                       "f": (3.6, 0, "Flink\n1-min windows", "worker"), "s": (2.4, 1.3, "S3 archive", "blob"),
                       "o": (3.6, 1.3, "OLAP DB", "db"), "a": (3.6, 2.5, "Dashboard", "client")},
                      [("u", "c"), ("c", "k", "click"), ("k", "f"), ("f", "o", "totals"),
                       ("k", "s", "raw copy", "dash"), ("a", "o", "query")], cw=118, bw=92),
             caption=("Streaming design: Flink counts per minute and updates the OLAP database within seconds. "
                      "The S3 copy of raw events is for the nightly check.",
                      "Потоковый вариант: Flink считает по минутам и обновляет OLAP-базу за секунды. Копия "
                      "сырых событий в S3 нужна для ночной сверки."),
             after=3),
        dict(svg=grid_table([["Partition key", "Where clicks go", "Verdict"],
                             ["ad_id", "viral ad: all to 1 shard", "hot shard"],
                             ["ad_id:0..9", "viral ad: 10 shards", "flat, 10 parts"],
                             ["Flink output", "strip suffix, SUM per ad", "dashboard sees ad_id"]],
                            [130, 190, 170], ch=30, hl=(2,)),
             caption=("Hot ad: add a random suffix 0-9 to the key for popular ads only. Flink adds the parts "
                      "back together.",
                      "Горячее объявление: добавляем случайный суффикс 0-9 к ключу только для популярных "
                      "объявлений. Flink складывает части обратно."),
             after="d1"),
        dict(svg=sequence(["Browser", "Click service", "Redis", "Stream"],
                          [(0, 1, "click + id + sig"), (1, 1, "verify HMAC"), (1, 2, "seen impression_id?"),
                           (2, 1, "no", "dash"), (1, 3, "write click"), (1, 2, "remember impression_id"),
                           (1, 0, "302 redirect", "dash")]),
             caption=("Dedup before the stream: verify the signature, check Redis, write to the stream, then "
                      "remember the id. A second click with the same id stops at the Redis check.",
                      "Дедупликация до потока: проверяем подпись, смотрим Redis, пишем в поток, затем "
                      "запоминаем id. Второй клик с тем же id останавливается на проверке Redis."),
             after="d3"),
    ],
)
