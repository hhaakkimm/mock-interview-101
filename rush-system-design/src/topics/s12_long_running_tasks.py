"""Pattern rush: Long-Running Tasks (source: devplus 23-patterns/03-long-running-tasks)."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Patterns",
    topics=["Long-running tasks", "Queues", "Worker pool", "Retries"],
    title=("Long-Running Tasks", "Долгие задачи"),
    statement=(
        "You build the upload flow of a video site. A user uploads a video. We must convert it into three sizes "
        "(1080p, 720p, 480p) and make a thumbnail. One video takes about 10 minutes to convert.\n\n"
        "What should the upload API return, where does the conversion run, and how does the user find out that "
        "the video is ready? Design it so that nothing is lost when a machine dies.",
        "Вы проектируете загрузку видео для видеосайта. Пользователь загружает ролик. Нам нужно сделать из него "
        "три размера (1080p, 720p, 480p) и превью. Один ролик конвертируется около 10 минут.\n\n"
        "Что должен вернуть API загрузки, где выполняется конвертация и как пользователь узнает, что видео готово? "
        "Спроектируйте так, чтобы ничего не терялось, если машина упадёт.",
    ),
    examples="""\
Scale / Масштаб:
  50K uploads per day / 50 тыс. загрузок в день
  1 conversion = ~10 min of one worker / 1 конвертация = ~10 мин работы одного воркера
  web servers time out after 30-60 s / веб-серверы обрывают запрос через 30-60 с
  a worker can crash at any moment / воркер может упасть в любой момент""",
    clarify=[
        ("Can the user wait on the page until the video is ready? No. They may close the tab, so we must tell them "
         "later (a status page, a push or an email).",
         "Может ли пользователь ждать на странице, пока видео не будет готово? Нет. Он может закрыть вкладку, "
         "поэтому сообщить о готовности нужно позже (страница статуса, пуш или письмо)."),
        ("How fast must the user get a first answer? Within a second: \"we got your video\".",
         "Как быстро пользователь должен получить первый ответ? За секунду: \"мы получили ваше видео\"."),
        ("What if a conversion fails? Retry a few times, then show the user a clear \"failed\" status. Never lose "
         "the video silently.",
         "Что делать, если конвертация упала? Повторить несколько раз, затем показать пользователю понятный "
         "статус \"ошибка\". Никогда не терять видео молча."),
        ("Are all jobs the same size? No. Most videos are short clips, a few are 2-hour movies.",
         "Все задачи одинаковые по размеру? Нет. Большинство роликов - короткие клипы, а несколько - двухчасовые "
         "фильмы."),
    ],
    requirements=dict(
        functional=[
            ("Accept an upload and answer right away with a job id.",
             "Принять загрузку и сразу ответить идентификатором задачи."),
            ("Convert the video in the background and let the user ask for the status at any time.",
             "Конвертировать видео в фоне и дать пользователю возможность в любой момент спросить статус."),
            ("Tell the user when the job is done or has failed.",
             "Сообщить пользователю, когда задача готова или завершилась ошибкой."),
        ],
        nonfunctional=[
            ("The API answers in milliseconds, whatever the conversion takes.",
             "API отвечает за миллисекунды, сколько бы ни шла конвертация."),
            ("No job is lost if a worker or a server crashes (at-least-once processing).",
             "Ни одна задача не теряется, если упал воркер или сервер (обработка минимум один раз)."),
            ("Doing the same job twice must not cause harm (idempotent work).",
             "Повторное выполнение одной и той же задачи не должно вредить (идемпотентная работа)."),
        ],
        estimates=[
            ("Work per day: 50,000 videos x 10 min = 500,000 min, which is 30M seconds of worker time. "
             "A day has 86,400 seconds, so we need about 30M / 86,400 = 350 workers busy all day.",
             "Работа за день: 50 000 роликов x 10 мин = 500 000 мин, то есть 30 млн секунд работы воркеров. "
             "В сутках 86 400 секунд, значит, нужно около 30 млн / 86 400 = 350 воркеров, занятых весь день."),
            ("Peaks are 3x the average, so we plan for about 1,000 workers at the busiest hour. A web server "
             "cannot do this work: it would be full of conversions and could not answer anyone.",
             "Пики в 3 раза выше среднего, поэтому на самый загруженный час закладываем около 1 000 воркеров. "
             "Веб-сервер с этим не справится: он будет забит конвертациями и не сможет ответить никому."),
            ("Only the first answer must be fast: 50,000 requests per day is about 0.6 per second. "
             "The API side is tiny compared with the worker side.",
             "Быстрым должен быть только первый ответ: 50 000 запросов в день - это около 0,6 в секунду. "
             "Часть с API крошечная по сравнению с частью с воркерами."),
        ],
    ),
    api=dict(
        text=("The API has two calls. The first one only accepts the work. The second one lets the user check "
              "progress. The status code `202 Accepted` means: \"we took it, it is not done yet\".",
              "У API два запроса. Первый только принимает работу. Второй позволяет проверить прогресс. Код `202 "
              "Accepted` означает: \"приняли, но ещё не готово\"."),
        code="""\
