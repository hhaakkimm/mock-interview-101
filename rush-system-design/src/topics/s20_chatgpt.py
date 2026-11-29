"""Design ChatGPT. Follows the shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def tbl(rows, widths, ch=26, size=12, marks=None):
    """Small grey-header table with custom column widths (first row and first column = header)."""
    marks = marks or {}
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, v in enumerate(row):
            hd = r == 0 or c == 0
            out.append(rect(x, y, widths[c], ch, marks.get((r, c), "g" if hd else "w")))
            out.append(text(x + widths[c] / 2, y + ch / 2, v, size, bold=hd))
            x += widths[c]
        y += ch
    return svg(sum(widths) + 4, len(rows) * ch + 4, *out)


G = dict(cw=146, bw=90, bh=52)

TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Streaming", "GPU scheduling", "Rate limiting", "Caching"],
    title=("Design ChatGPT", "Дизайн ChatGPT"),
    statement=(
        "Design a chat assistant like ChatGPT. A user types a prompt and the answer appears on the screen word by "
        "word while a large language model (LLM) writes it. Chats are saved, so the user can come back later, open "
        "an old chat and continue it.\n\n"
        "Treat the LLM as a black box: you do not train it or change its insides. You design the system around it. "
        "The hard parts are streaming the answer fast, sharing a small number of expensive GPUs fairly, and "
        "keeping the cost under control as chats grow. Text only.",
        "Спроектируйте чат-ассистента вроде ChatGPT. Пользователь вводит запрос, и ответ появляется на экране "
        "слово за словом, пока его пишет большая языковая модель (LLM). Чаты сохраняются, поэтому пользователь "
        "может вернуться позже, открыть старый чат и продолжить его.\n\n"
        "Считайте LLM чёрным ящиком: вы её не обучаете и не меняете её внутренности. Вы проектируете систему "
        "вокруг неё. Сложные места: быстро стримить ответ, честно делить небольшое число дорогих GPU и держать "
        "стоимость под контролем, пока чаты растут. Только текст.",
    ),
    examples="""\
