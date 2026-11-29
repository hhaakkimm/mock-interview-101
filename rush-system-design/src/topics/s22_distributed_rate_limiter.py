"""Design a Distributed Rate Limiter. Follows the shape of s18_bitly.py."""
from figs import *
from sdfigs import *

G = dict(cw=146, bw=90, bh=52)


def window_fig():
    """Fixed window boundary problem: 100 requests at 12:00:59 and 100 more at 12:01:00."""
    out = [rect(20, 40, 230, 54, "w"), rect(250, 40, 230, 54, "w"),
           text(135, 28, "window 12:00:00 - 12:00:59", 12), text(365, 28, "window 12:01:00 - 12:01:59", 12),
           text(135, 67, "limit 100: ok", 11, fill="#444"), text(365, 67, "limit 100: ok", 11, fill="#444"),
           rect(205, 44, 45, 46, "g"), rect(250, 44, 45, 46, "g"),
           text(227, 67, "100", 13, bold=True), text(272, 67, "100", 13, bold=True),
           line(250, 96, 250, 112, dash=True, sw=1), text(250, 124, "boundary: 200 requests in about 1 second", 12)]
    return svg(500, 138, *out)


TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Rate limiting", "Redis", "Atomic operations", "Sharding"],
    title=("Design a Distributed Rate Limiter", "Распределённый ограничитель запросов"),
    statement=(
        "Design a rate limiter for the API of a social network. It controls how many requests one client can make "
        "in a period of time, for example 100 requests per minute per user. When a client goes over the limit, the "
        "request is rejected with HTTP `429 Too Many Requests`.\n\n"
        "A rate limiter protects servers from overload and abuse and makes sure every user gets a fair share. Many "
        "servers handle the traffic at the same time, so the counters must be shared between them.",
        "Спроектируйте ограничитель запросов (rate limiter) для API социальной сети. Он следит, сколько запросов "
        "один клиент может сделать за промежуток времени, например 100 запросов в минуту на пользователя. Когда "
        "клиент превышает лимит, запрос отклоняется с HTTP `429 Too Many Requests`.\n\n"
        "Rate limiter защищает серверы от перегрузки и злоупотреблений и следит, чтобы каждому пользователю досталась "
        "честная доля. Трафик обслуживают много серверов одновременно, поэтому счётчики должны быть общими.",
    ),
    examples="""\
Scale / Масштаб:
  1M requests per second / 1 млн запросов в секунду
  100M daily active users / 100 млн активных пользователей в день
  check adds < 10 ms / проверка добавляет < 10 мс
  highly available, eventual consistency is ok / высокая доступность, согласованность в конечном счёте ок""",
    clarify=[
        ("Whom do we limit? A client is identified by user id, IP address or API key. Rules can be layered: per "
         "user, per IP, per endpoint.",
         "Кого ограничиваем? Клиент определяется по id пользователя, IP-адресу или API-ключу. Правила могут быть "
         "многослойными: по пользователю, по IP, по эндпоинту."),
        ("What happens when the limit is exceeded? Reject at once with `429` and helpful headers (limit, "
         "remaining, reset time). We do not queue requests.",
         "Что происходит при превышении лимита? Сразу отклоняем с `429` и полезными заголовками (лимит, остаток, "
         "время сброса). Запросы не ставим в очередь."),
        ("Must limits be exact? Not perfectly. A small delay in enforcement between nodes is fine, but the check "
         "must be fast and the limiter must stay available.",
         "Лимиты должны быть абсолютно точными? Не обязательно. Небольшая задержка применения между узлами "
         "допустима, но проверка должна быть быстрой, а лимитер доступным."),
    ],
    requirements=dict(
        functional=[
            ("Identify the client by user id, IP address or API key.",
             "Определять клиента по id пользователя, IP-адресу или API-ключу."),
            ("Limit requests by configurable rules (for example 100 per minute per user).",
             "Ограничивать запросы по настраиваемым правилам (например, 100 в минуту на пользователя)."),
            ("Reject excess requests with `429` and headers with the remaining count and the reset time.",
             "Отклонять лишние запросы с `429` и заголовками с остатком и временем сброса."),
        ],
        nonfunctional=[
            ("A check adds less than 10 ms to a request.", "Проверка добавляет к запросу меньше 10 мс."),
            ("Highly available. Eventual consistency is acceptable.",
             "Высокая доступность. Согласованность в конечном счёте допустима."),
            ("Handles 1M requests per second from 100M daily users.",
             "Выдерживает 1 млн запросов в секунду от 100 млн пользователей в день."),
        ],
        estimates=[
            ("Redis speed: one Redis instance does about 100-200K simple operations per second. A check needs a read "
             "and a write (2 operations), so one instance gives about 50-100K checks per second.",
             "Скорость Redis: один экземпляр делает около 100-200 тыс. простых операций в секунду. Проверке нужны "
             "чтение и запись (2 операции), поэтому один экземпляр даёт около 50-100 тыс. проверок в секунду."),
            ("Shards: 1M checks per second / 100K per shard = about 10 Redis shards.",
             "Шарды: 1 млн проверок в секунду / 100 тыс. на шард = около 10 шардов Redis."),
            ("Memory: a bucket is about 100 bytes (key + 2 fields). 100M users x 100 bytes = 10 GB in total, about "
             "1 GB per shard. Memory is not the problem, the request rate is.",
             "Память: корзина занимает около 100 байт (ключ + 2 поля). 100 млн пользователей x 100 байт = 10 ГБ "
             "всего, около 1 ГБ на шард. Проблема не в памяти, а в частоте запросов."),
        ],
    ),
    api=dict(
        text=("The limiter is a component that other code calls. When a request is rejected, the HTTP response tells "
              "a good client when to come back.",
              "Лимитер - это компонент, который вызывает остальной код. Когда запрос отклонён, HTTP-ответ "
              "подсказывает нормальному клиенту, когда вернуться."),
        code="""\
isRequestAllowed(client_id, rule_id) -> { allowed, remaining, reset_time }

HTTP/1.1 429 Too Many Requests
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1640995200     // when the limit resets (Unix time)
Retry-After: 60                   // seconds to wait""",
    ),
    data_model=dict(
        text=("Rules are rarely changed, so they live in a small table that the gateways copy and refresh "
              "(for example every 30 seconds). Counters live in Redis: one hash per client, which expires if the "
              "client is silent.",
              "Правила меняются редко, поэтому они лежат в небольшой таблице, которую шлюзы копируют и "
              "обновляют (например, раз в 30 секунд). Счётчики лежат в Redis: один хеш на клиента, который "
              "истекает, если клиент молчит."),
        code="""\
rules   (rule_id, client_type [user|ip|api_key], endpoint, capacity, refill_per_sec)

Redis hash per client:   bucket:alice
    tokens        // how many requests are still allowed
    last_refill   // timestamp of the last update
    EXPIRE 3600   // delete after 1 hour without requests""",
    ),
    solutions=[
        dict(name=("Weak: a counter inside each app server", "Слабо: счётчик внутри каждого сервера приложения"),
             text=("Each application server keeps its own counters in memory. A request comes in, the server adds 1 to "
                   "the counter of that user and rejects it if the count is above the limit. It is very fast: no "
                   "network, no extra service.\n\n"
                   "But every server sees only part of the traffic.",
                   "Каждый сервер приложения хранит собственные счётчики в памяти. Приходит запрос, сервер "
                   "прибавляет 1 к счётчику этого пользователя и отклоняет запрос, если счётчик выше лимита. Очень "
                   "быстро: ни сети, ни лишнего сервиса.\n\n"
                   "Но каждый сервер видит только часть трафика."),
             points=[
                 ("With 5 servers and a limit of 100 per minute, each server may see 20 requests and say \"fine\", "
                  "while the user really sent 100. Or 100 on each server, 500 in total.",
                  "При 5 серверах и лимите 100 в минуту каждый сервер может увидеть по 20 запросов и сказать "
                  "\"нормально\", хотя пользователь отправил все 100. Или по 100 на каждом, 500 всего."),
             ]),
        dict(name=("Good: rate limiter in the API gateway, shared counters in Redis",
                   "Хорошо: rate limiter в API-шлюзе, общие счётчики в Redis"),
             text=("Put the limiter at the edge, in the API gateway (the front door that every request passes "
                   "first). A rejected request never reaches the app servers. The gateway reads the client id from "
                   "the request (user id from the token, IP, or API key), asks a shared Redis for that client's "
                   "bucket, and either forwards the request or answers `429`.\n\n"
                   "Redis is the single source of truth, so it does not matter which gateway gets the request. "
                   "The bucket keeps the token count and the time of the last refill, using the token bucket "
                   "algorithm (see deep dive 1).",
                   "Ставим лимитер на входе, в API-шлюзе (парадная дверь, через которую сначала проходит каждый "
                   "запрос). Отклонённый запрос не доходит до серверов приложения. Шлюз берёт id клиента из "
                   "запроса (id пользователя из токена, IP или API-ключ), спрашивает у общего Redis корзину "
                   "этого клиента и либо пропускает запрос, либо отвечает `429`.\n\n"
                   "Redis - единый источник истины, поэтому неважно, какой шлюз получил запрос. В корзине "
                   "хранятся число токенов и время последнего пополнения по алгоритму token bucket (см. deep "
                   "dive 1)."),
             points=[
                 ("The limits are now global and exact, whichever gateway the user hits.",
                  "Лимиты теперь глобальные и точные, какой бы шлюз ни получил запрос."),
                 ("Problem: a read followed by a write is a race condition, and one Redis is far too small for "
                  "1M requests per second.",
                  "Проблема: чтение с последующей записью - это гонка, а один Redis слишком мал для 1 млн "
                  "запросов в секунду."),
             ]),
        dict(name=("Strong: atomic Lua script, sharded Redis with replicas, a failure plan",
                   "Сильно: атомарный Lua-скрипт, шардированный Redis с репликами, план на случай сбоя"),
             text=("Do the whole check in one atomic step: a Lua script runs inside Redis and reads the bucket, "
                   "refills it, takes a token and writes it back, with nobody able to interleave.\n\n"
                   "Split the buckets over about 10 Redis shards by hashing the client id, so one client always "
                   "lands on the same shard (Redis Cluster does this for you). Give each shard a replica that "
                   "takes over if the primary fails.\n\n"
                   "Decide in advance what happens if Redis is unreachable (fail closed or fail open), use "
                   "connection pools to keep latency low, and refresh the rules from the rules table.",
                   "Вся проверка выполняется одним атомарным шагом: Lua-скрипт работает внутри Redis, читает "
                   "корзину, пополняет её, забирает токен и записывает обратно, и никто не может вклиниться.\n\n"
                   "Делим корзины на около 10 шардов Redis по хешу id клиента, чтобы один клиент всегда попадал "
                   "на один и тот же шард (Redis Cluster делает это за вас). У каждого шарда есть реплика, "
                   "которая подхватывает работу, если primary упал.\n\n"
                   "Заранее решаем, что делать, если Redis недоступен (fail closed или fail open), используем "
                   "пулы соединений ради малой задержки и обновляем правила из таблицы правил."),
             points=[
                 ("10 shards x about 100K checks per second = the 1M requests per second we need.",
                  "10 шардов x около 100 тыс. проверок в секунду = нужный нам 1 млн запросов в секунду."),
             ]),
    ],
    deep_dives=[
        dict(title=("Which rate limiting algorithm do we use?", "Какой алгоритм ограничения выбрать?"),
             text=("Four common choices.\n\n"
                   "Fixed window counter: count requests in fixed time slots (each minute). Very simple, but the "
                   "boundary problem lets a client send 100 requests at 12:00:59 and 100 more at 12:01:00.\n\n"
                   "Sliding window log: store a timestamp for every request and count those from the last minute. "
                   "Exact, but costly in memory: 1000 requests per minute means 1000 timestamps per user.\n\n"
                   "Sliding window counter: keep two counters (this and the previous window) and weigh them. If "
                   "we are 30% into this minute, count 70% of the last minute plus all of this one. Cheap and "
                   "close, but an approximation.\n\n"
                   "Token bucket: a bucket holds up to `capacity` tokens and refills at a steady rate. Each "
                   "request takes a token. No tokens means `429`. It allows short bursts (up to the capacity) "
                   "and a steady average (the refill rate), and stores only 2 numbers per client. We choose it.",
                   "Четыре распространённых варианта.\n\n"
                   "Fixed window counter: считаем запросы в фиксированных отрезках времени (каждая минута). "
                   "Очень просто, но из-за проблемы границы клиент может отправить 100 запросов в 12:00:59 и "
                   "ещё 100 в 12:01:00.\n\n"
                   "Sliding window log: храним метку времени каждого запроса и считаем те, что за последнюю "
                   "минуту. Точно, но дорого по памяти: 1000 запросов в минуту - это 1000 меток на пользователя.\n\n"
                   "Sliding window counter: держим два счётчика (текущее и предыдущее окно) и взвешиваем их. "
                   "Если прошло 30% текущей минуты, считаем 70% прошлой плюс всю текущую. Дёшево и близко к "
                   "точному, но это приближение.\n\n"
                   "Token bucket: корзина вмещает до `capacity` токенов и пополняется с постоянной скоростью. "
                   "Каждый запрос забирает токен. Нет токенов - `429`. Допускает короткие всплески (до "
                   "ёмкости) и ровную среднюю скорость (скорость пополнения), а хранит всего 2 числа на клиента. "
                   "Выбираем его."),
             points=[
                 ("Example: capacity 100, refill 100 per minute (about 1.7 tokens per second). A client can send "
                  "100 requests now, then about 1 request per 0.6 seconds.",
                  "Пример: ёмкость 100, пополнение 100 в минуту (около 1,7 токена в секунду). Клиент может "
                  "отправить 100 запросов сейчас, а потом около 1 запроса в 0,6 секунды."),
             ]),
        dict(title=("How do we avoid race conditions on the shared counter?",
                    "Как избежать гонок на общем счётчике?"),
             text=("Suppose Alice has exactly 1 token left, and two requests reach two gateways at the same "
                   "moment. Both gateways read \"1 token\", both decide \"allowed\" and both write back 0. Two "
                   "requests passed on 1 token. This is a race condition.\n\n"
                   "A `MULTI/EXEC` transaction around only the writes does not help, because the read is outside "
                   "of it. The fix is to make the whole read-calculate-write sequence atomic (it happens as one "
                   "indivisible step). In Redis we do this with a Lua script: Redis runs a script from start to "
                   "finish before it looks at the next command, so no other request can sneak in between.",
                   "Допустим, у Alice остался ровно 1 токен, и два запроса одновременно приходят на два шлюза. "
                   "Оба шлюза читают \"1 токен\", оба решают \"разрешить\" и оба записывают 0. Два запроса прошли "
                   "на 1 токен. Это гонка (race condition).\n\n"
                   "Транзакция `MULTI/EXEC` только вокруг записей не помогает, потому что чтение находится вне "
                   "неё. Решение - сделать атомарной всю последовательность чтение-расчёт-запись (она "
                   "выполняется как один неделимый шаг). В Redis это делает Lua-скрипт: Redis выполняет скрипт "
                   "от начала до конца, прежде чем посмотрит на следующую команду, поэтому никакой другой "
                   "запрос не вклинится."),
             points=[
                 ("The script takes the key, the capacity, the refill rate and the current time, and returns "
                  "allowed and remaining.",
                  "Скрипт принимает ключ, ёмкость, скорость пополнения и текущее время, а возвращает "
                  "allowed и remaining."),
             ]),
        dict(title=("How do we scale to 1M requests per second and handle hot keys?",
                    "Как масштабироваться до 1 млн запросов в секунду и справиться с горячими ключами?"),
             text=("One Redis gives about 100K checks per second, so we shard: the gateway hashes the client "
                   "id (user id, IP or API key) and picks a shard. Use consistent hashing, or simply Redis "
                   "Cluster, which splits the keys into 16,384 hash slots. All requests of one client go to one "
                   "shard, so its bucket stays whole. 10 shards give 1M checks per second.\n\n"
                   "A hot key is one client sending tens of thousands of requests per second. It is usually "
                   "abuse (a bot, an attack) or a very heavy legitimate client. For abuse: after many rejections "
                   "(say 10 per minute) put the IP or key in a blocklist, and use DDoS protection such as "
                   "Cloudflare in front. For legitimate clients: ask them to limit themselves on the client "
                   "side, or sell a higher tier. Many users can share one IP (an office), so make IP limits "
                   "generous.",
                   "Один Redis даёт около 100 тыс. проверок в секунду, поэтому шардируем: шлюз хеширует id клиента "
                   "(id пользователя, IP или API-ключ) и выбирает шард. Используйте консистентное хеширование или "
                   "просто Redis Cluster, который делит ключи на 16 384 хеш-слота. Все запросы одного клиента "
                   "идут на один шард, поэтому его корзина остаётся целой. 10 шардов дают 1 млн проверок в "
                   "секунду.\n\n"
                   "Горячий ключ - это один клиент, который шлёт десятки тысяч запросов в секунду. Обычно это "
                   "злоупотребление (бот, атака) или очень тяжёлый добросовестный клиент. Против злоупотреблений: "
                   "после множества отказов (скажем, 10 в минуту) заносим IP или ключ в чёрный список и ставим "
                   "впереди защиту от DDoS, например Cloudflare. Для добросовестных клиентов: просим ограничивать "
                   "себя на стороне клиента или продаём тариф повыше. Один IP могут делить много пользователей "
                   "(офис), поэтому лимиты по IP делайте щедрыми."),
             points=[
             ]),
        dict(title=("What if Redis is down, and how do we keep latency low?",
                    "Что, если Redis недоступен, и как держать задержку малой?"),
             text=("Fail open: when Redis cannot be reached, let all requests through. The API stays up, but "
                   "there is no protection, and if Redis failed because of a traffic spike, we send all that "
                   "traffic to the backend. Fail closed: reject everything. Safe for backends, but the API is "
                   "offline. For a social network we choose fail closed: Redis problems often come together with "
                   "spikes, when protection matters most. A payment API would also fail "
                   "closed; a read-only public API may fail open.\n\n"
                   "Better, prevent it: each shard has a replica, and Redis Cluster promotes it when the primary "
                   "fails.\n\n"
                   "Latency: use connection pools (opening a new TCP connection can cost 20-50 ms), put gateways "
                   "and Redis in each region near the users (eventual consistency between regions is fine), and "
                   "send one Lua call per check.",
                   "Fail open: когда до Redis не достучаться, пропускаем все запросы. API работает, но защиты "
                   "нет, а если Redis упал из-за всплеска трафика, мы отправляем весь этот трафик на бэкенд. Fail "
                   "closed: отклоняем всё. Для бэкенда безопасно, но API недоступен. Для социальной сети выбираем "
                   "fail closed: проблемы с Redis часто совпадают со всплесками, когда защита нужнее всего. Платёжный "
                   "API тоже выбрал бы fail closed, а публичный API только для чтения может выбрать fail open.\n\n"
                   "Лучше предотвратить: у каждого шарда есть реплика, и Redis Cluster назначает её главной, "
                   "когда primary падает.\n\n"
                   "Задержка: используйте пулы соединений (новое TCP-соединение может стоить 20-50 мс), ставьте "
                   "шлюзы и Redis в каждом регионе рядом с пользователями (согласованность в конечном счёте между "
                   "регионами допустима) и делайте один вызов Lua на проверку."),
             points=[
                 ("Dynamic rules: gateways poll the rules table every 30 seconds (simple), or get changes pushed "
                  "through ZooKeeper (faster, harder).",
                  "Динамические правила: шлюзы опрашивают таблицу правил каждые 30 секунд (просто) или получают "
                  "изменения через ZooKeeper (быстрее, но сложнее)."),
             ]),
    ],
    hints=[
        ("If each app server counts on its own, how many requests can a user really send? Is that what we want?",
         "Если каждый сервер приложения считает сам, сколько запросов реально может отправить пользователь? "
         "Это то, что нам нужно?"),
        ("What happens at the boundary of two fixed windows? How can a bucket of tokens avoid it?",
         "Что происходит на границе двух фиксированных окон? Как корзина токенов этого избегает?"),
        ("Two gateways read the same token count at the same time. What goes wrong, and how can Redis help?",
         "Два шлюза одновременно читают одно и то же число токенов. Что идёт не так и как здесь поможет Redis?"),
        ("Can one Redis serve 1M checks per second? How do you split the clients, and what if a shard dies?",
         "Выдержит ли один Redis 1 млн проверок в секунду? Как разделить клиентов и что, если шард упадёт?"),
    ],
    rubric=[
        ("Junior: knows the idea (count requests per user), returns `429`, but keeps counters in one server.",
         "Начинающий: знает идею (считать запросы на пользователя), возвращает `429`, но держит счётчики на "
         "одном сервере."),
        ("Mid-level: puts the limiter in the gateway, uses Redis for shared state and can explain token bucket or "
         "another algorithm.",
         "Middle: ставит лимитер в шлюз, использует Redis для общего состояния и может объяснить token bucket или "
         "другой алгоритм."),
        ("Senior: spots the race condition and solves it with an atomic script, shards with consistent hashing, "
         "and argues fail open vs fail closed.",
         "Senior: замечает гонку и решает её атомарным скриптом, шардирует через консистентное хеширование и "
         "аргументирует fail open и fail closed."),
        ("Staff: multi-region design, observability, hot keys and abuse, gradual rollout of rule changes.",
         "Staff: дизайн на несколько регионов, наблюдаемость, горячие ключи и злоупотребления, постепенное "
         "внедрение изменений правил."),
    ],
    pitfalls=[
        ("Counting in memory of each server, so the limit multiplies with the number of servers.",
         "Считать в памяти каждого сервера, из-за чего лимит умножается на число серверов."),
        ("Reading the bucket and writing it back as two separate steps, which allows a race.",
         "Читать корзину и записывать её обратно двумя отдельными шагами, что допускает гонку."),
        ("Hashing the same client to different shards, so its state is split and useless.",
         "Хешировать одного клиента на разные шарды, из-за чего его состояние разбивается и бесполезно."),
    ],
    followups=[
        ("How would you limit by several rules at once (user, IP and endpoint) and apply the strictest?",
         "Как ограничивать сразу по нескольким правилам (пользователь, IP и эндпоинт) и применять самое "
         "строгое?"),
        ("How would the design change for a multi-region deployment?",
         "Как изменится дизайн при развёртывании в нескольких регионах?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 1, "Client", "client"), "lb": (1, 1, "Load\nbalancer", "lb"),
                       "a": (2, 0, "App server 1\ncounter: 20"), "b": (2, 1, "App server 2\ncounter: 20"),
                       "d": (2, 2, "App server 3\ncounter: 20")},
                      [("c", "lb"), ("lb", "a"), ("lb", "b"), ("lb", "d")], **G),
             caption=("Local counters: the user sent 60 requests (20 to each server), and every server thinks that is "
                      "far below the limit. Servers do not see each other.",
                      "Локальные счётчики: пользователь отправил 60 запросов (по 20 на сервер), и каждый сервер "
                      "считает, что это далеко от лимита. Серверы друг друга не видят."),
             after=1),
        dict(svg=arch({"c": (0, 1, "Client", "client"), "g1": (1, 0, "API gateway 1"), "g2": (1, 2, "API gateway 2"),
                       "r": (2, 1, "Redis\ntoken buckets", "cache"), "a": (3, 1, "App servers", "worker")},
                      [("c", "g1"), ("c", "g2"), ("g1", "r", "check", "both"), ("g2", "r", "check", "both"),
                       ("g1", "a", "allowed"), ("g2", "a", "allowed")], **G),
             caption=("Rate limiter at the gateway with one shared Redis. Rejected requests (429) never reach the app "
                      "servers.",
                      "Rate limiter в шлюзе с одним общим Redis. Отклонённые запросы (429) не доходят до серверов "
                      "приложения."),
             after=2),
        dict(svg=arch({"g": (0, 1, "API gateways\n(hash client id)", "worker"),
                       "s1": (1, 0, "Shard 1\nprimary", "cache"), "s2": (1, 1, "Shard 2\nprimary", "cache"),
                       "s3": (1, 2, "Shard 10\nprimary", "cache"),
                       "r1": (2, 0, "Shard 1\nreplica", "cache"), "r2": (2, 1, "Shard 2\nreplica", "cache"),
                       "r3": (2, 2, "Shard 10\nreplica", "cache")},
                      [("g", "s1"), ("g", "s2"), ("g", "s3"), ("s1", "r1", "copy", "dash"), ("s2", "r2", "copy", "dash"),
                       ("s3", "r3", "copy", "dash")], **G),
             caption=("About 10 Redis shards (3 drawn), each with a replica. A client id always hashes to the same "
                      "shard, and each check is one atomic Lua call.",
                      "Около 10 шардов Redis (нарисованы 3), у каждого есть реплика. Id клиента всегда хешируется в "
                      "один и тот же шард, а каждая проверка - один атомарный вызов Lua."),
             after=3),
        dict(svg=window_fig(),
             caption=("The fixed window problem: a client can use the full limit at the end of one window and again "
                      "at the start of the next.",
                      "Проблема фиксированного окна: клиент может использовать весь лимит в конце одного окна и "
                      "снова в начале следующего."),
             after="d1"),
        dict(svg=sequence(["Gateway A", "Redis", "Gateway B"],
                          [(0, 1, "read tokens"), (1, 0, "1 token", "dash"), (2, 1, "read tokens"),
                           (1, 2, "1 token", "dash"), (0, 1, "write 0, allow"), (2, 1, "write 0, allow")]),
             caption=("A race: both gateways read 1 token before either writes. Two requests pass on one token. A Lua "
                      "script does the read and the write as one step.",
                      "Гонка: оба шлюза читают 1 токен, прежде чем кто-то записал. Два запроса проходят на один "
                      "токен. Lua-скрипт выполняет чтение и запись одним шагом."),
             after="d2"),
    ],
)
