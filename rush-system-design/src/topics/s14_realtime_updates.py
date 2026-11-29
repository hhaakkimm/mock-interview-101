"""Pattern rush: Real-Time Updates (source: devplus 23-patterns/05-realtime-updates)."""
from figs import *
from sdfigs import *


def grid_table(rows, widths, ch=30, hl=()):
    """Plain table with per-column widths; rows[0] is the header; hl = row indexes to shade."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, cell in enumerate(row):
            out.append(rect(x, y, widths[c], ch, "g" if (r == 0 or r in hl) else "w"))
            ls = cell.split("\n")
            for k, s in enumerate(ls):
                out.append(text(x + widths[c] / 2, y + ch / 2 + (k - (len(ls) - 1) / 2) * 12, s, 11, bold=(r == 0)))
            x += widths[c]
        y += ch
    return svg(sum(widths) + 4, len(rows) * ch + 4, *out)


TOPIC = dict(
    level="Medium",
    group="Patterns",
    topics=["Real-time updates", "WebSocket / SSE", "Pub/Sub", "Polling"],
    title=("Real-Time Updates", "Обновления в реальном времени"),
    statement=(
        "You build a group chat app. 5 million people are online at the same time. When someone writes a message "
        "in a room, every other member must see it within about 1 second, without pressing refresh.\n\n"
        "A normal web request only works one way: the client asks, the server answers. How does the server tell "
        "a client that something new has happened? And how does a message sent to server A reach a user who is "
        "connected to server B?",
        "Вы делаете приложение для групповых чатов. Одновременно онлайн 5 миллионов человек. Когда кто-то пишет "
        "сообщение в комнату, все остальные участники должны увидеть его примерно за 1 секунду, не нажимая "
        "обновить.\n\n"
        "Обычный веб-запрос работает только в одну сторону: клиент спрашивает, сервер отвечает. Как серверу "
        "сообщить клиенту, что случилось что-то новое? И как сообщению, отправленному на сервер A, добраться до "
        "пользователя, который подключён к серверу B?",
    ),
    examples="""\
Scale / Масштаб:
  5M users online at once / 5 млн пользователей онлайн одновременно
  1 message per user per minute / 1 сообщение от пользователя в минуту
  average room: 20 members / средняя комната: 20 участников
  delivery within ~1 s / доставка примерно за 1 с""",
    clarify=[
        ("Do we need true real time (under 100 ms)? No. About 1 second is fine for chat. For a shooter game it "
         "would not be, but here it is.",
         "Нужен ли настоящий реальный режим (до 100 мс)? Нет. Для чата хватит примерно 1 секунды. Для "
         "шутера было бы мало, но здесь достаточно."),
        ("Do clients also send a lot? Not much: about one message a minute per user. Writes can go over a "
         "normal HTTP request.",
         "Клиенты тоже много отправляют? Нет: около одного сообщения в минуту на пользователя. Отправку можно "
         "делать обычным HTTP-запросом."),
        ("What if a user is offline or loses the connection for a minute? They must get the missed messages when "
         "they come back.",
         "Что, если пользователь офлайн или потерял связь на минуту? Когда он вернётся, он должен получить "
         "пропущенные сообщения."),
        ("Is message history stored? Yes, in a database. The real-time part is only the fast delivery of new "
         "messages.",
         "История сообщений хранится? Да, в базе данных. Реальное время - это только быстрая доставка новых "
         "сообщений."),
    ],
    requirements=dict(
        functional=[
            ("Send a message to a room.", "Отправить сообщение в комнату."),
            ("Every online member of the room sees the new message within about 1 second.",
             "Каждый участник комнаты, который онлайн, видит новое сообщение примерно за 1 секунду."),
            ("A user who was offline gets the missed messages on return.",
             "Пользователь, который был офлайн, получает пропущенные сообщения при возвращении."),
        ],
        nonfunctional=[
            ("5 million simultaneous connections.", "5 миллионов одновременных подключений."),
            ("Delivery in about 1 second; no message is lost, even when a server restarts.",
             "Доставка примерно за 1 секунду; ни одно сообщение не теряется, даже при перезапуске сервера."),
            ("A server restart or deploy must not hurt users for long.",
             "Перезапуск или деплой сервера не должен надолго влиять на пользователей."),
        ],
        estimates=[
            ("Messages: 5M users x 1 message per minute = 83,000 messages per second sent. With 20 members per "
             "room, that is about 1.7M deliveries per second.",
             "Сообщения: 5 млн пользователей x 1 сообщение в минуту = 83 000 отправляемых сообщений в секунду. "
             "При 20 участниках в комнате это около 1,7 млн доставок в секунду."),
            ("Polling cost: if every client asks \"anything new?\" every 2 seconds, that is 5M / 2 = 2.5M "
             "requests per second, and almost all answers are empty.",
             "Цена опроса: если каждый клиент каждые 2 секунды спрашивает \"что-нибудь новое?\", это "
             "5 млн / 2 = 2,5 млн запросов в секунду, и почти все ответы пустые."),
            ("Connections: one server can hold about 100,000 open connections (around 10 KB of memory each, so "
             "1 GB). 5M / 100K = 50 servers, and we plan 100 for headroom and deploys.",
             "Подключения: один сервер держит около 100 000 открытых соединений (по 10 КБ памяти на каждое, то "
             "есть 1 ГБ). 5 млн / 100 тыс. = 50 серверов, и мы закладываем 100 на запас и деплои."),
        ],
    ),
    api=dict(
        text=("Sending is a normal request. Receiving is a long-lived connection that the server keeps open and "
              "writes into. `last_id` lets a client ask for everything after the last message it saw.",
              "Отправка - обычный запрос. Получение - долгоживущее соединение, которое сервер держит открытым и "
              "в которое пишет. `last_id` позволяет клиенту попросить всё, что было после последнего "
              "увиденного сообщения."),
        code="""\