POST /videos                       (the file goes to blob storage, e.g. S3)
-> 202 Accepted  { "job_id": "j_81f2" }

GET /jobs/{job_id}
-> { "status": "pending | processing | done | failed",
     "result_url": "https://cdn/.../720p.mp4" }   // only when done""",
    ),
    data_model=dict(
        text=("One `jobs` table is the source of truth. The queue only carries the job id; all details live in the "
              "table. The raw video and the results live in blob storage, not in the database.",
              "Источник правды - одна таблица `jobs`. По очереди ходит только идентификатор задачи, все детали "
              "лежат в таблице. Сам ролик и результаты лежат в blob-хранилище, а не в базе."),
        code="""\
jobs
  job_id        PRIMARY KEY
  idempotency_key  UNIQUE        -- stops duplicate submits / защита от дублей
  user_id
  input_url                      -- the raw upload in S3 / исходник в S3
  status        pending | processing | done | failed
  attempts      int              -- how many tries so far / сколько попыток уже было
  result_url    (nullable)
  updated_at""",
    ),
    solutions=[
        dict(name=("Weak: convert inside the request", "Слабо: конвертировать прямо внутри запроса"),
             text=("The upload request runs the conversion itself and answers when it is finished. Simple to "
                   "write, and it even works on a laptop.\n\n"
                   "The trouble is time. The conversion takes 10 minutes, but web servers and load balancers cut "
                   "a request after 30-60 seconds. The browser shows a spinner and then an error, while the "
                   "server may still be working.",
                   "Запрос на загрузку сам запускает конвертацию и отвечает, когда она закончилась. Писать "
                   "просто, и даже на ноутбуке работает.\n\n"
                   "Беда во времени. Конвертация идёт 10 минут, а веб-серверы и балансировщики обрывают запрос "
                   "через 30-60 секунд. Браузер показывает крутилку, затем ошибку, а сервер при этом может "
                   "продолжать работать."),
             points=[
                 ("Timeouts: the request dies long before the work ends.",
                  "Таймауты: запрос умирает задолго до конца работы."),
                 ("Impatient users click again, so the same video is converted twice.",
                  "Нетерпеливые пользователи нажимают ещё раз, и один ролик конвертируется дважды."),
                 ("350+ conversions would eat all CPU of the web servers, so even login requests become slow.",
                  "350+ конвертаций съедят весь процессор веб-серверов, и даже вход в аккаунт станет медленным."),
                 ("If the server crashes, the work and the video are gone.",
                  "Если сервер упадёт, работа и видео пропадут."),
             ]),
        dict(name=("Good: queue and a pool of workers", "Хорошо: очередь и пул воркеров"),
             text=("Split the request into two parts. Part one is fast: the web server saves the file to blob "
                   "storage, writes a job row with status `pending`, puts the job id into a queue and returns "
                   "`202` with the job id. This takes milliseconds.\n\n"
                   "Part two is slow and lives somewhere else. A queue is a line of messages: producers add to "
                   "the back, consumers take from the front. A worker is a process in a loop: take a job from the "
                   "queue, set `processing`, do the work, save the result, set `done`.\n\n"
                   "The user polls `GET /jobs/{id}` (asks every few seconds) or gets a push or email at the end.",
                   "Разделите запрос на две части. Часть первая быстрая: веб-сервер сохраняет файл в blob-"
                   "хранилище, пишет строку задачи со статусом `pending`, кладёт id задачи в очередь и "
                   "возвращает `202` с id. Это занимает миллисекунды.\n\n"
                   "Часть вторая медленная и живёт в другом месте. Очередь - это линия сообщений: производители "
                   "добавляют в конец, потребители берут из начала. Воркер - это процесс в цикле: взял задачу из "
                   "очереди, поставил `processing`, выполнил работу, сохранил результат, поставил `done`.\n\n"
                   "Пользователь опрашивает `GET /jobs/{id}` (спрашивает раз в несколько секунд) или получает "
                   "пуш или письмо в конце."),
             points=[
                 ("Web servers stay small and fast. Workers can run on their own machines, even with GPUs.",
                  "Веб-серверы остаются маленькими и быстрыми. Воркеры работают на своих машинах, при "
                  "необходимости с GPU."),
                 ("Web and workers scale on their own: month-end rush means more workers, not more web servers.",
                  "Веб и воркеры масштабируются отдельно: в час пик добавляем воркеров, а не веб-серверы."),
                 ("A crash of one worker does not touch the API.",
                  "Падение одного воркера никак не задевает API."),
                 ("Still open: a worker that dies mid-job, jobs that fail forever, double clicks, a flood of jobs.",
                  "Остаётся открытым: воркер умер посреди задачи, задачи, которые падают всегда, двойные клики, "
                  "поток задач."),
             ]),
        dict(name=("Strong: a queue you can trust", "Сильно: очередь, которой можно доверять"),
             text=("Take the good design and close every hole. The queue is durable (it survives a restart). A "
                   "worker takes a job with a lease: if it stays silent too long, the queue gives the job to "
                   "another worker. After a few failed tries the job goes to a dead letter queue (DLQ), a parking "
                   "lot for jobs that need a human. An idempotency key stops duplicate submits, and the work "
                   "itself is safe to repeat.\n\n"
                   "Finally, split the queues by job size and scale the workers by queue depth, not by CPU. "
                   "Each of these steps is a separate deep dive below.",
                   "Берём хороший дизайн и закрываем каждую дыру. Очередь надёжная (переживает перезапуск). "
                   "Воркер берёт задачу в аренду: если он слишком долго молчит, очередь отдаёт задачу другому "
                   "воркеру. После нескольких неудачных попыток задача уходит в очередь мёртвых писем (DLQ) - "
                   "это парковка для задач, которыми должен заняться человек. Ключ идемпотентности защищает от "
                   "двойной отправки, а сама работа безопасна при повторе.\n\n"
                   "Наконец, делим очереди по размеру задач и масштабируем воркеры по длине очереди, а не по "
                   "процессору. Каждый из этих шагов - отдельный deep dive ниже."),
             points=[
                 ("Retry and DLQ turn \"lost forever\" into \"visible and fixable\".",
                  "Повторы и DLQ превращают \"потеряно навсегда\" в \"видно и можно исправить\"."),
                 ("Price: more moving parts (queue, workers, status table) and more things to monitor.",
                  "Цена: больше движущихся частей (очередь, воркеры, таблица статусов) и больше всего, что нужно "
                  "мониторить."),
                 ("The result is eventually consistent: the API says `pending` for a while. This is fine here.",
                  "Результат консистентен не сразу: какое-то время API отвечает `pending`. Здесь это нормально."),
             ]),
    ],
    deep_dives=[
        dict(title=("What if a worker crashes? And what if a job runs twice?",
                    "Что, если воркер упал? И что, если задача выполнилась дважды?"),
             text=("How does the queue know that a worker died? The worker sends a heartbeat: a tiny \"I am "
                   "alive\" message every few seconds. If the heartbeats stop, the queue takes the job back and "
                   "gives it to someone else. In SQS this is the visibility timeout, in RabbitMQ the heartbeat "
                   "interval, in Kafka the session timeout.\n\n"
                   "Choose the interval carefully. Too long: a dead worker delays the job for a long time. Too "
                   "short: a worker that just paused for a moment (for example a garbage-collection pause) is "
                   "declared dead and the job runs twice. A good start is 10-30 seconds.\n\n"
                   "Running twice will happen, so make it harmless. Idempotency means doing the same thing twice "
                   "has the same effect as once. Two tools: an idempotency key on submit (the same key returns the "
                   "same job id instead of making a new job), and work that checks first (is the 720p file already "
                   "there? then skip).",
                   "Как очередь узнаёт, что воркер умер? Воркер шлёт heartbeat: крошечное сообщение \"я жив\" раз "
                   "в несколько секунд. Если heartbeat пропал, очередь забирает задачу и отдаёт её другому. В SQS "
                   "это visibility timeout, в RabbitMQ - интервал heartbeat, в Kafka - session timeout.\n\n"
                   "Интервал выбирайте с умом. Слишком длинный: мёртвый воркер надолго задерживает задачу. "
                   "Слишком короткий: воркер, который просто на мгновение завис (например, из-за паузы сборщика "
                   "мусора), объявляют мёртвым, и задача выполняется дважды. Хорошее начало: 10-30 секунд.\n\n"
                   "Повтор случится обязательно, поэтому сделайте его безвредным. Идемпотентность значит: "
                   "сделать одно и то же дважды - то же самое, что один раз. Два инструмента: ключ "
                   "идемпотентности при отправке (тот же ключ возвращает тот же id задачи, а не создаёт новую) "
                   "и работа с проверкой (файл 720p уже есть? тогда пропускаем)."),
             points=[
                 ("Idempotency key example: `user_id + video_hash`. A second click with the same key returns the "
                  "first job id.",
                  "Пример ключа идемпотентности: `user_id + хеш видео`. Второй клик с тем же ключом вернёт id "
                  "первой задачи."),
                 ("Without idempotent work you can send two emails or charge a card twice.",
                  "Без идемпотентной работы можно отправить два письма или списать деньги дважды."),
             ]),
        dict(title=("What if a job keeps failing, or the jobs flood in?",
                    "Что, если задача падает снова и снова или задач слишком много?"),
             text=("A poison job is one that crashes its worker every time (a broken file, a bug). If we retry "
                   "it forever, it burns CPU and can kill the whole fleet one worker after another. The fix is a "
                   "dead letter queue (DLQ). Count the attempts in the job row. After 3-5 failures, move the job "
                   "to the DLQ and set the status to `failed`, so the user sees an honest error. A person later "
                   "reads the DLQ, fixes the bug or the data and moves the jobs back. A growing DLQ is an alarm "
                   "that something is broken.\n\n"
                   "Now the opposite problem: Black Friday, 10 times more jobs than usual. The queue grows to "
                   "millions and the wait grows to hours. Backpressure means slowing the intake when workers "
                   "cannot keep up: put a limit on the queue depth and answer \"system busy, try later\" instead "
                   "of promising what we cannot deliver. And autoscale workers by queue depth (not by CPU: when "
                   "CPU is high, the queue is already behind).",
                   "Ядовитая задача - это такая, которая роняет воркера каждый раз (битый файл, баг). Если "
                   "повторять её бесконечно, она жжёт процессор и может по очереди убить весь парк воркеров. "
                   "Решение - очередь мёртвых писем (DLQ). Считайте попытки в строке задачи. После 3-5 неудач "
                   "переносите задачу в DLQ и ставьте статус `failed`, чтобы пользователь увидел честную "
                   "ошибку. Позже человек читает DLQ, чинит баг или данные и возвращает задачи обратно. Растущая "
                   "DLQ - сигнал тревоги, что-то сломано.\n\n"
                   "Теперь обратная проблема: чёрная пятница, задач в 10 раз больше обычного. Очередь вырастает "
                   "до миллионов, а ожидание - до часов. Backpressure (обратное давление) - это замедление "
                   "приёма, когда воркеры не успевают: ограничьте глубину очереди и отвечайте \"система занята, "
                   "попробуйте позже\" вместо обещаний, которые мы не выполним. И автоскейлите воркеры по длине "
                   "очереди (не по процессору: когда процессор загружен, очередь уже отстала)."),
             points=[
                 ("Keep the DLQ alert: more than a few messages means a bug.",
                  "Держите алерт на DLQ: больше нескольких сообщений значит баг."),
                 ("Example rule: 500K jobs in the queue and 1,000 workers means a wait of about 500K x 10 min / "
                  "1,000 workers = 83 hours. Tell the user honestly or add workers.",
                  "Пример: 500 тыс. задач в очереди и 1 000 воркеров - это ожидание около 500 тыс. x 10 мин / "
                  "1 000 воркеров = 83 часа. Скажите это пользователю честно или добавьте воркеров."),
             ]),
        dict(title=("Short jobs and 5-hour jobs in one queue",
                    "Короткие задачи и 5-часовые задачи в одной очереди"),
             text=("Imagine a queue with 5-second thumbnails and a 5-hour movie. If every worker takes a movie, "
                   "nobody is left for the thumbnails. This is called head-of-line blocking: small jobs wait "
                   "behind big ones. The load on workers also becomes uneven, and autoscaling gets hard because "
                   "you cannot guess how long the work will take.\n\n"
                   "The simple fix is two queues. A fast queue (jobs under 1 minute) has many small workers. A "
                   "slow queue (hours) has a few big workers. The API picks the queue by the file length. If you "
                   "cannot know the length in advance, start in the fast queue and move the job to the slow one "
                   "when it passes a time limit.\n\n"
                   "A second tool is chunks: cut the 2-hour movie into 2-minute pieces, convert the pieces as "
                   "separate small jobs in parallel and glue the result at the end. For steps that depend on "
                   "each other (fetch, convert, publish) see the Multi-Step Processes rush.",
                   "Представьте очередь, где лежат 5-секундные превью и 5-часовой фильм. Если каждый воркер "
                   "возьмёт по фильму, на превью никого не останется. Это называется head-of-line blocking: "
                   "маленькие задачи ждут за большими. Нагрузка на воркеры тоже становится неравномерной, а "
                   "автоскейлинг усложняется, потому что длительность работы не угадать.\n\n"
                   "Простое решение - две очереди. Быстрая (задачи до 1 минуты) с множеством маленьких "
                   "воркеров. Медленная (часы) с несколькими большими воркерами. API выбирает очередь по длине "
                   "файла. Если длину заранее не узнать, начните в быстрой очереди и переведите задачу в "
                   "медленную, когда она превысит лимит времени.\n\n"
                   "Второй инструмент - части: порежьте двухчасовой фильм на куски по 2 минуты, конвертируйте "
                   "куски как отдельные маленькие задачи параллельно и склейте результат в конце. Про шаги, "
                   "которые зависят друг от друга (получить, конвертировать, опубликовать), см. rush "
                   "\"Многошаговые процессы\"."),
             points=[
                 ("Pick the queue by job size, scale each worker pool on its own queue depth.",
                  "Выбирайте очередь по размеру задачи, масштабируйте каждый пул воркеров по глубине своей "
                  "очереди."),
                 ("Trade-off: more queues to monitor, and the routing rule can be wrong.",
                  "Компромисс: больше очередей для мониторинга, а правило выбора очереди может ошибаться."),
             ]),
    ],
    hints=[
        ("A web server drops a request after about 30-60 seconds. What happens to a 10-minute conversion?",
         "Веб-сервер обрывает запрос через 30-60 секунд. Что будет с конвертацией на 10 минут?"),
        ("What can the API answer in milliseconds, and where does the real work happen?",
         "Что API может ответить за миллисекунды и где тогда выполняется настоящая работа?"),
        ("A worker takes a job and the machine dies. Who notices, and how does the job survive?",
         "Воркер взял задачу, и машина умерла. Кто это заметит и как задача выживет?"),
        ("One broken file crashes the worker every time you retry. How do you stop the loop?",
         "Один битый файл роняет воркера при каждом повторе. Как остановить этот цикл?"),
    ],
    rubric=[
        ("Junior: sees that a long request will time out and proposes returning at once and doing the work "
         "later, with some sort of queue.",
         "Начинающий: видит, что долгий запрос оборвётся по таймауту, и предлагает ответить сразу, а работу "
         "сделать позже, с какой-то очередью."),
        ("Mid-level: full flow (job row, queue, worker, status endpoint, notification), computes the number of "
         "workers, explains why web and workers scale separately.",
         "Middle: полный поток (строка задачи, очередь, воркер, запрос статуса, уведомление), считает число "
         "воркеров, объясняет, почему веб и воркеры масштабируются отдельно."),
        ("Senior: heartbeat or visibility timeout, retries with a DLQ, idempotency keys, backpressure, "
         "autoscaling by queue depth.",
         "Senior: heartbeat или visibility timeout, повторы с DLQ, ключи идемпотентности, backpressure, "
         "автоскейлинг по длине очереди."),
        ("Staff: separate fast and slow queues, chunking of huge jobs, an orchestrator for dependent steps, "
         "plus monitoring (queue depth, age of the oldest job, DLQ size).",
         "Staff: отдельные быстрая и медленная очереди, нарезка огромных задач, оркестратор для зависимых "
         "шагов, а также мониторинг (длина очереди, возраст старейшей задачи, размер DLQ)."),
    ],
    pitfalls=[
        ("Doing the heavy work inside the web request \"just for now\".",
         "Делать тяжёлую работу прямо в веб-запросе \"пока так\"."),
        ("Putting the whole video or job data in the queue message. Send only the job id and keep data in a "
         "table and blob storage.",
         "Класть в сообщение очереди само видео или все данные задачи. Отправляйте только id задачи, а данные "
         "держите в таблице и blob-хранилище."),
        ("Retrying forever with no DLQ, so one bad file stops the fleet.",
         "Повторять бесконечно без DLQ, из-за чего один плохой файл останавливает весь парк воркеров."),
        ("Scaling workers by CPU instead of by queue depth.",
         "Масштабировать воркеры по процессору, а не по длине очереди."),
    ],
    followups=[
        ("How would you show a progress bar (\"43% converted\") without hammering the database?",
         "Как показать прогресс (\"сконвертировано 43%\"), не заваливая базу запросами?"),
        ("The user wants to cancel a job that is already running. What do you do?",
         "Пользователь хочет отменить задачу, которая уже выполняется. Что вы сделаете?"),
        ("How would you give paying users priority over free users?",
         "Как дать платным пользователям приоритет над бесплатными?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Browser", "client"), "w": (1.5, 0, "Web server"),
                       "t": (3.0, 0, "Convert\n(10 min)", "worker")},
                      [("c", "w", "upload", "both"), ("w", "t", "waits...", "both")]),
             caption=("The weak design: the request must stay open for 10 minutes, but the connection is cut "
                      "after 30-60 seconds.",
                      "Слабый вариант: запрос должен висеть 10 минут, но соединение обрывается через "
                      "30-60 секунд."),
             after="question"),
        dict(svg=arch({"c": (0, 0.6, "Browser", "client"), "w": (1.3, 0.6, "Web server"),
                       "d": (2.6, 0, "Jobs table", "db"), "q": (2.6, 1.2, "Queue"),
                       "k": (3.9, 1.2, "Workers\n(pool)", "worker"), "s": (3.9, 0, "Blob storage", "blob")},
                      [("c", "w", "1. upload\n(202 + job id)", "both"), ("w", "d", "2. job row"),
                       ("w", "q", "3. job id"), ("q", "k", "4. take job"), ("k", "d", "5. status", "dash"),
                       ("k", "s", "6. result")]),
             caption=("The good design: the web server only accepts and enqueues. Workers do the slow part and "
                      "write the status and the result.",
                      "Хороший вариант: веб-сервер только принимает и ставит в очередь. Воркеры делают "
                      "медленную часть и пишут статус и результат."),
             after=2),
        dict(svg=sequence(["Queue", "Worker A", "Worker B"],
                          [(0, 1, "job j_81f2"), (1, 0, "heartbeat", "dash"), (1, 0, "heartbeat", "dash"),
                           (1, 1, "crash!"), (0, 0, "silence 30 s"), (0, 2, "job j_81f2 again"),
                           (2, 0, "done + ack", "dash")]),
             caption=("Worker A dies and its heartbeats stop. After the timeout the queue gives the same job to "
                      "worker B.",
                      "Воркер A падает, и его heartbeat прекращаются. После таймаута очередь отдаёт ту же задачу "
                      "воркеру B."),
             after="d1"),
        dict(svg=arch({"q": (0, 0, "Main queue"), "w": (1.5, 0, "Worker", "worker"),
                       "r": (1.5, 1.4, "Retry\n(attempts < 3)"), "x": (3.0, 1.4, "Dead letter\nqueue (DLQ)")},
                      [("q", "w", "take"), ("w", "r", "fails", "dash"), ("r", "q", "retry", "dash"),
                       ("r", "x", "3rd fail")], cw=150),
             caption=("A job that fails 3 times leaves the main queue and waits in the DLQ for a human, so it cannot block "
                      "healthy work.",
                      "Задача, упавшая 3 раза, уходит из основной очереди и ждёт человека в DLQ, поэтому не мешает "
                      "здоровой работе."),
             after="d2"),
        dict(svg=arch({"a": (0, 0.6, "API\n(picks queue)"), "f": (1.4, 0, "Fast queue\n< 1 min"),
                       "s": (1.4, 1.2, "Slow queue\nhours"), "fw": (2.9, 0, "50 small\nworkers", "worker"),
                       "sw": (2.9, 1.2, "10 big\nworkers", "worker")},
                      [("a", "f"), ("a", "s"), ("f", "fw"), ("s", "sw")], cw=140),
             caption=("Two queues by job size: thumbnails never wait behind a 5-hour movie.",
                      "Две очереди по размеру задач: превью никогда не ждут за пятичасовым фильмом."),
             after="d3"),
    ],
)
