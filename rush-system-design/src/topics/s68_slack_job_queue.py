"""In the wild: how Slack put Kafka in front of its Redis job queue to survive bursts."""
from figs import *
from sdfigs import *


def _roles_fig():
    """Before: one RAM box does everything and fills up. After: backlog on disk (Kafka), short window in RAM (Redis)."""
    o = [text(140, 12, "Before: Redis only", 13, bold=True), text(430, 12, "After: Kafka + Redis", 13, bold=True)]
    o.append(rect(20, 30, 240, 118, "w", rx=4))
    o.append(text(140, 44, "Redis RAM (one bounded pool)", 11, italic=True))
    for i, (lab, f) in enumerate((("backlog of waiting jobs", "g"), ("dedup index", "w"), ("in-flight list", "w"))):
        o.append(rect(36, 56 + i * 28, 208, 24, f))
        o.append(text(140, 68 + i * 28, lab, 11))
    o.append(text(140, 162, "RAM full: no enqueue, no dequeue", 11, bold=True))
    o.append(line(280, 24, 280, 176, dash=True, color="#777", sw=1))
    o.append(rect(300, 30, 260, 56, "g", rx=4))
    o.append(text(430, 46, "Kafka (disk, 2 days retention)", 11, italic=True))
    o.append(rect(316, 56, 228, 24, "w"))
    o.append(text(430, 68, "backlog of waiting jobs", 11))
    o.append(rect(300, 108, 260, 48, "w", rx=4))
    o.append(text(430, 120, "Redis RAM (short window only)", 11, italic=True))
    o.append(rect(316, 130, 108, 20, "w"))
    o.append(text(370, 140, "dedup index", 10))
    o.append(rect(436, 130, 108, 20, "w"))
    o.append(text(490, 140, "in-flight list", 10))
    o.append(line(430, 87, 430, 107, arrow=True))
    o.append(text(440, 97, "throttled", 10, anchor="start", italic=True))
    o.append(text(430, 172, "burst = longer log, not a full RAM", 11, bold=True))
    return svg(580, 188, *o)


