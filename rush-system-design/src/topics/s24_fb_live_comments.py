"""Facebook Live Comments (source: 24-breakdowns/08-fb-live-comments). Shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def _pages():
    """Two stacked rows of comment ids: offset paging repeats items, cursor paging does not."""
    cw, ch, x0 = 38, 28, 130
    ids = [52, 51, 50, 49, 48, 47, 46, 45]
    out = []

    def row(y, label, marks):
        out.append(text(4, y + ch / 2, label, 11, anchor="start", bold=True))
        for i, v in enumerate(ids):
            out.append(rect(x0 + i * cw, y, cw, ch, marks.get(i, "w")))
            out.append(text(x0 + i * cw + cw / 2, y + ch / 2, v, 12))

    out.append(text(4, 10, "Newest first. Page 1 showed 50, 49, 48; then 52 and 51 arrived. Page size 3.", 10.5,
                    anchor="start", italic=True))
    row(26, "Offset 3:", {3: "g", 4: "g", 5: "g"})
    out.append(text(x0, 66, "page 2 = 49, 48, 47: ids 49 and 48 are repeated", 10.5, anchor="start"))
    row(82, "Cursor <48:", {5: "g", 6: "g", 7: "g"})
    out.append(text(x0, 122, "page 2 = 47, 46, 45: no repeats, no gaps", 10.5, anchor="start"))
    return svg(x0 + len(ids) * cw + 6, 134, *out)


TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Real-time updates", "Pub/sub", "SSE vs WebSockets", "Pagination", "CDN"],
    title=("Design Facebook Live Comments", "Комментарии в прямом эфире (Facebook Live)"),
    statement=(
        "Design the comments of a live video, like Facebook Live. While a broadcaster streams, viewers write "
        "comments. Everyone who watches should see new comments appear almost at once. A viewer who joins late "
        "should also see what was written before.\n\n"
        "A comment must show up for other viewers in under 200 ms. Most videos have a few viewers, but one popular "
        "stream can have millions of viewers and thousands of comments per second.",
        "Спроектируйте комментарии к прямому эфиру, как в Facebook Live. Пока ведущий транслирует видео, зрители "
        "пишут комментарии. Все, кто смотрит, должны видеть новые комментарии почти сразу. Зритель, который "
        "зашёл позже, должен увидеть и то, что написали до него.\n\n"
        "Комментарий должен появиться у остальных зрителей меньше чем за 200 мс. У большинства эфиров мало "
        "зрителей, но у одного популярного могут быть миллионы зрителей и тысячи комментариев в секунду.",
    ),
    examples="""\
