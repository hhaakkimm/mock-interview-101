"""Fundamentals: API design, framed as an interview question about a ticket-booking API."""
from figs import *
from sdfigs import *


def _cells(labels, y, marks=None, cell=36, x0=2):
    """One row of labelled cells for the pagination figure. marks {i: fill}."""
    marks = marks or {}
    out = []
    for i, s in enumerate(labels):
        m = marks.get(i, "w")
        out.append(rect(x0 + i * cell, y, cell, 28, m))
        out.append(text(x0 + i * cell + cell / 2, y + 14, s, 11, fill="#fff" if m == "k" else "#000"))
    return "".join(out)


def _offset_fig():
    before = ["E10", "E9", "E8", "E7", "E6", "E5", "E4", "E3", "E2", "E1"]
    after = ["E11"] + before
    o = [text(2, 10, "1. Page 1 = offset 0, limit 5: E10 ... E6", 12, anchor="start", bold=True),
         _cells(before, 22, {0: "g", 1: "g", 2: "g", 3: "g", 4: "g"}),
         text(2, 76, "2. A new event E11 appears. Every row shifts one place down.", 12, anchor="start", bold=True),
         text(2, 98, "3. Page 2 = offset 5, limit 5:", 12, anchor="start", bold=True),
         _cells(after, 110, {5: "d", 6: "g", 7: "g", 8: "g", 9: "g"}),
         line(2 + 5 * 36 + 18, 150, 2 + 5 * 36 + 18, 168, arrow=True),
         text(2 + 5 * 36 + 18, 178, "E6 again: the user sees it twice", 12, bold=True)]
    return svg(410, 192, *o)


