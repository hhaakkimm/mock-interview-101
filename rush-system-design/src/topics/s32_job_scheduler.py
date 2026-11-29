"""Design a job scheduler: definitions vs executions, delay queue, 2 s precision, at-least-once."""
from figs import *
from sdfigs import *

BIG = dict(cw=170, bw=104, bh=52, rh=92)

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Job scheduler", "Message queues", "Scaling writes", "At-least-once delivery"],
    title=("Design a Job Scheduler", "Планировщик задач"),
    statement=(
        "Design a job scheduler: a system that runs jobs at the right time. A user says what to run (a task, for "
        "example \"send an email\"), when to run it, and with which parameters. The time can be now, a moment in "
        "the future, or a repeating schedule like \"every day at 10:00\". The user can also check the status of "
        "their jobs.\n\n"
        "Two words first. A task is the reusable piece of work (\"send an email\"). A job is one concrete "
        "order: that task, with these parameters, on this schedule (\"send the daily report to john@example.com "
        "at 10:00 every day\").",
        "Спроектируйте планировщик задач: систему, которая запускает работу в нужное время. Пользователь "
        "говорит, что запустить (task, например \"отправить письмо\"), когда и с какими параметрами. Время может "
        "быть \"сейчас\", моментом в будущем или повторяющимся расписанием вроде \"каждый день в 10:00\". "
        "Пользователь также может смотреть статус своих задач.\n\n"
        "Сначала два слова. Task - это переиспользуемый кусок работы (\"отправить письмо\"). Job - это один "
        "конкретный заказ: эта задача с такими параметрами по такому расписанию (\"отправлять ежедневный отчёт "
        "на john@example.com каждый день в 10:00\").",
    ),
    examples="""\
Scale / Масштаб:
  10,000 job executions per second / 10 000 запусков задач в секунду
  start within 2 seconds of the scheduled time / старт не позже чем через 2 секунды после времени
  at-least-once execution / выполнение минимум один раз
  high availability / высокая доступность""",
    clarify=[
        ("Do we need to cancel or reschedule jobs? No, out of scope.",
         "Нужно ли отменять и переносить задачи? Нет, это за рамками задачи."),
        ("How exact must the start time be? Within 2 seconds of the scheduled time.",
         "Насколько точным должен быть старт? В пределах 2 секунд от назначенного времени."),
        ("What if something fails? Retry a few times. We prefer to run a job twice rather than never, so tasks "
         "must be safe to repeat.",
         "Что делать при сбое? Повторять несколько раз. Лучше запустить задачу дважды, чем ни разу, поэтому задачи "
         "должны быть безопасны для повтора."),
        ("What matters more, availability or consistency? Availability.",
         "Что важнее: доступность или консистентность? Доступность."),
    ],
    requirements=dict(
        functional=[
            ("Schedule a job to run now, at a future time, or on a recurring schedule (a cron expression).",
             "Запланировать задачу: сейчас, в будущем или по повторяющемуся расписанию (cron-выражение)."),
            ("Check the status of your jobs (pending, running, done, failed...).",
             "Смотреть статус своих задач (ожидает, выполняется, готово, ошибка...)."),
        ],
        nonfunctional=[
            ("Highly available (availability matters more than consistency).",
             "Высокая доступность (она важнее консистентности)."),
            ("Jobs start within 2 seconds of their scheduled time.",
             "Задачи стартуют не позже чем через 2 секунды после назначенного времени."),
            ("Scales to 10,000 job executions per second.",
             "Масштабируется до 10 000 запусков задач в секунду."),
            ("At-least-once execution: never lose a job, duplicates are possible.",
             "Выполнение минимум один раз: задача не теряется, дубли возможны."),
        ],
        estimates=[
            ("Volume: 10,000 per second x 86,400 seconds = about 860 million executions per day. At about 200 bytes "
             "per execution record that is roughly 170 GB per day, so old records must move to cheap storage.",
             "Объём: 10 000 в секунду x 86 400 секунд = около 860 млн запусков в день. При примерно 200 байтах на "
             "запись это около 170 ГБ в день, поэтому старые записи нужно уносить в дешёвое хранилище."),
            ("Polling the database every 2 seconds would fetch 10,000 x 2 = 20,000 rows per query. Too heavy.",
             "Опрос базы каждые 2 секунды вытаскивал бы 10 000 x 2 = 20 000 строк за запрос. Слишком тяжело."),
            ("A 5-minute window holds 10,000 x 300 = 3 million jobs. At 200 bytes each that is 600 MB, which a queue "
             "holds easily.",
             "В 5-минутном окне 10 000 x 300 = 3 млн задач. По 200 байт это 600 МБ, очередь легко это вмещает."),
        ],
    ),
    api=dict(
        text=("Two endpoints. The schedule is either a date, a cron expression, or \"now\". A cron expression is "
              "five fields (minute, hour, day of month, month, day of week): `0 10 * * *` means minute 0 of hour 10, "
              "every day. The user id comes from the login token.",
              "Два запроса. Расписание - это дата, cron-выражение или \"сейчас\". Cron-выражение - пять полей "
              "(минута, час, день месяца, месяц, день недели): `0 10 * * *` значит минута 0 часа 10, каждый день. "
              "Id пользователя берётся из токена входа."),
        code="""\
POST /jobs
{ "task_id": "send_email",
  "schedule": { "type": "CRON", "expression": "0 10 * * *" },   // or DATE / NOW
  "parameters": { "to": "john@example.com", "subject": "Daily Report" } }
-> { "job_id": "j1" }

GET /executions?status=FAILED&from=2026-01-01&to=2026-01-31
-> [ { "job_id": "j1", "execution_time": ..., "status": "FAILED", "attempt": 3 } ]""",
    ),
    data_model=dict(
        text=("Key idea: split the definition from its runs, like a calendar. An event \"every Monday\" is one "
              "definition. Each Monday is a separate occurrence. So we keep a `jobs` table (what and how often) and "
              "an `executions` table (one row per planned run). The time bucket is the hour rounded down, so one "
              "hour of runs lives together and \"what is due soon?\" reads only one or two buckets.",
              "Ключевая идея: отделить определение от его запусков, как в календаре. Событие \"каждый понедельник\" - "
              "одно определение. Каждый понедельник - отдельное вхождение. Поэтому у нас таблица `jobs` (что и как "
              "часто) и таблица `executions` (одна строка на запланированный запуск). Time bucket - это час, "
              "округлённый вниз: запуски одного часа лежат вместе, и вопрос \"что скоро пора запускать?\" читает один "
              "или два бакета."),
        code="""\
jobs         job_id PK, user_id, task_id, schedule {type, expression}, parameters
executions   partition key: time_bucket   (unix time rounded down to the hour)
             sort key:      execution_time + job_id
             status (PENDING | IN_PROGRESS | COMPLETED | RETRYING | FAILED), attempt
             index by user_id, sorted by execution_time   -- for "my jobs"
time_bucket = (execution_time // 3600) * 3600""",
    ),
    solutions=[
        dict(name=("Weak: one table with cron text, a scheduler that scans everything",
                   "Слабо: одна таблица с cron-текстом и планировщик, который просматривает всё"),
             text=("Store each job as one row with its cron expression. One scheduler process wakes up every minute, "
                   "reads all rows, evaluates every cron expression to see if it is due now, and runs the "
                   "matching tasks itself.\n\n"
                   "It works for a hobby project and breaks quickly after that.",
                   "Храним каждую задачу одной строкой вместе с cron-выражением. Один процесс-планировщик просыпается "
                   "раз в минуту, читает все строки, для каждого cron-выражения проверяет, пора ли запускать, и "
                   "сам выполняет подходящие задачи.\n\n"
                   "Для хобби-проекта сойдёт, а дальше быстро ломается."),
             points=[
                 ("Evaluating every cron expression on every wake-up does not scale: the work grows with the number "
                  "of jobs, not with the number of due jobs.",
                  "Проверять каждое cron-выражение при каждом пробуждении нельзя: работа растёт с числом задач, а не "
                  "с числом тех, что пора запускать."),
                 ("The minute-long loop gives at best 1-minute precision, not 2 seconds.",
                  "Цикл раз в минуту даёт в лучшем случае точность в минуту, а не 2 секунды."),
                 ("One process is a single point of failure, and it also runs the tasks.",
                  "Один процесс - единая точка отказа, к тому же он ещё и выполняет задачи."),
             ]),
        dict(name=("Good: jobs and executions tables, workers poll due rows",
                   "Хорошо: таблицы jobs и executions, воркеры опрашивают наступившие строки"),
             text=("Use the two tables above. When a user creates a job, we save the definition and create the first "
                   "`executions` row (status PENDING). After a recurring run finishes, we compute the next time from "
                   "the cron expression and insert the next row.\n\n"
                   "Several workers (separate machines that run tasks) read the current hour bucket, take PENDING "
                   "rows that are due in the next few minutes, look up the job, run it, and update the status. "
                   "An index on `user_id` answers \"show my jobs\".",
                   "Используем две таблицы выше. Когда пользователь создаёт задачу, сохраняем определение и "
                   "создаём первую строку `executions` (статус PENDING). После завершения повторяющегося запуска "
                   "вычисляем следующее время по cron-выражению и вставляем следующую строку.\n\n"
                   "Несколько воркеров (отдельные машины, которые выполняют задачи) читают бакет текущего часа, "
                   "берут PENDING-строки, которым пора в ближайшие минуты, находят задачу, выполняют и обновляют "
                   "статус. Индекс по `user_id` отвечает на \"покажи мои задачи\"."),
             points=[
                 ("Finding due work is cheap now: one or two partitions, no cron parsing.",
                  "Искать, что пора запускать, теперь дёшево: одна-две партиции, никакого разбора cron."),
                 ("Precision equals the poll interval. Polling every 2 seconds would read 20,000 rows each time, so "
                  "2-second precision is out of reach.",
                  "Точность равна интервалу опроса. Опрос каждые 2 секунды читал бы по 20 000 строк, поэтому точность "
                  "в 2 секунды недостижима."),
             ]),
        dict(name=("Strong: two layers - database for durability, delay queue for precision",
                   "Сильно: два слоя - база для надёжности, очередь с задержкой для точности"),
             text=("Add a message queue between the database and the workers. A queue is a line of messages: one side "
                   "adds, workers take. We need a delay queue, one that keeps a message invisible until its time "
                   "(Amazon SQS has this: `DelaySeconds`).\n\n"
                   "Layer 1: a loader runs every 5 minutes, reads executions due in the next 5 minutes, and "
                   "pushes them to the queue with the right delay. Layer 2: workers take messages exactly when they "
                   "become visible. A job created for less than 5 minutes ahead goes to the queue directly. Workers "
                   "retry failures with exponential backoff and write the final status to the database.",
                   "Добавляем очередь сообщений между базой и воркерами. Очередь - это вереница сообщений: одна "
                   "сторона добавляет, воркеры забирают. Нужна очередь с задержкой, которая прячет сообщение до его "
                   "времени (у Amazon SQS так умеет `DelaySeconds`).\n\n"
                   "Слой 1: загрузчик раз в 5 минут читает запуски на ближайшие 5 минут и кладёт их в очередь с "
                   "нужной задержкой. Слой 2: воркеры берут сообщения ровно когда те становятся видимыми. Задача, "
                   "созданная меньше чем на 5 минут вперёд, идёт в очередь напрямую. Воркеры повторяют неудачные "
                   "запуски с экспоненциальной паузой и пишут итоговый статус в базу."),
             points=[
                 ("The database is queried once per 5 minutes instead of every 2 seconds, and precision comes from "
                  "the queue.",
                  "К базе обращаются раз в 5 минут вместо каждых 2 секунд, а точность даёт очередь."),
                 ("If the loader or queue is lost, the database still has every PENDING row to reload.",
                  "Если загрузчик или очередь потеряны, в базе остаются все PENDING-строки, их можно загрузить "
                  "заново."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we start jobs within 2 seconds?", "Как стартовать задачи в пределах 2 секунд?"),
             text=("Polling the database fast is not an option (20,000 rows per query, hundreds of milliseconds for "
                   "the read alone, and heavy load). The two-layer design fixes this, but it creates one new "
                   "question: which queue?\n\n"
                   "Not Kafka: it keeps messages in order of arrival, so a new job due in 10 seconds would wait "
                   "behind everything already queued. We need delayed delivery. Options:\n\n"
                   "- Redis sorted set: score = run time, workers fetch entries with score <= now. Very fast, but "
                   "you build retries and failover yourself.\n"
                   "- RabbitMQ: delay via message TTL plus a dead-letter exchange. Mature, but clumsy and needs "
                   "quorum queues for safety.\n"
                   "- Amazon SQS: native delay (up to 15 minutes, so our 5-minute window fits), visibility timeout, "
                   "dead-letter queue, no servers to run. Delay is a minimum, not a guarantee, but it is fine for "
                   "2 seconds.\n\n"
                   "If the interviewer wants no managed services, say so and use the Redis sorted set.",
                   "Быстро опрашивать базу нельзя (20 000 строк на запрос, сотни миллисекунд на одно чтение и "
                   "большая нагрузка). Двухслойный дизайн это решает, но создаёт новый вопрос: какая очередь?\n\n"
                   "Не Kafka: она хранит сообщения в порядке прихода, и новая задача на через 10 секунд будет "
                   "ждать за всем, что уже в очереди. Нужна отложенная доставка. Варианты:\n\n"
                   "- Sorted set в Redis: score = время запуска, воркеры берут записи со score <= now. Очень "
                   "быстро, но повторы и отказоустойчивость придётся делать самим.\n"
                   "- RabbitMQ: задержка через TTL сообщения и dead-letter exchange. Зрелый, но неуклюжий и для "
                   "надёжности нужны quorum-очереди.\n"
                   "- Amazon SQS: встроенная задержка (до 15 минут, наше окно в 5 минут помещается), visibility "
                   "timeout, dead-letter очередь и никаких серверов. Задержка - это минимум, а не гарантия, но для "
                   "2 секунд подходит.\n\n"
                   "Если интервьюер не хочет управляемых сервисов, скажите это и берите sorted set в Redis."),
             points=[
                 ("A queue is a buffer: the database is no longer on the hot path of every start.",
                  "Очередь - это буфер: база больше не стоит на горячем пути каждого старта."),
             ]),
        dict(title=("How do we scale to 10,000 jobs per second?", "Как масштабироваться до 10 000 задач в секунду?"),
             text=("Walk left to right and look for the first bottleneck.\n\n"
                   "Job creation: 10K per second is the upper bound (recurring jobs create far fewer new rows). "
                   "Stateless API servers scale by adding more. Putting another queue in front of the database is "
                   "usually over-engineering.\n\n"
                   "Database: `jobs` is keyed by job id, so writes spread evenly. `executions` is keyed by hour "
                   "bucket, and every write for the current hour hits one partition: a hot partition. Fix it with "
                   "write sharding: add a random suffix to the key (`10:00#shard_3`) so one hour spreads over, say, "
                   "4 partitions. Readers query all 4.\n\n"
                   "Queue: 600 MB per 5-minute window is small, and SQS scales itself. Workers: containers are "
                   "cheaper for a steady load like this and have no cold start; Lambda is simpler to run but cold "
                   "starts can break the 2-second target.",
                   "Идём слева направо и ищем первое узкое место.\n\n"
                   "Создание задач: 10 тыс. в секунду - это верхняя граница (повторяющиеся задачи создают гораздо "
                   "меньше новых строк). Серверы API без состояния масштабируются добавлением. Ставить ещё одну "
                   "очередь перед базой обычно излишне.\n\n"
                   "База: `jobs` ключуется по id задачи, поэтому записи распределяются ровно. `executions` ключуется "
                   "по часовому бакету, и все записи текущего часа попадают в одну партицию: это горячая партиция. "
                   "Лечится шардированием записи: добавляем случайный суффикс к ключу (`10:00#shard_3`), и один час "
                   "расходится, скажем, по 4 партициям. Читатели запрашивают все 4.\n\n"
                   "Очередь: 600 МБ на 5-минутное окно - немного, а SQS масштабируется сама. Воркеры: контейнеры "
                   "дешевле при ровной нагрузке и не имеют холодного старта; Lambda проще в эксплуатации, но "
                   "холодный старт может сломать цель в 2 секунды."),
             points=[
                 ("Finished executions are kept for users to query, then moved to cheaper storage (for example S3) "
                  "after about a year.",
                  "Завершённые запуски хранятся, чтобы пользователи могли их смотреть, а примерно через год "
                  "переезжают в более дешёвое хранилище (например, S3)."),
             ]),
        dict(title=("How do we guarantee at-least-once execution?", "Как гарантировать выполнение минимум один раз?"),
             text=("A job can fail in two ways.\n\n"
                   "Visible failure: the task code throws an error. The worker catches it, sets status RETRYING, and "
                   "puts the job back in the queue with a growing delay, for example 5 s, 25 s, 125 s (exponential "
                   "backoff: each pause is 5 times longer, so we do not hammer a broken dependency). After 3 retries "
                   "the status becomes FAILED and the message goes to a dead-letter queue, a parking place for "
                   "humans to inspect.\n\n"
                   "Invisible failure: the worker machine dies and says nothing. With SQS the message is hidden from "
                   "other workers while one holds it (the visibility timeout, say 30 seconds). If the worker never "
                   "deletes it, the message reappears and another worker takes it. For long jobs the worker sends a "
                   "heartbeat: it extends the timeout every 15 seconds. This beats health-check polling (false "
                   "alarms, extra infrastructure) and database leases (50,000 renewals per second, clock drift).\n\n"
                   "Because a job can run twice, tasks must be idempotent: running them twice equals running once. "
                   "Use an idempotency key (job id + execution time) that the task or downstream service checks, "
                   "and prefer \"set value to X\" over \"add 1\".",
                   "Задача может упасть двумя способами.\n\n"
                   "Видимая ошибка: код задачи выбросил исключение. Воркер ловит его, ставит статус RETRYING и "
                   "возвращает задачу в очередь с растущей задержкой, например 5 с, 25 с, 125 с (экспоненциальная "
                   "пауза: каждая в 5 раз длиннее, чтобы не долбить сломанную зависимость). После 3 повторов "
                   "статус становится FAILED, а сообщение уходит в dead-letter очередь, куда складывают задачи для "
                   "разбора людьми.\n\n"
                   "Невидимый сбой: машина воркера умерла и ничего не сказала. В SQS сообщение скрыто от других "
                   "воркеров, пока его держит один (visibility timeout, скажем 30 секунд). Если воркер его не "
                   "удалил, сообщение появляется снова, и его берёт другой воркер. Для долгих задач воркер шлёт "
                   "heartbeat: продлевает таймаут каждые 15 секунд. Это лучше опроса health-check (ложные тревоги, "
                   "лишняя инфраструктура) и аренды в базе (50 000 продлений в секунду, расхождение часов).\n\n"
                   "Раз задача может выполниться дважды, она должна быть идемпотентной: два запуска равны одному. "
                   "Используйте ключ идемпотентности (id задачи + время запуска), который проверяет задача или "
                   "нижестоящий сервис, и предпочитайте \"установить значение X\" вместо \"прибавить 1\"."),
             points=[
                 ("Without idempotency, a retried \"charge the card\" job charges twice. Exactly-once is not "
                  "possible, so aim for at-least-once plus safe repeats.",
                  "Без идемпотентности повторенная задача \"списать с карты\" спишет дважды. Ровно один раз "
                  "добиться нельзя, поэтому цель - минимум один раз плюс безопасные повторы."),
             ]),
    ],
    hints=[
        ("Why is evaluating every cron expression on every wake-up a bad idea? What if you stored each next run "
         "as its own row?",
         "Чем плохо проверять каждое cron-выражение при каждом пробуждении? А если хранить каждый следующий "
         "запуск отдельной строкой?"),
        ("What precision can you get if you poll the database every 5 minutes? Which component can add the "
         "missing precision?",
         "Какая точность получится при опросе базы раз в 5 минут? Какой компонент добавит недостающую точность?"),
        ("Why does a plain Kafka topic not fit a job due in 10 seconds when thousands of jobs are queued?",
         "Почему обычный топик Kafka не подходит для задачи на через 10 секунд, когда в очереди тысячи задач?"),
        ("What happens to a job if the worker dies right after taking it? And if the worker runs it twice?",
         "Что будет с задачей, если воркер умер сразу после того, как взял её? А если воркер выполнит её "
         "дважды?"),
    ],
    rubric=[
        ("Junior: two endpoints, a jobs table with a schedule, and a worker that runs due jobs.",
         "Начинающий: два запроса, таблица задач с расписанием и воркер, который запускает наступившие задачи."),
        ("Mid-level: separates job definitions from executions, uses time buckets, adds workers and retries.",
         "Middle: отделяет определения задач от запусков, использует time buckets, добавляет воркеров и повторы."),
        ("Senior: two-layer design with a delay queue, explains why polling and plain Kafka fail, handles worker "
         "crashes with visibility timeouts and idempotency.",
         "Senior: двухслойный дизайн с очередью задержки, объясняет почему опрос и обычная Kafka не годятся, "
         "обрабатывает падения воркеров через visibility timeout и идемпотентность."),
        ("Staff: write sharding for the hot bucket, container vs Lambda trade-off, DLQ operations, and what to "
         "monitor (lag between scheduled and actual start).",
         "Staff: шардирование записи для горячего бакета, выбор контейнеры или Lambda, работа с DLQ и что "
         "мониторить (разрыв между назначенным и реальным стартом)."),
    ],
    pitfalls=[
        ("Storing only cron expressions and scanning all of them to find what is due.",
         "Хранить только cron-выражения и сканировать их все, чтобы найти что пора запускать."),
        ("Promising exactly-once and forgetting idempotency of the task.",
         "Обещать ровно один раз и забыть про идемпотентность задачи."),
        ("Putting all executions of one hour on one partition and creating a hot key.",
         "Складывать все запуски одного часа в одну партицию и получить горячий ключ."),
        ("Running tasks inside the scheduler process instead of separate workers.",
         "Выполнять задачи внутри процесса планировщика вместо отдельных воркеров."),
    ],
    followups=[
        ("How would you add job cancellation and rescheduling while jobs may already be in the queue?",
         "Как добавить отмену и перенос задач, когда они уже могут лежать в очереди?"),
        ("How would you add job priorities so urgent jobs are not stuck behind a big batch?",
         "Как добавить приоритеты, чтобы срочные задачи не застревали за большой пачкой?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "api": (1, 0, "API server", "worker"),
                       "db": (2, 0, "Jobs table\n(cron text)", "db"),
                       "sc": (2, 1, "Scheduler\n(1 process)", "worker")},
                      [("c", "api", "POST /jobs"), ("api", "db", "insert"), ("sc", "db", "scan ALL rows,\nevery minute", "both")],
                      **BIG),
             caption=("The weak design: one scheduler wakes up every minute, reads every job and runs the due tasks "
                      "itself.",
                      "Слабый вариант: один планировщик просыпается раз в минуту, читает все задачи и сам "
                      "запускает наступившие."),
             after=1),
        dict(svg=arch({"c": (0, 1, "Client", "client"), "api": (1, 1, "Job service", "worker"),
                       "jb": (2, 0, "jobs\n(definitions)", "db"), "ex": (2, 1, "executions\n(hour buckets)", "db"),
                       "wk": (2, 2, "Workers", "worker")},
                      [("c", "api", "POST /jobs"), ("api", "jb", "definition"), ("api", "ex", "runs"),
                       ("wk", "ex", "poll due rows", "both")], **BIG),
             caption=("Definitions and planned runs are separate tables. Workers poll the executions table for rows "
                      "that are due.",
                      "Определения и запланированные запуски - отдельные таблицы. Воркеры опрашивают таблицу "
                      "запусков в поисках наступивших строк."),
             after=2),
        dict(svg=arch({"c": (0, 0, "Client", "client"), "api": (1, 0, "Job service", "worker"),
                       "db": (2, 0, "jobs +\nexecutions", "db"), "ld": (2, 1, "Loader\n(every 5 min)", "worker"),
                       "q": (1, 2, "Delay queue\n(SQS)", "queue"), "wk": (2, 2, "Workers", "worker")},
                      [("c", "api", "POST /jobs"), ("api", "db", "save"), ("api", "q", "due in < 5 min", "dash"),
                       ("ld", "db", "next 5 min", "both"), ("ld", "q", "push with\ndelay"), ("q", "wk", "pull")],
                      **BIG),
             caption=("The strong design: the database is the durable source of truth, the delay queue gives precise "
                      "starts. Workers write statuses back to the database.",
                      "Сильный вариант: база - надёжный источник правды, очередь с задержкой даёт точный старт. "
                      "Воркеры пишут статусы обратно в базу."),
             after=3),
        dict(svg=table([["partition key", "sort key", "status"],
                        ["10:00#shard_1", "10:00:05 j1", "PENDING"],
                        ["10:00#shard_3", "10:00:05 j2", "PENDING"],
                        ["10:00#shard_0", "10:00:06 j3", "PENDING"],
                        ["11:00#shard_2", "11:00:00 j1", "PENDING"]], cw=150, ch=30),
             caption=("Write sharding: a random suffix spreads one hour of writes over 4 partitions. Workers read all "
                      "4 shards of the current hour.",
                      "Шардирование записи: случайный суффикс раскладывает записи одного часа по 4 партициям. "
                      "Воркеры читают все 4 шарда текущего часа."),
             after="d2"),
        dict(svg=sequence(["Worker", "Queue (SQS)", "executions DB"],
                          [(0, 1, "receive (hidden 30 s)"), (0, 2, "IN_PROGRESS"), (0, 0, "run the task"),
                           (0, 1, "heartbeat: +30 s", "dash"), (0, 2, "COMPLETED"), (0, 1, "delete message")],
                          cw=190),
             caption=("One run. If the worker dies before \"delete message\", the message becomes visible again "
                      "after the timeout and another worker takes it.",
                      "Один запуск. Если воркер умер до \"delete message\", сообщение снова становится видимым после "
                      "таймаута, и его берёт другой воркер."),
             after="d3"),
    ],
)