Scale / Масштаб:
  200M daily active users / 200 млн активных пользователей в день
  ~20K prompts per second at peak / ~20 тыс. запросов в секунду в пике
  ~120K streams at the same moment / ~120 тыс. одновременных потоков
  first token < 500 ms / первый токен < 500 мс""",
    clarify=[
        ("Do we train or run the model ourselves? No. We call it as a black box that takes a prompt and returns "
         "tokens (small pieces of text, about 3/4 of a word each).",
         "Мы сами обучаем или запускаем модель? Нет. Мы вызываем её как чёрный ящик: на вход промпт, на выходе "
         "токены (маленькие кусочки текста, примерно 3/4 слова)."),
        ("What matters most for speed? The time to the first token (TTFT), not the total time. A blank screen for a "
         "few seconds feels broken.",
         "Что важнее всего для скорости? Время до первого токена (TTFT), а не общее время. Пустой экран в течение "
         "нескольких секунд выглядит как поломка."),
        ("Are GPUs unlimited? No. They are scarce and very expensive, so the system must decide who gets compute "
         "and when. Users come in tiers: free, Plus, Pro.",
         "GPU безграничны? Нет. Их мало, и они очень дорогие, поэтому система решает, кому и когда дать "
         "вычисления. Пользователи делятся на тарифы: free, Plus, Pro."),
    ],
    requirements=dict(
        functional=[
            ("Send a prompt in a chat and receive an AI-generated answer.",
             "Отправить запрос в чате и получить ответ от ИИ."),
            ("View past chats and resume one, with the earlier messages used as context.",
             "Просматривать прошлые чаты и продолжать их, при этом прежние сообщения служат контекстом."),
        ],
        nonfunctional=[
            ("Low time to first token: under about 500 ms.", "Малое время до первого токена: меньше примерно 500 мс."),
            ("Fault tolerance: if a connection drops or a server dies, the stream continues without losing tokens.",
             "Отказоустойчивость: если соединение оборвалось или сервер упал, поток продолжается без потери "
             "токенов."),
            ("Availability over strong consistency for chat state (about 99.9%).",
             "Доступность важнее строгой консистентности состояния чатов (около 99,9%)."),
            ("Scale under limited GPUs, with fair sharing between free and paid users.",
             "Масштабирование при ограниченных GPU и честное распределение между бесплатными и платными "
             "пользователями."),
        ],
        estimates=[
            ("Prompts: 200M users x about 5 prompts = 1B per day, about 11,600 per second on average. Peak is about "
             "2x, so plan for roughly 20K per second.",
             "Запросы: 200 млн пользователей x около 5 запросов = 1 млрд в день, в среднем около 11 600 в секунду. "
             "Пик примерно в 2 раза выше, закладываем порядка 20 тыс. в секунду."),
            ("Streams: an answer takes about 6 seconds, so 20K per second x 6 s = about 120K answers streaming at "
             "the same moment.",
             "Потоки: ответ генерируется около 6 секунд, поэтому 20 тыс. в секунду x 6 с = около 120 тыс. "
             "ответов, идущих одновременно."),
            ("GPUs: a big model is split across the 8 GPUs of one server. If one server handles about 32 streams at "
             "once, we need 120K / 32 = 3,750 servers, about 30,000 GPUs. GPU time is the main cost.",
             "GPU: большая модель делится между 8 GPU одного сервера. Если один сервер обслуживает около 32 "
             "потоков сразу, нужно 120 тыс. / 32 = 3 750 серверов, около 30 000 GPU. Время GPU - главная "
             "статья расходов."),
            ("Context: a chat of 50 turns x about 500 tokens = 25K tokens. If we resend all of it every turn, input "
             "cost grows with the chat.",
             "Контекст: чат из 50 реплик x около 500 токенов = 25 тыс. токенов. Если отправлять всё каждый раз, "
             "стоимость входа растёт вместе с чатом."),
        ],
    ),
    api=dict(
        text=("Sending a prompt only creates a run (one attempt to generate an answer) and returns its id at once. "
              "The tokens come on a separate stream, which the browser reads with a GET. The user id is never in "
              "the request: it comes from the session token.",
              "Отправка запроса только создаёт run (одну попытку сгенерировать ответ) и сразу возвращает его id. "
              "Токены приходят по отдельному потоку, который браузер читает через GET. Идентификатор "
              "пользователя в запросе не передаётся: он берётся из токена сессии."),
        code="""\
POST /chats                         -> { chat_id }
GET  /chats?cursor=&limit=          -> Chat[]          // sidebar
GET  /chats/{chat_id}/messages?cursor=&limit=  -> Message[]

POST /chats/{chat_id}/messages      { "content": "Hello" }
-> { "run_id": "r_42" }             // returns immediately

GET  /runs/{run_id}/stream          // Server-Sent Events, one event per token
     Last-Event-ID: <id>            // sent by the browser on reconnect