POST /rooms/{room_id}/messages   { "text": "hi", "client_msg_id": "m-9f" }
-> 201 Created { "message_id": 1042 }

GET /stream?last_id=1040         (WebSocket upgrade or SSE)
<- { "room_id": "r7", "message_id": 1041, "text": "..." }
<- { "room_id": "r7", "message_id": 1042, "text": "hi" }""",
    ),
    data_model=dict(
        text=("Messages are the source of truth. The live connection is only a fast lane on top of them. The "
              "connection servers keep a small in-memory map of who is connected where.",
              "Источник правды - сообщения. Живое соединение - лишь быстрая полоса поверх них. Серверы "
              "соединений держат в памяти небольшую карту того, кто и где подключён."),
        code="""\
messages
  room_id, message_id (increasing)   PRIMARY KEY (room_id, message_id)
  sender_id, text, created_at
room_members
  room_id, user_id
-- in memory on each connection server / в памяти каждого сервера соединений
  user_id -> open connection""",
    ),
    solutions=[
        dict(name=("Weak: the client polls every 2 seconds", "Слабо: клиент опрашивает сервер каждые 2 секунды"),
             text=("Every client asks `GET /messages?after=last_id` on a timer. The server reads the database "
                   "and answers. Polling is the simplest baseline: nothing special, stateless, works "
                   "everywhere. If 2-5 seconds of delay were fine, we would stop here.\n\n"
                   "For our numbers it is too slow and too heavy. A message waits up to 2 seconds just for the "
                   "next poll, and the servers answer 2.5M requests per second, almost all of them with \"nothing "
                   "new\".",
                   "Каждый клиент по таймеру делает `GET /messages?after=last_id`. Сервер читает базу и "
                   "отвечает. Опрос - самая простая основа: ничего особенного, без состояния, работает везде. "
                   "Если бы 2-5 секунд задержки устраивали, мы бы на этом остановились.\n\n"
                   "Для наших цифр это слишком медленно и слишком тяжело. Сообщение ждёт до 2 секунд просто "
                   "следующего опроса, а серверы отвечают на 2,5 млн запросов в секунду, почти все с ответом "
                   "\"ничего нового\"."),
             points=[
                 ("Delay: up to the polling interval, plus processing.",
                  "Задержка: до интервала опроса плюс время обработки."),
                 ("Wasted load: millions of empty requests, each with headers and often a new connection.",
                  "Лишняя нагрузка: миллионы пустых запросов, каждый с заголовками и часто с новым соединением."),
                 ("Shorter interval means lower delay but even more load. You cannot win both.",
                  "Короче интервал - меньше задержка, но ещё больше нагрузка. Выиграть в обоих нельзя."),
             ]),
        dict(name=("Good: a persistent connection plus pub/sub", "Хорошо: постоянное соединение и pub/sub"),
             text=("Flip the direction. Each client opens one connection and keeps it open. The server writes "
                   "into it when something happens. The simple options are long polling (the server holds the "
                   "request until it has data, then the client asks again) and SSE (Server-Sent Events: one "
                   "HTTP response that stays open and receives many chunks). For two-way traffic use a "
                   "WebSocket, a connection that both sides can write into.\n\n"
                   "Second problem: the sender is on server A and the receiver on server B. A pub/sub system "
                   "(publish/subscribe) solves it. A server subscribes to a channel, anyone publishes to the "
                   "channel, and every subscriber gets the message. Each room is a channel; a connection server "
                   "subscribes to every room that has at least one of its users. Sending goes: write the "
                   "message to the database, then publish to the room channel.",
                   "Меняем направление. Каждый клиент открывает одно соединение и держит его открытым. Сервер "
                   "пишет в него, когда что-то происходит. Простые варианты: long polling (сервер держит запрос, "
                   "пока не появятся данные, потом клиент спрашивает снова) и SSE (Server-Sent Events: один "
                   "HTTP-ответ остаётся открытым и получает много кусков). Для двустороннего обмена берут "
                   "WebSocket - соединение, в которое могут писать обе стороны.\n\n"
                   "Вторая проблема: отправитель на сервере A, а получатель на сервере B. Её решает pub/sub "
                   "(публикация и подписка). Сервер подписывается на канал, кто угодно публикует в канал, и "
                   "каждый подписчик получает сообщение. Каждая комната - это канал; сервер соединений "
                   "подписывается на каждую комнату, где есть хотя бы один его пользователь. Отправка идёт так: "
                   "записать сообщение в базу, затем опубликовать в канал комнаты."),
             points=[
                 ("Delay is just the network time, about 100 ms. No empty requests.",
                  "Задержка - только время сети, около 100 мс. Пустых запросов нет."),
                 ("Connections are stateful: each user is tied to one server, so deploys and load balancing "
                  "need thought.",
                  "Соединения с состоянием: каждый пользователь привязан к одному серверу, поэтому деплоям и "
                  "балансировке нужно уделить внимание."),
                 ("Plain pub/sub (for example Redis) does not store messages. If a server is down for a second, "
                  "it misses them.",
                  "Обычный pub/sub (например, Redis) не хранит сообщения. Если сервер недоступен секунду, он их "
                  "пропустит."),
             ]),
        dict(name=("Strong: thin connection service, database first, catch-up on reconnect",
                   "Сильно: тонкий сервис соединений, сначала база, догоняющая синхронизация при переподключении"),
             text=("Keep the stateful part as small as possible. A dedicated connection service does one job: "
                   "hold the sockets and forward what pub/sub gives it. Everything else (sending, history, "
                   "permissions) lives in ordinary stateless services that scale easily.\n\n"
                   "Make it reliable. The database is the source of truth: a message is saved first and "
                   "published second. A live push is only a fast hint. If a client misses it, on reconnect it "
                   "sends `last_id` and the server replays everything after it from the database. This is why "
                   "a lost pub/sub message or a restarted server does not lose data.\n\n"
                   "Use an L4 load balancer (it passes the raw TCP connection through, so it fits long-lived "
                   "sockets) with a \"least connections\" rule to spread users evenly.",
                   "Держите часть с состоянием как можно меньше. Отдельный сервис соединений делает одну "
                   "работу: держит сокеты и пересылает то, что даёт pub/sub. Всё остальное (отправка, история, "
                   "права) живёт в обычных сервисах без состояния, которые легко масштабируются.\n\n"
                   "Сделайте надёжно. База данных - источник правды: сообщение сначала сохраняется, потом "
                   "публикуется. Живая доставка - лишь быстрая подсказка. Если клиент её пропустил, при "
                   "переподключении он присылает `last_id`, и сервер воспроизводит из базы всё, что было после "
                   "него. Поэтому потерянное сообщение pub/sub или перезапуск сервера не приводят к потере "
                   "данных.\n\n"
                   "Используйте L4-балансировщик (он пропускает сырое TCP-соединение, поэтому подходит для "
                   "долгих сокетов) с правилом \"наименьшее число соединений\", чтобы равномерно распределить "
                   "пользователей."),
             points=[
                 ("Stateless services scale and deploy freely. Only the small connection tier is stateful.",
                  "Сервисы без состояния свободно масштабируются и деплоятся. Состояние есть только в небольшом "
                  "слое соединений."),
                 ("Price: one more tier to run, and clients need reconnect logic with backoff.",
                  "Цена: ещё один слой для эксплуатации, а клиентам нужна логика переподключения с "
                  "нарастающими паузами."),
             ]),
    ],
    deep_dives=[
        dict(title=("Which protocol should the client use?", "Какой протокол выбрать для клиента?"),
             text=("Start with the simplest one that meets the requirement.\n\n"
                   "Simple polling: the client asks on a timer. Fine if a few seconds of delay is allowed.\n\n"
                   "Long polling: the server holds the request open until data comes. Works on any HTTP "
                   "infrastructure, but each message needs a new request and a new round trip, so busy streams "
                   "get slow.\n\n"
                   "SSE: the server streams many messages over one open HTTP response. One direction only, "
                   "built into browsers, reconnects by itself and can send a `Last-Event-ID`. Some proxies "
                   "buffer streams, which is nasty to debug. Very popular for AI chat tokens.\n\n"
                   "WebSocket: a two-way connection upgraded from HTTP. Pick it for frequent messages in both "
                   "directions (games, collaborative editing). It needs infrastructure that supports it.\n\n"
                   "WebRTC: peers talk directly to each other (video calls). A server called a signaling "
                   "server only introduces them. Overkill for chat.",
                   "Начните с самого простого, что подходит под требования.\n\n"
                   "Простой опрос: клиент спрашивает по таймеру. Подходит, если допустимы несколько секунд "
                   "задержки.\n\n"
                   "Long polling: сервер держит запрос открытым, пока не появятся данные. Работает на любой "
                   "HTTP-инфраструктуре, но каждому сообщению нужен новый запрос и новый круг по сети, поэтому "
                   "на оживлённых потоках он тормозит.\n\n"
                   "SSE: сервер стримит много сообщений по одному открытому HTTP-ответу. Только в одну сторону, "
                   "встроен в браузеры, переподключается сам и умеет отправлять `Last-Event-ID`. Некоторые прокси "
                   "буферизуют потоки, это неприятно отлаживать. Очень популярен для токенов AI-чатов.\n\n"
                   "WebSocket: двустороннее соединение, апгрейд от HTTP. Берите его для частых сообщений в обе "
                   "стороны (игры, совместное редактирование). Ему нужна поддерживающая инфраструктура.\n\n"
                   "WebRTC: участники общаются напрямую (видеозвонки). Сервер, называемый signaling-сервером, лишь "
                   "знакомит их. Для чата избыточно."),
             points=[
                 ("For our chat: SSE or WebSocket for receiving, plain HTTP POST for sending. Choose "
                  "WebSocket only if typing indicators or cursors need fast two-way traffic.",
                  "Для нашего чата: SSE или WebSocket для получения, обычный HTTP POST для отправки. WebSocket "
                  "берите, только если индикаторам набора текста или курсорам нужен быстрый двусторонний обмен."),
                 ("Say aloud: \"I start simple and upgrade if latency requires it.\" Interviewers like it.",
                  "Скажите вслух: \"Начну с простого и усложню, если этого потребует задержка\". Интервьюерам "
                  "это нравится."),
             ]),
        dict(title=("How does a message find the right server?", "Как сообщение находит нужный сервер?"),
             text=("Three ways to link the source of an update to the server that holds the user's connection.\n\n"
                   "Pull: nobody pushes. Clients poll a database. Simple, and the state is only in the "
                   "database, but there is delay and a lot of read load (1M clients polling every 10 seconds is "
                   "100K reads per second).\n\n"
                   "Consistent hashing: hash the `user_id` to pick the one connection server that owns this user. "
                   "A consistent hash ring means that when a server is added or removed, only a small share of "
                   "users move. To send, hash the receiver and call that server directly. Fast and no broker, "
                   "but the servers must agree on the ring, and moving a server means moving live connections.\n\n"
                   "Pub/sub: servers subscribe to channels (a room or a user), and the sender publishes. No "
                   "need to know where anyone is. One more hop and one more system, but it is simple and "
                   "flexible. Redis pub/sub holds millions of channels. Default to this in an interview.",
                   "Три способа связать источник обновления с сервером, который держит соединение "
                   "пользователя.\n\n"
                   "Pull: никто ничего не толкает. Клиенты опрашивают базу. Просто, состояние только в базе, но "
                   "есть задержка и много нагрузки на чтение (1 млн клиентов с опросом раз в 10 секунд - это "
                   "100 тыс. чтений в секунду).\n\n"
                   "Консистентное хеширование: хешируем `user_id` и выбираем единственный сервер соединений, "
                   "которому принадлежит пользователь. Кольцо консистентного хеширования гарантирует, что при "
                   "добавлении или удалении сервера переезжает лишь небольшая доля пользователей. Чтобы "
                   "отправить, хешируем получателя и обращаемся прямо к этому серверу. Быстро и без брокера, но "
                   "серверы должны согласовать кольцо, а перенос сервера означает перенос живых соединений.\n\n"
                   "Pub/sub: серверы подписываются на каналы (комната или пользователь), а отправитель "
                   "публикует. Знать, кто где находится, не нужно. Ещё один шаг и ещё одна система, но это "
                   "просто и гибко. Redis pub/sub выдерживает миллионы каналов. На интервью берите это по "
                   "умолчанию."),
             points=[
                 ("Channel per room: a room with members on all 100 servers means each message goes to all 100. "
                  "That is fine for 20-person rooms. For huge rooms, split the fan-out in tiers.",
                  "Канал на комнату: если участники комнаты сидят на всех 100 серверах, каждое сообщение уходит "
                  "на все 100. Для комнат по 20 человек нормально. Для огромных комнат разбейте рассылку на "
                  "уровни."),
                 ("Shard pub/sub by room id so one Redis node is not a bottleneck.",
                  "Шардируйте pub/sub по id комнаты, чтобы один узел Redis не стал узким местом."),
             ]),
        dict(title=("Reconnects, deploys and missed messages", "Переподключения, деплои и пропущенные сообщения"),
             text=("Long-lived connections break. A phone enters a tunnel, a server restarts, a deploy replaces "
                   "all servers. Plan for it.\n\n"
                   "Client side: when the connection drops, reconnect with a growing pause and a little "
                   "random jitter. Without jitter, 50,000 clients of a restarted server all reconnect at the "
                   "same second and knock over the next server (a thundering herd).\n\n"
                   "Catch-up: each message has an increasing id inside its room. On reconnect the client sends "
                   "the last id it saw. The server replays the gap from the database and then switches to "
                   "live pushes. Because replay reads from the database, nothing is lost.\n\n"
                   "Deploys: the simple way is to close old connections gently, a few at a time, and let "
                   "clients reconnect to new servers. Do not try to move live sockets between machines.",
                   "Долгоживущие соединения рвутся. Телефон заехал в тоннель, сервер перезапустился, деплой "
                   "заменил все серверы. К этому нужно быть готовыми.\n\n"
                   "На клиенте: когда соединение оборвалось, переподключайтесь с растущей паузой и небольшим "
                   "случайным разбросом (jitter). Без jitter 50 000 клиентов перезапущенного сервера "
                   "переподключатся в ту же секунду и положат следующий сервер (thundering herd, стадо).\n\n"
                   "Догоняющая синхронизация: у каждого сообщения есть возрастающий id внутри комнаты. При "
                   "переподключении клиент присылает последний увиденный id. Сервер воспроизводит пропуск из "
                   "базы и затем переключается на живую доставку. Поскольку воспроизведение читает из базы, "
                   "ничего не теряется.\n\n"
                   "Деплои: простой путь - мягко закрывать старые соединения по несколько штук и давать "
                   "клиентам переподключаться к новым серверам. Не пытайтесь переносить живые сокеты между "
                   "машинами."),
             points=[
                 ("Do not keep the only copy of a message in the pub/sub or in server memory.",
                  "Не держите единственную копию сообщения в pub/sub или в памяти сервера."),
                 ("Monitor: open connections per server, reconnect rate, delivery delay.",
                  "Мониторьте: открытые соединения на сервер, частоту переподключений, задержку доставки."),
             ]),
    ],
    hints=[
        ("If all 5M clients ask every 2 seconds, how many requests per second is that? How many are useful?",
         "Если все 5 млн клиентов спрашивают каждые 2 секунды, сколько это запросов в секунду? Сколько из них "
         "полезные?"),
        ("Who starts the conversation in plain HTTP? How can the server speak first?",
         "Кто начинает разговор в обычном HTTP? Как сделать так, чтобы сервер заговорил первым?"),
        ("The sender is on server A, the receiver on server B. How does the message get across?",
         "Отправитель на сервере A, получатель на сервере B. Как сообщению туда добраться?"),
        ("A server restarts and 100,000 clients reconnect. What do they ask for, and who is protected?",
         "Сервер перезапустился, и 100 000 клиентов переподключаются. Что они просят и кого это защищает?"),
    ],
    rubric=[
        ("Junior: knows polling and WebSocket by name, and understands that the server must push.",
         "Начинающий: знает опрос и WebSocket по названию и понимает, что сервер должен отправлять данные сам."),
        ("Mid-level: compares polling, long polling, SSE and WebSocket with reasons. Computes polling load and "
         "the number of connection servers.",
         "Middle: сравнивает опрос, long polling, SSE и WebSocket с доводами. Считает нагрузку от опроса и число "
         "серверов соединений."),
        ("Senior: solves the second hop with pub/sub or consistent hashing, saves to the database first, and "
         "explains the catch-up with `last_id`.",
         "Senior: решает второй переход через pub/sub или консистентное хеширование, сначала сохраняет в базу и "
         "объясняет догоняющую синхронизацию через `last_id`."),
        ("Staff: keeps the stateful tier thin, handles deploys and thundering herd, picks L4 vs L7 balancing, "
         "shards pub/sub and plans huge rooms.",
         "Staff: делает слой с состоянием тонким, учитывает деплои и thundering herd, выбирает балансировку L4 "
         "или L7, шардирует pub/sub и продумывает огромные комнаты."),
    ],
    pitfalls=[
        ("Jumping to WebSocket when polling or SSE is enough.",
         "Сразу брать WebSocket, когда достаточно опроса или SSE."),
        ("Forgetting the second hop: how the update gets from the source to the right connection server.",
         "Забыть про второй переход: как обновление попадает от источника на нужный сервер соединений."),
        ("Treating pub/sub as storage. It forgets messages, so the database must keep them.",
         "Считать pub/sub хранилищем. Он забывает сообщения, поэтому хранить их должна база."),
        ("No reconnect plan: no backoff, no jitter, no `last_id` catch-up.",
         "Нет плана переподключения: ни нарастающей паузы, ни jitter, ни догонки через `last_id`."),
    ],
    followups=[
        ("A room has 1 million members (a live stream). What changes?",
         "В комнате 1 миллион участников (прямой эфир). Что меняется?"),
        ("How would you show who is online (presence) without flooding the system?",
         "Как показать, кто онлайн (presence), не заваливая систему?"),
        ("How would you guarantee the order of messages in a room?",
         "Как гарантировать порядок сообщений в комнате?"),
    ],
    figures=[
        dict(svg=arch({"s": (0, 0, "Sender", "client"), "c": (1.3, 0, "Chat\nservice"),
                       "k": (2.6, 0, "Connection\nserver", "worker"), "r": (3.9, 0, "Receiver", "client")},
                      [("s", "c", "send"), ("c", "k", "hop 2"), ("k", "r", "hop 1")],
                      cw=135, bw=96),
             caption=("Every real-time design has two hops: from the source to the server (hop 2) and from that "
                      "server to the client (hop 1).",
                      "В любом дизайне реального времени есть два перехода: от источника к серверу (переход 2) и от "
                      "этого сервера к клиенту (переход 1)."),
             after="question"),
        dict(svg=arch({"u1": (0, 0, "User 1", "client"), "u2": (0, 1, "User 2", "client"), "u3": (0, 2, "User 3", "client"),
                       "lb": (1.3, 1, "L4 load\nbalancer", "lb"),
                       "a": (2.6, 0.4, "Conn. server A", "worker"), "b": (2.6, 1.6, "Conn. server B", "worker"),
                       "p": (3.9, 1, "Pub/sub", "cache")},
                      [("u1", "lb"), ("u2", "lb"), ("u3", "lb"), ("lb", "a"), ("lb", "b"),
                       ("a", "p", "", "both"), ("b", "p", "", "both")], cw=135, rh=64, bw=104),
             caption=("Users hold long-lived connections to server A or B. The servers hear each other through "
                      "pub/sub, so a message sent on A reaches users on B.",
                      "Пользователи держат долгие соединения с сервером A или B. Серверы слышат друг друга через "
                      "pub/sub, поэтому сообщение, отправленное на A, доходит до пользователей на B."),
             after=2),
        dict(svg=grid_table([["Option", "Direction", "Delay", "Pick it when"],
                             ["Polling", "client asks", "seconds", "a few seconds\nis fine"],
                             ["Long polling", "client asks", "~100 ms+", "rare events,\nplain HTTP only"],
                             ["SSE", "server to client", "~100 ms", "one-way stream,\nAI tokens"],
                             ["WebSocket", "both ways", "~100 ms", "frequent two-way\nmessages"],
                             ["WebRTC", "peer to peer", "lowest", "video / audio calls"]],
                            [100, 110, 80, 160], ch=34, hl=(3, 4)),
             caption=("Quick guide to the first hop. For our chat, SSE or WebSocket (highlighted) fits.",
                      "Краткая шпаргалка по первому переходу. Для нашего чата подходит SSE или WebSocket "
                      "(выделен)."),
             after="d1"),
        dict(svg=arch({"s": (0, 0.6, "Sender\n(server A)", "worker"), "p": (1.4, 0.6, "Channel\nroom:r7", "cache"),
                       "a": (2.8, 0, "Server A\n(2 users in r7)", "worker"), "b": (2.8, 1.2, "Server B\n(1 user in r7)", "worker"),
                       "c": (2.8, 2.4, "Server C\n(no user in r7)", "ext")},
                      [("s", "p", "publish"), ("p", "a", "deliver"), ("p", "b", "deliver"), ("p", "c", "not subscribed", "dash")],
                      cw=150, rh=66, bw=108),
             caption=("A channel per room. Only servers that have a member of the room subscribe, so server C "
                      "never sees these messages.",
                      "Канал на комнату. Подписываются только серверы, где есть участник комнаты, поэтому "
                      "сервер C этих сообщений не видит."),
             after="d2"),
        dict(svg=sequence(["Client", "Conn. server", "Database"],
                          [(0, 1, "connection lost", "dash"), (0, 0, "wait 1 s + jitter"),
                           (0, 1, "reconnect, last_id=1040"), (1, 2, "messages after 1040"),
                           (2, 1, "1041, 1042", "dash"), (1, 0, "replay 1041, 1042", "dash"),
                           (1, 0, "then live pushes", "dash")]),
             caption=("After a reconnect the client sends the last id it saw. The server fills the gap from "
                      "the database, then goes back to live pushes.",
                      "После переподключения клиент присылает последний увиденный id. Сервер заполняет пропуск "
                      "из базы и возвращается к живой доставке."),
             after="d3"),
    ],
)
