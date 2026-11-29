"""Ticketmaster (Medium). Shape follows s18_bitly.py."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Ticket booking", "Contention", "Distributed lock", "Search"],
    title=("Design Ticketmaster", "Продажа билетов (Ticketmaster)"),
    statement=(
        "Design a ticket-selling site like Ticketmaster. Users browse and search for concerts, sports games and "
        "shows, open an event page with a seat map, pick seats and pay.\n\n"
        "The hard part is a hot sale. When tickets for a big concert go on sale, millions of people open the same "
        "page at the same second, and only a few thousand seats exist. Two people must never buy the same seat, "
        "and nobody should type their card number only to learn the seat is gone.",
        "Спроектируйте сайт продажи билетов вроде Ticketmaster. Пользователи просматривают и ищут концерты, "
        "спортивные матчи и спектакли, открывают страницу события со схемой мест, выбирают места и "
        "платят.\n\n"
        "Сложность - горячая продажа. Когда билеты на большой концерт поступают в продажу, миллионы людей "
        "в ту же секунду открывают одну и ту же страницу, а мест всего несколько тысяч. Два человека не "
        "должны купить одно место, и никто не должен вводить номер карты, чтобы потом узнать, что места "
        "уже нет.",
    ),
    examples="""\
Scale / Масштаб:
  10M users hitting one popular event / 10 млн пользователей на одном популярном событии
  reads : writes = 100 : 1 / чтений : записей = 100 : 1
  search < 500 ms / поиск < 500 мс
  never double-book a seat / никогда не продавать место дважды""",
    clarify=[
        ("What is in scope? View an event, search for events, book tickets. Showing past bookings, event "
         "creation by admins and dynamic pricing are out.",
         "Что входит в задачу? Просмотр события, поиск событий, бронирование билетов. Список прошлых "
         "покупок, создание событий администраторами и динамические цены - за рамками."),
        ("Availability or consistency? Both, in different places. Viewing and searching must stay available "
         "(a slightly stale page is fine). Booking must be consistent: no double bookings.",
         "Доступность или консистентность? И то и другое, но в разных местах. Просмотр и поиск должны "
         "оставаться доступными (чуть устаревшая страница допустима). Бронирование должно быть "
         "консистентным: никаких двойных продаж."),
        ("How hot can one event get? Up to 10 million users for a single event.",
         "Насколько горячим бывает одно событие? До 10 миллионов пользователей на одно событие."),
        ("How fast must search be? Under 500 ms.",
         "Как быстро должен работать поиск? Быстрее 500 мс."),
    ],
    requirements=dict(
        functional=[
            ("View an event: details, venue and a seat map with availability.",
             "Смотреть событие: описание, площадку и схему мест с доступностью."),
            ("Search for events by keyword, performer, dates.",
             "Искать события по ключевому слову, исполнителю, датам."),
            ("Book tickets to an event.",
             "Бронировать билеты на событие."),
        ],
        nonfunctional=[
            ("Availability for view and search. Consistency for booking: no double booking.",
             "Доступность для просмотра и поиска. Консистентность для бронирования: без двойных продаж."),
            ("Handle a hot event: 10 million users, one event.",
             "Выдерживать горячее событие: 10 млн пользователей, одно событие."),
            ("Search latency under 500 ms.", "Задержка поиска меньше 500 мс."),
            ("Read heavy: 100 reads for every write.",
             "Много чтений: 100 чтений на одну запись."),
        ],
        estimates=[
            ("Seats: a stadium has about 50,000 seats, so one event is 50,000 ticket rows. 10M users compete "
             "for 50K seats, about 200 people per seat. Total writes are small, but contention is extreme.",
             "Места: на стадионе около 50 000 мест, значит одно событие - 50 000 строк билетов. 10 млн "
             "пользователей борются за 50 тыс. мест, около 200 человек на место. Записей мало, но "
             "конкуренция огромная."),
            ("Reads: if each of 10M users refreshes the page every 10 seconds, that is 10M / 10 = 1M requests "
             "per second for one event. One database cannot answer that, so most reads must come from a cache.",
             "Чтения: если каждый из 10 млн пользователей обновляет страницу раз в 10 секунд, это 10 млн / 10 = "
             "1 млн запросов в секунду на одно событие. Одна база этого не выдержит, поэтому большинство "
             "чтений должно идти из кэша."),
            ("Holds: at most 50,000 seats can be reserved at once, so 50,000 small keys in Redis. That is "
             "trivial for memory.",
             "Удержания: одновременно могут быть зарезервированы максимум 50 000 мест, то есть 50 000 "
             "маленьких ключей в Redis. Для памяти это мелочь."),
        ],
    ),
    api=dict(
        text=("Booking evolves into two steps: first reserve the seat (hold it for a few minutes), then pay "
              "and confirm. The simple first version `POST /bookings` is not enough once we add the hold.",
              "Бронирование превращается в два шага: сначала резерв места (удержание на несколько минут), "
              "потом оплата и подтверждение. Простой первый вариант `POST /bookings` перестаёт хватать, "
              "когда появляется удержание."),
        code="""\