POST /runs/{run_id}/cancel          // user pressed Stop""",
    ),
    data_model=dict(
        text=("Plain rows in one database (Postgres is a fine default). The `runs` table is the new idea: a run has "
              "its own life (queued, streaming, done, failed, cancelled), so it is not the same thing as a message.",
              "Обычные строки в одной базе (Postgres - хороший выбор по умолчанию). Новая идея - таблица `runs`: у "
              "run своя жизнь (в очереди, идёт, готов, ошибка, отменён), поэтому это не то же самое, что "
              "сообщение."),
        code="""\
users     user_id PK, tier (free | plus | pro)
chats     chat_id PK, user_id, title, updated_at
messages  message_id PK, chat_id, role (user | assistant), content, token_count, created_at
runs      run_id PK, chat_id, message_id, status, model, input_tokens, output_tokens

Redis (temporary):  stream "run:{run_id}"  -> token deltas
                    token bucket per user  -> usage budget""",
    ),
    solutions=[
        dict(name=("Weak: one synchronous call, full history every time",
                   "Слабо: один синхронный вызов, вся история каждый раз"),
             text=("The browser sends the prompt to a stateless Chat Service. The service saves the message, builds "
                   "the prompt from the whole chat history and calls the GPU workers (the machines that run the "
                   "LLM). It waits for the full answer, saves it and returns it.\n\n"
                   "It is correct and simple, and the split into a cheap Chat Service and expensive GPU workers is "
                   "already right: we scale them independently. But it breaks on the requirements.",
                   "Браузер отправляет запрос в сервис чатов без состояния. Сервис сохраняет сообщение, собирает "
                   "промпт из всей истории чата и вызывает GPU-воркеры (машины, на которых работает LLM). Он ждёт "
                   "полного ответа, сохраняет его и возвращает.\n\n"
                   "Это просто и правильно, и разделение на дешёвый сервис чатов и дорогие GPU-воркеры уже верное: "
                   "их можно масштабировать отдельно. Но требования такой вариант не выдерживает."),
             points=[
                 ("A long answer takes up to 30 seconds, so the user stares at a blank screen. TTFT is terrible.",
                  "Длинный ответ идёт до 30 секунд, и пользователь смотрит на пустой экран. TTFT ужасное."),
                 ("Nobody decides which requests to accept when all GPUs are busy: no queue, no limits.",
                  "Никто не решает, какие запросы принимать, когда все GPU заняты: нет ни очереди, ни лимитов."),
                 ("Resending the full history grows the cost every turn and fails once the chat exceeds the model's "
                  "context window (the maximum text it can read at once).",
                  "Повторная отправка всей истории с каждой репликой удорожает запрос и ломается, когда чат "
                  "превышает контекстное окно модели (максимум текста, который она читает за раз)."),
             ]),
        dict(name=("Good: runs, SSE streaming and a Redis Stream between workers and servers",
                   "Хорошо: runs, стриминг по SSE и Redis Stream между воркерами и серверами"),
             text=("Split sending from reading. `POST .../messages` creates a run and returns the `run_id`. The "
                   "browser opens `GET /runs/{id}/stream` over SSE (Server-Sent Events: one normal HTTP response "
                   "that the server keeps open and writes events into).\n\n"
                   "The GPU worker does not talk to one fixed Chat Service instance. It appends every token to a "
                   "Redis Stream named after the `run_id` (an append-only log where each entry has an id). Any Chat "
                   "Service instance can read that stream and forward the entries to the browser. When the answer "
                   "is finished, the worker saves the full message to the database.",
                   "Разделяем отправку и чтение. `POST .../messages` создаёт run и возвращает `run_id`. Браузер "
                   "открывает `GET /runs/{id}/stream` по SSE (Server-Sent Events: обычный HTTP-ответ, который "
                   "сервер держит открытым и дописывает в него события).\n\n"
                   "GPU-воркер не привязан к одному экземпляру сервиса чатов. Он добавляет каждый токен в Redis "
                   "Stream с именем `run_id` (журнал, куда можно только дописывать, у каждой записи свой id). Любой "
                   "экземпляр сервиса чатов может читать этот поток и пересылать записи в браузер. Когда ответ "
                   "готов, воркер сохраняет полное сообщение в базу."),
             points=[
                 ("The first token appears as soon as the model makes it: no polling delay, smooth typing.",
                  "Первый токен появляется, как только модель его сделала: нет задержки опроса, текст "
                  "печатается плавно."),
                 ("If the connection drops, the browser reconnects with `Last-Event-ID` to any instance, which "
                  "replays the missed entries. No hole in the answer.",
                  "Если соединение оборвалось, браузер переподключается с `Last-Event-ID` к любому экземпляру, и "
                  "тот повторяет пропущенные записи. Дыр в ответе нет."),
             ]),
        dict(name=("Strong: queue, continuous batching, per-user token budgets, smarter context",
                   "Сильно: очередь, continuous batching, токенные бюджеты пользователей, умный контекст"),
             text=("Put a bounded, tier-aware request queue between Chat Service and GPU workers. Workers pull work "
                   "when they have room and run many requests together as one batch (continuous batching). When "
                   "the queue is too long, new requests get a fast \"we are busy, try again\" (backpressure).\n\n"
                   "Before a request enters the queue, a limiter checks the user's token budget, which depends on "
                   "the tier. Paid requests are pulled before free ones. To keep cost under control as chats grow, "
                   "cache the model's work for the repeated start of the prompt (prefix caching) and replace old "
                   "turns with a short summary.",
                   "Между сервисом чатов и GPU-воркерами ставим ограниченную очередь запросов с учётом тарифа. "
                   "Воркеры забирают работу, когда есть место, и выполняют много запросов вместе как один батч "
                   "(continuous batching). Если очередь слишком длинная, новые запросы сразу получают \"мы заняты, "
                   "попробуйте позже\" (backpressure).\n\n"
                   "Перед очередью лимитер проверяет токенный бюджет пользователя, который зависит от тарифа. "
                   "Платные запросы достаются раньше бесплатных. Чтобы стоимость не росла вместе с чатом, "
                   "кэшируем работу модели над повторяющимся началом промпта (prefix caching) и заменяем старые "
                   "реплики короткой сводкой."),
             points=[
                 ("The GPUs stay busy, load spikes become a short wait instead of errors, and one user cannot "
                  "starve the others.",
                  "GPU загружены, всплески нагрузки превращаются в короткое ожидание, а не в ошибки, и один "
                  "пользователь не может задавить остальных."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we stream tokens, and keep the stream alive?",
                    "Как стримить токены и не потерять поток?"),
             text=("Polling: the browser asks \"any new tokens?\" every 300 ms. It adds up to 300 ms of dead time "
                   "before the first token, the text arrives in lumps, and 120K streams make 120K / 0.3 s = 400K "
                   "mostly empty requests per second. Bad.\n\n"
                   "WebSocket works, but it is two-way and only the server talks here. SSE is made for this: plain "
                   "HTTP, and the browser reconnects by itself. Use SSE.\n\n"
                   "The next trap: the instance holding the browser connection is routinely replaced (deploys, "
                   "crashes). Redis Pub/Sub does not help, since it keeps nothing: tokens sent while nobody "
                   "listens are lost. A Redis Stream keeps entries, so a new instance reads from the last id the "
                   "browser saw and replays the gap, then goes live. Send small deltas (one new token), not the "
                   "whole text so far, and cap each stream with `MAXLEN` and a TTL. The database holds the final "
                   "message.",
                   "Опрос: браузер каждые 300 мс спрашивает \"есть новые токены?\". Это до 300 мс мёртвого времени "
                   "до первого токена, текст приходит кусками, а 120 тыс. потоков дают 120 тыс. / 0,3 с = 400 тыс. "
                   "почти пустых запросов в секунду. Плохо.\n\n"
                   "WebSocket работает, но он двусторонний, а у нас говорит только сервер. SSE создан именно для "
                   "этого: обычный HTTP, а браузер переподключается сам. Берём SSE.\n\n"
                   "Следующая ловушка: экземпляр, который держит соединение с браузером, регулярно заменяется "
                   "(деплои, падения). Redis Pub/Sub не помогает, он ничего не хранит: токены, отправленные, пока "
                   "никто не слушал, теряются. Redis Stream хранит записи, поэтому новый экземпляр читает с "
                   "последнего id, который видел браузер, повторяет пропущенное и дальше идёт вживую. Отправляйте "
                   "маленькие дельты (один новый токен), а не весь текст целиком, и ограничьте каждый поток через "
                   "`MAXLEN` и TTL. Итоговое сообщение хранится в базе."),
             points=[
                 ("Closing the tab is not a cancel. The run keeps going, and the user can reconnect or reload the "
                  "final message later.",
                  "Закрытие вкладки - это не отмена. Run продолжается, и пользователь может переподключиться или "
                  "позже загрузить готовое сообщение."),
                 ("Stop is an explicit `POST /runs/{id}/cancel`. The worker sees it between tokens and frees the "
                  "GPU slot at once.",
                  "Стоп - это явный `POST /runs/{id}/cancel`. Воркер видит его между токенами и сразу освобождает "
                  "место на GPU."),
             ]),
        dict(title=("How do we schedule requests on scarce GPUs?",
                    "Как распределять запросы по дефицитным GPU?"),
             text=("First, a queue between the Chat Service and the workers. Prompts arrive in bursts (up to 20K per "
                   "second), but the workers can only do so much. The queue turns a burst into a short wait. "
                   "Workers pull from it only when they have room.\n\n"
                   "A queue alone leaves two problems. It can grow forever, and the GPU is used badly. Producing a "
                   "token means moving all the model weights through the chip, and that is the slow part. Doing "
                   "this for one request gives one token. Doing it for 32 requests together gives 32 tokens for "
                   "almost the same cost. So each worker runs a batch. In continuous batching, when one request "
                   "finishes, its slot is given to a waiting request right away, so the batch stays full.\n\n"
                   "For the first problem add backpressure: a limit on the queue depth. Above it, reject or "
                   "delay new requests with a fast message instead of an endless spinner.",
                   "Сначала очередь между сервисом чатов и воркерами. Запросы приходят пачками (до 20 тыс. в "
                   "секунду), а воркеры могут обработать лишь ограниченное число. Очередь превращает всплеск в "
                   "короткое ожидание. Воркеры берут из неё работу, только когда есть место.\n\n"
                   "Одной очереди мало: остаются две проблемы. Она может расти бесконечно, и GPU используется "
                   "плохо. Чтобы получить токен, нужно прогнать через чип все веса модели, и это самая медленная "
                   "часть. Для одного запроса это даёт один токен. Для 32 запросов сразу - 32 токена почти за ту "
                   "же цену. Поэтому каждый воркер выполняет батч. В continuous batching, когда один запрос "
                   "завершился, его место сразу отдаётся ожидающему запросу, и батч остаётся полным.\n\n"
                   "Для первой проблемы добавьте backpressure: ограничение глубины очереди. Выше него новые "
                   "запросы отклоняются или откладываются быстрым сообщением, а не бесконечным спиннером."),
             points=[
             ]),
        dict(title=("How do we keep heavy users from taking all the GPUs, and give paid tiers a better deal?",
                    "Как не дать тяжёлым пользователям занять все GPU и как дать платным тарифам больше?"),
             text=("One global rate limit (requests per minute for everyone) fails: one noisy user uses the whole "
                   "budget and everyone else gets `429` errors.\n\n"
                   "Step 1: key the limiter by `user_id`: each user has their own bucket in Redis, so one flood cannot "
                   "drain the others.\n\n"
                   "Step 2: count tokens, not requests. A 30K-token prompt costs far more GPU than a one-liner. "
                   "Use a token bucket per user, refilled at a rate set by the tier. Check it in the Chat Service "
                   "(only it knows the prompt size). On admission subtract the input tokens and reserve the "
                   "maximum output, and give back the unused part when the run ends.\n\n"
                   "Step 3: tiers in the queue. Paid requests are pulled first, but keep a floor of capacity for "
                   "free users so they are not starved.",
                   "Один общий лимит (запросов в минуту на всех) не работает: один шумный пользователь тратит весь "
                   "бюджет, и остальные получают ошибки `429`.\n\n"
                   "Шаг 1: ключ лимитера - `user_id`: у каждого пользователя своя корзина в Redis, и один поток "
                   "запросов не опустошит чужие.\n\n"
                   "Шаг 2: считаем токены, а не запросы. Промпт в 30 тыс. токенов стоит намного больше GPU, чем "
                   "короткая фраза. Берём token bucket на пользователя, он пополняется со скоростью, которую "
                   "задаёт тариф. Проверяем его в сервисе чатов (только он знает размер промпта). При приёме "
                   "вычитаем входные токены и резервируем максимум выходных, а когда run закончился, "
                   "неиспользованное возвращаем.\n\n"
                   "Шаг 3: тарифы в очереди. Платные запросы берутся первыми, но для бесплатных оставляем "
                   "гарантированную долю мощности, чтобы они не голодали."),
             points=[
             ]),
        dict(title=("How do we control cost as chats get long?",
                    "Как держать стоимость под контролем, когда чаты становятся длинными?"),
             text=("Resending 25K tokens every turn costs more and more, and past the context window it does not "
                   "fit. Keeping only the last N turns bounds the cost, but the assistant suddenly forgets the "
                   "start of the chat.\n\n"
                   "Better, in two parts. Prefix caching: the start of the prompt (system text and old turns) is "
                   "the same every turn, so the server keeps its internal state for it (the KV cache) and "
                   "processes only the new message. This lowers cost and TTFT. Route a chat to the worker that "
                   "already has its prefix warm. Rolling summary: keep the last few turns word for word and "
                   "replace older turns with a short summary updated in the background. Update it rarely, or "
                   "you invalidate the prefix cache.",
                   "Если отправлять 25 тыс. токенов на каждой реплике, цена растёт, а за пределами контекстного "
                   "окна запрос не помещается. Если хранить только последние N реплик, стоимость ограничена, но "
                   "ассистент вдруг забывает начало чата.\n\n"
                   "Лучше из двух частей. Prefix caching: начало промпта (системный текст и старые реплики) "
                   "одинаково на каждой реплике, поэтому сервер хранит своё внутреннее состояние для него "
                   "(KV-кэш) и обрабатывает только новое сообщение. Это снижает стоимость и TTFT. Направляйте чат "
                   "на воркер, где его префикс уже прогрет. Скользящая сводка: последние несколько реплик храним "
                   "дословно, а старые заменяем короткой сводкой, которая обновляется в фоне. Обновляйте её "
                   "редко, иначе сломаете кэш префикса."),
             ),
    ],
    hints=[
        ("A long answer takes 30 seconds. What does the user see, and how can you change that?",
         "Длинный ответ идёт 30 секунд. Что видит пользователь и как это изменить?"),
        ("Only the server sends data while the answer is generated. Is a two-way channel really needed?",
         "Пока генерируется ответ, данные шлёт только сервер. Нужен ли двусторонний канал?"),
        ("The server holding the connection restarts in the middle of an answer. Where could the tokens wait so a "
         "new server can continue?",
         "Сервер, который держит соединение, перезапустился посреди ответа. Где могут ждать токены, чтобы новый "
         "сервер продолжил?"),
        ("GPUs are scarce: how can one GPU serve many requests at once, and who should be refused when it is full?",
         "GPU дефицитны: как одной GPU обслуживать много запросов сразу и кому отказывать, когда она полна?"),
    ],
    rubric=[
        ("Junior: clean API and tables (chats, messages), a working synchronous design, saves history and resends "
         "it.",
         "Начинающий: чистый API и таблицы (чаты, сообщения), рабочий синхронный дизайн, сохраняет историю и "
         "отправляет её заново."),
        ("Mid-level: sees that 30 s of blank screen is unacceptable, picks SSE or WebSocket, and puts a queue "
         "before the GPU workers.",
         "Middle: видит, что 30 секунд пустого экрана недопустимы, выбирает SSE или WebSocket и ставит очередь "
         "перед GPU-воркерами."),
        ("Senior: explains SSE over WebSocket, a replayable stream for reconnects, continuous batching, "
         "backpressure, and summarization for long chats.",
         "Senior: объясняет выбор SSE вместо WebSocket, повторяемый поток для переподключений, continuous "
         "batching, backpressure и сводки для длинных чатов."),
        ("Staff: brings the GPU economics (about 30,000 GPUs) unprompted, separates per-user fairness from tier "
         "priority, and knows prefix caching and speculative decoding.",
         "Staff: сам приводит экономику GPU (около 30 000 GPU), разделяет справедливость между пользователями и "
         "приоритет тарифов, знает prefix caching и speculative decoding."),
    ],
    pitfalls=[
        ("Waiting for the full answer before sending anything, or polling for tokens.",
         "Ждать полного ответа, прежде чем что-то отправить, или опрашивать сервер за токенами."),
        ("Using Pub/Sub for the token stream and losing tokens when a server restarts.",
         "Использовать Pub/Sub для потока токенов и терять токены при перезапуске сервера."),
        ("Limiting by request count only. One 30K-token prompt can cost more than a hundred short ones.",
         "Ограничивать только по числу запросов. Один промпт в 30 тыс. токенов может стоить дороже ста коротких."),
    ],
    followups=[
        ("How would you add content moderation when some tokens are already streamed to the user?",
         "Как добавить модерацию, если часть токенов уже отправлена пользователю?"),
        ("How would you route simple prompts to a smaller, cheaper model?",
         "Как направлять простые запросы на меньшую и более дешёвую модель?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Browser", "client"), "g": (1, 0, "API gateway"),
                       "s": (2, 0, "Chat service\n(stateless)"), "w": (3, 0, "GPU workers\n(LLM)", "worker"),
                       "d": (2, 1, "Postgres", "db")},
                      [("c", "g"), ("g", "s"), ("s", "w", "wait 30 s", "both"), ("s", "d", "history", "both")], **G),
             caption=("The naive design: the Chat service waits for the whole answer from the GPU workers, so the user "
                      "sees nothing for up to 30 seconds.",
                      "Наивный дизайн: сервис чатов ждёт весь ответ от GPU-воркеров, поэтому пользователь до 30 "
                      "секунд ничего не видит."),
             after=1),
        dict(svg=arch({"c": (0, 0, "Browser", "client"), "s": (1, 0, "Chat service\n(any copy)"),
                       "w": (3, 0, "GPU workers", "worker"), "r": (2, 1, "Redis Stream\nper run_id", "cache"),
                       "d": (1, 1, "Postgres", "db")},
                      [("s", "c", "SSE", "dash"), ("s", "w", "prompt + run_id"), ("w", "r", "XADD token"),
                       ("r", "s", "XREAD", "dash"), ("s", "d")], **G),
             caption=("Streaming: workers append tokens to a Redis Stream, and any Chat service copy reads it and "
                      "forwards the tokens to the browser over SSE.",
                      "Стриминг: воркеры дописывают токены в Redis Stream, а любая копия сервиса чатов читает его и "
                      "пересылает токены в браузер по SSE."),
             after=2),
        dict(svg=arch({"c": (0, 0, "Browser", "client"), "s": (1, 0, "Chat service"),
                       "q": (2, 0, "Tier-aware\nqueue", "cache"), "w": (3, 0, "GPU workers\n(batching)", "worker"),
                       "b": (1, 1, "Token buckets\n(Redis)", "cache"), "r": (3, 1, "Redis Stream", "cache")},
                      [("c", "s"), ("s", "b", "budget?", "both"), ("s", "q", "enqueue"), ("q", "w", "pull"),
                       ("w", "r", "tokens")], **G),
             caption=("The strong design: a budget check, a bounded tier-aware queue, and GPU workers that pull work "
                      "and run it in batches.",
                      "Сильный дизайн: проверка бюджета, ограниченная очередь с учётом тарифа и GPU-воркеры, которые "
                      "забирают работу и выполняют её батчами."),
             after=3),
        dict(svg=sequence(["Browser", "Chat svc A", "Chat svc B", "Redis Stream"],
                          [(0, 1, "open SSE"), (1, 3, "XREAD from start"), (3, 1, "tokens 1-5", "dash"),
                           (1, 0, "events 1-5", "dash"), (1, 1, "A is redeployed"),
                           (0, 2, "reconnect, Last-Event-ID 5"), (2, 3, "XREAD after 5"),
                           (3, 2, "tokens 6-9", "dash"), (2, 0, "events 6-9", "dash")]),
             caption=("A reconnect lands on another instance. It resumes from the last id the browser saw, so tokens "
                      "6-9 arrive with no hole.",
                      "Переподключение попадает на другой экземпляр. Он продолжает с последнего id, который видел "
                      "браузер, поэтому токены 6-9 приходят без пропусков."),
             after="d1"),
        dict(svg=tbl([("", "Slot 1", "Slot 2", "Slot 3", "Slot 4"),
                      ("Pass 1", "A: tok 42", "B: tok 17", "C: tok 91", "D: tok 8"),
                      ("Pass 2", "A: tok 43", "B: tok 18", "C: done", "D: tok 9"),
                      ("Pass 3", "A: tok 44", "B: tok 19", "E: tok 1", "D: tok 10")],
                     [64, 84, 84, 84, 84], marks={(2, 3): "k", (3, 3): "g"}),
             caption=("Continuous batching: each pass makes one token for every request in the batch. When C finishes, "
                      "the waiting request E takes its slot in the next pass.",
                      "Continuous batching: каждый проход делает по одному токену для каждого запроса батча. Когда C "
                      "завершился, ожидающий запрос E занимает его место на следующем проходе."),
             after="d2"),
    ],
)