Scale / Масштаб:
  1M live videos at once, 50M viewers at once / 1 млн эфиров одновременно, 50 млн зрителей одновременно
  average video: ~50 viewers / в среднем ~50 зрителей на эфир
  mega stream: 1M viewers, 5,000 comments/s / мега-эфир: 1 млн зрителей, 5 000 комментариев/с
  delivery < 200 ms, availability over consistency / доставка < 200 мс, доступность важнее согласованности""",
    clarify=[
        ("What can a viewer do? Post a comment, see new comments live, and scroll up to see older ones. Replies and "
         "reactions are out of scope.",
         "Что может делать зритель? Писать комментарии, видеть новые в реальном времени и прокручивать вверх к "
         "старым. Ответы и реакции вне рамок задачи."),
        ("How fast must a comment reach viewers? Under 200 ms. People feel anything below that as instant.",
         "Как быстро комментарий должен дойти до зрителей? Меньше 200 мс. Всё, что быстрее, люди ощущают как "
         "мгновенное."),
        ("Consistency or availability? Availability. If one viewer sees a comment a little later than another, "
         "that is fine.",
         "Согласованность или доступность? Доступность. Если один зритель увидит комментарий чуть позже другого, "
         "это нормально."),
        ("Do we handle spam, moderation and auth? No, mention them at the end. The video itself is owned by "
         "another team.",
         "Нужны ли спам-фильтр, модерация и авторизация? Нет, упомяните их в конце. Само видео делает другая "
         "команда."),
    ],
    requirements=dict(
        functional=[
            ("A viewer can post a comment on a live video.",
             "Зритель может написать комментарий к прямому эфиру."),
            ("A viewer sees new comments while watching, without refreshing.",
             "Зритель видит новые комментарии во время просмотра, не обновляя страницу."),
            ("A viewer who joins late can load and scroll through older comments.",
             "Зритель, который зашёл позже, может загрузить и пролистать старые комментарии."),
        ],
        nonfunctional=[
            ("Scale: millions of live videos, thousands of comments per second on a single video.",
             "Масштаб: миллионы эфиров, тысячи комментариев в секунду на одном эфире."),
            ("Latency: under 200 ms from posting to appearing on screens.",
             "Задержка: меньше 200 мс от отправки до появления на экранах."),
            ("Availability over consistency: eventual consistency is fine.",
             "Доступность важнее согласованности: достаточно итоговой консистентности."),
        ],
        estimates=[
            ("Open connections: 50M viewers at once. One server holds about 100K connections, so we need about "
             "50M / 100K = 500 servers just for connections.",
             "Открытые соединения: 50 млн зрителей одновременно. Один сервер держит около 100 тыс. соединений, "
             "значит нужно около 50 млн / 100 тыс. = 500 серверов только под соединения."),
            ("Writes: 1M videos x 0.1 comment per second = about 100K comments per second. At about 200 bytes "
             "each that is 20 MB/s, or about 1.7 TB per day.",
             "Записи: 1 млн эфиров x 0,1 комментария в секунду = около 100 тыс. комментариев в секунду. "
             "При ~200 байт на комментарий это 20 МБ/с, то есть около 1,7 ТБ в сутки."),
            ("Fan-out (one message copied to many receivers): 100K comments/s x 50 viewers = about 5M deliveries "
             "per second. Reads are about 50 times heavier than writes.",
             "Fan-out (одно сообщение копируется многим получателям): 100 тыс. комментариев/с x 50 зрителей = "
             "около 5 млн доставок в секунду. Чтений примерно в 50 раз больше, чем записей."),
            ("Mega stream: 5,000 comments/s x 1M viewers = 5 billion deliveries per second. This cannot work, so "
             "we must deliver less, not more.",
             "Мега-эфир: 5 000 комментариев/с x 1 млн зрителей = 5 млрд доставок в секунду. Так не получится, "
             "поэтому нужно доставлять меньше, а не больше."),
        ],
    ),
    api=dict(
        text=("One call to write, one to read history. The user id is never in the body: the server takes it from "
              "the auth token (JWT or session), so nobody can post as someone else.",
              "Один запрос на запись и один на чтение истории. Идентификатора пользователя в теле нет: сервер берёт "
              "его из токена (JWT или сессии), поэтому писать от чужого имени нельзя."),
        code="""\
POST /comments/{liveVideoId}
Header: Authorization: <JWT>
{ "message": "Cool video!" }