GET /events/{eventId}
-> Event + Venue + Performer + Ticket[]       // tickets draw the seat map

GET /events/search?keyword=&start=&end=&page=&pageSize=
-> Event[]

POST /bookings/reserve                         // step 1: hold the seat
{ "eventId": "...", "ticketId": "..." }
-> { "bookingId": "...", "expiresAt": "..." }

POST /bookings/{bookingId}/confirm             // step 2: pay
{ "paymentToken": "..." }                      // card goes to the payment provider, not to us
-> { "status": "confirmed" }""",
    ),
    data_model=dict(
        text=("One ticket row exists per seat of an event. It is created when the event is created. A booking "
              "groups tickets that one user buys in one order, with one price and one payment status.",
              "Для каждого места события есть одна строка билета. Она создаётся вместе с событием. Бронь "
              "объединяет билеты, которые один пользователь покупает за один заказ, с единой ценой и одним "
              "статусом оплаты."),
        code="""\
events    (id, venue_id, performer_id, name, description, starts_at)
venues    (id, name, address, seat_map)
tickets   (id, event_id, section, row, seat, price, status, version)  -- available | booked
bookings  (id, user_id, ticket_ids, total_price, status)              -- in_progress | confirmed""",
    ),
    solutions=[
        dict(name=("Weak: check the seat and book it after payment details",
                   "Слабо: проверить место и забронировать после ввода платёжных данных"),
             text=("A `Booking Service` receives the ticket ids and card details. In one database transaction it "
                   "checks that the tickets are available, marks them `booked` and creates a booking. If "
                   "someone else got there first, the transaction fails and the user sees an error.\n\n"
                   "The database transaction makes it correct. It does not make it pleasant.",
                   "`Booking Service` получает id билетов и данные карты. В одной транзакции базы он "
                   "проверяет, что билеты свободны, помечает их `booked` и создаёт бронь. Если кто-то успел "
                   "раньше, транзакция падает, и пользователь видит ошибку.\n\n"
                   "Транзакция делает всё корректным, но не приятным."),
             points=[
                 ("No double booking, but the user types card details for 5 minutes and then learns that "
                  "the seat is gone.",
                  "Двойной продажи нет, но пользователь 5 минут вводит данные карты, а потом узнаёт, что "
                  "места нет."),
                 ("A seat held with a long-open database transaction (`SELECT ... FOR UPDATE` while the user "
                  "pays) strains the database and can block seats forever.",
                  "Место, удерживаемое долго открытой транзакцией (`SELECT ... FOR UPDATE`, пока пользователь "
                  "платит), нагружает базу и может навсегда заблокировать место."),
                 ("Every view and every search hits the same database.",
                  "Каждый просмотр и каждый поиск идут в одну и ту же базу."),
             ]),
        dict(name=("Good: reservation with an expiry in the database",
                   "Хорошо: резерв со сроком действия в базе"),
             text=("Add a hold. A ticket is `available`, `reserved` or `booked`, and `reserved` has an "
                   "`expires_at` time. When the user picks a seat, a short transaction checks \"is the "
                   "ticket available, or reserved but expired?\" and sets it to `reserved` until now plus 10 "
                   "minutes. Then the user pays. After payment a second short transaction sets `booked`.\n\n"
                   "There are no long locks, and an abandoned hold frees itself because an expired "
                   "reservation counts as available. We do not need a cron job to clean up.",
                   "Добавляем удержание. Билет бывает `available`, `reserved` или `booked`, а у `reserved` есть "
                   "время `expires_at`. Когда пользователь выбирает место, короткая транзакция проверяет "
                   "\"билет свободен или зарезервирован, но просрочен?\" и ставит `reserved` до текущего "
                   "времени плюс 10 минут. Затем пользователь платит. После оплаты вторая короткая "
                   "транзакция ставит `booked`.\n\n"
                   "Долгих блокировок нет, а брошенное удержание освобождается само, потому что просроченный "
                   "резерв считается свободным. Cron для уборки не нужен."),
             points=[
                 ("Reads must check two things (status and time), so use a compound index.",
                  "Чтения должны проверять две вещи (статус и время), поэтому нужен составной индекс."),
                 ("Every seat click is a database write, and a hot event sends many of them. Reads also hit "
                  "the same database.",
                  "Каждый клик по месту - запись в базу, а горячее событие присылает их много. Чтения "
                  "тоже идут в ту же базу."),
             ]),
        dict(name=("Strong: Redis lock with a timer, caches, waiting room, search engine",
                   "Сильно: блокировка в Redis с таймером, кэши, зал ожидания, поисковый движок"),
             text=("Move the temporary hold out of the database into Redis: a distributed lock with a TTL "
                   "(time to live: the key disappears on its own). The ticket table has only two states, "
                   "`available` and `booked`, and the database stays the final judge through optimistic "
                   "locking.\n\n"
                   "Around that: the event page and seat map come from a cache and a CDN. For monster events "
                   "a virtual waiting room lets users in a few at a time. Search runs on Elasticsearch, "
                   "kept in sync with Postgres by change data capture (CDC).",
                   "Выносим временное удержание из базы в Redis: распределённая блокировка с TTL (time to "
                   "live: ключ исчезает сам). В таблице билетов остаются два состояния, `available` и "
                   "`booked`, а база остаётся последним судьёй за счёт оптимистичной блокировки.\n\n"
                   "Вокруг этого: страница события и схема мест берутся из кэша и CDN. Для огромных событий "
                   "виртуальный зал ожидания пускает пользователей по немногу. Поиск работает на "
                   "Elasticsearch, который синхронизируется с Postgres через change data capture (CDC)."),
             points=[
                 ("If Redis goes down, users may see errors, but we still never double-book, because the "
                  "database check is the last line of defence.",
                  "Если Redis упадёт, пользователи могут увидеть ошибки, но двойной продажи всё равно не "
                  "будет: проверка в базе - последняя линия защиты."),
                 ("Trade-off: more moving parts (Redis, cache, Elasticsearch, queue). Add each only when its "
                  "problem is real.",
                  "Компромисс: больше подвижных частей (Redis, кэш, Elasticsearch, очередь). Добавляйте "
                  "каждую, только когда её проблема реальна."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we reserve tickets while the user pays?",
                    "Как резервировать билеты, пока пользователь платит?"),
             text=("Compare ways to hold a seat for 10 minutes.\n\n"
                   "Long database lock: bad. Databases are built for locks that last milliseconds. A "
                   "5-minute lock strains the database, risks deadlocks and can leave a seat stuck forever.\n\n"
                   "Status plus expiry in the table: works. The risk is the cleanup. A cron job frees "
                   "expired holds, but with a delay, so seats sit unavailable. The better version treats "
                   "\"reserved and expired\" as available inside a short transaction.\n\n"
                   "Distributed lock with TTL in Redis: great. A distributed lock is a lock shared by many "
                   "servers. Use `SET ticket:123 userA NX EX 600`. `NX` means \"only if the key does not "
                   "exist\", and the command is atomic, so exactly one user gets the seat. `EX 600` makes the "
                   "key vanish in 600 seconds. If the user pays, we write `booked` in Postgres and delete "
                   "the key. If they walk away, Redis frees the seat by itself.\n\n"
                   "If TTL ends during payment, another user may take the seat. The database transaction "
                   "then lets only one of them win (OCC: update only if the ticket is still `available`).",
                   "Сравним способы удерживать место 10 минут.\n\n"
                   "Долгая блокировка в базе: плохо. Базы рассчитаны на блокировки в миллисекунды. "
                   "5-минутная блокировка нагружает базу, рискует взаимными блокировками и может навсегда "
                   "оставить место заблокированным.\n\n"
                   "Статус и срок в таблице: работает. Риск - уборка. Cron освобождает просроченные "
                   "удержания, но с задержкой, и места лежат недоступными. Лучший вариант - считать "
                   "\"зарезервирован и просрочен\" свободным внутри короткой транзакции.\n\n"
                   "Распределённая блокировка с TTL в Redis: отлично. Распределённая блокировка - это "
                   "блокировка, общая для многих серверов. Используем `SET ticket:123 userA NX EX 600`. "
                   "`NX` значит \"только если ключа нет\", команда атомарна, поэтому место получит ровно один "
                   "пользователь. `EX 600` удалит ключ через 600 секунд. Если пользователь заплатил, пишем "
                   "`booked` в Postgres и удаляем ключ. Если ушёл, Redis освободит место сам.\n\n"
                   "Если TTL закончится во время оплаты, место может занять другой. Тогда транзакция в базе "
                   "пропустит только одного (OCC: обновляем, только если билет всё ещё `available`)."),
             points=[
                 ("Multi-seat orders: lock each seat in turn, and release the ones you got if one fails.",
                  "Заказ из нескольких мест: блокируем места по очереди и отпускаем уже взятые, если одно не "
                  "получилось."),
                 ("The seat map must show held seats as taken, so the Event Service also reads the "
                  "reservations from Redis. Use keys with TTL, not a plain set whose members never expire.",
                  "Схема мест должна показывать удержанные места занятыми, поэтому Event Service читает "
                  "резервы и из Redis. Используйте ключи с TTL, а не обычное множество, элементы которого не "
                  "истекают."),
             ]),
        dict(title=("How do we serve millions of readers of one event?",
                    "Как обслужить миллионы читателей одного события?"),
             text=("This is the scaling reads pattern. Event details, venue and performer data almost never "
                   "change, so cache them hard. Use a read-through cache: look in Redis first, on a miss read "
                   "the database and store the result. Keep long TTLs for static data (venue) and short ones "
                   "for fast-changing data (availability, a few seconds).\n\n"
                   "The Event Service is stateless, so add servers behind a load balancer. Static parts of "
                   "the page can sit on a CDN. If an event's date or lineup changes, invalidate its cache "
                   "key.\n\n"
                   "Result: of 1M requests per second for one hot event, almost all are answered from memory "
                   "and the database sees only a trickle.",
                   "Это паттерн масштабирования чтения. Описание события, площадка и исполнители почти не "
                   "меняются, поэтому кэшируем агрессивно. Используем read-through кэш: сначала смотрим в "
                   "Redis, при промахе читаем базу и сохраняем результат. Для статичных данных (площадка) "
                   "ставим длинный TTL, для быстро меняющихся (доступность) - короткий, несколько секунд.\n\n"
                   "Event Service не хранит состояние, поэтому добавляем серверы за балансировщиком. "
                   "Статичные части страницы можно отдавать из CDN. Если у события меняется дата или состав, "
                   "сбрасываем его ключ в кэше.\n\n"
                   "Итог: из 1 млн запросов в секунду на одно горячее событие почти все отвечаются из памяти, "
                   "а база видит лишь тонкий ручеёк."),
             points=[
                 ("Pitfall: keeping cache and database in sync when data changes. Rare changes make it "
                  "manageable.",
                  "Подвох: синхронизировать кэш и базу при изменении данных. Редкие изменения делают это "
                  "управляемым."),
             ]),
        dict(title=("How do we keep the experience sane at a Taylor Swift sale?",
                    "Как сохранить адекватный пользовательский опыт на продаже уровня Тейлор Свифт?"),
             text=("Step 1: push seat changes with SSE (Server-Sent Events: the server sends updates over one "
                   "long HTTP connection), so the seat map stays fresh. This works for popular events.\n\n"
                   "For an extreme event it is not enough: the map empties in seconds, and users see seats "
                   "vanish under their finger. Fix the problem with product thinking, not more servers: a "
                   "virtual waiting room.\n\n"
                   "How it works. 1) A user who wants the booking page joins a queue (Redis sorted set, "
                   "score = join time) and keeps an SSE connection. 2) A controller lets in a batch from the "
                   "front, for example as seats are released or sold. 3) Admitted users are added to an "
                   "`admitted:{eventId}` set with a TTL, and the Booking Service rejects anyone not in it. "
                   "4) Waiting users get live position and estimated time.",
                   "Шаг 1: рассылаем изменения мест по SSE (Server-Sent Events: сервер шлёт обновления по "
                   "одному долгому HTTP-соединению), чтобы схема мест оставалась свежей. Это работает для "
                   "популярных событий.\n\n"
                   "Для экстремального события этого мало: схема опустеет за секунды, и пользователи будут "
                   "видеть, как места исчезают из-под пальца. Проблема решается продуктовым мышлением, а не "
                   "новыми серверами: виртуальный зал ожидания.\n\n"
                   "Как это работает. 1) Пользователь, который хочет на страницу бронирования, встаёт в "
                   "очередь (сортированное множество Redis, score = время входа) и держит SSE-соединение. "
                   "2) Контроллер пускает пачку с головы очереди, например по мере освобождения или продажи "
                   "мест. 3) Допущенных добавляют в множество `admitted:{eventId}` с TTL, а Booking Service "
                   "отклоняет всех, кого в нём нет. 4) Ожидающие получают живую позицию и оценку времени."),
             points=[
                 ("The waiting room protects the Booking Service from a stampede, and gives honest feedback "
                  "instead of broken pages.",
                  "Зал ожидания защищает Booking Service от давки и даёт честный отклик вместо сломанных "
                  "страниц."),
                 ("Be careful with wait-time estimates. A wrong estimate makes users angrier than no estimate.",
                  "Осторожнее с оценкой времени ожидания. Неверная оценка злит сильнее, чем её отсутствие."),
             ]),
        dict(title=("How do we make search fast?", "Как сделать поиск быстрым?"),
             text=("The naive query `WHERE name LIKE '%Taylor%'` has a wildcard at the start, so the database "
                   "scans every row. Improve step by step.\n\n"
                   "1) Indexes on the searched columns, and optimized queries. A normal index does not help "
                   "with partial words in the middle of a string.\n\n"
                   "2) Full-text search built into Postgres (`tsvector` and a GIN index). Good for "
                   "moderate loads.\n\n"
                   "3) A search engine such as Elasticsearch. It builds an inverted index (a map from each "
                   "word to the events that contain it, like the index at the back of a book), so lookup is "
                   "fast, and it supports fuzzy search, which finds \"Taylor Swift\" from \"Tayler Swift\". "
                   "Keep it in sync with Postgres using CDC (change data capture: a stream of every change "
                   "from the database log).\n\n"
                   "Then cache repeated queries: the key is built from all search parameters, with a TTL, "
                   "and a CDN can cache popular results.",
                   "Наивный запрос `WHERE name LIKE '%Taylor%'` имеет подстановку в начале, поэтому база "
                   "перебирает все строки. Улучшаем по шагам.\n\n"
                   "1) Индексы по искомым столбцам и оптимизированные запросы. Обычный индекс не помогает "
                   "при поиске части слова в середине строки.\n\n"
                   "2) Полнотекстовый поиск, встроенный в Postgres (`tsvector` и индекс GIN). Хорош для "
                   "умеренных нагрузок.\n\n"
                   "3) Поисковый движок вроде Elasticsearch. Он строит инвертированный индекс (словарь "
                   "\"слово -> события, где оно есть\", как предметный указатель в конце книги), поэтому "
                   "поиск быстрый, а ещё он умеет нечёткий поиск, который найдёт \"Taylor Swift\" по "
                   "\"Tayler Swift\". Синхронизируем его с Postgres через CDC (change data capture: поток "
                   "всех изменений из журнала базы).\n\n"
                   "Затем кэшируем повторяющиеся запросы: ключ строится из всех параметров поиска, с TTL, а "
                   "популярные результаты может кэшировать CDN."),
             points=[
                 ("Cost: another cluster to run, and the index can lag a little behind the database.",
                  "Цена: ещё один кластер в эксплуатации, а индекс может немного отставать от базы."),
             ]),
    ],
    hints=[
        ("Two users click the same seat in the same millisecond. What in the database makes sure only one "
         "wins?",
         "Двое нажимают на одно место в одну миллисекунду. Что в базе гарантирует, что победит только один?"),
        ("The user needs 5-10 minutes to pay. Why not keep a database transaction open for that long, and "
         "what do you do instead?",
         "Пользователю нужно 5-10 минут на оплату. Почему нельзя держать транзакцию открытой так долго и что "
         "делать вместо этого?"),
        ("If Redis loses the lock, can you double-sell a seat? Where is the last line of defence?",
         "Если Redis потеряет блокировку, можно ли продать место дважды? Где последняя линия защиты?"),
        ("10 million people open one page. Which parts of it change every second and which almost never?",
         "10 миллионов человек открывают одну страницу. Какие её части меняются каждую секунду, а какие "
         "почти никогда?"),
    ],
    rubric=[
        ("Junior: the three endpoints, tables for events and tickets, and a database transaction to avoid "
         "double booking.",
         "Начинающий: три запроса, таблицы событий и билетов и транзакция базы против двойной продажи."),
        ("Mid-level: a reservation with an expiry, an index for search, and a cache for event pages.",
         "Middle: резерв со сроком, индекс для поиска и кэш для страниц событий."),
        ("Senior: Redis lock with TTL plus database OCC as the final guard, read scaling with cache and CDN, "
         "full-text search or Elasticsearch with CDC.",
         "Senior: блокировка в Redis с TTL плюс OCC в базе как последняя защита, масштабирование чтения "
         "кэшем и CDN, полнотекстовый поиск или Elasticsearch с CDC."),
        ("Staff: virtual waiting room for stampedes, failure modes (Redis down, TTL expiring during payment), "
         "and product thinking about fairness and bots.",
         "Staff: виртуальный зал ожидания для давки, режимы отказа (Redis упал, TTL истёк во время оплаты) и "
         "продуктовое мышление о справедливости и ботах."),
    ],
    pitfalls=[
        ("Holding a database row lock while the user types a card number.",
         "Держать блокировку строки в базе, пока пользователь вводит номер карты."),
        ("Trusting Redis alone for correctness and removing the database check.",
         "Доверять корректность одному Redis и убрать проверку в базе."),
        ("Keeping reserved seats in a plain Redis set, whose members never expire.",
         "Хранить зарезервированные места в обычном множестве Redis, элементы которого не истекают."),
        ("Searching with `LIKE '%word%'` on millions of rows.",
         "Искать через `LIKE '%слово%'` по миллионам строк."),
    ],
    followups=[
        ("How would you stop bots from grabbing all the tickets?",
         "Как не дать ботам скупить все билеты?"),
        ("How would you add dynamic pricing for popular events?",
         "Как добавить динамическое ценообразование для популярных событий?"),
        ("How would you let users sell tickets to each other (resale)?",
         "Как позволить пользователям перепродавать билеты друг другу?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.5, "Clients", "client"), "g": (1.2, 0.5, "API gateway", "lb"),
                       "e": (2.5, 0, "Event / Search\nservice", "worker"), "b": (2.5, 1, "Booking\nservice", "worker"),
                       "d": (3.9, 0.5, "Postgres\n(events, tickets)", "db"), "s": (3.9, 1.7, "Payment\nprovider", "ext")},
                      [("c", "g"), ("g", "e", "view"), ("g", "b", "book"), ("e", "d", "", "both"),
                       ("b", "d", "txn", "both"), ("b", "s", "", "both")], cw=125),
             caption=("The first working design. Booking is one short transaction; the user pays first and may "
                      "lose the seat.",
                      "Первый рабочий вариант. Бронь - одна короткая транзакция; пользователь платит первым и "
                      "может потерять место."),
             after=1),
        dict(svg=sequence(["Client", "Booking svc", "Redis", "Postgres", "Stripe"],
                          [(0, 1, "pick seat 12A"), (1, 2, "SET ticket NX EX 600"), (2, 1, "OK (or fail)", "dash"),
                           (1, 3, "booking: in_progress"), (1, 0, "bookingId, pay page", "dash"),
                           (0, 4, "pay (token)"), (4, 1, "webhook: paid", "dash"),
                           (1, 3, "txn: ticket=booked"), (1, 2, "DEL lock")], cw=118),
             caption=("Reservation flow: Redis holds the seat for 10 minutes. Postgres makes the final, safe "
                      "write after payment.",
                      "Схема резерва: Redis держит место 10 минут. Postgres делает финальную безопасную запись "
                      "после оплаты."),
             after="d1"),
        dict(svg=arch({"c": (0, 1, "Clients", "client"), "cdn": (1.2, 0, "CDN", "cache"),
                       "w": (1.2, 1, "Waiting room\n(Redis queue)", "cache"), "e": (2.5, 0, "Event service\n+ cache", "worker"),
                       "b": (2.5, 1, "Booking\nservice", "worker"), "es": (2.5, 2, "Search\n(Elasticsearch)", "worker"),
                       "k": (3.8, 1, "Redis\n(locks)", "cache"), "d": (3.8, 0, "Postgres", "db"),
                       "x": (3.8, 2, "CDC", "box")},
                      [("c", "cdn"), ("c", "w"), ("c", "es"), ("cdn", "e"), ("w", "b", "admitted"), ("b", "k"),
                       ("b", "d", "OCC", "both"), ("d", "x", "", "dash"), ("x", "es", "sync", "dash")], cw=125),
             caption=("Strong design: CDN and cache for reads, a waiting room before booking, Redis locks "
                      "backed by Postgres, and Elasticsearch fed by CDC.",
                      "Сильное решение: CDN и кэш для чтения, зал ожидания перед бронированием, блокировки в "
                      "Redis с Postgres за ними и Elasticsearch, который питает CDC."),
             after=3),
        dict(svg=arch({"u": (0, 0.5, "Millions\nof users", "client"), "q": (1.4, 0.5, "Waiting queue\n(sorted set)", "cache"),
                       "c": (2.8, 0.5, "Controller", "worker"), "a": (2.8, 1.7, "admitted set\n(TTL)", "cache"),
                       "b": (4.2, 0.5, "Booking\nservice", "worker")},
                      [("u", "q", "join + SSE"), ("q", "c", "next batch"), ("c", "a", "add"), ("a", "b", "check", "dash")],
                      cw=128),
             caption=("Virtual waiting room: users queue first; only admitted users reach the Booking Service.",
                      "Виртуальный зал ожидания: пользователи сначала встают в очередь; до Booking Service "
                      "доходят только допущенные."),
             after="d3"),
        dict(svg=arch({"p": (0, 0, "Postgres", "db"), "c": (1.4, 0, "CDC", "box"),
                       "e": (2.8, 0, "Elasticsearch\n(inverted index)", "worker"), "s": (1.4, 1.3, "Search\nservice", "worker"),
                       "u": (0, 1.3, "Client", "client"), "r": (2.8, 1.3, "Result cache\n(TTL)", "cache")},
                      [("p", "c", "changes"), ("c", "e", "index"), ("u", "s", "query"), ("s", "r", "check cache", "both"),
                       ("s", "e", "on miss", "dash both")], cw=128),
             caption=("Search: Postgres stays the source of truth. CDC feeds Elasticsearch. Repeated queries are "
                      "answered from a cache.",
                      "Поиск: Postgres остаётся источником истины. CDC питает Elasticsearch. Повторные запросы "
                      "отвечаются из кэша."),
             after="d4"),
    ],
)
