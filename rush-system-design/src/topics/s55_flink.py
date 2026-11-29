"""Key technologies: Apache Flink, framed as a live per-minute view counter."""
from figs import *
from sdfigs import *


def _grid(rows, widths, rh=30, size=11, note=None):
    """Text table with custom column widths; first row is the header (grey, bold)."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            out.append(rect(x, y, widths[c], rh, "g" if r == 0 else "w"))
            ls = s.split("\n")
            for k, t in enumerate(ls):
                out.append(text(x + widths[c] / 2, y + rh / 2 + (k - (len(ls) - 1) / 2) * (size + 2), t, size,
                                bold=(r == 0)))
            x += widths[c]
        y += rh
    W = sum(widths) + 4
    if note:
        for k, ln in enumerate(note.split("\n")):
            out.append(text(W / 2, y + 14 + k * 14, ln, 10.5, italic=True))
        y += 8 + 14 * len(note.split("\n"))
    return svg(W, y + 2, *out)


TOPIC = dict(
    level="Hard",
    group="Key technologies",
    topics=["Apache Flink", "Stream processing", "Windows and watermarks", "Checkpoints"],
    title=("Apache Flink", "Apache Flink"),
    statement=(
        "You work on the analytics team of a video app called Reely. At peak, viewers send about 200,000 \"view\" "
        "events per second into a Kafka topic. The product team wants a live dashboard: the number of views per "
        "video per minute, never more than about a minute behind. Phones sometimes send events late or out of order. "
        "The numbers must stay correct when a server crashes: no lost views and no double-counted views.\n\n"
        "A colleague proposes Apache Flink. Explain why a simple consumer service is not enough, what Flink does for "
        "you, how it works inside, and when you would NOT use it.",
        "Вы работаете в команде аналитики видеоприложения Reely. В пике зрители шлют около 200 000 событий "
        "\"просмотр\" в секунду в топик Kafka. Продукту нужен живой дашборд: число просмотров на каждое видео за "
        "каждую минуту, с отставанием не больше минуты. Телефоны иногда присылают события с опозданием или не по "
        "порядку. Цифры должны оставаться верными, когда падает сервер: без потерянных и без посчитанных дважды "
        "просмотров.\n\n"
        "Коллега предлагает Apache Flink. Объясните, почему простого сервиса-потребителя недостаточно, что Flink "
        "делает за вас, как он устроен внутри и когда вы бы его НЕ брали.",
    ),
    examples="""\
Scale / Масштаб:
  peak 200,000 view events/s, ~200 bytes each (~40 MB/s) / пик 200 000 событий/с, ~200 байт (~40 МБ/с)
  ~500K videos get views in one minute / ~500 тыс. видео получают просмотры за минуту
  result at most ~1 minute behind / результат отстаёт не больше ~1 минуты
  late events: usually under 2 minutes / опоздавшие события: обычно меньше 2 минут""",
    clarify=[
        ("Do we really need real time? Yes: the dashboard is live and a minute is the limit. (If an hourly report "
         "was enough, a batch job would be simpler and cheaper.)",
         "Нужно ли нам реальное время? Да: дашборд живой, и предел - минута. (Если бы хватало отчёта раз в час, "
         "пакетная задача была бы проще и дешевле.)"),
        ("What is counted? One view event adds 1 to its video in the minute when the view happened, not the minute "
         "when we received it.",
         "Что считаем? Событие просмотра добавляет 1 видео в ту минуту, когда просмотр случился, а не когда мы "
         "его получили."),
        ("How late can events be? Mostly under 2 minutes. A few are hours late, and those can be fixed by a nightly "
         "batch.",
         "Насколько поздно приходят события? В основном меньше чем через 2 минуты. Единицы опаздывают на часы, их "
         "можно поправить ночной пакетной задачей."),
        ("What if the system crashes? It must resume without losing or double-counting views. The dashboard may "
         "pause for a short time.",
         "Что если система упадёт? Она должна продолжить без потерь и двойного счёта. Дашборд может ненадолго "
         "замереть."),
    ],
    requirements=dict(
        functional=[
            ("Count views per video in one-minute windows, by the time the view happened.",
             "Считать просмотры по видео в окнах по одной минуте, по времени самого просмотра."),
            ("Publish each minute's count to a store the dashboard reads from.",
             "Публиковать счётчик каждой минуты в хранилище, из которого читает дашборд."),
            ("Fix a minute's count when a late event arrives.",
             "Исправлять счётчик минуты, когда приходит опоздавшее событие."),
        ],
        nonfunctional=[
            ("A minute's count is published within about 1 minute after that minute ends.",
             "Счётчик минуты публикуется примерно через минуту после её окончания."),
            ("Correct after a crash: no lost and no duplicated views.",
             "Верный результат после падения: без потерянных и без повторных просмотров."),
            ("Scales with traffic by adding machines.", "Масштабируется с трафиком добавлением машин."),
        ],
        estimates=[
            ("Input: 200,000 events per second x 200 bytes = 40 MB per second. With 40 Kafka partitions, each "
             "partition carries about 5,000 events per second, which one task handles easily.",
             "Вход: 200 000 событий в секунду x 200 байт = 40 МБ в секунду. При 40 партициях Kafka на партицию "
             "приходится около 5 000 событий в секунду, с этим легко справляется одна задача."),
            ("State: about 500K videos are active in a minute, and one counter is about 100 bytes, so the state is "
             "about 50 MB. It fits in memory.",
             "Состояние: за минуту активны около 500 тыс. видео, один счётчик занимает около 100 байт, значит "
             "состояние около 50 МБ. Оно помещается в память."),
            ("Output: 500K counts per minute is about 8,000 writes per second to the dashboard store. Fine for "
             "Redis or a database.",
             "Выход: 500 тыс. счётчиков в минуту - это около 8 000 записей в секунду в хранилище дашборда. Для "
             "Redis или базы это нормально."),
        ],
    ),
    data_model=dict(
        text=("Flink is a pipeline, not a database. These are the stream it reads and the rows it writes.",
              "Flink - это конвейер, а не база. Вот поток, который он читает, и строки, которые он пишет."),
        code="""\