GET /comments/{liveVideoId}?cursor={last_comment_id}&pageSize=10   // older comments
GET /comments/{liveVideoId}?since={last_comment_id}                // newer, for catch-up
GET /stream/{liveVideoId}        // SSE: server pushes new comments""",
    ),
    data_model=dict(
        text=("One table. The partition key is the video, the sort key is the comment id. Ids grow with time, so "
              "\"the newest comments of this video\" is one cheap range read in a key-value store such as DynamoDB.",
              "Одна таблица. Ключ партиции - эфир, ключ сортировки - id комментария. Id растут со временем, поэтому "
              "\"последние комментарии этого эфира\" - это один дешёвый диапазонный запрос в key-value базе вроде "
              "DynamoDB."),
        code="""\
comments
  live_video_id   PARTITION KEY
  comment_id      SORT KEY   -- time-ordered id (e.g. timestamp + sequence)
  user_id
  message
  created_at""",
    ),
    solutions=[
        dict(name=("Weak: clients poll the database", "Слабо: клиенты опрашивают базу"),
             text=("A comment service writes comments to the database. Every viewer asks every second or so: "
                   "\"give me comments newer than the last one I have\". This is called polling.\n\n"
                   "It is simple and it works for a demo.",
                   "Сервис комментариев пишет их в базу. Каждый зритель раз в секунду спрашивает: \"дай комментарии "
                   "новее последнего, который у меня есть\". Это называется polling (опрос).\n\n"
                   "Просто, и для демо работает."),
             points=[
                 ("Most requests return nothing. 50M viewers x 1 request per second is 50M queries per second "
                  "against the database.",
                  "Большинство запросов возвращают пустоту. 50 млн зрителей x 1 запрос в секунду - это 50 млн "
                  "запросов в секунду к базе."),
                 ("Latency is bad: on average a comment waits half the polling interval. To get under 200 ms we "
                  "would have to poll every few milliseconds, which is impossible.",
                  "Задержка плохая: в среднем комментарий ждёт полпериода опроса. Чтобы уложиться в 200 мс, нужно "
                  "опрашивать каждые несколько миллисекунд, а это невозможно."),
             ]),
        dict(name=("Good: push comments over SSE", "Хорошо: пушим комментарии через SSE"),
             text=("Flip the direction: the server pushes. Each viewer opens one long-lived HTTP connection and the "
                   "server writes new comments into it. This is Server-Sent Events (SSE): a one-way stream from the "
                   "server to the browser over plain HTTP.\n\n"
                   "Why not WebSockets (a two-way channel)? Viewers read a lot and write almost never, so we do not "
                   "need two ways. Posting stays a normal `POST`. SSE is simpler, works over HTTP and reconnects by "
                   "itself.\n\n"
                   "The comment service keeps a map in memory: video id -> list of open connections. On a new "
                   "comment it writes to every connection of that video.",
                   "Меняем направление: пушит сервер. Каждый зритель открывает одно долгое HTTP-соединение, и "
                   "сервер пишет в него новые комментарии. Это Server-Sent Events (SSE): односторонний поток от "
                   "сервера к браузеру по обычному HTTP.\n\n"
                   "Почему не WebSocket (двусторонний канал)? Зрители много читают и почти не пишут, двусторонний "
                   "канал не нужен. Отправка остаётся обычным `POST`. SSE проще, работает по HTTP и сам "
                   "переподключается.\n\n"
                   "Сервис хранит в памяти карту: id эфира -> список открытых соединений. При новом комментарии он "
                   "пишет в каждое соединение этого эфира."),
             points=[
                 ("No wasted requests and low latency: the comment leaves the server the moment it is saved.",
                  "Нет лишних запросов и низкая задержка: комментарий уходит сразу после сохранения."),
                 ("Problem: one server holds about 100K connections, but we have 50M viewers. With 500 servers, "
                  "viewers of one video land on different servers and a server cannot see the others' connections.",
                  "Проблема: один сервер держит около 100 тыс. соединений, а зрителей 50 млн. На 500 серверах "
                  "зрители одного эфира попадают на разные серверы, и сервер не видит чужих соединений."),
             ]),
        dict(name=("Strong: realtime servers + pub/sub, with a CDN for mega streams",
                   "Сильно: realtime-серверы + pub/sub, а для мега-эфиров CDN"),
             text=("Split the system in two. The Comment Service handles `POST` and storage. Many Realtime "
                   "Messaging Servers hold the SSE connections. Between them sits pub/sub: a message hub where one "
                   "side publishes to a named channel and every server subscribed to that channel receives a copy.\n\n"
                   "Flow: save the comment, publish it to the channel of that video, every realtime server that has "
                   "viewers of the video gets it and writes it to its own connections. A cache keeps the last few "
                   "minutes of comments for catching up. For a mega stream we switch delivery to a CDN snapshot "
                   "(deep dive 3).",
                   "Делим систему на две части. Сервис комментариев принимает `POST` и хранит данные. Много "
                   "Realtime-серверов держат SSE-соединения. Между ними стоит pub/sub: центр сообщений, где одна "
                   "сторона публикует в именованный канал, а каждый подписанный на канал сервер получает копию.\n\n"
                   "Поток такой: сохранили комментарий, опубликовали в канал этого эфира, каждый realtime-сервер, у "
                   "которого есть зрители этого эфира, получил его и записал в свои соединения. Кэш хранит "
                   "последние несколько минут комментариев для догона. Для мега-эфира переключаем доставку на "
                   "снапшоты через CDN (разбор 3)."),
             points=[
                 ("Reads and writes scale separately: 500 realtime servers, a few comment servers.",
                  "Чтение и запись масштабируются отдельно: 500 realtime-серверов и несколько серверов "
                  "комментариев."),
                 ("Redis pub/sub fits: it is fast and cheap to subscribe and unsubscribe. Messages are not kept, "
                  "but that is fine, the database has every comment.",
                  "Redis pub/sub подходит: он быстрый, подписаться и отписаться дёшево. Сообщения он не хранит, но "
                  "это нормально, все комментарии лежат в базе."),
                 ("Trade-off: more moving parts, and a viewer's server may receive channels it does not need (deep "
                  "dive 2).",
                  "Компромисс: больше подвижных частей, а сервер может получать каналы, которые ему не нужны "
                  "(разбор 2)."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we load older comments (pagination)?",
                    "Как загружать старые комментарии (пагинация)?"),
             text=("A late viewer scrolls up, so we load comments in pages. There are two ways.\n\n"
                   "Offset: \"skip 30, give 10\". It is slow, because the database counts past all skipped rows. "
                   "Worse, it is unstable. New comments arrive all the time and push everything down, so the "
                   "next page repeats comments you have already seen.\n\n"
                   "Cursor: \"give 10 comments older than id X\", where X is the oldest id on the screen. The "
                   "database jumps straight to X using the sort key. New comments do not change the answer. The "
                   "cost does not grow with the history size.\n\n"
                   "Use the cursor.",
                   "Опоздавший зритель листает вверх, поэтому комментарии грузим страницами. Способов два.\n\n"
                   "Offset: \"пропусти 30, дай 10\". Это медленно: база считает все пропущенные строки. А хуже "
                   "то, что это нестабильно. Новые комментарии приходят постоянно и сдвигают всё вниз, поэтому "
                   "следующая страница повторяет уже виденные комментарии.\n\n"
                   "Cursor (курсор): \"дай 10 комментариев старше id X\", где X - самый старый id на экране. "
                   "База сразу прыгает к X по ключу сортировки. Новые комментарии ответ не меняют. Цена не "
                   "растёт с размером истории.\n\n"
                   "Берите курсор."),
             points=[
                 ("The cursor is just the last comment id the client has: no server state is needed.",
                  "Курсор - это просто последний id у клиента: состояние на сервере не нужно."),
                 ("Each new page still costs one database query, so cache the newest page of hot videos.",
                  "Каждая новая страница всё равно стоит одного запроса к базе, поэтому кэшируйте свежую страницу "
                  "популярных эфиров."),
             ]),
        dict(title=("How do realtime servers get the right comments?",
                    "Как realtime-серверы получают нужные комментарии?"),
             text=("Take plain pub/sub with one channel for everything. Every realtime server receives every "
                   "comment of every video, though most of them have no viewers of that video. That is wasted "
                   "work. Better ideas:\n\n"
                   "Channels per video group: put comments into N channels with `hash(liveVideoId) % N` (a channel "
                   "per video would be too many for some tools). A server subscribes only to channels it needs.\n\n"
                   "Co-locate viewers: a Layer 7 load balancer (it can read the request path) uses consistent "
                   "hashing on the video id. All viewers of one video land on the same few servers, so each "
                   "server needs only a few channels.\n\n"
                   "Dispatcher: instead of pub/sub, a small service remembers which servers hold viewers of which "
                   "video and sends the comment only there. It is smart but the map must stay fresh.\n\n"
                   "Pub/sub with co-location is simpler and has fewer corner cases. Start there.",
                   "Возьмём простой pub/sub с одним каналом на всё. Каждый realtime-сервер получает каждый "
                   "комментарий каждого эфира, хотя у большинства нет зрителей этого эфира. Это лишняя работа. "
                   "Идеи получше:\n\n"
                   "Каналы по группам эфиров: раскладываем комментарии в N каналов через `hash(liveVideoId) % N` "
                   "(канал на каждый эфир - слишком много для некоторых систем). Сервер подписывается только на "
                   "нужные ему каналы.\n\n"
                   "Держим зрителей рядом: балансировщик уровня 7 (он умеет читать путь запроса) применяет "
                   "консистентное хеширование по id эфира. Все зрители одного эфира попадают на несколько одних и "
                   "тех же серверов, и каждому серверу нужно мало каналов.\n\n"
                   "Dispatcher: вместо pub/sub небольшой сервис помнит, на каких серверах сидят зрители какого "
                   "эфира, и отправляет комментарий только туда. Умно, но карту нужно держать свежей.\n\n"
                   "Pub/sub с группировкой зрителей проще и имеет меньше особых случаев. Начинайте с него."),
             points=[
                 ("Servers keep a local map `liveVideoId -> open connections` and update it on connect and "
                  "disconnect.",
                  "Серверы держат локальную карту `liveVideoId -> открытые соединения` и обновляют её при "
                  "подключении и отключении."),
                 ("Kafka scales well but is awkward when users keep switching videos. Redis pub/sub handles "
                  "changing subscriptions easily.",
                  "Kafka хорошо масштабируется, но неудобна, когда зрители постоянно переключают эфиры. Redis "
                  "pub/sub легко справляется со сменой подписок."),
             ]),
        dict(title=("What if one stream has millions of viewers?",
                    "Что, если у одного эфира миллионы зрителей?"),
             text=("5,000 comments per second means a comment lives on screen for about 4 ms if the chat shows 20 "
                   "lines. Nobody can read that. People do not read, they feel the \"vibe\" of the crowd. So we "
                   "can deliver less.\n\n"
                   "Sampling: send each viewer only a slice of the stream. At 100 comments/s keep 50%, at 5,000 "
                   "comments/s keep 1-2%. Every viewer gets a readable, roughly constant number of comments per "
                   "second. We can favour comments from friends or verified users. But we still keep millions "
                   "of open SSE connections.\n\n"
                   "CDN snapshots: stop pushing. Every second the server writes the last 100-200 comments of this "
                   "stream as one small file to a CDN (a network of caches near users). Clients fetch that file "
                   "every second and animate the new comments smoothly. A CDN exists to serve one file to "
                   "millions of people, so the origin sees about one request per edge location per second. "
                   "The delay grows to 1-2 s, which is fine here.",
                   "5 000 комментариев в секунду означают, что при чате на 20 строк комментарий живёт на экране "
                   "около 4 мс. Прочитать это невозможно. Люди не читают, а чувствуют \"атмосферу\" толпы. "
                   "Значит, можно доставлять меньше.\n\n"
                   "Сэмплирование: каждому зрителю шлём только часть потока. При 100 комментариях/с оставляем "
                   "50%, при 5 000 комментариях/с - 1-2%. Каждый зритель получает читаемое, примерно постоянное "
                   "число комментариев в секунду. Можно отдавать приоритет друзьям и верифицированным "
                   "пользователям. Но миллионы открытых SSE-соединений остаются.\n\n"
                   "Снапшоты через CDN: перестаём пушить. Раз в секунду сервер записывает последние 100-200 "
                   "комментариев эфира одним маленьким файлом в CDN (сеть кэшей рядом с пользователями). Клиенты "
                   "раз в секунду скачивают файл и плавно анимируют новые комментарии. CDN создан, чтобы отдавать "
                   "один файл миллионам людей, поэтому к источнику приходит примерно один запрос в секунду от "
                   "каждой точки присутствия. Задержка вырастает до 1-2 с, и здесь это допустимо."),
             points=[
                 ("Switch modes automatically, for example above 100K viewers or 500 comments/s. Add hysteresis "
                  "(different thresholds up and down) so the mode does not flap.",
                  "Режим переключается автоматически, например при более 100 тыс. зрителей или 500 комментариях/с. "
                  "Добавьте гистерезис (разные пороги вверх и вниз), чтобы режим не дёргался."),
                 ("A user sees their own comment at once because the client inserts it locally.",
                  "Свой комментарий пользователь видит сразу, потому что клиент вставляет его локально."),
             ]),
        dict(title=("What if a viewer loses the connection?",
                    "Что, если у зрителя оборвалась связь?"),
             text=("Mobile networks are flaky: tunnels, switching Wi-Fi to LTE, a backgrounded app. If we do "
                   "nothing, comments posted during the gap are lost for that viewer.\n\n"
                   "SSE helps: every event carries an id (the comment id). After a drop, the browser reconnects "
                   "and sends the header `Last-Event-ID`. The server replays what was missed from a Redis cache of "
                   "the recent comments (the new connection may land on a different server, so the cache must be "
                   "shared).\n\n"
                   "Limit the replay: for example the last 5 minutes. For longer gaps just show the latest page "
                   "and a message like \"you missed 47 comments\". The client removes duplicates by comment id.",
                   "Мобильные сети нестабильны: туннели, переключение с Wi-Fi на LTE, приложение ушло в фон. Если "
                   "ничего не делать, комментарии за время разрыва для зрителя потеряются.\n\n"
                   "SSE помогает: у каждого события есть id (id комментария). После обрыва браузер "
                   "переподключается и шлёт заголовок `Last-Event-ID`. Сервер повторяет пропущенное из "
                   "Redis-кэша с недавними комментариями (новое соединение может попасть на другой сервер, "
                   "поэтому кэш общий).\n\n"
                   "Ограничьте повтор: например, последние 5 минут. Для более долгих разрывов просто покажите "
                   "свежую страницу и сообщение вроде \"вы пропустили 47 комментариев\". Дубликаты клиент убирает "
                   "по id комментария."),
             points=[
                 ("On mobile, disconnect on purpose when the app goes to the background and catch up when it "
                  "returns: this saves battery.",
                  "На мобильных отключайтесь намеренно, когда приложение уходит в фон, и догоняйте при возврате: "
                  "это экономит батарею."),
             ]),
    ],
    hints=[
        ("How often would viewers have to poll to get under 200 ms, and how many queries is that?",
         "Как часто зрителям пришлось бы опрашивать сервер, чтобы уложиться в 200 мс, и сколько это запросов?"),
        ("Viewers mostly read and rarely write. Which transport is enough: WebSocket or SSE?",
         "Зрители в основном читают и редко пишут. Какого транспорта достаточно: WebSocket или SSE?"),
        ("Two viewers of one video sit on different servers. How does a comment reach both?",
         "Двое зрителей одного эфира сидят на разных серверах. Как комментарий дойдёт до обоих?"),
        ("Can a human read 5,000 comments per second? What does that suggest about delivery?",
         "Может ли человек прочитать 5 000 комментариев в секунду? Что это говорит о доставке?"),
    ],
    rubric=[
        ("Junior: POST and GET endpoints, a database for comments, and polling as a first working idea.",
         "Начинающий: запросы POST и GET, база для комментариев и опрос как первая рабочая идея."),
        ("Mid-level: explains why polling does not scale, chooses SSE with reasons, and knows cursor "
         "pagination beats offset.",
         "Middle: объясняет, почему опрос не масштабируется, выбирает SSE с обоснованием и знает, что "
         "курсорная пагинация лучше offset."),
        ("Senior: solves the multi-server problem with pub/sub and viewer co-location, and handles reconnects "
         "with `Last-Event-ID` and a bounded replay.",
         "Senior: решает проблему нескольких серверов через pub/sub и группировку зрителей, обрабатывает "
         "переподключения через `Last-Event-ID` и ограниченный повтор."),
        ("Staff: recognises that mega streams need a different model (sampling, CDN snapshots with hysteresis), "
         "and sizes everything from numbers.",
         "Staff: понимает, что мега-эфирам нужна другая модель (сэмплирование, снапшоты в CDN с гистерезисом), "
         "и оценивает всё от цифр."),
    ],
    pitfalls=[
        ("Using offset pagination on a feed that grows every second: users see repeated comments.",
         "Использовать offset-пагинацию в ленте, которая растёт каждую секунду: пользователи видят повторы."),
        ("Choosing WebSockets by habit, without noticing the read/write imbalance.",
         "Выбирать WebSocket по привычке, не заметив перекос между чтением и записью."),
        ("Forgetting that viewers of one video are on different servers.",
         "Забыть, что зрители одного эфира сидят на разных серверах."),
        ("Trying to push every comment to millions of viewers instead of sampling or caching.",
         "Пытаться пушить каждый комментарий миллионам зрителей вместо сэмплирования или кэширования."),
    ],
    followups=[
        ("How would you add replies and reactions to comments?",
         "Как бы вы добавили ответы и реакции на комментарии?"),
        ("Where would spam filtering and moderation fit, and how would they affect the 200 ms budget?",
         "Где разместить фильтр спама и модерацию и как они повлияют на бюджет в 200 мс?"),
        ("How would you keep the system working if one region goes down?",
         "Как сохранить работу системы, если выйдет из строя целый регион?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.5, "Viewers", "client"), "s": (1.4, 0.5, "Comment\nservice"),
                       "d": (2.8, 0.5, "Comments DB", "db")},
                      [("c", "s", "POST / poll", "both"), ("s", "d", "write / read", "both")]),
             caption=("Polling: every viewer keeps asking the database for new comments. Most answers are empty.",
                      "Опрос: каждый зритель постоянно спрашивает базу о новых комментариях. Большинство ответов "
                      "пустые."),
             after=1),
        dict(svg=arch({"v": (0, 0, "Viewers\n(SSE)", "client"), "w": (1, 0, "Comment\nservice"),
                       "p": (2, 0, "Pub/sub", "queue"), "d": (1, 1.5, "Comments DB", "db"),
                       "r": (2, 1.5, "Realtime\nservers", "worker"), "k": (3, 1.5, "Recent\ncache", "cache")},
                      [("v", "w", "POST"), ("w", "p", "publish"), ("w", "d", "save"), ("p", "r", "subscribe"),
                       ("r", "v", "SSE push"), ("r", "k", "replay", "dash both")], cw=150, bw=90),
             caption=("Strong design (behind an L7 load balancer): save the comment, publish it to a channel, and each "
                      "realtime server writes it to its own SSE connections.",
                      "Сильный вариант (за балансировщиком L7): комментарий сохраняется, публикуется в канал, и каждый "
                      "realtime-сервер пишет его в свои SSE-соединения."),
             after=3),
        dict(svg=_pages(),
             caption=("Why offset breaks: after 2 new comments, offset=3 repeats ids 49 and 48. The cursor "
                      "\"id < 48\" does not.",
                      "Почему ломается offset: после 2 новых комментариев offset=3 повторяет id 49 и 48. Курсор "
                      "\"id < 48\" не повторяет."),
             after="d1"),
        dict(svg=arch({"w": (0, 0, "Comment\nservice"), "b": (1, 0, "Ring buffer\n(last 200)", "cache"),
                       "o": (2, 0, "CDN origin", "blob"), "e": (3, 0, "CDN edges", "lb"),
                       "v": (3, 1.5, "Viewers\n(poll 1/s)", "client")},
                      [("w", "b", "every\ncomment"), ("b", "o", "snapshot\nper second"), ("o", "e", "cache"),
                       ("v", "e", "GET snapshot", "both")], cw=150, bw=90),
             caption=("Mega stream: the server writes one snapshot per second, the CDN serves it to millions of "
                      "viewers. Delay is 1-2 s.",
                      "Мега-эфир: сервер раз в секунду пишет один снапшот, CDN раздаёт его миллионам зрителей. "
                      "Задержка 1-2 с."),
             after="d3"),
        dict(svg=sequence(["Viewer", "Realtime server", "Redis cache"], cw=170, msgs=
                          [(0, 1, "SSE connected"), (1, 0, "comment 41", "dash"), (1, 0, "comment 42", "dash"),
                           (0, 0, "connection lost"), (0, 1, "reconnect, Last-Event-ID: 42"),
                           (1, 2, "comments after 42?"), (2, 1, "43, 44, 45", "dash"),
                           (1, 0, "replay 43-45, then live", "dash")]),
             caption=("Reconnect: the viewer sends the last id it saw, and the server replays the gap from the "
                      "shared cache.",
                      "Переподключение: зритель присылает последний виденный id, сервер повторяет пропущенное из "
                      "общего кэша."),
             after="d4"),
    ],
)
