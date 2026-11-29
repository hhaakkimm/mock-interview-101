"""Design a notification platform: durable queue, priority isolation, idempotent dedup."""
from figs import *
from sdfigs import *

BIG = dict(cw=170, bw=104, bh=52, rh=92)

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Notification platform", "Message queues", "Priority isolation", "Idempotency"],
    title=("Design a Notification System", "Система уведомлений"),
    statement=(
        "Design an internal notification platform. Other teams in the company call it to send messages to users "
        "by push, email or SMS. For example the login service sends a one-time password (OTP), and the marketing "
        "team sends a promo to a million users at 9 am.\n\n"
        "A message can go now or later. A campaign is one message sent to a whole group of users. Users can turn "
        "channels off and set quiet hours. We do not own the last mile: Apple and Google push services, an SMS "
        "provider such as Twilio, and an email provider deliver the message. Our system is the router and the "
        "bookkeeper.",
        "Спроектируйте внутреннюю платформу уведомлений. Другие команды компании обращаются к ней, чтобы отправить "
        "пользователям сообщения через push, почту или SMS. Например, сервис входа шлёт одноразовый код (OTP), а "
        "маркетинг в 9 утра шлёт промо миллиону пользователей.\n\n"
        "Сообщение может уйти сейчас или позже. Кампания - это одно сообщение для целой группы пользователей. "
        "Пользователи могут отключать каналы и задавать тихие часы. Последнюю милю мы не держим: доставляют "
        "push-сервисы Apple и Google, SMS-провайдер вроде Twilio и почтовый провайдер. Наша система - "
        "маршрутизатор и бухгалтер.",
    ),
    examples="""\
Scale / Масштаб:
  10M notifications per day (~100/s average) / 10 млн уведомлений в день (~100/с в среднем)
  surges of 5,000 per second / всплески по 5 000 в секунду
  OTP and security alerts delivered within 5 s / OTP и алерты безопасности доставляются за 5 с
  at-least-once with best-effort dedup / минимум один раз, дедупликация по возможности""",
    clarify=[
        ("Which channels? Push, email and SMS. Templates, analytics and in-app feeds are out of scope.",
         "Какие каналы? Push, почта и SMS. Шаблоны, аналитика и ленты внутри приложения за рамками задачи."),
        ("Which is worse, a duplicate or a lost message? A lost one. We accept a rare duplicate.",
         "Что хуже: дубль или потерянное сообщение? Потерянное. Редкий дубль допустим."),
        ("Are all messages equally urgent? No. High priority (OTP, fraud alerts) must arrive within 5 seconds even "
         "during a promo blast. Standard messages (promos, digests) can wait minutes.",
         "Все ли сообщения одинаково срочные? Нет. Высокий приоритет (OTP, алерты о мошенничестве) должен "
         "приходить за 5 секунд даже во время промо-рассылки. Обычные (промо, дайджесты) могут ждать минуты."),
        ("Who are the callers? Internal services with API keys, not end users.",
         "Кто вызывающие? Внутренние сервисы с API-ключами, а не конечные пользователи."),
    ],
    requirements=dict(
        functional=[
            ("Send a notification to one user by push, email or SMS, now or at a scheduled time.",
             "Отправить уведомление одному пользователю через push, почту или SMS, сейчас или в назначенное время."),
            ("Send a campaign: the same message to a segment of users, now or scheduled.",
             "Отправить кампанию: одно сообщение сегменту пользователей, сейчас или по расписанию."),
            ("Users set preferences: channel opt-outs and quiet hours.",
             "Пользователи задают настройки: отключение каналов и тихие часы."),
        ],
        nonfunctional=[
            ("At-least-once delivery with best-effort deduplication.",
             "Доставка минимум один раз с дедупликацией по возможности."),
            ("Handle surges of about 5,000 notifications per second.",
             "Выдерживать всплески около 5 000 уведомлений в секунду."),
            ("High priority notifications arrive within 5 seconds of acceptance, even during a surge.",
             "Уведомления высокого приоритета доходят за 5 секунд после приёма, даже во время всплеска."),
        ],
        estimates=[
            ("Average: 10M per day / 100,000 s = about 100 per second. Almost nothing.",
             "В среднем: 10 млн в день / 100 000 с = около 100 в секунду. Почти ничего."),
            ("Surge: a campaign of 1M messages in 5 minutes = 1,000,000 / 300 = over 3,300 per second for one "
             "campaign. So we design for 5,000 per second, 50 times the average.",
             "Всплеск: кампания в 1 млн сообщений за 5 минут = 1 000 000 / 300 = больше 3 300 в секунду для "
             "одной кампании. Поэтому проектируем под 5 000 в секунду, в 50 раз выше среднего."),
            ("The problem in numbers: 1M promo messages are queued, providers allow 5,000 per second, so the queue "
             "drains in 1,000,000 / 5,000 = 200 seconds. An OTP behind them waits 200 s instead of 5 s.",
             "Проблема в цифрах: в очереди 1 млн промо-сообщений, провайдеры пускают 5 000 в секунду, значит "
             "очередь опустеет за 1 000 000 / 5 000 = 200 секунд. OTP за ними ждёт 200 с вместо 5 с."),
        ],
    ),
    api=dict(
        text=("Single sends and campaigns are different resources, so they get different endpoints. Both return "
              "`202 Accepted` once the message is safely stored: sending happens later, so there is no delivery "
              "result yet. Callers pass an idempotency key (a unique id for this request, explained below). "
              "`userId` is in the path of the preferences call because the caller is an internal service acting on "
              "behalf of a user.",
              "Одиночные отправки и кампании - разные ресурсы, поэтому у них разные запросы. Оба возвращают `202 "
              "Accepted`, когда сообщение надёжно сохранено: отправка происходит позже, результата доставки ещё "
              "нет. Вызывающий передаёт ключ идемпотентности (уникальный id этого запроса, объясним ниже). `userId` "
              "стоит в пути запроса настроек, потому что вызывающий - внутренний сервис, действующий от имени "
              "пользователя."),
        code="""\
POST /notifications   -> 202 { "id": "n1" }
{ "idempotency_key": "otp-8412", "userId": "u1", "channel": "sms",     // push | email | sms
  "priority": "high",                                                   // high | standard
  "content": { "title": "Code", "body": "Your code is 123456" },
  "scheduledAt": null }                                                 // optional

GET /notifications/{id}   -> { "id": "n1", "status": "SENT", "updatedAt": ... }

POST /campaigns       -> 202 { "id": "c1" }
{ "idempotency_key": "promo-2026-09", "segmentId": "canada", "channel": "email",
  "priority": "standard", "templateId": "t7", "scheduledAt": "2026-09-01T09:00:00Z" }

PUT /users/{userId}/preferences
{ "optOuts": ["sms"], "quietHours": { "start": "22:00", "end": "08:00", "tz": "Europe/Berlin" } }""",
    ),
    data_model=dict(
        text=("A notification is like an instance, a campaign is like its class: one campaign produces many "
              "notifications. The same split exists between a recurring job and its runs. Statuses tell the full "
              "story, including messages we chose not to send (SUPPRESSED), so that on-call engineers can answer "
              "\"why did this user not get it?\".",
              "Уведомление - как экземпляр, кампания - как класс: одна кампания порождает много уведомлений. Такое "
              "же разделение есть между повторяющейся задачей и её запусками. Статусы рассказывают всю историю, "
              "включая сообщения, которые мы решили не отправлять (SUPPRESSED), чтобы дежурный мог ответить "
              "\"почему этот пользователь не получил?\"."),
        code="""\
notifications  id PK (derived from idempotency key), user_id, channel, priority, content,
               status (SCHEDULED | SENT | FAILED | SUPPRESSED), reason, scheduled_at, updated_at
campaigns      id PK, segment_id, channel, priority, template_id, scheduled_at, status
users          user_id PK, email, phone, quiet_hours, opt_outs[]
devices        user_id, platform (ios | android), push_token""",
    ),
    solutions=[
        dict(name=("Weak: call the provider inside the request",
                   "Слабо: вызывать провайдера прямо внутри запроса"),
             text=("The Notification service receives the request, writes a PENDING row, calls the email or SMS "
                   "provider, updates the row to SENT or FAILED, and only then answers. Scheduled sends are a cron "
                   "job that scans the table every minute. A campaign is a loop in the cron job that sends to "
                   "every user in the segment.\n\n"
                   "It is simple and works in a demo.",
                   "Сервис уведомлений получает запрос, пишет строку PENDING, вызывает почтового или SMS-провайдера, "
                   "обновляет строку до SENT или FAILED и только потом отвечает. Отложенные отправки - это cron-"
                   "задача, сканирующая таблицу раз в минуту. Кампания - цикл в cron-задаче, который шлёт каждому "
                   "пользователю сегмента.\n\n"
                   "Просто и работает в демо."),
             points=[
                 ("If the provider is slow, callers wait. The login service times out because our SMS provider is "
                  "sick.",
                  "Если провайдер тормозит, вызывающие ждут. Сервис входа получает таймаут, потому что нашему "
                  "SMS-провайдеру плохо."),
                 ("A crash after writing the row but before calling the provider loses the message forever.",
                  "Сбой после записи строки, но до вызова провайдера теряет сообщение навсегда."),
                 ("A 1M-user campaign runs as one loop on one machine. If it dies halfway, nobody knows where it "
                  "stopped, and the promo sits in front of every OTP.",
                  "Кампания на 1 млн пользователей - один цикл на одной машине. Если он умер на середине, никто не "
                  "знает, где он остановился, а промо стоит перед каждым OTP."),
             ]),
        dict(name=("Good: durable queue between accept and delivery",
                   "Хорошо: надёжная очередь между приёмом и доставкой"),
             text=("Separate accepting from delivering. The Notification service checks the request, puts it on a "
                   "durable queue (a queue that stores messages on disk and replicas, for example SQS), and returns "
                   "202. The accept path is a single write.\n\n"
                   "Workers pull messages. A message that is taken becomes invisible to other workers for a "
                   "visibility timeout. The worker looks up the address or push token, checks the user's "
                   "preferences, calls the provider, writes SENT or FAILED to the database, and only then deletes "
                   "the message. If the worker dies, the timeout expires and another worker retries. Provider "
                   "errors are retried with exponential backoff, and after too many failures the message goes to a "
                   "dead-letter queue (a parking place for humans).",
                   "Разделяем приём и доставку. Сервис уведомлений проверяет запрос, кладёт его в надёжную очередь "
                   "(очередь, которая хранит сообщения на диске и репликах, например SQS) и возвращает 202. Путь "
                   "приёма - одна запись.\n\n"
                   "Воркеры берут сообщения. Взятое сообщение становится невидимым для других воркеров на время "
                   "visibility timeout. Воркер находит адрес или push-токен, проверяет настройки пользователя, "
                   "вызывает провайдера, пишет SENT или FAILED в базу и только потом удаляет сообщение. Если воркер "
                   "умер, таймаут истекает, и другой воркер повторяет. Ошибки провайдера повторяются с "
                   "экспоненциальной паузой, а после слишком многих неудач сообщение уходит в dead-letter очередь "
                   "(место для разбора людьми)."),
             points=[
                 ("An accepted notification is never dropped: it lives in the queue until a worker finishes.",
                  "Принятое уведомление не теряется: оно живёт в очереди, пока воркер не закончит."),
                 ("Still broken: one queue means an OTP waits behind a million promos, and duplicates now appear "
                  "because the queue delivers at-least-once.",
                  "Всё ещё сломано: одна очередь означает, что OTP ждёт за миллионом промо, а дубли теперь "
                  "возникают, потому что очередь доставляет минимум один раз."),
             ]),
        dict(name=("Strong: priority tiers with isolation, provider budgets, dedup",
                   "Сильно: приоритетные уровни с изоляцией, бюджеты провайдеров, дедупликация"),
             text=("Split everything by the priority the caller declared. Two queues (high and standard), two "
                   "separate worker pools, and a shared Redis token bucket per provider that reserves a slice of "
                   "the provider's rate for high priority. A worker takes a token before each provider call, so "
                   "promos can never use up the OTP slice.\n\n"
                   "Protect against slow providers with a circuit breaker, a bulkhead, and a backup provider. Make "
                   "every notification id stable (from the idempotency key) and check a sent-marker before "
                   "dispatching, to keep duplicates rare. The campaign fan-out job runs on the queue too, so it can "
                   "resume after a crash.",
                   "Делим всё по приоритету, который заявил вызывающий. Две очереди (высокая и обычная), два "
                   "отдельных пула воркеров и общий token bucket в Redis на каждого провайдера, который резервирует "
                   "часть скорости провайдера для высокого приоритета. Воркер берёт токен перед каждым вызовом "
                   "провайдера, поэтому промо не могут израсходовать долю OTP.\n\n"
                   "От медленных провайдеров защищаемся circuit breaker-ом, bulkhead-ом и запасным провайдером. "
                   "Делаем id каждого уведомления стабильным (из ключа идемпотентности) и проверяем метку "
                   "\"отправлено\" перед отправкой, чтобы дубли были редкими. Рассылка кампании тоже идёт через "
                   "очередь, поэтому после сбоя может продолжиться."),
             points=[
                 ("OTP latency no longer depends on how big the promo is.",
                  "Задержка OTP больше не зависит от размера промо."),
                 ("The high priority pool sits mostly idle. That is a deliberate price for readiness.",
                  "Пул высокого приоритета в основном простаивает. Это осознанная цена за готовность."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we guarantee an accepted notification is never lost?",
                    "Как гарантировать, что принятое уведомление не потеряется?"),
             text=("Three attempts, from worst to best.\n\n"
                   "Retries around the inline call: survives one flaky response only. The retry loop is in memory, "
                   "so a deploy loses it, and the caller's connection stays open during a provider outage. It is "
                   "actually at-most-once.\n\n"
                   "PENDING rows plus a poller: acknowledge after saving the row. It survives restarts, but now we "
                   "build a queue on Postgres. Several pollers can grab the same row (needs `SELECT ... FOR UPDATE "
                   "SKIP LOCKED`), we write retries ourselves, the table fills with history, and latency is as bad "
                   "as the poll interval.\n\n"
                   "A real durable queue: the accept path writes only to the queue and answers 202 after the queue "
                   "confirms. The queue gives visibility timeouts, retries and a dead-letter queue for free. Do not "
                   "write the row and then publish: a crash between them leaves a row with no message (the dual "
                   "write problem). Kafka is also fine, and lets you replay after a bad deploy.",
                   "Три попытки, от худшей к лучшей.\n\n"
                   "Повторы вокруг прямого вызова: переживает только один сбойный ответ. Цикл повторов в памяти, "
                   "поэтому деплой его теряет, а соединение вызывающего висит открытым во время сбоя провайдера. На "
                   "деле это at-most-once.\n\n"
                   "Строки PENDING плюс опрашивающий процесс: подтверждаем после сохранения строки. Это переживает "
                   "перезапуски, но теперь мы строим очередь на Postgres. Несколько опросчиков могут схватить одну "
                   "строку (нужен `SELECT ... FOR UPDATE SKIP LOCKED`), повторы пишем сами, таблица заполняется "
                   "историей, а задержка не лучше интервала опроса.\n\n"
                   "Настоящая надёжная очередь: путь приёма пишет только в очередь и отвечает 202 после её "
                   "подтверждения. Очередь даёт visibility timeout, повторы и dead-letter очередь бесплатно. Не "
                   "пишите сначала строку, а потом публикуйте: сбой между ними оставит строку без сообщения "
                   "(проблема двойной записи). Kafka тоже подойдёт и позволяет проиграть заново после плохого "
                   "деплоя."),
             points=[
                 ("If we crash before the enqueue, the caller gets an error and retries. No silent loss.",
                  "Если мы упали до постановки в очередь, вызывающий получает ошибку и повторяет. Тихой потери нет."),
             ]),
        dict(title=("How do we deliver an OTP within 5 seconds during a promo blast?",
                    "Как доставить OTP за 5 секунд во время промо-рассылки?"),
             text=("The core of the problem. A promo queues 1M messages, providers accept 5,000 per second, so the "
                   "queue needs 200 seconds. An OTP behind them waits 200 s.\n\n"
                   "More workers? To clear 1M in 5 seconds you would need 200,000 sends per second, 40 times the "
                   "target, which cloud account limits and cost make unrealistic.\n\n"
                   "Separate queues by priority: the OTP now sits in a short queue that workers drain first. But "
                   "everything downstream is still shared: if promos consume all of our Twilio rate, the OTP is "
                   "throttled by Twilio, and a worker stuck on a slow call blocks the line.\n\n"
                   "Full isolation: separate queues, separate worker pools, and a provider budget. Say Twilio gives "
                   "1,000 SMS per second. A shared token bucket in Redis, refilled each second: 100 tokens reserved for "
                   "high priority, 900 for standard. Standard cannot touch the reserved 100, however far behind it "
                   "is.\n\n"
                   "Provider brownout (a provider gets very slow): a circuit breaker stops calling it after many "
                   "failures, so calls fail fast; a bulkhead limits calls in flight to one provider; a router "
                   "switches to a backup provider or another channel.",
                   "Суть задачи. Промо ставит в очередь 1 млн сообщений, провайдеры принимают 5 000 в секунду, "
                   "значит очереди нужно 200 секунд. OTP за ними ждёт 200 с.\n\n"
                   "Больше воркеров? Чтобы разгрести 1 млн за 5 секунд, нужно 200 000 отправок в секунду, это в 40 "
                   "раз выше цели, а лимиты облачного аккаунта и цена делают это нереалистичным.\n\n"
                   "Раздельные очереди по приоритету: OTP теперь в короткой очереди, которую воркеры разбирают "
                   "первой. Но всё ниже по потоку общее: если промо съедят весь наш лимит Twilio, OTP "
                   "притормозит сам Twilio, а воркер, застрявший на медленном вызове, блокирует линию.\n\n"
                   "Полная изоляция: отдельные очереди, отдельные пулы воркеров и бюджет провайдера. Скажем, Twilio "
                   "даёт 1 000 SMS в секунду. Общий token bucket в Redis, пополняемый каждую секунду: 100 токенов "
                   "зарезервировано для высокого приоритета, 900 для обычного. Обычный не может тронуть "
                   "зарезервированные 100, как бы ни отстал.\n\n"
                   "Провайдер \"приболел\" (стал очень медленным): circuit breaker перестаёт его вызывать после "
                   "многих ошибок, и вызовы падают быстро; bulkhead ограничивает число одновременных вызовов к "
                   "одному провайдеру; роутер переключается на запасного провайдера или другой канал."),
             points=[
                 ("Quiet hours apply to standard messages only. OTPs and fraud alerts ignore them.",
                  "Тихие часы действуют только на обычные сообщения. OTP и алерты о мошенничестве их игнорируют."),
             ]),
        dict(title=("How do we avoid duplicates on top of at-least-once?",
                    "Как избежать дублей при доставке минимум один раз?"),
             text=("Duplicates come from two places: the queue (a worker sends, then dies before deleting, so the "
                   "message returns) and callers (a request times out and is sent again; a campaign job crashes and "
                   "re-publishes the segment). Exactly-once is impossible past the provider boundary, so we make "
                   "duplicates rare.\n\n"
                   "Step 1, stable ids. A caller sends an idempotency key, a unique id for this logical request. "
                   "The notification id is derived from it, so a retried request has the same id. Campaign messages "
                   "get `campaignId:userId`. For that the campaign itself needs an idempotency key too.\n\n"
                   "Step 2, a lock is wrong. `SET id NX` before sending (set only if absent) stops two racing workers, "
                   "but if the worker dies after taking it, every redelivery is skipped and nothing is ever sent: "
                   "we turned at-least-once into at-most-once.\n\n"
                   "Step 3, flip the order. Check, send, then mark. Before sending: `GET sent:{id}`. If present, "
                   "drop the message. After the provider accepts: `SET sent:{id} 1 EX 172800` (48 hours), and also "
                   "write the outcome row in the database, which is the source of truth. A small window remains "
                   "(the provider sent it, the worker died before marking), so a rare duplicate is possible. We "
                   "accept it so that a loss is impossible. If Redis is down, fall back to the database, and if "
                   "that is down too, send anyway and count it.",
                   "Дубли появляются в двух местах: очередь (воркер отправил, умер до удаления, сообщение "
                   "вернулось) и вызывающие (запрос завис по таймауту и отправлен снова; задача кампании упала и "
                   "заново публикует сегмент). Ровно один раз после границы провайдера невозможно, поэтому мы делаем "
                   "дубли редкими.\n\n"
                   "Шаг 1, стабильные id. Вызывающий шлёт ключ идемпотентности - уникальный id логического "
                   "запроса. Id уведомления выводится из него, поэтому повторный запрос получает тот же id. "
                   "Сообщения кампании получают `campaignId:userId`. Для этого самой кампании тоже нужен ключ "
                   "идемпотентности.\n\n"
                   "Шаг 2, блокировка - ошибка. `SET id NX` перед отправкой (поставить, только если нет) останавливает "
                   "двух гоняющихся воркеров, но если воркер умер после захвата, каждая повторная доставка "
                   "пропускается и ничего не отправляется: мы превратили at-least-once в at-most-once.\n\n"
                   "Шаг 3, меняем порядок. Проверить, отправить, потом пометить. Перед отправкой: `GET sent:{id}`. "
                   "Если есть - сообщение отбрасываем. После принятия провайдером: `SET sent:{id} 1 EX 172800` (48 "
                   "часов) и запись результата в базу, которая является источником правды. Остаётся маленькое окно "
                   "(провайдер отправил, воркер умер до пометки), так что редкий дубль возможен. Мы принимаем его "
                   "ради того, чтобы потеря была невозможна. Если Redis недоступен, откатываемся на базу, а если "
                   "и она недоступна - отправляем всё равно и считаем такие случаи."),
             points=[
                 ("Name your semantics aloud: at-least-once with deduplication at every point where duplicates can "
                  "enter.",
                  "Называйте семантику вслух: минимум один раз с дедупликацией в каждой точке, где могут появиться "
                  "дубли."),
             ]),
        dict(title=("How do campaigns and scheduled sends work?",
                    "Как работают кампании и отложенные отправки?"),
             text=("Scheduled single sends are saved as SCHEDULED. A scheduling job scans every minute and pushes due "
                   "rows into the same queue as live sends (anything needing seconds, like an OTP, never uses this "
                   "path).\n\n"
                   "A campaign is saved as one row and answered with 202. When its time comes, a fan-out job reads "
                   "the segment as a snapshot and publishes one message per recipient to the queue in batches. "
                   "Someone who joins the segment mid-fan-out misses this campaign: say this aloud, it is fine for "
                   "marketing. Because message ids are `campaignId:userId`, a crashed fan-out can safely restart.\n\n"
                   "Each message goes through the normal path: preferences check (opt-out or quiet hours produce "
                   "SUPPRESSED with a reason, never a silent drop), then the provider call.",
                   "Отложенные одиночные отправки сохраняются как SCHEDULED. Задача планирования раз в минуту "
                   "сканирует таблицу и кладёт наступившие строки в ту же очередь, что и обычные отправки (всё, что "
                   "требует секунд, например OTP, этим путём не идёт).\n\n"
                   "Кампания сохраняется одной строкой, и в ответ идёт 202. Когда наступает время, задача fan-out "
                   "читает сегмент как снимок и публикует по одному сообщению на получателя в очередь пачками. "
                   "Кто вступил в сегмент посреди рассылки, пропустит эту кампанию: скажите это вслух, для "
                   "маркетинга это нормально. Поскольку id сообщений - `campaignId:userId`, упавшую рассылку можно "
                   "безопасно перезапустить.\n\n"
                   "Каждое сообщение идёт обычным путём: проверка настроек (отказ или тихие часы дают SUPPRESSED с "
                   "причиной, а не тихую потерю), потом вызов провайдера."),
             points=[]),
    ],
    hints=[
        ("Why is calling the provider inside the API request dangerous? Name two failure cases.",
         "Чем опасно вызывать провайдера прямо внутри запроса API? Назовите два случая сбоя."),
        ("A promo of 1M messages and a provider limit of 5,000 per second: how long does an OTP wait in the same "
         "queue?",
         "Промо из 1 млн сообщений и лимит провайдера 5 000 в секунду: как долго OTP ждёт в той же очереди?"),
        ("Separate queues are not enough. What else is shared between high and standard traffic?",
         "Раздельных очередей мало. Что ещё общее у высокого и обычного трафика?"),
        ("Why can a \"lock before sending\" turn at-least-once into at-most-once?",
         "Почему \"блокировка перед отправкой\" может превратить at-least-once в at-most-once?"),
    ],
    rubric=[
        ("Junior: endpoints for send, campaign and preferences, a notifications table, and calls to providers.",
         "Начинающий: запросы для отправки, кампании и настроек, таблица уведомлений и вызовы провайдеров."),
        ("Mid-level: moves delivery off the request path with a queue, retries with backoff, dead-letter queue, "
         "preferences check.",
         "Middle: убирает доставку из пути запроса с помощью очереди, повторы с паузой, dead-letter очередь, "
         "проверка настроек."),
        ("Senior: priority tiers with separate queues, workers and provider token buckets; idempotency keys and "
         "check-send-mark deduplication.",
         "Senior: приоритетные уровни с отдельными очередями, воркерами и token bucket для провайдеров; ключи "
         "идемпотентности и дедупликация по схеме проверить-отправить-пометить."),
        ("Staff: circuit breaker, bulkhead and backup providers, the exact failure windows, dual-write pitfalls, "
         "Kafka vs SQS, timezone-aware sends and frequency caps.",
         "Staff: circuit breaker, bulkhead и запасные провайдеры, точные окна сбоя, ловушки двойной записи, Kafka "
         "или SQS, отправки с учётом часовых поясов и ограничение частоты."),
    ],
    pitfalls=[
        ("Designing sockets to phones: that is the provider's job (APNs, FCM). We are the router and bookkeeper.",
         "Проектировать сокеты до телефонов: это дело провайдера (APNs, FCM). Мы - маршрутизатор и бухгалтер."),
        ("One shared queue and provider budget for OTPs and promos.",
         "Одна общая очередь и бюджет провайдера для OTP и промо."),
        ("A SET NX lock before sending that is never released after a crash.",
         "Блокировка SET NX перед отправкой, которая не снимается после сбоя."),
        ("Dropping a suppressed message silently instead of recording SUPPRESSED with a reason.",
         "Молча отбрасывать подавленное сообщение вместо записи SUPPRESSED с причиной."),
    ],
    followups=[
        ("How would you cancel a campaign that has already started fanning out?",
         "Как отменить кампанию, которая уже начала рассылаться?"),
        ("How would you send at 9 am in each user's own time zone?",
         "Как отправлять в 9 утра по часовому поясу каждого пользователя?"),
        ("How would you add a limit of N notifications per user per day?",
         "Как добавить лимит N уведомлений на пользователя в день?"),
    ],
    figures=[
        dict(svg=arch({"u": (0, 0.5, "Caller\nservice", "client"), "n": (1, 0.5, "Notification\nservice", "worker"),
                       "d": (2, 0, "Database", "db"), "p": (2, 1, "Provider\n(SMS / email)", "ext")},
                      [("u", "n", "POST"), ("n", "d", "1. PENDING row", "both"), ("n", "p", "2. send", "both")],
                      **BIG),
             caption=("The weak design: the provider is called inside the request, so a slow provider or a crash "
                      "loses or delays messages.",
                      "Слабый вариант: провайдер вызывается внутри запроса, поэтому медленный провайдер или сбой "
                      "теряют или задерживают сообщения."),
             after=1),
        dict(svg=arch({"u": (0, 0.5, "Caller\nservice", "client"), "n": (1, 0.5, "Notification\nservice", "worker"),
                       "q": (2, 0, "Durable queue\n(SQS)", "queue"), "w": (2, 1, "Workers", "worker"),
                       "d": (1, 2, "Database", "db"), "p": (3, 1, "Provider", "ext")},
                      [("u", "n", "POST"), ("n", "q", "enqueue"), ("q", "w", "pull"),
                       ("w", "p", "send"), ("w", "d", "SENT / FAILED")], cw=150, bw=104, bh=52, rh=92),
             caption=("Accepting is one write to a durable queue. Workers deliver, record the outcome, and only "
                      "then delete the message.",
                      "Приём - одна запись в надёжную очередь. Воркеры доставляют, записывают результат и только "
                      "потом удаляют сообщение."),
             after=2),
        dict(svg=arch({"n": (0, 0.5, "Notification\nservice", "worker"), "h": (1, 0, "High queue\n(OTP)", "queue"),
                       "s": (1, 1, "Standard queue\n(promos)", "queue"), "hw": (2, 0, "High\nworkers", "worker"),
                       "sw": (2, 1, "Standard\nworkers", "worker"), "tb": (3, 0.5, "Redis token\nbucket", "cache"),
                       "p": (3, 1.9, "Provider\n(1,000/s)", "ext")},
                      [("n", "h"), ("n", "s"), ("h", "hw"), ("s", "sw"), ("hw", "tb", "100/s"),
                       ("sw", "tb", "900/s"), ("tb", "p")], cw=150, bw=104, bh=52, rh=92),
             caption=("Isolation by priority: separate queues, separate workers and a shared provider budget: 100 "
                      "tokens per second reserved for high priority, 900 for standard.",
                      "Изоляция по приоритету: отдельные очереди, отдельные воркеры и общий бюджет провайдера: 100 "
                      "токенов в секунду зарезервировано для высокого приоритета, 900 для обычного."),
             after=3),
        dict(svg=sequence(["Worker", "Redis", "Provider", "Database"],
                          [(0, 1, "GET sent:id"), (1, 0, "absent", "dash"), (0, 2, "send"),
                           (2, 0, "accepted", "dash"), (0, 3, "write outcome row"), (0, 1, "SET sent:id (48 h)")],
                          cw=140),
             caption=("Check, send, then mark. If the worker dies before the mark, the redelivery sends again (a "
                      "rare duplicate), but a notification is never lost.",
                      "Проверить, отправить, потом пометить. Если воркер умер до пометки, повторная доставка "
                      "отправит снова (редкий дубль), но уведомление не теряется."),
             after="d3"),
    ],
)