Input event (Kafka topic "views", key = video_id, 40 partitions)
  { video_id: "v91", user_id: "u5", event_time: "12:00:50.120" }

Output row (Redis / SQL), written as an UPSERT
  views_per_minute
    video_id, window_start     PRIMARY KEY      -- the same row is overwritten, never added twice
    count""",
    ),
    solutions=[
        dict(name=("Weak: a consumer service with counters in memory",
                   "Слабо: сервис-потребитель со счётчиками в памяти"),
             text=("Write a service that reads the Kafka topic and keeps a map `video_id -> count` for the current "
                   "minute. When the minute ends, it writes the map to the dashboard store. For a stateless task (reformat "
                   "each event, write it to a database) this is exactly right. Here the counts are state.",
                   "Пишем сервис, который читает топик Kafka и держит словарь `video_id -> count` для текущей "
                   "минуты. Когда минута заканчивается, он записывает словарь в хранилище дашборда. Для задач без "
                   "состояния (переформатировать событие и записать в базу) это именно то, что нужно. Здесь же "
                   "счётчики - это состояние."),
             points=[
                 ("A crash loses the map. Replaying the whole topic to rebuild it is slow and costly.",
                  "Падение теряет словарь. Перечитывать весь топик, чтобы его восстановить, долго и дорого."),
                 ("To add a second instance you must move part of the map to it. That is a hard dance with many "
                  "failure cases.",
                  "Чтобы добавить второй экземпляр, нужно перенести ему часть словаря. Это сложный танец с кучей "
                  "ошибочных случаев."),
                 ("Late events: when is a minute \"done\"? A wall clock guess gives wrong numbers.",
                  "Опоздавшие события: когда минута \"закончена\"? Догадка по настенным часам даёт неверные "
                  "цифры."),
             ]),
        dict(name=("Good: consumers that `INCR` counters in Redis",
                   "Хорошо: потребители, которые делают `INCR` счётчиков в Redis"),
             text=("Move the state out of the service. Many stateless consumers (one consumer group) read the topic and "
                   "run `INCR views:v91:12:00` in Redis for every event. The key contains the minute of the "
                   "event, so late events land in the right minute. A crash loses nothing, because the counters are in "
                   "Redis, and adding consumers is easy.\n\n"
                   "It is a real option and good for modest load. But the guarantees are weak.",
                   "Выносим состояние из сервиса. Много потребителей без состояния (одна consumer group) читают "
                   "топик и на каждое событие делают `INCR views:v91:12:00` в Redis. В ключе стоит минута "
                   "события, поэтому опоздавшие попадают в правильную минуту. Падение ничего не теряет, потому что "
                   "счётчики лежат в Redis, а добавлять потребителей легко.\n\n"
                   "Это рабочий вариант и хорош для умеренной нагрузки. Но гарантии у него слабые."),
             points=[
                 ("Duplicates: if a consumer crashes after `INCR` but before it commits its Kafka offset, the event "
                  "is read again and counted twice.",
                  "Дубли: если потребитель падает после `INCR`, но до фиксации офсета Kafka, событие прочитают "
                  "снова и посчитают дважды."),
                 ("One Redis write per event means 200,000 writes per second, and it is hard to know when a minute "
                  "is complete. Sliding windows and joins are hard to build.",
                  "Одна запись в Redis на событие - это 200 000 записей в секунду, и трудно понять, когда минута "
                  "завершена. Скользящие окна и соединения потоков строить сложно."),
             ]),
        dict(name=("Strong: a Flink job with event-time windows and checkpoints",
                   "Сильно: задача Flink с окнами по времени события и чекпоинтами"),
             text=("Write one Flink job. The source reads Kafka. `keyBy(video_id)` sends all events of one video to "
                   "the same task. A one-minute tumbling event-time window counts them, and a watermark (a marker "
                   "that says how far event time has progressed) decides when a minute is complete. The sink "
                   "upserts `(video_id, minute) -> count` into the store.\n\n"
                   "Flink keeps the counters as managed state and snapshots them (with the Kafka offsets) every "
                   "30 seconds. After a crash it restores the snapshot and rewinds Kafka, so each event affects "
                   "the state exactly once.",
                   "Пишем одну задачу Flink. Источник читает Kafka. `keyBy(video_id)` отправляет все события "
                   "одного видео в одну и ту же задачу. Тумблинг-окно в одну минуту по времени события считает "
                   "их, а watermark (метка, показывающая, докуда дошло время событий) решает, когда минута "
                   "завершена. Приёмник делает upsert `(video_id, minute) -> count` в хранилище.\n\n"
                   "Flink хранит счётчики как управляемое состояние и каждые 30 секунд делает их снимок вместе с "
                   "офсетами Kafka. После падения он восстанавливает снимок и перематывает Kafka, поэтому каждое "
                   "событие влияет на состояние ровно один раз."),
             points=[
                 ("Handles state, scaling, late data and recovery for you, with the same few building blocks.",
                  "Берёт на себя состояние, масштабирование, опоздавшие данные и восстановление, на одних и тех же "
                  "нескольких кирпичиках."),
                 ("Cost: a cluster to run (job manager, task managers, state, monitoring) and engineers who know "
                  "it. Only worth it when the problem really is stateful and real-time.",
                  "Цена: кластер, который нужно эксплуатировать (job manager, task managers, состояние, "
                  "мониторинг), и инженеры, которые его знают. Оправдано, только когда задача правда "
                  "с состоянием и в реальном времени."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do windows and watermarks handle late events?",
                    "Как окна и watermark справляются с опоздавшими событиями?"),
             text=("Processing time is when our server sees an event. Event time is when the view really happened. "
                   "Phones delay events, so the two differ, and counting by processing time puts views in the wrong "
                   "minute. Flink windows by event time.\n\n"
                   "But then how does it know that minute 12:00 is complete? Through a watermark: a marker that "
                   "travels with the data and says \"all events up to time T have arrived\". We use \"bounded "
                   "out-of-orderness\": watermark = newest event time seen minus 30 seconds. When the watermark passes "
                   "12:01:00, the 12:00 window fires and emits its count.\n\n"
                   "Window types: tumbling (fixed, no overlap: \"views per minute\"), sliding (fixed size, overlapping: "
                   "\"last 10 minutes, updated every minute\"), session (ends after a gap of no activity).",
                   "Processing time - это когда наш сервер видит событие. Event time - когда просмотр правда "
                   "случился. Телефоны задерживают события, поэтому они различаются, а подсчёт по processing time "
                   "кладёт просмотры не в ту минуту. Flink делает окна по event time.\n\n"
                   "Но как он узнаёт, что минута 12:00 завершена? Через watermark: метку, которая едет вместе с "
                   "данными и говорит \"все события до времени T уже пришли\". Мы используем \"ограниченную "
                   "неупорядоченность\": watermark = самое новое время события минус 30 секунд. Когда watermark "
                   "проходит 12:01:00, окно 12:00 срабатывает и отдаёт свой счётчик.\n\n"
                   "Типы окон: tumbling (фиксированные, без наложения: \"просмотры за минуту\"), sliding "
                   "(фиксированного размера, с наложением: \"последние 10 минут, обновляется каждую минуту\"), session "
                   "(заканчивается после паузы без активности)."),
             points=[
                 ("Allowed lateness (say 2 minutes) lets a late event re-open a fired window and emit a corrected "
                  "count. This is why the sink must be an upsert.",
                  "Допустимое опоздание (скажем, 2 минуты) позволяет опоздавшему событию переоткрыть сработавшее окно "
                  "и выдать исправленный счётчик. Поэтому приёмник должен быть upsert."),
                 ("Events later than that are dropped by the job. Fix them with a nightly batch true-up.",
                  "События позднее этого срока задача отбрасывает. Их исправляют ночной пакетной сверкой."),
             ]),
        dict(title=("How does Flink survive a crash? Checkpoints",
                    "Как Flink переживает падение? Чекпоинты"),
             text=("Every 30 seconds the job manager (the coordinator) tells the sources to insert a checkpoint barrier "
                   "into the stream. A barrier is a special marker that flows with the data. When an operator "
                   "has seen the barrier from all its inputs, it saves its state to durable storage such as S3. The "
                   "sources save their Kafka offsets. When all parts have saved, the checkpoint is complete.\n\n"
                   "After a crash, Flink stops the whole job, restores every operator from the last complete "
                   "checkpoint, moves the Kafka consumers back to the saved offsets and continues. Events after the "
                   "checkpoint are replayed, but the restored state does not contain them, so nothing is counted twice. "
                   "Kafka must keep data long enough to replay (its default is 7 days).\n\n"
                   "Important: \"exactly once\" covers Flink's own state. The sink may write the same row again during a "
                   "replay. Our upsert by `(video_id, window_start)` overwrites it with the same value, so the "
                   "result stays right.",
                   "Каждые 30 секунд job manager (координатор) просит источники вставить в поток барьер "
                   "чекпоинта. Барьер - это специальная метка, которая едет вместе с данными. Когда оператор увидел "
                   "барьер со всех своих входов, он сохраняет своё состояние в надёжное хранилище вроде S3. "
                   "Источники сохраняют офсеты Kafka. Когда все части сохранили, чекпоинт завершён.\n\n"
                   "После падения Flink останавливает всю задачу, восстанавливает каждый оператор из последнего "
                   "полного чекпоинта, возвращает потребителей Kafka на сохранённые офсеты и продолжает. События "
                   "после чекпоинта проигрываются заново, но в восстановленном состоянии их нет, поэтому дважды "
                   "ничего не считается. Kafka должна хранить данные достаточно долго для перечитывания (по "
                   "умолчанию 7 дней).\n\n"
                   "Важно: \"ровно один раз\" относится к состоянию самого Flink. Приёмник при перепроигрывании "
                   "может записать ту же строку снова. Наш upsert по `(video_id, window_start)` перезапишет её тем же "
                   "значением, поэтому результат остаётся верным."),
             points=[
                 ("State backends: in memory is fastest but limited by RAM. RocksDB keeps state on disk, so it can "
                  "hold terabytes, at higher latency.",
                  "Хранилища состояния: в памяти быстрее всего, но ограничено ОЗУ. RocksDB держит состояние на "
                  "диске и может вместить терабайты, но медленнее."),
                 ("The cost of exactly-once is slower throughput and a short pause on recovery. If duplicates are "
                  "harmless, a weaker mode is fine.",
                  "Цена exactly-once - меньшая пропускная способность и короткая пауза при восстановлении. Если "
                  "дубли безвредны, хватит более слабого режима."),
             ]),
        dict(title=("How does the job scale, and what about a viral video?",
                    "Как масштабируется задача и что с вирусным видео?"),
             text=("Parallelism is the number of copies of each operator. A source copy reads one or more Kafka "
                   "partitions, so use about as many source copies as partitions (40). After `keyBy(video_id)`, Flink "
                   "hashes the key and sends each event over the network to the window copy that owns that "
                   "key (a shuffle). So every view of video v91 meets the same counter. Each copy runs in a task slot, a "
                   "reserved share of CPU and memory on a worker machine (task manager).\n\n"
                   "To scale, take a savepoint (a manual checkpoint), stop the job and restart it with higher "
                   "parallelism. Flink splits the saved state by key range over the new copies.\n\n"
                   "Skew: one viral video sends most views to one window copy. Fix it with two-step counting: first "
                   "count by `(video_id, random 0-9)` in parallel, then add the 10 partial counts.",
                   "Parallelism - это число копий каждого оператора. Копия источника читает одну или несколько "
                   "партиций Kafka, поэтому копий источника берут примерно столько же, сколько партиций (40). После "
                   "`keyBy(video_id)` Flink хеширует ключ и отправляет каждое событие по сети той копии окна, "
                   "которая владеет этим ключом (shuffle). Так что все просмотры видео v91 попадают к одному "
                   "счётчику. Каждая копия работает в task slot - выделенной доле CPU и памяти на рабочей машине "
                   "(task manager).\n\n"
                   "Чтобы масштабироваться, делают savepoint (ручной чекпоинт), останавливают задачу и запускают её "
                   "с большим parallelism. Flink делит сохранённое состояние по диапазонам ключей между новыми "
                   "копиями.\n\n"
                   "Перекос: одно вирусное видео шлёт большинство просмотров в одну копию окна. Лечится счётом в два "
                   "шага: сначала считаем по `(video_id, случайное 0-9)` параллельно, потом складываем 10 частичных "
                   "счётчиков."),
             points=[
                 ("Kafka partitions are the upper limit for source parallelism: 40 partitions, 40 useful source "
                  "copies.",
                  "Партиции Kafka - верхняя граница parallelism источника: 40 партиций, 40 полезных копий "
                  "источника."),
                 ("A hot key is the same problem as a hot Kafka partition: salting the key is the cure.",
                  "Горячий ключ - та же проблема, что и горячая партиция Kafka: лечится добавлением соли к ключу."),
             ]),
    ],
    hints=[
        ("Is an hourly batch report enough here? What in the requirements forces real time?",
         "Хватит ли здесь отчёта раз в час? Что в требованиях заставляет работать в реальном времени?"),
        ("A consumer crashes after it updates a counter but before it commits its Kafka offset. What happens?",
         "Потребитель падает после обновления счётчика, но до фиксации офсета Kafka. Что будет?"),
        ("An event from 12:00:58 arrives after one from 12:01:05. How does the job know minute 12:00 is complete?",
         "Событие 12:00:58 приходит после события 12:01:05. Как задача узнаёт, что минута 12:00 завершена?"),
        ("After a crash, the job replays some events. Why does the count not double, and why does the sink still "
         "need care?",
         "После падения задача проигрывает часть событий заново. Почему счётчик не удваивается и почему "
         "приёмнику всё же нужна аккуратность?"),
    ],
    rubric=[
        ("Junior: knows the idea of stream processing, a Kafka consumer, and that counting needs state.",
         "Начинающий: знает идею потоковой обработки, потребителя Kafka и что для подсчёта нужно состояние."),
        ("Mid-level: separates event time from processing time, uses windows and keyBy, and asks whether real time "
         "is needed at all.",
         "Middle: различает event time и processing time, использует окна и keyBy и спрашивает, нужно ли вообще "
         "реальное время."),
        ("Senior: explains watermarks, allowed lateness, checkpoints with barriers and offset rewind, and why the "
         "sink must be idempotent.",
         "Senior: объясняет watermark, допустимое опоздание, чекпоинты с барьерами и перемотку офсетов, и почему "
         "приёмник должен быть идемпотентным."),
        ("Staff: plans parallelism against Kafka partitions, state backend and size, hot keys, savepoints for "
         "upgrades, a nightly batch true-up and the operational cost.",
         "Staff: планирует parallelism относительно партиций Kafka, хранилище и размер состояния, горячие ключи, "
         "savepoint для обновлений, ночную пакетную сверку и стоимость эксплуатации."),
    ],
    pitfalls=[
        ("Reaching for Flink for a stateless job (read, reformat, write). A plain consumer service is simpler. "
         "When NOT to use Flink: simple transforms, hourly or daily results (use batch), or when nobody can run "
         "the cluster.",
         "Брать Flink для задачи без состояния (прочитать, переформатировать, записать). Обычный сервис-потребитель "
         "проще. Когда НЕ брать Flink: простые преобразования, результат раз в час или в сутки (берите пакетную "
         "обработку) или некому эксплуатировать кластер."),
        ("Counting by processing time, so late events fall into the wrong minute.",
         "Считать по processing time, из-за чего опоздавшие события попадают не в ту минуту."),
        ("Believing \"exactly once\" covers the outside world. API calls and database writes can be repeated "
         "after recovery. Use upserts or transactions.",
         "Верить, что \"ровно один раз\" распространяется на внешний мир. Вызовы API и записи в базу могут "
         "повториться после восстановления. Используйте upsert или транзакции."),
        ("Ignoring state growth. A window or join that never expires keeps state forever and the job dies.",
         "Не следить за ростом состояния. Окно или соединение, которое никогда не истекает, хранит состояние "
         "вечно, и задача падает."),
    ],
    followups=[
        ("How would you add \"trending: views in the last 10 minutes, updated every minute\"?",
         "Как добавить \"в тренде: просмотры за последние 10 минут, обновляется каждую минуту\"?"),
        ("How would you detect fake views from one user (many views of one video in seconds)?",
         "Как обнаружить накрутку просмотров от одного пользователя (много просмотров одного видео за секунды)?"),
        ("How do you deploy a new version of the job without losing state?",
         "Как выкатить новую версию задачи, не потеряв состояние?"),
    ],
    figures=[
        dict(svg=arch({"k": (0, 0, "Kafka\ntopic \"views\"", "ext"), "s": (1, 0, "Source"),
                       "w": (2, 0, "keyBy video\n1-min window", "worker"), "r": (3, 0, "Redis\n(upsert)", "db")},
                      [("k", "s"), ("s", "w"), ("w", "r")],
                      groups=[(1, 0, 2, 1, "Flink job")], cw=140, bw=96, bh=52, pad=26, glabel_above=True),
             caption=("The Flink job: read Kafka, group by video, count per one-minute window, upsert the result.",
                      "Задача Flink: читает Kafka, группирует по видео, считает по окнам в одну минуту и делает upsert "
                      "результата."),
             after=3),
        dict(svg=_grid([["Arrival", "Event", "Event time", "Window", "Watermark after it"],
                        ["1", "A", "12:00:50", "12:00", "12:00:20"],
                        ["2", "B", "12:01:05", "12:01", "12:00:35"],
                        ["3", "C (late)", "12:00:58", "12:00", "12:00:35"],
                        ["4", "D", "12:01:40", "12:01", "12:01:10"]],
                       [58, 66, 82, 62, 150], rh=28,
                       note="Watermark = newest event time minus 30 s.\nAfter D it is 12:01:10, past 12:01:00, so "
                            "window 12:00 fires: A + C = 2."),
             caption=("Event C arrives out of order but is still counted in window 12:00, because the watermark has "
                      "not passed 12:01:00 yet.",
                      "Событие C приходит не по порядку, но всё равно считается в окне 12:00, потому что watermark "
                      "ещё не дошёл до 12:01:00."),
             after="d1"),
        dict(svg=arch({"jm": (1.2, 0, "Job manager", "box"), "s": (0, 1.3, "Source\n(Kafka offsets)"),
                       "o": (1.2, 1.3, "Window\n(counters)", "worker"), "k": (2.4, 1.3, "Sink\n(upsert)"),
                       "d": (1.2, 2.6, "Durable storage\n(S3)", "blob")},
                      [("jm", "s", "1. barrier", "dash"), ("s", "o", "data +\nbarrier"), ("o", "k"),
                       ("s", "d", "2. offsets", "dash"), ("o", "d", "2. state", "dash")],
                      cw=160, bw=100, bh=50, rh=76),
             caption=("A checkpoint: barriers flow with the data. Each part saves its state or offsets to durable "
                      "storage. On a crash, everything is restored from the last complete checkpoint.",
                      "Чекпоинт: барьеры едут вместе с данными. Каждая часть сохраняет своё состояние или офсеты в "
                      "надёжное хранилище. При падении всё восстанавливается из последнего полного чекпоинта."),
             after="d2"),
        dict(svg=arch({"k": (0, 0.5, "Kafka\n(40 partitions)", "ext"), "s1": (1.3, 0, "Source 1"),
                       "s2": (1.3, 1, "Source 2"), "w1": (2.6, 0, "Window 1\nvideos A-M", "worker"),
                       "w2": (2.6, 1, "Window 2\nvideos N-Z", "worker"), "r": (3.9, 0.5, "Redis", "db")},
                      [("k", "s1"), ("k", "s2"), ("s1", "w1"), ("s1", "w2"), ("s2", "w1"), ("s2", "w2"),
                       ("w1", "r"), ("w2", "r")],
                      cw=112, bw=92, bh=46, rh=70),
             caption=("After keyBy, every source sends each event over the network to the window copy that owns its "
                      "key (hash of video id). Two copies are drawn here, 40 in the design.",
                      "После keyBy каждый источник отправляет событие по сети той копии окна, которой принадлежит "
                      "его ключ (хеш id видео). Нарисованы две копии, в расчёте их 40."),
             after="d3"),
    ],
)
