"""Design LeetCode: sandboxed code execution, async submissions via a queue, live contest leaderboard."""
from figs import *
from sdfigs import *

BIG = dict(cw=170, bw=104, bh=52, rh=92)

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Sandboxed code execution", "Task queue", "Leaderboard", "Long-running tasks"],
    title=("Design LeetCode", "Дизайн LeetCode"),
    statement=(
        "Design a platform like LeetCode, where people practise coding interview problems. A user can browse a "
        "list of problems, open one, write a solution in the browser in a language of their choice, submit it, "
        "and quickly see whether it passed all the tests. The platform also runs contests: a few problems, a "
        "fixed time, and a live leaderboard.\n\n"
        "The tricky part: we run code written by strangers on our machines.",
        "Спроектируйте платформу вроде LeetCode, где люди тренируются на задачах для собеседований. Пользователь "
        "листает список задач, открывает одну, пишет решение в браузере на выбранном языке, отправляет его и "
        "быстро видит, прошло ли оно все тесты. Ещё на платформе проходят соревнования: несколько задач, "
        "ограниченное время и живая таблица лидеров.\n\n"
        "Сложность в том, что мы запускаем на своих машинах код, написанный незнакомыми людьми.",
    ),
    examples="""\
Scale / Масштаб:
  ~4,000 problems, a few hundred thousand users / ~4 000 задач, несколько сотен тысяч пользователей
  contest: 90 minutes, 10 problems, up to 100,000 users / соревнование: 90 минут, 10 задач, до 100 000 человек
  verdict within 5 seconds / вердикт не позже чем за 5 секунд
  availability over consistency / доступность важнее консистентности""",
    clarify=[
        ("Do we need login, profiles, payments or social features? No. Assume the user is already logged in and "
         "we know the user id.",
         "Нужны ли вход, профили, платежи и соцфункции? Нет. Считаем, что пользователь уже вошёл и мы знаем его id."),
        ("How is the contest ranked? By the number of different problems solved. Ties are broken by who finished "
         "earlier (time of the last solved problem, counted from the contest start).",
         "Как ранжируем соревнование? По числу разных решённых задач. При равенстве выигрывает тот, кто закончил "
         "раньше (время последней решённой задачи от начала соревнования)."),
        ("Which languages? Several, for example Python, JavaScript and Java.",
         "Какие языки? Несколько, например Python, JavaScript и Java."),
        ("How big is the system? Small compared to most interview systems, but a contest creates a sharp "
         "spike of up to 100,000 users.",
         "Какого размера система? Небольшая по меркам большинства задач, но соревнование даёт резкий всплеск до "
         "100 000 человек."),
    ],
    requirements=dict(
        functional=[
            ("View a list of problems.", "Смотреть список задач."),
            ("View one problem and write a solution in several languages.",
             "Открыть задачу и написать решение на нескольких языках."),
            ("Submit a solution and get a verdict (passed, wrong answer, too slow, error).",
             "Отправить решение и получить вердикт (прошло, неверный ответ, слишком долго, ошибка)."),
            ("See a live leaderboard during a contest.",
             "Видеть живую таблицу лидеров во время соревнования."),
        ],
        nonfunctional=[
            ("Availability matters more than consistency.", "Доступность важнее консистентности."),
            ("User code runs in isolation and cannot harm the system or other users.",
             "Код пользователя выполняется изолированно и не может навредить системе и другим пользователям."),
            ("A verdict arrives within 5 seconds.", "Вердикт приходит за 5 секунд."),
            ("Supports a contest with 100,000 users.", "Выдерживает соревнование на 100 000 человек."),
        ],
        estimates=[
            ("Problems: 4,000 x about 100 KB (statement, stubs, tests) = about 400 MB. Tiny: it fits in one "
             "database and even in memory.",
             "Задачи: 4 000 x около 100 КБ (условие, заготовки, тесты) = около 400 МБ. Совсем мало: помещается в одну "
             "базу и даже в память."),
            ("Code execution is the heavy part. Peak: 10,000 submissions at once x 100 test cases x 20 ms = "
             "20,000 CPU-seconds. To finish in 5 s you would need 4,000 CPU cores. So we need many workers and "
             "a queue to smooth the spike.",
             "Выполнение кода - самое тяжёлое. Пик: 10 000 решений одновременно x 100 тестов x 20 мс = 20 000 "
             "CPU-секунд. Чтобы уложиться в 5 с, нужно 4 000 ядер. Поэтому нужно много воркеров и очередь, чтобы "
             "сгладить всплеск."),
            ("Leaderboard: 100,000 users polling every 5 s = 20,000 requests per second. The data is only "
             "100,000 rows x about 50 bytes = 5 MB, perfect for memory.",
             "Таблица лидеров: 100 000 человек опрашивают каждые 5 с = 20 000 запросов в секунду. Данных всего "
             "100 000 строк x около 50 байт = 5 МБ, идеально для памяти."),
        ],
    ),
    api=dict(
        text=("Four endpoints for four requirements, plus one to check a submission. Never accept the user id or "
              "the submit time from the client: take them from the login token and the server clock.",
              "Четыре запроса на четыре требования и ещё один для проверки решения. Никогда не принимайте id "
              "пользователя и время отправки от клиента: берите их из токена входа и часов сервера."),
        code="""\
GET  /problems?page=1&limit=100       -> [ { id, title, level, tags } ]
GET  /problems/{id}?language=python   -> { statement, code_stub }
POST /problems/{id}/submit { "code": "...", "language": "python" }
                                      -> { "submission_id": "s1" }
GET  /submissions/{id}                -> { "status": "RUNNING" | "ACCEPTED" | "WRONG_ANSWER" | "TIMEOUT" }
GET  /leaderboard/{contest_id}?page=1&limit=100 -> [ { rank, user_id, solved } ]""",
    ),
    data_model=dict(
        text=("The problem document holds its test cases inside it, because we always read them together. "
              "A submission records the verdict and the server time. The live leaderboard is not a table: it is "
              "a Redis sorted set.",
              "Документ задачи хранит тесты внутри себя, ведь мы всегда читаем их вместе. Решение записывает вердикт "
              "и серверное время. Живая таблица лидеров - это не таблица, а sorted set в Redis."),
        code="""\
problems     id PK, title, statement, level, tags[], code_stubs { python, java, ... },
             test_cases [ { input, expected_output } ]
submissions  submission_id PK, user_id, problem_id, contest_id (nullable),
             language, code, status, passed, submitted_at
Redis        leaderboard:{contest_id}   sorted set: member = user_id,
             score = solved_count * 1_000_000 - seconds_of_last_solve""",
    ),
    solutions=[
        dict(name=("Weak: run the code inside the API server",
                   "Слабо: запускать код прямо в API-сервере"),
             text=("The API server saves the submitted code to a file, runs it with the test inputs, and reads the "
                   "output. For the leaderboard, every request runs a SQL query over all submissions of the contest: "
                   "group by user, count distinct solved problems, sort.\n\n"
                   "It takes ten minutes to build, and it is dangerous.",
                   "API-сервер сохраняет присланный код в файл, запускает его с входными данными тестов и читает "
                   "вывод. Для таблицы лидеров каждый запрос выполняет SQL по всем решениям соревнования: "
                   "группировка по пользователю, подсчёт разных решённых задач, сортировка.\n\n"
                   "Строится за десять минут и очень опасно."),
             points=[
                 ("Security: a submission can delete files, steal data, or mine crypto on your server.",
                  "Безопасность: решение может удалить файлы, украсть данные или майнить крипту на вашем сервере."),
                 ("Stability: an infinite loop or a memory leak takes the whole API server down for everyone.",
                  "Стабильность: бесконечный цикл или утечка памяти кладёт весь API-сервер для всех."),
                 ("100,000 users polling a heavy SQL query every 5 seconds kills the database.",
                  "100 000 человек, опрашивающих тяжёлый SQL-запрос каждые 5 секунд, убьют базу."),
             ]),
        dict(name=("Good: sandbox containers per language, cached leaderboard",
                   "Хорошо: контейнеры-песочницы на каждый язык, кэшированная таблица лидеров"),
             text=("Run the code in a container. A container is an isolated mini-environment that shares the "
                   "machine's operating system kernel, but sees only its own files and processes. It starts in "
                   "milliseconds. A virtual machine isolates more strongly, but is heavy and slow to start. A "
                   "serverless function is also an option, but it has cold starts.\n\n"
                   "We keep one container image per language (Python, Java, JS) and reuse containers between "
                   "submissions. A separate component, the worker, passes the code and tests into the container and "
                   "collects the output. The leaderboard goes to Redis, rebuilt from the database every 30 seconds.",
                   "Запускаем код в контейнере. Контейнер - это изолированная мини-среда, которая использует ядро "
                   "операционной системы машины, но видит только свои файлы и процессы. Он стартует за "
                   "миллисекунды. Виртуальная машина изолирует сильнее, но тяжёлая и долго стартует. Ещё вариант - "
                   "serverless-функция, но у неё холодные старты.\n\n"
                   "Держим по одному образу контейнера на язык (Python, Java, JS) и переиспользуем контейнеры между "
                   "решениями. Отдельный компонент, воркер, передаёт код и тесты в контейнер и собирает вывод. "
                   "Таблица лидеров лежит в Redis и пересобирается из базы раз в 30 секунд."),
             points=[
                 ("Much safer, but a container shares the kernel, so it must be locked down (see the deep dive).",
                  "Намного безопаснее, но контейнер делит ядро, поэтому его нужно ужесточать (см. углубление)."),
                 ("The API server waits for the result, so a contest spike can overload the containers. The "
                  "leaderboard is up to 30 s old.",
                  "API-сервер ждёт результат, поэтому всплеск соревнования может перегрузить контейнеры. Таблица "
                  "лидеров отстаёт до 30 с."),
             ]),
        dict(name=("Strong: queue + autoscaled workers + Redis sorted-set leaderboard",
                   "Сильно: очередь + автомасштабируемые воркеры + таблица лидеров в sorted set Redis"),
             text=("Make submissions asynchronous. The API server saves the submission as QUEUED, puts it on a queue "
                   "(for example SQS), and immediately returns a `submission_id`. A pool of workers pulls jobs, runs "
                   "them in sandboxes, and reports the verdict. The browser asks `GET /submissions/{id}` every "
                   "second until it is final (LeetCode itself does exactly this).\n\n"
                   "When a worker reports an accepted solution, the API server updates both the database and the "
                   "Redis sorted set. Leaderboard requests read the top N from Redis and never touch the database. "
                   "The number of workers follows queue length.",
                   "Делаем отправку асинхронной. API-сервер сохраняет решение со статусом QUEUED, кладёт его в очередь "
                   "(например SQS) и сразу возвращает `submission_id`. Пул воркеров берёт задания, запускает их в "
                   "песочницах и сообщает вердикт. Браузер спрашивает `GET /submissions/{id}` раз в секунду, пока "
                   "вердикт не станет окончательным (сам LeetCode делает именно так).\n\n"
                   "Когда воркер сообщает о принятом решении, API-сервер обновляет и базу, и sorted set в Redis. "
                   "Запросы таблицы лидеров читают топ N из Redis и не трогают базу. Число воркеров следует за "
                   "длиной очереди."),
             points=[
                 ("The queue absorbs the contest spike and allows a retry if a container crashes.",
                  "Очередь сглаживает всплеск соревнования и позволяет повторить запуск, если контейнер упал."),
                 ("Honest remark: at this scale a queue may be more than needed. We still choose it for the retries "
                  "and the smooth peak.",
                  "Честное замечание: при таком масштабе очередь, возможно, избыточна. Мы всё равно берём её ради "
                  "повторов и ровного пика."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we run untrusted code safely?", "Как безопасно запускать чужой код?"),
             text=("A container is a good start, but it needs locking down. Apply these limits to every run:\n\n"
                   "- Read-only file system for the code folder. Output goes to a temp folder that is deleted soon "
                   "after.\n"
                   "- CPU and memory limits. If the program exceeds them, the container is killed.\n"
                   "- A hard timeout (about 5 seconds), so an infinite loop is stopped. It also helps keep our "
                   "5-second promise.\n"
                   "- No network, so the code cannot send data out or attack others.\n"
                   "- A syscall filter (seccomp): the program cannot call dangerous operating system functions.\n"
                   "- Run as a normal user, never as root.\n\n"
                   "In an interview you do not need the exact flags. Say \"containers with no network, resource "
                   "limits, a timeout and a syscall filter\", and go deeper only if asked.",
                   "Контейнер - хорошее начало, но его нужно ужесточить. Примените такие ограничения к каждому "
                   "запуску:\n\n"
                   "- Файловая система только для чтения для папки с кодом. Вывод идёт во временную папку, которую "
                   "вскоре удаляют.\n"
                   "- Лимиты CPU и памяти. Если программа их превысила, контейнер убивают.\n"
                   "- Жёсткий таймаут (около 5 секунд), чтобы бесконечный цикл остановился. Он же помогает "
                   "держать обещание в 5 секунд.\n"
                   "- Никакой сети, чтобы код не мог отправлять данные наружу и атаковать других.\n"
                   "- Фильтр системных вызовов (seccomp): программа не может вызывать опасные функции "
                   "операционной системы.\n"
                   "- Запуск от обычного пользователя, никогда не от root.\n\n"
                   "На интервью точные флаги не нужны. Скажите \"контейнеры без сети, с лимитами ресурсов, "
                   "таймаутом и фильтром системных вызовов\" и углубляйтесь, только если спросят."),
             points=[
                 ("Containers share the kernel, so their isolation is weaker than a VM. The limits above make up "
                  "for it.",
                  "Контейнеры делят ядро, поэтому изоляция слабее, чем у VM. Ограничения выше это компенсируют."),
             ]),
        dict(title=("How do we make the leaderboard fast?", "Как сделать таблицу лидеров быстрой?"),
             text=("Three levels, from worst to best.\n\n"
                   "SQL on every poll: group the whole `submissions` table by user and sort. Each query scans many "
                   "rows, and 20,000 of them per second will break the database.\n\n"
                   "Cache refreshed every 30 seconds: the load drops, but the data is stale and everyone still "
                   "polls.\n\n"
                   "Redis sorted set: a sorted set keeps members ordered by a numeric score and returns the top N "
                   "instantly. We encode both rules in one number: `score = solved x 1,000,000 - seconds of the last "
                   "solve`. More solved problems always wins, and with equal counts the smaller time wins. When a "
                   "user solves a new problem, we `ZADD` the new score. Reading the top 100 is `ZREVRANGE` from "
                   "memory.\n\n"
                   "Clients simply poll every 5 seconds. WebSockets would push updates, but for 100,000 users and "
                   "a 5-second delay that is more complexity than needed. (You can poll faster in the last minutes.)",
                   "Три уровня, от худшего к лучшему.\n\n"
                   "SQL на каждый опрос: группируем всю таблицу `submissions` по пользователю и сортируем. Каждый "
                   "запрос просматривает много строк, а 20 000 таких в секунду сломают базу.\n\n"
                   "Кэш, обновляемый раз в 30 секунд: нагрузка падает, но данные устаревают, и все по-прежнему "
                   "опрашивают.\n\n"
                   "Sorted set в Redis: он хранит элементы упорядоченными по числовой оценке и мгновенно отдаёт "
                   "топ N. Оба правила кодируем одним числом: `score = решено x 1 000 000 - секунды последнего "
                   "решения`. Больше решённых задач всегда побеждает, а при равенстве выигрывает меньшее время. Когда "
                   "пользователь решает новую задачу, делаем `ZADD` с новой оценкой. Чтение топ-100 - это "
                   "`ZREVRANGE` из памяти.\n\n"
                   "Клиенты просто опрашивают раз в 5 секунд. WebSocket слал бы обновления сам, но для 100 000 "
                   "человек и задержки в 5 секунд это лишняя сложность. (В последние минуты можно опрашивать "
                   "чаще.)"),
             points=[
                 ("Update the score only when a user solves a problem for the first time, and use the server "
                  "clock for the time.",
                  "Обновляйте оценку только когда пользователь решил задачу впервые и берите время с часов "
                  "сервера."),
             ]),
        dict(title=("How do we survive a 100,000-user contest?", "Как пережить соревнование на 100 000 человек?"),
             text=("API servers are easy: they are stateless and scale out. The CPU-heavy part is running code. "
                   "From the estimate: 10,000 submissions x 100 tests x 20 ms = 20,000 CPU-seconds.\n\n"
                   "A bigger machine (vertical scaling) cannot do that and sits idle between contests. More "
                   "machines (horizontal scaling) with autoscaling is better. Adding a queue in front is best: it "
                   "buffers the spike, workers take work at their own pace, and a crashed worker's job simply "
                   "returns to the queue. The price is that the API becomes asynchronous: the client gets a "
                   "`submission_id` and polls for the result.\n\n"
                   "Contests are registered in advance, so we know the start time and can pre-scale the workers "
                   "before it begins.",
                   "Серверы API - это просто: они без состояния и масштабируются вширь. Тяжёлая для CPU часть - "
                   "запуск кода. По оценке: 10 000 решений x 100 тестов x 20 мс = 20 000 CPU-секунд.\n\n"
                   "Более мощная машина (вертикальное масштабирование) с этим не справится и простаивает между "
                   "соревнованиями. Больше машин (горизонтальное масштабирование) с автомасштабированием лучше. "
                   "Очередь впереди - лучше всего: она буферизует всплеск, воркеры берут работу в своём темпе, а "
                   "задание упавшего воркера просто возвращается в очередь. Цена - API становится асинхронным: "
                   "клиент получает `submission_id` и опрашивает результат.\n\n"
                   "На соревнования регистрируются заранее, поэтому мы знаем время старта и можем заранее "
                   "увеличить число воркеров."),
             points=[
                 ("Different languages can have separate worker pools and separate queues.",
                  "Для разных языков можно держать отдельные пулы воркеров и отдельные очереди."),
             ]),
        dict(title=("How do we run test cases in any language?", "Как запускать тесты на любом языке?"),
             text=("We do not want to write the tests for every problem in every language. Write each test once, as "
                   "plain JSON: `{ \"input\": [[3,9,20,null,null,15,7]], \"output\": 3 }`.\n\n"
                   "For each language keep a small test harness (a runner program). It reads the JSON, converts the "
                   "input into native objects (for example a `TreeNode` for a tree problem), calls the user's "
                   "function, and compares the result to the expected output. The code stub the user sees is "
                   "generated for each language from one description.",
                   "Мы не хотим писать тесты для каждой задачи на каждом языке. Каждый тест пишется один раз, "
                   "простым JSON: `{ \"input\": [[3,9,20,null,null,15,7]], \"output\": 3 }`.\n\n"
                   "Для каждого языка держим небольшой тестовый harness (запускающую программу). Он читает JSON, "
                   "превращает вход в родные объекты языка (например `TreeNode` для задачи про дерево), вызывает "
                   "функцию пользователя и сравнивает результат с ожидаемым. Заготовка кода, которую видит "
                   "пользователь, генерируется для каждого языка из одного описания."),
             points=[]),
    ],
    hints=[
        ("What is the worst that can happen if you run a stranger's code on your API server? List three things.",
         "Что худшее может случиться, если запустить чужой код на вашем API-сервере? Назовите три вещи."),
        ("How is a container different from a virtual machine, and why does a container still need extra limits?",
         "Чем контейнер отличается от виртуальной машины и почему контейнеру всё равно нужны дополнительные "
         "ограничения?"),
        ("100,000 users poll the leaderboard every 5 seconds. Which data structure answers that from memory, "
         "and how do you put two ranking rules into one number?",
         "100 000 человек опрашивают таблицу лидеров каждые 5 секунд. Какая структура данных отвечает из "
         "памяти, и как уложить два правила ранжирования в одно число?"),
        ("What changes for the user when you put a queue between the API and the workers?",
         "Что меняется для пользователя, когда между API и воркерами появляется очередь?"),
    ],
    rubric=[
        ("Junior: four endpoints, a problems table, a submissions table, and the idea of running code somewhere "
         "separate.",
         "Начинающий: четыре запроса, таблицы задач и решений и идея запускать код где-то отдельно."),
        ("Mid-level: sandbox with a container, lists the security limits, replaces the heavy SQL leaderboard with "
         "a cache.",
         "Middle: песочница в контейнере, перечисляет ограничения безопасности, заменяет тяжёлый SQL для таблицы "
         "лидеров кэшем."),
        ("Senior: async flow with queue and polling, Redis sorted set with a score encoding, the CPU math, and "
         "pre-scaling before contests.",
         "Senior: асинхронный поток с очередью и опросом, sorted set в Redis с кодированием оценки, расчёт CPU и "
         "масштабирование заранее перед соревнованиями."),
        ("Staff: argues polling over WebSockets and queue over no queue honestly, designs the test harness, and "
         "plans worker pools per language, retries and abuse protection.",
         "Staff: честно обосновывает опрос вместо WebSocket и очередь вместо её отсутствия, проектирует тестовый "
         "harness и планирует пулы воркеров по языкам, повторы и защиту от злоупотреблений."),
    ],
    pitfalls=[
        ("Running user code in the API process, or in a container with network access and no limits.",
         "Запускать код пользователя в процессе API или в контейнере с доступом к сети и без лимитов."),
        ("Computing the leaderboard with a full SQL scan for every poll.",
         "Считать таблицу лидеров полным SQL-сканом на каждый опрос."),
        ("Trusting the client for the user id or submit time.",
         "Доверять клиенту id пользователя или время отправки."),
        ("Reaching for WebSockets when a 5-second poll is simpler and good enough.",
         "Хвататься за WebSocket, когда опрос раз в 5 секунд проще и достаточно хорош."),
    ],
    followups=[
        ("How would you detect and block plagiarism or cheating during a contest?",
         "Как бы вы находили и блокировали списывание во время соревнования?"),
        ("How would you add \"run against sample tests\" without hurting the contest load?",
         "Как добавить \"запуск на примерах\", не усугубляя нагрузку соревнования?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Browser", "client"), "api": (1, 0, "API server\n+ user code (!)", "worker"),
                       "db": (2, 0, "Database", "db")},
                      [("c", "api", "submit"), ("api", "db", "results", "both")], **BIG),
             caption=("The weak design: the API server runs the stranger's code itself, and answers leaderboard "
                      "requests with a heavy query.",
                      "Слабый вариант: API-сервер сам запускает чужой код и отвечает на запросы таблицы лидеров "
                      "тяжёлым запросом."),
             after=1),
        dict(svg=arch({"c": (0, 1, "Browser", "client"), "api": (1, 1, "API server", "worker"),
                       "sb": (2, 1, "Sandbox\ncontainers", "worker"), "db": (1, 0, "Database", "db"),
                       "k": (1, 2, "Redis\n(cache, 30 s)", "cache")},
                      [("c", "api"), ("api", "sb", "code + tests", "both"), ("api", "db", "save"),
                       ("api", "k", "leaderboard", "both")], **BIG),
             caption=("Code runs in isolated containers. The API server waits for the result and serves the "
                      "leaderboard from a cache.",
                      "Код выполняется в изолированных контейнерах. API-сервер ждёт результат и отдаёт таблицу "
                      "лидеров из кэша."),
             after=2),
        dict(svg=arch({"c": (0, 1, "Browser", "client"), "api": (1, 1, "API server", "worker"),
                       "q": (2, 0, "Queue\n(SQS)", "queue"), "wk": (2, 1, "Workers\n+ sandboxes", "worker"),
                       "db": (1, 2, "Database", "db"), "rk": (2, 2, "Redis\nsorted set", "cache")},
                      [("c", "api"), ("api", "q", "enqueue"), ("q", "wk", "pull"), ("wk", "api", "verdict"),
                       ("api", "db", "save"), ("api", "rk", "ZADD /\ntop N", "both")], **BIG),
             caption=("The strong design: submissions go through a queue to autoscaled workers; verdicts update the "
                      "database and the Redis leaderboard.",
                      "Сильный вариант: решения идут через очередь к автомасштабируемым воркерам; вердикты "
                      "обновляют базу и таблицу лидеров в Redis."),
             after=3),
        dict(svg=table([["rank", "user", "solved", "last solve (s)", "score"],
                        ["1", "bob", "3", "90", "2,999,910"],
                        ["2", "ana", "3", "130", "2,999,870"],
                        ["3", "cy", "2", "40", "1,999,960"]], cw=104, ch=30),
             caption=("Score = solved x 1,000,000 - seconds of the last solve. Bob and Ana both solved 3, Bob was "
                      "faster, so his score is higher.",
                      "Оценка = решено x 1 000 000 - секунды последнего решения. Боб и Аня решили по 3, Боб был "
                      "быстрее, поэтому его оценка выше."),
             after="d2"),
        dict(svg=sequence(["Browser", "API server", "Queue", "Worker"],
                          [(0, 1, "POST /submit"), (1, 2, "enqueue"), (1, 0, "submission_id", "dash"),
                           (2, 3, "job"), (3, 3, "run in sandbox"), (3, 1, "verdict", "dash"),
                           (0, 1, "GET /submissions/id"), (1, 0, "status", "dash")], cw=140),
             caption=("Asynchronous submit. The browser repeats the GET about once per second until the verdict is "
                      "final.",
                      "Асинхронная отправка. Браузер повторяет GET примерно раз в секунду, пока вердикт не станет "
                      "окончательным."),
             after="d3"),
    ],
)