TOPIC = dict(
    level="Easy",
    group="Fundamentals",
    topics=["API design", "REST", "Pagination", "Idempotency"],
    title=("API Design", "Проектирование API"),
    statement=(
        "You are building the API for a concert ticket app (like Ticketmaster). Users browse events, look at the "
        "tickets that are still free and book them. A mobile app and a website will call your API.\n\n"
        "A first draft already exists: `GET /getAllEvents` and `POST /bookTickets`. In testing, two things went "
        "wrong. The app froze, because `getAllEvents` returned every event in one response. And a user on a bad "
        "network tapped \"Book\", the request timed out, the app tried again, and the user was charged twice.\n\n"
        "Redesign the API so that it is clean, cannot be used to crash the server, and is safe to retry.",
        "Вы делаете API для приложения по продаже билетов на концерты (вроде Ticketmaster). Пользователи листают "
        "события, смотрят свободные билеты и бронируют их. API будут вызывать мобильное приложение и сайт.\n\n"
        "Черновик уже есть: `GET /getAllEvents` и `POST /bookTickets`. На тестах всплыли две проблемы. Приложение "
        "зависло, потому что `getAllEvents` отдал все события одним ответом. А пользователь с плохой сетью "
        "нажал \"Забронировать\", запрос завис, приложение повторило его, и деньги списали дважды.\n\n"
        "Перепроектируйте API так, чтобы оно было аккуратным, не позволяло уронить сервер и безопасно "
        "переживало повторы запросов.",
    ),
    examples="""\
Scale / Масштаб:
  2M events, ~1 KB each / 2 млн событий, по ~1 КБ
  ~10 bookings per second / ~10 бронирований в секунду
  1 in 100 requests times out / 1 запрос из 100 завис по таймауту
  old mobile apps live for years / старые версии приложения живут годами""",
    clarify=[
        ("Who calls the API? A mobile app and a website now, maybe partners later. So the API must be simple and "
         "usable from any language.",
         "Кто вызывает API? Сейчас мобильное приложение и сайт, позже, возможно, партнёры. Значит, API должно "
         "быть простым и работать из любого языка."),
        ("Do we need live updates of the seat map? No. The app can ask again. Real-time (WebSocket) is out of "
         "scope.",
         "Нужны ли живые обновления схемы мест? Нет, приложение может спросить ещё раз. Real-time (WebSocket) за "
         "рамками задачи."),
        ("Who may see and cancel a booking? Only its owner. Users log in and send a token with every request.",
         "Кто может видеть и отменять бронь? Только её владелец. Пользователи входят в систему и шлют токен с "
         "каждым запросом."),
        ("Can we break old clients? No. Some people never update the app, so old versions must keep working.",
         "Можно ли ломать старых клиентов? Нет. Некоторые никогда не обновляют приложение, поэтому старые версии "
         "должны продолжать работать."),
    ],
    requirements=dict(
        functional=[
            ("List events, with filters such as city and date.",
             "Показать список событий с фильтрами, например по городу и дате."),
            ("Show the free tickets of one event.", "Показать свободные билеты одного события."),
            ("Book tickets for an event; view and cancel my own bookings.",
             "Забронировать билеты на событие; смотреть и отменять свои брони."),
        ],
        nonfunctional=[
            ("A retried request never creates a second booking or a second charge.",
             "Повторный запрос никогда не создаёт вторую бронь и второе списание."),
            ("Every list is paginated, with a hard limit on the page size.",
             "Каждый список разбит на страницы, у размера страницы есть жёсткий потолок."),
            ("Every endpoint checks who the caller is and what they may do.",
             "Каждый запрос проверяет, кто вызывает и что ему разрешено."),
            ("Adding features must not break old clients.",
             "Новые возможности не должны ломать старых клиентов."),
        ],
        estimates=[
            ("The whole event list: 2M events x 1 KB = about 2 GB in one response. That is why the app froze.",
             "Весь список событий: 2 млн x 1 КБ = около 2 ГБ одним ответом. Поэтому приложение и зависло."),
            ("One page of 20 events is about 20 KB. That loads in a blink even on a slow network.",
             "Одна страница из 20 событий - около 20 КБ. Она грузится мгновенно даже по медленной сети."),
            ("Retries: 10 bookings per second x 1% timeouts = 0.1 per second, about 8,600 possible double charges "
             "per day.",
             "Повторы: 10 броней в секунду x 1% таймаутов = 0,1 в секунду, то есть около 8 600 возможных двойных "
             "списаний в день."),
        ],
    ),
    api=dict(
        text=("The final API. Resources are plural nouns, the method says what we do, and the version is in the "
              "path.",
              "Итоговое API. Ресурсы - существительные во множественном числе, метод говорит, что мы делаем, "
              "версия стоит в пути."),
        code="""\
GET    /v1/events?city=NYC&date=2027-05-01&limit=20&cursor=...
GET    /v1/events/{id}
GET    /v1/events/{id}/tickets
POST   /v1/events/{id}/bookings        Idempotency-Key: <uuid>
GET    /v1/bookings/{id}
DELETE /v1/bookings/{id}
GET    /v1/users/me/bookings

POST body: { "tickets": [{ "section": "VIP", "quantity": 2 }] }
Error:     { "error": { "code": "SEAT_UNAVAILABLE", "message": "Only 1 VIP seat left" } }""",
    ),
    data_model=dict(
        text=("One extra table makes retries safe: it remembers the result of every request that carried an "
              "idempotency key.",
              "Одна дополнительная таблица делает повторы безопасными: она помнит результат каждого запроса с "
              "ключом идемпотентности."),
        code="""\
idempotency_keys
  key          PRIMARY KEY      -- UNIQUE: two requests cannot both insert it
  user_id
  request_hash                  -- to detect a reused key with a different body
  response     (status + body of the first answer)
  created_at                    -- delete after ~24 hours""",
    ),
    solutions=[
        dict(name=("Weak: action-style endpoints, no limits, no retry protection",
                   "Слабо: эндпоинты-действия, без лимитов и без защиты от повторов"),
             text=("Each feature gets its own endpoint named after an action: `GET /getAllEvents`, "
                   "`POST /bookTickets`, `POST /cancelBooking`. Lists return everything. Errors come back as "
                   "`200 OK` with `\"success\": false` in the body.\n\n"
                   "It works in a demo. In production it falls over, as the story in the question showed.",
                   "Для каждой функции свой эндпоинт с именем-действием: `GET /getAllEvents`, "
                   "`POST /bookTickets`, `POST /cancelBooking`. Списки отдают всё целиком. Ошибки приходят как "
                   "`200 OK` с `\"success\": false` в теле.\n\n"
                   "В демо это работает. В продакшене всё падает, как и показала история в условии."),
             points=[
                 ("Verbs in the URL give you endless names, and nobody can guess the next one.",
                  "Глаголы в адресе дают бесконечное число имён, и следующее никто не угадает."),
                 ("No pagination: the answer can be 2 GB, so one request can take the server down.",
                  "Нет пагинации: ответ может весить 2 ГБ, и один запрос способен положить сервер."),
                 ("`200 OK` for an error breaks every tool and cache that trusts status codes.",
                  "`200 OK` для ошибки ломает все инструменты и кэши, которые доверяют кодам статуса."),
                 ("A retry of `bookTickets` books twice.",
                  "Повтор `bookTickets` бронирует дважды."),
             ]),
        dict(name=("Good: REST resources, status codes, offset pagination",
                   "Хорошо: REST-ресурсы, коды статусов, пагинация через offset"),
             text=("Think in things, not actions. The things are events, tickets and bookings, so the URLs are "
                   "`/events`, `/events/{id}/tickets`, `/events/{id}/bookings`. The HTTP method is the action: "
                   "`GET` reads, `POST` creates, `DELETE` removes.\n\n"
                   "Use honest status codes: `200` ok, `201` created, `400` bad input, `401` not logged in, `403` "
                   "not allowed, `404` not found, `409` conflict, `5xx` our fault. Errors share one shape.\n\n"
                   "Every list takes `?limit=20&offset=40`, and the server caps `limit` at 100.",
                   "Думайте вещами, а не действиями. Вещи здесь - события, билеты и брони, поэтому адреса такие: "
                   "`/events`, `/events/{id}/tickets`, `/events/{id}/bookings`. Действие - это HTTP-метод: "
                   "`GET` читает, `POST` создаёт, `DELETE` удаляет.\n\n"
                   "Используйте честные коды статусов: `200` успех, `201` создано, `400` плохой ввод, `401` не "
                   "вошли, `403` нельзя, `404` не найдено, `409` конфликт, `5xx` наша вина. Ошибки имеют одну общую "
                   "форму.\n\n"
                   "Каждый список принимает `?limit=20&offset=40`, а сервер ограничивает `limit` числом 100."),
             points=[
                 ("Cleaner and predictable. Someone who has seen `/events` can guess `/venues`.",
                  "Чище и предсказуемо. Кто видел `/events`, тот угадает `/venues`."),
                 ("Offset pagination has two problems: shifting pages and slow deep pages (see deep dive 1).",
                  "У пагинации через offset две проблемы: страницы \"съезжают\" и глубокие страницы медленные "
                  "(см. deep dive 1)."),
                 ("Still unsafe to retry: `POST` is not idempotent.",
                  "Повторы по-прежнему небезопасны: `POST` не идемпотентен."),
             ]),
        dict(name=("Strong: cursors, idempotency keys, versioning and auth",
                   "Сильно: курсоры, ключи идемпотентности, версии и авторизация"),
             text=("Start from the good design and fix its weak spots.\n\n"
                   "Pagination uses a cursor instead of an offset. Booking requests carry an "
                   "`Idempotency-Key` header, and the server stores the first result under that key. The URL starts "
                   "with `/v1`. Every endpoint requires a token (JWT) unless it is marked public, and the server "
                   "checks that the caller owns the booking they touch. A rate limit protects the whole API.",
                   "Берём хороший вариант и чиним его слабые места.\n\n"
                   "Пагинация идёт через курсор, а не offset. Запросы бронирования несут заголовок "
                   "`Idempotency-Key`, и сервер сохраняет первый результат под этим ключом. Адрес начинается с "
                   "`/v1`. Каждый эндпоинт требует токен (JWT), если он не помечен публичным, а сервер проверяет, "
                   "что вызывающий владеет бронью, к которой обращается. Ограничение частоты запросов защищает всё "
                   "API."),
             points=[
                 ("Both original bugs are gone: no giant lists, no double charges.",
                  "Обе исходные проблемы исчезли: нет гигантских списков и нет двойных списаний."),
                 ("Cost: an extra table and a little code on the server. Worth it for payments and bookings.",
                  "Цена: дополнительная таблица и немного кода на сервере. Для платежей и бронирований это "
                  "оправдано."),
             ]),
    ],
    deep_dives=[
        dict(title=("Offset or cursor pagination?", "Пагинация: offset или курсор?"),
             text=("Offset pagination says \"skip N rows, give me 20\". It is easy, and it allows \"jump to page "
                   "5\". It has two flaws.\n\n"
                   "First, pages shift. If a new row is added while the user scrolls, every row moves down one "
                   "place, and the next page repeats an item (or skips one if a row was deleted).\n\n"
                   "Second, deep pages are slow. With `OFFSET 1000000` the database still reads and throws away a "
                   "million rows before it returns yours.\n\n"
                   "Cursor pagination says \"give me the 20 events after this one\". The cursor is the position of "
                   "the last item you saw, for example its `(created_at, id)`. The query is `WHERE (created_at, id) "
                   "< (x, y) ORDER BY created_at DESC, id DESC LIMIT 20`. It uses an index, so page 50,000 is as "
                   "fast as page 1, and new rows do not shift anything.",
                   "Offset-пагинация говорит \"пропусти N строк и дай 20\". Это просто, и можно \"перейти на "
                   "страницу 5\". Но есть два недостатка.\n\n"
                   "Первый: страницы съезжают. Если пока пользователь листает, добавилась новая строка, все строки "
                   "сдвигаются на одну позицию, и следующая страница повторяет элемент (или пропускает один, если "
                   "строку удалили).\n\n"
                   "Второй: глубокие страницы медленные. При `OFFSET 1000000` база всё равно читает и выбрасывает "
                   "миллион строк, прежде чем отдаст ваши.\n\n"
                   "Курсорная пагинация говорит \"дай 20 событий после этого\". Курсор - это позиция последнего "
                   "увиденного элемента, например его `(created_at, id)`. Запрос такой: `WHERE (created_at, id) "
                   "< (x, y) ORDER BY created_at DESC, id DESC LIMIT 20`. Он идёт по индексу, поэтому страница "
                   "50 000 открывается так же быстро, как первая, а новые строки ничего не сдвигают."),
             points=[
                 ("The server returns `next_cursor` (an opaque string) with every page. When it is empty, the list "
                  "is over.",
                  "С каждой страницей сервер возвращает `next_cursor` (непрозрачную строку). Когда он пуст, список "
                  "закончился."),
                 ("Trade-off: no \"jump to page 5\". For infinite scroll that is fine. For an admin table, offset is "
                  "fine too.",
                  "Компромисс: нельзя \"прыгнуть на страницу 5\". Для бесконечной ленты это нормально. Для "
                  "админской таблицы offset тоже подойдёт."),
                 ("Always cap `limit` (say 100), or a client can ask for `limit=100000`.",
                  "Всегда ограничивайте `limit` (скажем, 100), иначе клиент попросит `limit=100000`."),
             ]),
        dict(title=("How do we make a booking safe to retry?", "Как сделать бронирование безопасным для повтора?"),
             text=("Idempotent means: doing it twice has the same result as doing it once. `GET`, `PUT` and `DELETE` "
                   "are idempotent by nature. `POST` is not, so a retried `POST /bookings` books twice.\n\n"
                   "The fix is an idempotency key. The client makes a random id (a UUID) once per user action and "
                   "sends it in a header. The server inserts the key into a table with a UNIQUE constraint, does "
                   "the work, and saves the response next to the key. If the same key comes again, the server does "
                   "not repeat anything. It returns the saved response.\n\n"
                   "The client must reuse the same key on a retry and make a new key for a new booking.",
                   "Идемпотентность значит: сделать дважды - то же, что сделать один раз. `GET`, `PUT` и `DELETE` "
                   "идемпотентны по природе. `POST` - нет, поэтому повторный `POST /bookings` бронирует дважды.\n\n"
                   "Решение - ключ идемпотентности. Клиент один раз на действие пользователя генерирует случайный "
                   "id (UUID) и шлёт его в заголовке. Сервер вставляет ключ в таблицу с ограничением UNIQUE, "
                   "выполняет работу и сохраняет ответ рядом с ключом. Если тот же ключ пришёл снова, сервер "
                   "ничего не повторяет, а возвращает сохранённый ответ.\n\n"
                   "При повторе клиент обязан использовать тот же ключ, а для новой брони - сделать новый."),
             points=[
                 ("Two copies of the same request arrive at once? The UNIQUE constraint lets only one insert "
                  "succeed; the other waits or gets `409`.",
                  "Две копии одного запроса пришли одновременно? Ограничение UNIQUE пропустит только одну вставку, "
                  "вторая ждёт или получает `409`."),
                 ("Same key but a different body is a client bug: answer `422`. That is why we store `request_hash`.",
                  "Тот же ключ, но другое тело - ошибка клиента: отвечаем `422`. Для этого мы храним "
                  "`request_hash`."),
                 ("Delete old keys after about 24 hours so the table does not grow forever.",
                  "Удаляйте старые ключи примерно через 24 часа, чтобы таблица не росла бесконечно."),
             ]),
        dict(title=("REST, GraphQL or gRPC? And how do we evolve the API?",
                    "REST, GraphQL или gRPC? И как развивать API?"),
             text=("Default to REST. It is simple, every language and every browser speaks it, and caches and "
                   "tools understand it. Say \"I will use REST\" and move on, unless there is a reason.\n\n"
                   "GraphQL has one endpoint and lets the client list the exact fields it wants. It helps when "
                   "many clients need very different shapes of the same data. The price: harder caching and "
                   "expensive queries that you must limit.\n\n"
                   "gRPC is a binary protocol for fast calls between our own services. Browsers cannot call it "
                   "directly, so it is not for the public API.\n\n"
                   "Old apps live for years, so plan for change. Adding a field is safe. Renaming, removing or "
                   "changing the meaning of a field is a breaking change: ship it as `/v2` and keep `/v1` running "
                   "until its users are gone.",
                   "По умолчанию берите REST. Он простой, на нём говорят все языки и браузеры, а кэши и "
                   "инструменты его понимают. Скажите \"возьму REST\" и идите дальше, если нет причин для другого.\n\n"
                   "У GraphQL один эндпоинт, и клиент сам перечисляет нужные поля. Это помогает, когда разным "
                   "клиентам нужны очень разные срезы одних данных. Цена: кэшировать сложнее, а дорогие запросы "
                   "приходится ограничивать.\n\n"
                   "gRPC - бинарный протокол для быстрых вызовов между нашими сервисами. Браузеры не могут "
                   "вызывать его напрямую, поэтому для публичного API он не подходит.\n\n"
                   "Старые приложения живут годами, поэтому закладывайте изменения. Добавить поле безопасно. "
                   "Переименовать, удалить или изменить смысл поля - это ломающее изменение: выпускайте его как "
                   "`/v2` и держите `/v1`, пока им кто-то пользуется."),
             points=[
                 ("Authentication is \"who are you\", authorization is \"may you do this\". Users get a JWT, "
                  "services get API keys.",
                  "Аутентификация - это \"кто вы\", авторизация - \"можно ли вам это\". Пользователям выдаём JWT, "
                  "сервисам - API-ключи."),
             ]),
    ],
    hints=[
        ("Look at `POST /bookTickets`. Is it a thing or an action? What would the URL be if you named the thing?",
         "Посмотрите на `POST /bookTickets`. Это вещь или действие? Каким был бы адрес, если назвать вещь?"),
        ("How big is the answer of `getAllEvents`? What would you add to every list endpoint?",
         "Каков размер ответа `getAllEvents`? Что вы добавите в каждый эндпоинт со списком?"),
        ("A new event is added while the user scrolls with `offset=20`. What does the next page contain?",
         "Пока пользователь листает с `offset=20`, добавилось новое событие. Что будет на следующей странице?"),
        ("The request timed out. Did the server book the seat or not? How can the client retry without risk?",
         "Запрос завис по таймауту. Сервер забронировал место или нет? Как клиенту повторить запрос без риска?"),
    ],
    rubric=[
        ("Junior: turns actions into resources, uses the right HTTP methods and status codes, and remembers "
         "pagination.",
         "Начинающий: превращает действия в ресурсы, использует нужные HTTP-методы и коды статусов и помнит про "
         "пагинацию."),
        ("Mid-level: chooses path vs query parameters correctly, adds filters and a consistent error shape, and "
         "checks ownership on every endpoint.",
         "Middle: верно выбирает параметры пути и запроса, добавляет фильтры и единую форму ошибок, проверяет "
         "владельца на каждом эндпоинте."),
        ("Senior: explains why offset breaks and uses cursors, designs idempotency keys with a UNIQUE constraint, "
         "and plans versioning.",
         "Senior: объясняет, почему offset ломается, и берёт курсоры, проектирует ключи идемпотентности с UNIQUE и "
         "планирует версии."),
        ("Staff: handles concurrent duplicates and key reuse, adds rate limits, and weighs REST against GraphQL and "
         "gRPC for each kind of client.",
         "Staff: учитывает одновременные дубли и повторное использование ключа, добавляет лимиты запросов и "
         "сопоставляет REST, GraphQL и gRPC под каждый тип клиента."),
    ],
    pitfalls=[
        ("Putting verbs in URLs (`/getUser`, `/processPayment`) instead of naming the resource.",
         "Класть глаголы в адреса (`/getUser`, `/processPayment`) вместо того, чтобы назвать ресурс."),
        ("Returning `200 OK` with an error inside the body.",
         "Возвращать `200 OK` с ошибкой внутри тела."),
        ("Forgetting pagination, or forgetting to cap `limit`.",
         "Забыть про пагинацию или про потолок для `limit`."),
        ("Saying \"just do not retry\". Networks fail all the time, so retries must be safe.",
         "Говорить \"просто не повторяйте запрос\". Сети падают постоянно, поэтому повторы должны быть безопасны."),
    ],
    followups=[
        ("How would you let partners call the API, and how would you protect it from abuse?",
         "Как дать доступ к API партнёрам и как защитить его от злоупотреблений?"),
        ("How would you tell the app that a seat was just taken, without polling?",
         "Как сообщить приложению, что место только что заняли, без постоянных опросов?"),
        ("How would you retire `/v1` when a few old apps still use it?",
         "Как бы вы отключили `/v1`, если им ещё пользуются несколько старых приложений?"),
    ],
    figures=[
        dict(svg=arch({"e": (0, 0, "Events"), "t": (1, 0, "Tickets"), "b": (0, 1, "Bookings"), "u": (1, 1, "Users")},
                      [("e", "t", "GET /events/{id}/\ntickets"), ("e", "b", "POST /events/\n{id}/bookings"),
                       ("u", "b", "GET /users/me/\nbookings")],
                      cw=260, rh=110),
             caption=("Name the things (events, tickets, bookings, users). The method says the action.",
                      "Называем вещи (события, билеты, брони, пользователей). Действие задаёт метод."),
             after="question"),
        dict(svg=sequence(["App", "Server", "Payment"],
                          [(0, 1, "POST /bookTickets"), (1, 2, "charge $100"), (1, 0, "(answer lost: timeout)", "dash"),
                           (0, 1, "retry POST"), (1, 2, "charge $100 again!")]),
             caption=("The first draft: the answer is lost, the app retries and the user pays twice.",
                      "Первый вариант: ответ потерялся, приложение повторяет запрос, и пользователь платит дважды."),
             after=1),
        dict(svg=_offset_fig(),
             caption=("Offset pagination: after E11 is added, page 2 starts with E6, which the user already saw on "
                      "page 1.",
                      "Offset-пагинация: после появления E11 страница 2 начинается с E6, который пользователь уже "
                      "видел на странице 1."),
             after="d1"),
        dict(svg=sequence(["App", "Server", "Payment"],
                          [(0, 1, "POST + Key: k1"), (1, 2, "charge $100"), (1, 0, "(answer lost)", "dash"),
                           (0, 1, "retry + Key: k1"), (1, 0, "saved answer, no charge", "dash")]),
             caption=("With an idempotency key the server finds `k1` in its table and returns the saved answer.",
                      "С ключом идемпотентности сервер находит `k1` в таблице и возвращает сохранённый ответ."),
             after="d2"),
    ],
)