TOPIC = dict(
    level="Medium",
    group="In the wild",
    topics=["Job queue", "Kafka", "Redis", "Backpressure", "Durable buffer"],
    title=("How Slack Runs Its Job Queue", "Как устроена очередь задач в Slack"),
    statement=(
        "You work at Slack. Many things must not happen inside a web request because they are too slow: posting "
        "a message, sending a push notification, building a link preview (an unfurl), firing a calendar "
        "reminder, counting a bill. The web app puts each of these into an async job queue, and pools of "
        "worker machines run the jobs.\n\n"
        "On the busiest days the queue handles more than 1.4 billion jobs, with a peak of 33,000 jobs per "
        "second. For years the whole queue lived in Redis. Then a database slowdown made jobs run slowly, "
        "jobs piled up in Redis until its memory was full, and Slack went down. The queue did not recover "
        "even after the database did.\n\n"
        "Explain why this happened and redesign the queue so it never happens again. This is a real case. "
        "The text marks what Slack did and what is generic good practice.",
        "Вы работаете в Slack. Многое нельзя делать прямо внутри веб-запроса, потому что это слишком "
        "медленно: отправить сообщение, послать push-уведомление, собрать превью ссылки (unfurl), "
        "сработать напоминанию в календаре, посчитать счёт. Веб-приложение кладёт каждое такое дело в "
        "асинхронную очередь задач, а группы воркеров (worker-машин) эти задачи выполняют.\n\n"
        "В самые загруженные дни очередь обрабатывает больше 1,4 млрд задач, пик - 33 000 задач в секунду. "
        "Много лет вся очередь жила в Redis. Потом из-за замедления базы данных задачи стали выполняться "
        "медленно, накапливались в Redis, пока не кончилась память, и Slack упал. Очередь не восстановилась "
        "даже после того, как база пришла в норму.\n\n"
        "Объясните, почему так вышло, и перепроектируйте очередь, чтобы это не повторилось. Это реальный "
        "случай. В тексте отмечено, что сделал Slack, а что - общая хорошая практика."),
    examples="""\
Scale / Масштаб:
  1.4B jobs on the busiest days / 1,4 млрд задач в самые загруженные дни
  peak 33,000 jobs per second / пик 33 000 задач в секунду
  jobs run from a few ms to several minutes / задачи идут от нескольких мс до нескольких минут
  Example / Пример: DB slow for 10 min = about 20M jobs wait / БД тормозит 10 мин = около 20 млн задач ждут""",
    clarify=[
        ("What do jobs look like? Anything slow or delayed: messages, push, unfurls, reminders, billing. They "
         "run from a few milliseconds to several minutes.",
         "Как выглядят задачи? Всё медленное или отложенное: сообщения, push, unfurl, напоминания, счета. "
         "Они идут от нескольких миллисекунд до нескольких минут."),
        ("Can we rewrite the queue from scratch? No. Years of application code depend on its exact behavior: "
         "deduplication, retries, a list of failed jobs. We want the smallest change that fixes availability.",
         "Можно переписать очередь с нуля? Нет. От её точного поведения зависят годы кода приложения: "
         "дедупликация, повторы, список упавших задач. Нужно наименьшее изменение, которое чинит "
         "доступность."),
        ("Is losing a job acceptable? Very rarely. Slack judged a small chance of loss acceptable for most "
         "jobs in exchange for lower latency.",
         "Можно ли потерять задачу? Очень редко. Slack счёл небольшой шанс потери допустимым для большинства "
         "задач ради меньшей задержки."),
        ("What must keep working when workers or the database are slow? Enqueueing. A user action must not "
         "fail just because workers are behind.",
         "Что должно работать, когда воркеры или база тормозят? Постановка в очередь. Действие "
         "пользователя не должно падать из-за того, что воркеры отстали."),
    ],
    requirements=dict(
        functional=[
            ("Enqueue a job from the web app; workers fetch it, run it and mark it done.",
             "Поставить задачу из веб-приложения; воркеры берут её, выполняют и отмечают как готовую."),
            ("Keep the old behavior: drop a duplicate of a job that is already waiting, retry failures, keep "
             "permanently failed jobs for humans to repair.",
             "Сохранить старое поведение: отбрасывать дубликат уже ожидающей задачи, повторять сбои, хранить "
             "окончательно упавшие задачи для ручного разбора."),
        ],
        nonfunctional=[
            ("The backlog must never run out of memory, whether jobs flood in or drain slowly.",
             "Бэклог не должен упираться в память ни при наплыве задач, ни при медленной обработке."),
            ("Operators can slow down the flow into the dispatch layer (rate limits) without stopping "
             "enqueues.",
             "Операторы могут замедлить поток в слой выдачи (rate limits), не останавливая постановку задач."),
            ("Adding workers must not add load to an already overloaded Redis.",
             "Добавление воркеров не должно увеличивать нагрузку на уже перегруженный Redis."),
        ],
        estimates=[
            ("1.4B jobs per day is about 16,000 per second on average, so the peak of 33,000 is only about 2x. "
             "The danger is not the peak, it is a stall: if workers stop for 10 minutes at the peak, "
             "33,000 x 600 = about 20M jobs wait. That is our own example, not a number from Slack.",
             "1,4 млрд задач в день - это в среднем около 16 000 в секунду, поэтому пик в 33 000 всего "
             "примерно вдвое выше. Опасен не пик, а затор: если воркеры встанут на 10 минут в пике, ждать "
             "будут 33 000 x 600 = около 20 млн задач. Это наш пример, а не цифра Slack."),
            ("Slack's Kafka cluster: 16 brokers, 32 partitions per topic, 50 topics (one per Redis cluster), "
             "so 1,600 partitions. Replication factor 3, 2 days of retention.",
             "Кластер Kafka у Slack: 16 брокеров, 32 партиции на топик, 50 топиков (по одному на Redis-"
             "кластер), то есть 1 600 партиций. Фактор репликации 3, хранение 2 дня."),
        ],
    ),
    api=dict(
        text=("Slack added one plain HTTP call in front of Kafka. The app picks the topic (one per Redis "
              "cluster) and the partition. The fields are simplified.",
              "Slack добавил один обычный HTTP-вызов перед Kafka. Приложение выбирает топик (по одному на "
              "Redis-кластер) и партицию. Поля упрощены."),
        code="""\
POST /enqueue            // sent to Kafkagate
{ "topic": "jobs-cluster-07", "partition": 12,
  "content": { "type": "url_unfurl", "args": { ... } } }
-> ack (leader wrote it)  or  error""",
    ),
    solutions=[
        dict(name=("Weak: do the slow work inside the web request", "Слабо: делать медленное прямо в веб-запросе"),
             text=("The simplest idea: when a user posts a message, the web server does everything before it "
                   "answers: stores the message, sends pushes, builds previews.\n\n"
                   "A slow step makes the user wait, a failed step fails the whole request, and one traffic "
                   "spike overloads the web servers. This is generic, not something Slack ran. Moving the work "
                   "into a queue is the first step.",
                   "Самая простая идея: когда пользователь пишет сообщение, веб-сервер делает всё до ответа: "
                   "сохраняет сообщение, шлёт push, строит превью.\n\n"
                   "Медленный шаг заставляет пользователя ждать, упавший шаг роняет весь запрос, а один скачок "
                   "трафика перегружает веб-серверы. Это общий пример, Slack так не делал. Первый шаг - "
                   "вынести работу в очередь.")),
        dict(name=("Good, until it broke: the whole queue in Redis (what Slack had)",
                   "Хорошо, пока не сломалось: вся очередь в Redis (то, что было у Slack)"),
             text=("The web app builds a job id from the job type and arguments. It hashes the id with the "
                   "queue name to choose one of many Redis hosts. That host drops the job if an identical id "
                   "is already waiting (dedup). Workers poll the Redis clusters, move a job to an in-flight "
                   "list, run it, and remove it when done. Failures retry, and jobs that keep failing go to a "
                   "failed list for humans.\n\n"
                   "It is fast and the semantics were easy to build, so it grew from Slack's first days without "
                   "a change in architecture. The weakness: the same finite RAM holds both the buffer for "
                   "bursts and the working space for dispatch.",
                   "Веб-приложение собирает id задачи из её типа и аргументов. Хеширует id вместе с именем "
                   "очереди и выбирает один из многих Redis-хостов. Этот хост отбрасывает задачу, если "
                   "такой же id уже ждёт (dedup). Воркеры опрашивают Redis-кластеры, переносят задачу в "
                   "список in-flight (в работе), выполняют и удаляют по готовности. Сбои повторяются, а "
                   "задачи, которые падают снова и снова, попадают в список ошибок для людей.\n\n"
                   "Это быстро, и семантику было легко построить, поэтому очередь росла с первых дней без "
                   "смены архитектуры. Слабое место: одна и та же конечная память держит и буфер для "
                   "всплесков, и рабочее пространство выдачи."),
             points=[
                 ("What happened: the database slowed down, jobs ran slowly, the backlog grew until Redis hit "
                  "its max memory. Enqueues failed, and every Slack feature that used the queue failed too.",
                  "Что случилось: база замедлилась, задачи шли медленно, бэклог рос, пока Redis не упёрся в "
                  "максимум памяти. Постановка в очередь стала падать, а с ней и все функции Slack, "
                  "использующие очередь."),
                 ("Dequeue needs a little free memory too, because taking a job moves it to the in-flight "
                  "list. A full Redis could not hand out jobs, so the queue stayed stuck after the database "
                  "recovered. People had to revive it by hand.",
                  "Для выдачи задачи тоже нужна свободная память: взять задачу значит перенести её в in-flight. "
                  "Полный Redis не мог выдавать задачи, поэтому очередь осталась застрявшей и после "
                  "восстановления базы. Её оживляли вручную."),
                 ("The post-mortem found more: every client connects to every Redis (a full mesh). More "
                  "workers means more polling load on Redis, so adding capacity can hurt. Dequeue cost grew "
                  "with queue length, so a long queue slowed the draining. Nobody was sure of the exact "
                  "queue semantics.",
                  "Разбор нашёл и другое: каждый клиент подключён к каждому Redis (полная сетка). Больше "
                  "воркеров - больше опросов Redis, так что добавление мощности могло навредить. Стоимость "
                  "выдачи росла с длиной очереди, поэтому длинная очередь замедляла разбор. Точную "
                  "семантику очереди никто не знал наверняка."),
             ]),
        dict(name=("Strong: Kafka in front of Redis (what Slack built)",
                   "Сильно: Kafka перед Redis (то, что построил Slack)"),
             text=("Separate the two roles. Kafka is a durable log on disk, so a burst only makes the log "
                   "longer. Redis keeps only the short window of jobs that workers are about to run.\n\n"
                   "The web app enqueues into Kafka through a small service called Kafkagate. A second service, "
                   "JQRelay, copies jobs from Kafka into Redis at a controlled speed. Redis, the workers and "
                   "the enqueue interface stay as they were. Slack called it the \"minimum viable change\".",
                   "Разделим две роли. Kafka - надёжный журнал на диске, поэтому всплеск лишь удлиняет "
                   "журнал. Redis хранит только короткое окно задач, которые воркеры вот-вот выполнят.\n\n"
                   "Веб-приложение ставит задачи в Kafka через небольшой сервис Kafkagate. Второй сервис, "
                   "JQRelay, переносит задачи из Kafka в Redis с контролируемой скоростью. Redis, воркеры и "
                   "интерфейс постановки остались как были. Slack назвал это \"minimum viable change\" "
                   "(минимально достаточное изменение)."),
             points=[
                 ("If the database is slow again, the backlog grows on disk while operators turn the relay "
                  "down to match what workers can run. Redis never fills up.",
                  "Если база снова замедлится, бэклог растёт на диске, а операторы снижают скорость relay "
                  "до того, что воркеры успевают выполнять. Redis не заполняется."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why Kafka in front, and not instead of Redis?",
                    "Почему Kafka перед Redis, а не вместо него?"),
             text=("Kafka stores an append-only log in partitions on disk, bounded by a retention window, not by "
                   "RAM. A consumer remembers its place as an offset. But an offset is a position, not a "
                   "per-job state. Per-job acknowledgment, retries, dedup and in-flight tracking must be built "
                   "on top. Slack already had all of that in Redis, and years of code depended on it. Kafka "
                   "alone would turn a small availability fix into a rewrite.\n\n"
                   "Other options Slack rejected, with their reasons. RabbitMQ, SQS and "
                   "beanstalkd also write to disk, but each has its own delivery rules, so you rewrite against a "
                   "new API. Turning on Redis persistence does not help: the data must still fit in RAM, and "
                   "the outage was about capacity, not durability. Keeping Redis alone is the design that just "
                   "failed.",
                   "Kafka хранит журнал только на добавление в партициях на диске, ограниченный окном "
                   "хранения, а не памятью. Потребитель запоминает своё место как offset. Но offset - это "
                   "позиция, а не состояние отдельной задачи. Подтверждение каждой задачи, повторы, dedup и "
                   "учёт in-flight пришлось бы строить сверху. У Slack всё это уже было в Redis, и годы кода "
                   "на это опирались. Один Kafka превратил бы небольшое исправление доступности в "
                   "переписывание.\n\n"
                   "Другие варианты, которые Slack отверг, и их причины. RabbitMQ, SQS и beanstalkd тоже "
                   "пишут на диск, но у каждого свои правила доставки, и пришлось бы переписывать под новый "
                   "API. Включить персистентность Redis не помогает: данные всё равно должны помещаться в "
                   "память, а авария была про ёмкость, а не про надёжность. Оставить один Redis - это дизайн, "
                   "который только что упал."),
             points=[
                 ("Idea to remember: a durable buffer plus a fast dispatch layer. The buffer absorbs bursts, "
                  "the dispatch layer stays small.",
                  "Идея на запоминание: надёжный буфер плюс быстрый слой выдачи. Буфер гасит всплески, слой "
                  "выдачи остаётся маленьким."),
             ]),
        dict(title=("How do Kafkagate and JQRelay work?", "Как работают Kafkagate и JQRelay?"),
             text=("Both are small stateless services written in Go.\n\n"
                   "Kafkagate is the enqueue path. It keeps persistent broker connections, follows partition "
                   "leaders when they move, and writes synchronously, so the caller gets an ack or an error. "
                   "It waits only for the partition leader to confirm, not for replication. That is the lowest "
                   "latency, with a small chance to lose a job if a broker dies before it replicates. Slack "
                   "judged that right for most jobs. Hosts prefer a Kafkagate in their own availability zone. "
                   "Also, the web app no longer holds connections to fifty Redis clusters.\n\n"
                   "JQRelay is the drain: one instance relays one topic into its Redis cluster. Consul, a "
                   "service with distributed locks, picks the instance: whoever holds the topic's lock relays "
                   "all its partitions. If it loses the lock, it drops everything and restarts. The loop "
                   "commits the Kafka offset only after the job is safely in Redis. If Redis is down, it "
                   "retries until Redis returns. A job that errors is re-enqueued to Kafka. Rate limits live in "
                   "Consul, and operators turn them down during a backlog.",
                   "Оба - небольшие сервисы без состояния, написанные на Go.\n\n"
                   "Kafkagate - путь постановки. Он держит постоянные соединения с брокерами, следует за "
                   "лидерами партиций, когда они переезжают, и пишет синхронно, так что вызывающий получает "
                   "ack или ошибку. Он ждёт подтверждения только от лидера партиции, а не репликации. Это "
                   "минимальная задержка при небольшом шансе потерять задачу, если брокер умрёт до репликации. "
                   "Slack счёл это верным для большинства задач. Хосты предпочитают Kafkagate в своей зоне "
                   "доступности. К тому же веб-приложению больше не нужно держать соединения с пятьюдесятью "
                   "Redis-кластерами.\n\n"
                   "JQRelay - это слив: один экземпляр переносит один топик в свой Redis-кластер. Выбирает "
                   "экземпляр Consul, сервис с распределёнными блокировками: кто держит блокировку топика, "
                   "тот переносит все его партиции. Если блокировку потеряли, он всё бросает и "
                   "перезапускается. Цикл фиксирует offset в Kafka только после того, как задача надёжно "
                   "лежит в Redis. Если Redis недоступен, он повторяет, пока тот не вернётся. Задача с "
                   "ошибкой снова ставится в Kafka. Rate limits лежат в Consul, и операторы снижают их во "
                   "время бэклога."),
             points=[
                 ("Committing the offset after the Redis write means a crash can replay a job. That is "
                  "\"at least once\". Generic advice: make jobs safe to run twice (idempotent).",
                  "Фиксация offset после записи в Redis значит, что при сбое задача может повториться. Это "
                  "\"минимум один раз\". Общий совет: делайте задачи безопасными при повторе (идемпотентными)."),
             ]),
        dict(title=("How do you roll out a change like this safely?",
                    "Как безопасно выкатить такое изменение?"),
             text=("This is what Slack did. First they sized the cluster with load tests and ran failure "
                   "drills: a broker lost, a forced unclean leader election (Kafka accepts a stale replica as "
                   "leader, trading possible loss for availability), and a full cluster restart.\n\n"
                   "Then the rollout. Every job was double-written, to the old Redis path and to the new Kafka "
                   "path. JQRelay ran in \"shadow\" mode: it read everything from Kafka and dropped it. Real "
                   "traffic went through every new part with zero user impact. They counted jobs at each hop "
                   "(web app, Kafkagate, Kafka, Redis) and ran heartbeat canaries: one test job per partition "
                   "per minute across all 1,600 partitions, with alerts. The new path served Slack internally "
                   "for a few weeks, then went to customers one job type at a time.\n\n"
                   "One surprise: adding Go to a PHP pipeline. JQRelay decodes and re-encodes each job's JSON. "
                   "Go escapes `<`, `>` and `&` by default, PHP escapes `/`. The same data gave different "
                   "bytes, which caused real trouble.",
                   "Так делал Slack. Сначала размер кластера подобрали нагрузочными тестами и прогнали учения "
                   "по отказам: потеря брокера, принудительный unclean leader election (Kafka принимает "
                   "устаревшую реплику лидером, меняя возможную потерю на доступность) и полный "
                   "перезапуск кластера.\n\n"
                   "Потом выкатка. Каждая задача писалась дважды: в старый путь через Redis и в новый через "
                   "Kafka. JQRelay работал в \"shadow\"-режиме: читал всё из Kafka и выбрасывал. Реальный "
                   "трафик проходил через каждую новую часть без влияния на пользователей. Задачи считали на "
                   "каждом шаге (веб-приложение, Kafkagate, Kafka, Redis) и запускали heartbeat-канарейки: "
                   "одна тестовая задача на партицию в минуту по всем 1 600 партициям, с алертами. Новый путь "
                   "несколько недель обслуживал Slack внутри компании, потом пошёл к клиентам по одному типу "
                   "задач.\n\n"
                   "Один сюрприз: добавление Go в PHP-конвейер. JQRelay декодирует и снова кодирует JSON "
                   "каждой задачи. Go по умолчанию экранирует `<`, `>` и `&`, PHP экранирует `/`. Одни и те "
                   "же данные давали разные байты, и это принесло реальные проблемы."),
             points=[
             ]),
    ],
    hints=[
        ("Why could Redis neither accept new jobs nor hand out old ones when it was full?",
         "Почему полный Redis не мог ни принимать новые задачи, ни выдавать старые?"),
        ("Which two jobs does the same RAM do, and can they be separated?",
         "Какие две работы делает одна и та же память и можно ли их разделить?"),
        ("What cheap storage can grow during a burst without running out of memory?",
         "Какое дешёвое хранилище может расти во время всплеска и не упереться в память?"),
        ("When can the relay tell Kafka \"I am done with this job\", and what if it does it too early?",
         "Когда relay может сказать Kafka \"с этой задачей закончено\" и что будет, если сделать это слишком "
         "рано?"),
    ],
    rubric=[
        ("Junior: explains why slow work goes into a queue, and that workers pull jobs and retry failures.",
         "Начинающий: объясняет, зачем медленную работу класть в очередь, и что воркеры берут задачи и "
         "повторяют сбои."),
        ("Mid-level: finds the root cause (backlog and dispatch share RAM) and proposes a durable disk buffer.",
         "Middle: находит первопричину (бэклог и выдача делят память) и предлагает надёжный буфер на диске."),
        ("Senior: keeps Redis semantics, puts Kafka in front, commits offsets after the Redis write, uses "
         "rate limits and talks about at-least-once.",
         "Senior: сохраняет семантику Redis, ставит Kafka перед ним, фиксирует offset после записи в Redis, "
         "использует rate limits и говорит про at-least-once."),
        ("Staff: plans the rollout (double write, shadow mode, canaries), judges alternatives (SQS, Kafka "
         "alone) and the cost of running two systems.",
         "Staff: планирует выкатку (двойная запись, shadow-режим, канарейки), оценивает альтернативы (SQS, "
         "один Kafka) и цену эксплуатации двух систем."),
    ],
    pitfalls=[
        ("Turning on Redis persistence and calling it solved. The data still has to fit in RAM.",
         "Включить персистентность Redis и считать задачу решённой. Данные всё равно должны помещаться в "
         "память."),
        ("Proposing a rewrite on Kafka alone and ignoring years of code that depend on the old semantics.",
         "Предложить переписать всё на одном Kafka, не учитывая годы кода, который опирается на старую "
         "семантику."),
        ("Committing the Kafka offset before the job is in Redis, so a crash silently loses jobs.",
         "Фиксировать offset в Kafka до записи в Redis, из-за чего сбой тихо теряет задачи."),
    ],
    followups=[
        ("How would you add priorities, so urgent jobs skip a long backlog?",
         "Как бы вы добавили приоритеты, чтобы срочные задачи обгоняли длинный бэклог?"),
        ("How would you scale workers without more polling load on Redis?",
         "Как бы вы масштабировали воркеры без дополнительной нагрузки опросов на Redis?"),
        ("How would you handle a job that is delivered twice?",
         "Как бы вы обработали задачу, доставленную дважды?"),
    ],
    figures=[
        dict(svg=arch({"a": (0, 0.8, "Web app"), "r1": (1.7, 0, "Redis A\n(all in RAM)", "cache"),
                       "r2": (1.7, 1.6, "Redis B\n(all in RAM)", "cache"), "w": (3.4, 0.8, "Workers", "worker")},
                      [("a", "r1", "enqueue"), ("a", "r2"), ("w", "r1", "poll"), ("w", "r2")]),
             caption=("Slack's old queue: every web host and worker talks to every Redis, and one bounded RAM "
                      "holds everything.",
                      "Старая очередь Slack: каждый веб-хост и воркер общается с каждым Redis, а всё лежит в "
                      "одной ограниченной памяти."),
             after=2),
        dict(svg=arch({"w": (0, 0, "Web app"), "g": (1, 0, "Kafkagate"), "k": (2, 0, "Kafka (disk)", "db"),
                       "r": (2, 1.5, "JQRelay"), "q": (1, 1.5, "Redis\n(short queue)", "cache"),
                       "x": (0, 1.5, "Workers", "worker"), "c": (3.1, 0.75, "Consul\n(lock, limits)", "ext")},
                      [("w", "g", "POST"), ("g", "k", "write"), ("k", "r", "read"), ("r", "q", "drain"),
                       ("x", "q", "poll"), ("c", "r", "", "dash")], cw=135, bw=88),
             caption=("The new path: jobs wait on disk in Kafka and flow into Redis only as fast as workers "
                      "can take them.",
                      "Новый путь: задачи ждут на диске в Kafka и попадают в Redis лишь так быстро, как "
                      "воркеры успевают их брать."),
             after=3),
        dict(svg=_roles_fig(),
             caption=("The root cause and the fix. Before, backlog and dispatch fight for one RAM. After, the "
                      "backlog lives on disk and Redis holds a short window.",
                      "Первопричина и исправление. Раньше бэклог и выдача боролись за одну память. Теперь "
                      "бэклог на диске, а Redis держит короткое окно."),
             after="d1"),
        dict(svg=sequence(["Consul", "JQRelay", "Kafka", "Redis"],
                          [(1, 0, "1. take the topic lock"), (0, 1, "granted", "dash"), (1, 2, "2. read job"),
                           (1, 3, "3. write job (retry if down)"), (1, 2, "4. commit offset")], cw=140),
             caption=("One relay per topic. The offset is committed only after the job is in Redis, so a crash "
                      "replays the job instead of losing it.",
                      "Один relay на топик. Offset фиксируется только после записи задачи в Redis, поэтому при "
                      "сбое задача повторится, а не пропадёт."),
             after="d2"),
    ],
)
