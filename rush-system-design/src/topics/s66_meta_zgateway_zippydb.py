"""In the wild: Meta's ZGateway and ZippyDB (source: devplus 25-in-the-wild/03-meta-zgateway-zippydb)."""
from figs import *
from sdfigs import *


TOPIC = dict(
    level="Medium",
    group="In the wild",
    topics=["Meta ZippyDB", "Reverse proxy", "Connection pooling", "Batching and coalescing", "Admission control"],
    title=("Meta's ZGateway and ZippyDB", "ZGateway и ZippyDB в Meta"),
    statement=(
        "You run ZippyDB at Meta. It is a key-value database (you ask for a value by its key, such as a user "
        "profile by user id) shared by hundreds of internal teams. More than a million client machines use it.\n\n"
        "At this size the trouble is no longer the data. Every client opens its own connections, and thousands of "
        "clients ask for the same keys again and again. The database spends its power on connections and on repeated "
        "work, and one team's traffic spike slows everyone else. Design a layer that fixes this.\n\n"
        "This is a real case. Meta added a reverse proxy called ZGateway in front of ZippyDB. The solutions go from "
        "the starting point to what Meta built.",
        "Вы отвечаете за ZippyDB в Meta. Это база ключ-значение (значение запрашивают по ключу, например профиль "
        "пользователя по id), общая для сотен внутренних команд. Ею пользуется больше миллиона клиентских машин.\n\n"
        "При таком размере проблема уже не в данных. Каждый клиент открывает свои соединения, а тысячи клиентов "
        "снова и снова просят одни и те же ключи. База тратит силы на соединения и на повторную работу, а всплеск "
        "трафика одной команды тормозит всех остальных. Спроектируйте слой, который это исправит.\n\n"
        "Это реальный случай. Meta поставила перед ZippyDB reverse proxy под названием ZGateway. Решения идут от "
        "исходной точки к тому, что построила Meta.",
    ),
    examples="""\
Scale / Масштаб (from the real case / из реального случая):
  hundreds of teams, 1M+ client hosts / сотни команд, более 1 млн клиентских машин
  clients hold tens of thousands of outgoing connections / клиенты держат десятки тысяч исходящих соединений
  DB hosts accept tens of thousands of incoming connections / хосты БД принимают десятки тысяч входящих""",
    clarify=[
        ("What is the workload? Fast key-value lookups and updates, such as a profile by id. No joins, no "
         "complex queries.",
         "Какая нагрузка? Быстрые чтения и обновления по ключу, например профиль по id. Без join и сложных "
         "запросов."),
        ("Can clients change? They can point at a new address, but their code and the database API must stay the "
         "same. Hundreds of teams will not rewrite their apps.",
         "Могут ли клиенты меняться? Они могут перейти на новый адрес, но их код и API базы должны остаться "
         "прежними. Сотни команд не станут переписывать приложения."),
        ("Can a read be slightly stale? For some reads yes, within an agreed limit on how far reads may lag behind "
         "writes.",
         "Может ли чтение быть слегка устаревшим? Для части чтений да, в пределах согласованного лимита отставания "
         "от записи."),
        ("What if one team sends too much? The system must protect the others. It is better to reject the excess "
         "than to slow everyone down.",
         "Что если одна команда шлёт слишком много? Система должна защитить остальных. Лучше отклонить лишнее, "
         "чем замедлить всех."),
    ],
    requirements=dict(
        functional=[
            ("Clients read and write keys, one at a time or many at once, with the same API as before.",
             "Клиенты читают и пишут ключи, по одному или пачкой, через прежний API."),
            ("Each client belongs to a use case (a team's workload) with its own priority.",
             "Каждый клиент относится к use case (нагрузке команды) со своим приоритетом."),
        ],
        nonfunctional=[
            ("The database must not drown in connections, for example when many apps restart together.",
             "База не должна тонуть в соединениях, например когда много приложений перезапускаются одновременно."),
            ("Repeated identical work should reach the database as little as possible.",
             "Повторяющаяся одинаковая работа должна доходить до базы как можно реже."),
            ("Fairness: a spike from one team must not slow the others.",
             "Справедливость: всплеск одной команды не должен тормозить остальных."),
            ("The new layer adds little latency and its memory is bounded.",
             "Новый слой добавляет мало задержки, а его память ограничена."),
        ],
        estimates=[
            ("Our example: if each client talks to 50 database hosts, 1M clients mean up to 50M connections to keep "
             "track of. If 1,000 gateway hosts each keep one pooled connection to each of the 50 database hosts, "
             "the database sees only 50,000.",
             "Наш пример: если каждый клиент общается с 50 хостами базы, то 1 млн клиентов - это до 50 млн "
             "соединений. Если 1000 хостов шлюза держат по одному общему соединению с каждым из 50 хостов базы, "
             "база видит всего 50 000."),
        ],
    ),
    solutions=[
        dict(name=("Weak: every app connects straight to the database", "Слабо: каждое приложение подключается к базе напрямую"),
             text=("The starting point. Each application instance opens connections to every database host it needs "
                   "and sends its own requests. Each app may keep its own pool (a set of ready connections it "
                   "reuses).\n\n"
                   "It works for a few apps. At Meta's size it hurts in three ways.",
                   "Исходная точка. Каждый экземпляр приложения открывает соединения со всеми нужными хостами базы и "
                   "шлёт свои запросы. У каждого приложения может быть свой пул (набор готовых соединений, которые "
                   "переиспользуются).\n\n"
                   "Для нескольких приложений это работает. В масштабе Meta это больно тремя способами."),
             points=[
                 ("Connections are not free. Each one costs memory (even idle), and opening one costs CPU for "
                  "authentication and encryption. If many apps restart together, reconnecting storms the database.",
                  "Соединения не бесплатны. Каждое занимает память (даже простаивая), а открытие стоит CPU на "
                  "аутентификацию и шифрование. Если много приложений перезапускаются вместе, переподключение "
                  "заваливает базу."),
                 ("Repeated work: a thousand apps read the same profile, so the database does the same lookup a "
                  "thousand times, and again a second later.",
                  "Повторная работа: тысяча приложений читает один профиль, и база делает один и тот же поиск тысячу "
                  "раз, а потом ещё раз через секунду."),
                 ("No fairness: one team's spike fills the queues and slows teams whose traffic did not change.",
                  "Нет справедливости: всплеск одной команды забивает очереди и тормозит команды, чей трафик не "
                  "менялся."),
             ]),
        dict(name=("Good: bigger pools, more database hosts, per-app caches (generic)",
                   "Хорошо: пулы побольше, больше хостов базы, кэши в приложениях (общие меры)"),
             text=("Generic first fixes, not Meta's final answer. Add more database hosts. Give every app a "
                   "local cache. Tune the pools.\n\n"
                   "This helps a little, but it attacks the symptoms and not the cause.",
                   "Общие первые меры, не итоговый ответ Meta. Добавить хостов базы. Дать каждому приложению "
                   "локальный кэш. Подкрутить пулы.\n\n"
                   "Это немного помогает, но лечит симптомы, а не причину."),
             points=[
                 ("A pool inside each app still means the database holds connections from every app. More apps, "
                  "more connections.",
                  "Пул внутри каждого приложения всё равно значит, что база держит соединения от каждого "
                  "приложения. Больше приложений - больше соединений."),
                 ("Per-app caches do not share anything: a thousand apps still fill a thousand caches, and each cache "
                  "needs its own invalidation.",
                  "Кэши в приложениях ничем не делятся: тысяча приложений всё равно наполняет тысячу кэшей, и "
                  "каждому нужна своя инвалидация."),
                 ("Nobody sees all the traffic, so nobody can be fair.",
                  "Никто не видит весь трафик, поэтому справедливости достичь некому."),
             ]),
        dict(name=("Strong: ZGateway, a shared reverse proxy with five techniques (Meta)",
                   "Сильно: ZGateway, общий reverse proxy с пятью приёмами (Meta)"),
             text=("Meta put a reverse proxy (a server that sits in front of another service and talks to it for "
                   "the clients) between all internal apps and ZippyDB. Apps send requests to the gateway, and the "
                   "gateway talks to the database.\n\n"
                   "Now traffic from different apps passes through one place. That place can do work the apps could "
                   "not do alone. Meta uses five techniques, and each one fixes a different bottleneck:\n\n"
                   "- connection pooling: share database connections\n"
                   "- batching: send several requests as one\n"
                   "- request coalescing: answer identical in-flight reads with one lookup\n"
                   "- read-through caching: keep recent results in memory\n"
                   "- admission control: reject excess traffic fairly",
                   "Meta поставила reverse proxy (сервер, который стоит перед другим сервисом и общается с ним от "
                   "имени клиентов) между всеми внутренними приложениями и ZippyDB. Приложения шлют запросы шлюзу, а "
                   "шлюз общается с базой.\n\n"
                   "Теперь трафик разных приложений проходит через одно место. Это место может делать то, что "
                   "приложения в одиночку не могут. Meta использует пять приёмов, и каждый лечит своё узкое место:\n\n"
                   "- пул соединений: общие соединения с базой\n"
                   "- батчинг: несколько запросов уходят одним\n"
                   "- объединение запросов: одинаковые читающие запросы в полёте получают один поиск\n"
                   "- read-through кэш: недавние результаты хранятся в памяти\n"
                   "- admission control: честно отклонять лишний трафик"),
             points=[
                 ("Cost, said openly by Meta: one more service to run, one more network hop, extra latency and "
                  "extra responsibility.",
                  "Цена, о которой Meta говорит прямо: ещё один сервис в эксплуатации, ещё один сетевой переход, "
                  "лишняя задержка и лишняя ответственность."),
                 ("The lesson: first find where the database spends its resources (connections, repeated reads, or "
                  "too much traffic), then pick the technique that fits.",
                  "Урок: сначала выяснить, на что база тратит ресурсы (соединения, повторные чтения или слишком "
                  "много трафика), и только потом выбирать подходящий приём."),
             ]),
    ],
    deep_dives=[
        dict(title=("Connection pooling and batching", "Пул соединений и батчинг"),
             text=("Pooling. A client connects to a small set of gateway hosts. The gateways forward its requests over "
                   "their own shared pools to ZippyDB. A new client uses connections that already exist, so it does "
                   "not open a connection to every database host. The database now sees connections from the "
                   "gateways, not from over a million clients.\n\n"
                   "Batching. Even with shared connections, every small request has overhead: receive it, decode it, "
                   "process it. Take three requests for profiles 73, 81 and 92 for the same shard. The gateway "
                   "sends the 3 keys in one backend request and routes each result back to the right caller. The "
                   "database still does 3 lookups, but they share the fixed costs. Writes can travel together too "
                   "and still be applied as separate changes. Fewer backend requests also use less of a use "
                   "case's rate-limit budget.\n\n"
                   "The trade-off is waiting. When key 73 arrives, the gateway could send it at once. Holding it a "
                   "little lets 81 and 92 join, but caller 73 now waits longer. ZGateway flushes a batch when a timer "
                   "expires or the batch reaches a size or request-count limit, and it limits how many batches are in "
                   "flight, to protect its own memory when the database slows down.",
                   "Пул соединений. Клиент подключается к небольшому набору хостов шлюза. Шлюзы пересылают его запросы "
                   "в ZippyDB по своим общим пулам. Новый клиент использует уже существующие соединения и не "
                   "открывает соединение с каждым хостом базы. Теперь база видит соединения от шлюзов, а не от "
                   "более чем миллиона клиентов.\n\n"
                   "Батчинг. Даже при общих соединениях у каждого маленького запроса есть накладные расходы: принять, "
                   "разобрать, обработать. Возьмём три запроса профилей 73, 81 и 92 к одному шарду. Шлюз отправляет 3 "
                   "ключа одним запросом к базе и раздаёт результаты нужным вызывающим. База всё равно делает 3 "
                   "поиска, но они делят постоянные расходы. Записи тоже могут ехать вместе и всё равно применяться "
                   "как отдельные изменения. Меньше запросов к базе - меньше тратится бюджет rate limit у use case.\n\n"
                   "Компромисс - ожидание. Когда пришёл ключ 73, шлюз мог бы отправить его сразу. Если чуть "
                   "подержать, к нему присоединятся 81 и 92, но вызывающий 73 ждёт дольше. ZGateway отправляет батч, "
                   "когда истёк таймер или батч достиг предела по размеру или числу запросов, и ограничивает число "
                   "батчей в полёте, чтобы защитить свою память, когда база замедляется."),
             points=[
                 ("Tune batch size and wait time to the latency budget of the workload.",
                  "Подбирайте размер батча и время ожидания под допустимую задержку нагрузки."),
             ]),
        dict(title=("Request coalescing and read-through caching", "Объединение запросов и read-through кэш"),
             text=("Coalescing. Say callers A, B and C all want `user:73`. A arrives first and the gateway starts a "
                   "lookup. B and C arrive before it finishes, so they join that lookup instead of starting two more. "
                   "When the result comes back, all three get it. Batching does not do this: a batch of three "
                   "different keys still needs three lookups. Coalescing answers three callers with one.\n\n"
                   "It has limits. Requests must reach the same gateway while the lookup is running (each gateway "
                   "tracks only its own work), and they must have compatible read requirements. The gateway spends "
                   "memory on remembering who waits, so it needs limits and cleanup on timeouts. And coalescing "
                   "stops helping once the lookup is done. (Discord uses the same idea, see the Discord topic.)\n\n"
                   "Read-through caching. The gateway checks its in-memory cache first. On a miss it reads "
                   "ZippyDB and stores the value, so the next request skips the database. When a popular entry "
                   "expires, thousands may ask for it at once (a thundering herd). A per-key fill lock stops that: "
                   "one request fetches the value and the others wait for it. That is coalescing with the result "
                   "kept afterwards.\n\n"
                   "The price is staleness. Meta uses a change-data-capture (CDC) stream, a feed of database changes, "
                   "to invalidate or refresh cache entries, with an agreed limit on how far cached reads may lag.",
                   "Объединение. Допустим, вызывающие A, B и C хотят `user:73`. A пришёл первым, и шлюз начал поиск. "
                   "B и C пришли до его окончания и присоединились к этому поиску, а не запустили ещё два. Когда "
                   "результат вернулся, его получили все трое. Батчинг так не умеет: батч из трёх разных ключей "
                   "всё равно требует трёх поисков. Объединение отвечает трём вызывающим одним.\n\n"
                   "У него есть пределы. Запросы должны попасть на один и тот же шлюз, пока поиск идёт (каждый шлюз "
                   "знает только о своей работе), и их требования к чтению должны быть совместимы. Шлюз тратит память "
                   "на то, чтобы помнить, кто ждёт, поэтому нужны лимиты и очистка по таймауту. И как только поиск "
                   "закончился, объединение больше не помогает. (Discord использует ту же идею, см. тему про "
                   "Discord.)\n\n"
                   "Read-through кэш. Шлюз сначала смотрит в кэш в памяти. При промахе он читает ZippyDB и "
                   "сохраняет значение, поэтому следующий запрос обходится без базы. Когда популярная запись "
                   "протухает, тысячи могут запросить её одновременно (thundering herd, 'стадо'). Блокировка "
                   "заполнения по ключу это останавливает: один запрос получает значение, остальные ждут его. Это "
                   "объединение, где результат потом сохраняется.\n\n"
                   "Цена - устаревание. Meta использует поток change-data-capture (CDC), ленту изменений базы, чтобы "
                   "инвалидировать или обновлять записи кэша, с согласованным пределом отставания кэшированных "
                   "чтений."),
             points=[
                 ("Choose by need: coalescing never serves old data, a cache gives a higher hit rate but needs "
                  "invalidation.",
                  "Выбирайте по задаче: объединение никогда не отдаёт старые данные, кэш даёт больший hit rate, "
                  "но требует инвалидации."),
             ]),
        dict(title=("Admission control: protect everyone, reject the excess", "Admission control: защитить всех, отклонить лишнее"),
             text=("Even after all the savings, traffic can exceed what the database can serve. Admission control "
                   "decides which requests to accept, so one team's spike does not slow everyone.\n\n"
                   "ZGateway sorts requests into bounded queues (a queue with a size limit) by use case and "
                   "priority, and serves the queues in turns. If Team A's queue fills up, its excess requests are "
                   "rejected right away, while Team B's queue still gets its turns. CPU and memory pressure on the "
                   "gateway also lower how much work it accepts.\n\n"
                   "The trade-off: some callers get an error instead of waiting. That protects capacity for work "
                   "the system can actually finish. Callers must back off before they retry. If they retry at "
                   "once, they recreate the same overload.",
                   "Даже после всех экономий трафик может превысить то, что база способна обслужить. Admission "
                   "control решает, какие запросы принимать, чтобы всплеск одной команды не тормозил всех.\n\n"
                   "ZGateway раскладывает запросы по ограниченным очередям (очередь с лимитом размера) по use case "
                   "и приоритету и обслуживает очереди по очереди. Если очередь команды A заполнилась, её лишние "
                   "запросы сразу отклоняются, а очередь команды B продолжает получать свои ходы. Нагрузка на CPU и "
                   "память шлюза тоже уменьшает объём принимаемой работы.\n\n"
                   "Компромисс: часть вызывающих получает ошибку вместо ожидания. Это бережёт ёмкость для работы, "
                   "которую система реально успеет сделать. Вызывающие должны делать паузу перед повтором. Если они "
                   "повторят сразу, они воссоздадут ту же перегрузку."),
             points=[
                 ("Generic good practice: backoff with jitter (a small random delay) on the client side.",
                  "Общая хорошая практика: backoff с jitter (небольшой случайной задержкой) на стороне клиента."),
             ]),
    ],
    hints=[
        ("Count the connections: clients times database hosts. Who holds them, and is a pool inside each app "
         "enough?",
         "Посчитайте соединения: клиенты умножить на хосты базы. Кто их держит, и хватит ли пула в каждом "
         "приложении?"),
        ("What can a single shared service do that a thousand separate apps cannot?",
         "Что может сделать один общий сервис такого, чего не могут тысяча отдельных приложений?"),
        ("Three callers want key 73 at the same moment. How many lookups does the database need? And for keys 73, "
         "81, 92?",
         "Три вызывающих хотят ключ 73 в один момент. Сколько поисков нужно базе? А для ключей 73, 81, 92?"),
        ("When there is more traffic than capacity, who should be refused, and what should the caller do next?",
         "Когда трафика больше, чем ёмкости, кому нужно отказать и что должен делать вызывающий дальше?"),
    ],
    rubric=[
        ("Junior: explains connection pooling and a cache in front of a database.",
         "Начинающий: объясняет пул соединений и кэш перед базой."),
        ("Mid-level: finds the three problems (connections, repeated work, noisy neighbours) and places a proxy "
         "between apps and the database.",
         "Middle: находит три проблемы (соединения, повторная работа, шумные соседи) и ставит прокси между "
         "приложениями и базой."),
        ("Senior: tells batching from coalescing, handles the batch wait trade-off and the thundering herd with a "
         "per-key lock.",
         "Senior: отличает батчинг от объединения, разбирает компромисс ожидания батча и thundering herd с "
         "блокировкой по ключу."),
        ("Staff: designs admission control with bounded per-use-case queues, a CDC freshness limit and bounded "
         "memory, and names the cost of the extra service.",
         "Staff: проектирует admission control с ограниченными очередями по use case, пределом свежести через CDC и "
         "ограниченной памятью и называет цену лишнего сервиса."),
    ],
    pitfalls=[
        ("Scaling the database first, before finding out whether the problem is connections, repeated reads or "
         "raw traffic.",
         "Масштабировать базу сразу, не выяснив, в чём проблема: в соединениях, повторных чтениях или в самом "
         "трафике."),
        ("Mixing up batching and coalescing. A batch still does one lookup per key.",
         "Путать батчинг и объединение. Батч всё равно делает один поиск на ключ."),
        ("A gateway with unbounded queues or waiter lists, which runs out of memory when the database slows.",
         "Шлюз с неограниченными очередями или списками ожидающих: память кончается, когда база замедляется."),
        ("Rejecting excess traffic without telling callers to back off, so they retry at once.",
         "Отклонять лишний трафик и не сказать клиентам делать паузу: они сразу повторяют запросы."),
    ],
    followups=[
        ("What happens if one gateway host dies? How do clients and the pools recover?",
         "Что будет, если упадёт один хост шлюза? Как восстанавливаются клиенты и пулы?"),
        ("How would you pick the batch timer and size for a latency-sensitive use case?",
         "Как выбрать таймер и размер батча для use case, чувствительного к задержке?"),
        ("Which reads can use the cache, and which must go to the database?",
         "Какие чтения можно отдавать из кэша, а какие должны идти в базу?"),
    ],
    figures=[
        dict(svg=arch({"a1": (0, 0, "App 1", "client"), "a2": (0, 1, "App 2", "client"), "a3": (0, 2, "App 3", "client"),
                       "s1": (2, 0, "DB host 1", "db"), "s2": (2, 1, "DB host 2", "db"), "s3": (2, 2, "DB host 3", "db")},
                      [("a1", "s1"), ("a1", "s2"), ("a1", "s3"), ("a2", "s1"), ("a2", "s2"), ("a2", "s3"),
                       ("a3", "s1"), ("a3", "s2"), ("a3", "s3")], cw=140),
             caption=("The starting point: every client opens connections to every database host it needs. With 1M "
                      "clients the database tracks all of them.",
                      "Исходная точка: каждый клиент открывает соединения с каждым нужным хостом базы. При 1 млн "
                      "клиентов база следит за всеми ними."),
             after=1),
        dict(svg=arch({"a1": (0, 0, "App 1", "client"), "a2": (0, 1, "App 2", "client"), "a3": (0, 2, "App 3", "client"),
                       "g": (1.5, 1, "ZGateway\n(shared proxy)", "lb"),
                       "s1": (3, 0, "DB host 1", "db"), "s2": (3, 1, "DB host 2", "db"), "s3": (3, 2, "DB host 3", "db")},
                      [("a1", "g"), ("a2", "g"), ("a3", "g"), ("g", "s1"), ("g", "s2"), ("g", "s3")], cw=140, bw=104),
             caption=("With ZGateway: clients talk to a few gateways, and the gateways share pooled connections to the "
                      "database.",
                      "С ZGateway: клиенты общаются с несколькими шлюзами, а шлюзы делят общие соединения с базой."),
             after=3),
        dict(svg=sequence(["App 1", "App 2", "App 3", "ZGateway", "ZippyDB"],
                          [(0, 3, "get 73"), (1, 3, "get 81"), (2, 3, "get 92"), (3, 3, "wait, then flush"),
                           (3, 4, "one request: 73, 81, 92"), (4, 3, "3 results", "dash"),
                           (3, 0, "result 73", "dash"), (3, 1, "result 81", "dash"), (3, 2, "result 92", "dash")],
                          cw=112, rowh=28),
             caption=("Batching: three small requests wait briefly and travel as one backend request. The database "
                      "still does three lookups.",
                      "Батчинг: три маленьких запроса недолго ждут и едут одним запросом к базе. База всё равно "
                      "делает три поиска."),
             after="d1"),
        dict(svg=arch({"a": (0, 0, "Team A\n(spike)", "client"), "b": (0, 1, "Team B", "client"),
                       "qa": (1, 0, "Queue A\n(full, rejects)"), "qb": (1, 1, "Queue B\n(bounded)"),
                       "s": (2, 0.5, "Scheduler\ntakes turns", "lb"), "z": (3, 0.5, "ZippyDB", "db")},
                      [("a", "qa"), ("b", "qb"), ("qa", "s"), ("qb", "s"), ("s", "z")], cw=140, bw=96),
             caption=("Admission control: Team A fills its bounded queue and its excess is rejected, while Team B's "
                      "queue keeps getting turns.",
                      "Admission control: команда A заполняет свою ограниченную очередь, и её лишнее отклоняется, а "
                      "очередь команды B продолжает получать ходы."),
             after="d3"),
    ],
)
