"""Robinhood (Hard). Shape follows s18_bitly.py."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Stock trading", "Real-time updates", "Consistency", "Pub/Sub"],
    title=("Design Robinhood (Stock Trading)", "Брокерское приложение (Robinhood)"),
    statement=(
        "Design a stock trading app like Robinhood. Users see live stock prices and place or cancel orders to "
        "buy and sell shares.\n\n"
        "Robinhood is a broker, not an exchange. An exchange is the market where buyers and sellers are matched. "
        "A broker passes customer orders to the exchange. The exchange gives us two things: a request/response "
        "API to place and cancel orders, and a trade feed that pushes every trade (symbol, price, number of "
        "shares, order id) to subscribers. Connections to an exchange are expensive, so we want very few.",
        "Спроектируйте приложение для торговли акциями вроде Robinhood. Пользователи видят цены акций в "
        "реальном времени и создают или отменяют заявки на покупку и продажу.\n\n"
        "Robinhood - это брокер, а не биржа. Биржа - это рынок, где покупателей и продавцов сводят друг с "
        "другом. Брокер передаёт заявки клиентов на биржу. Биржа даёт нам две вещи: API запрос-ответ для "
        "создания и отмены заявок и ленту сделок, которая присылает подписчикам каждую сделку (тикер, цена, "
        "число акций, id заявки). Соединения с биржей дорогие, поэтому их должно быть очень мало.",
    ),
    examples="""\
Scale / Масштаб:
  20M daily active users / 20 млн активных пользователей в день
  5 trades per user per day = 100M orders per day / 5 сделок на человека в день = 100 млн заявок в день
  thousands of symbols / тысячи тикеров
  price update and order placement < 200 ms / обновление цены и размещение заявки < 200 мс""",
    clarify=[
        ("Which terms do we need? A symbol (ticker) names a stock, like AAPL. A market order buys or sells right "
         "now at the current price. A limit order sets a target price and waits until it can be filled or is "
         "cancelled.",
         "Какие термины нужны? Symbol (тикер) - название акции, например AAPL. Рыночная заявка покупает или "
         "продаёт прямо сейчас по текущей цене. Лимитная заявка задаёт целевую цену и ждёт, пока её можно "
         "исполнить или отменить."),
        ("What is in scope? Live prices and managing orders (create, cancel, list). Options, crypto, after-hours "
         "trading, the order book and fees are out.",
         "Что входит в задачу? Цены в реальном времени и управление заявками (создать, отменить, список). "
         "Опционы, крипта, торги вне часов, стакан заявок и комиссии - за рамками."),
        ("What matters most for orders? Consistency. A user must always see up-to-date order information when "
         "trading.",
         "Что важнее всего для заявок? Консистентность. Пользователь всегда должен видеть актуальные данные "
         "о заявках, когда торгует."),
        ("How is the exchange limited? Order placement is a synchronous call. Trades are pushed to us through a "
         "feed. Connections are expensive, so we must minimise them.",
         "Какие у биржи ограничения? Размещение заявки - синхронный вызов. Сделки приходят к нам по ленте. "
         "Соединения дорогие, поэтому их нужно минимизировать."),
    ],
    requirements=dict(
        functional=[
            ("See live prices of stocks (many at once).",
             "Видеть цены акций в реальном времени (много сразу)."),
            ("Manage orders: create market or limit orders, cancel orders, list my orders.",
             "Управлять заявками: создавать рыночные и лимитные, отменять, смотреть список своих."),
        ],
        nonfunctional=[
            ("High consistency for orders.", "Высокая консистентность заявок."),
            ("Scale to 20M daily users and thousands of symbols.",
             "Масштаб: 20 млн пользователей в день и тысячи тикеров."),
            ("Low latency, under 200 ms, for price updates and order placement.",
             "Низкая задержка, меньше 200 мс, для обновлений цен и размещения заявок."),
            ("Few connections to the exchange, because they are expensive.",
             "Мало соединений с биржей, потому что они дорогие."),
        ],
        estimates=[
            ("Orders: 20M users x 5 trades = 100M orders per day. At about 100K seconds in a day that is about "
             "1,000 orders per second on average. Trading is bursty (market open), so design for about 10x, "
             "10K per second.",
             "Заявки: 20 млн пользователей x 5 сделок = 100 млн заявок в день. При примерно 100 тыс. секунд в "
             "сутках это около 1 000 заявок в секунду в среднем. Торги идут всплесками (открытие рынка), "
             "поэтому закладываем около 10x, 10 тыс. в секунду."),
            ("Prices: the number of price updates depends on trades on the exchange, not on our users. One feed "
             "gives every symbol. We have to fan it out to millions of users.",
             "Цены: число обновлений зависит от сделок на бирже, а не от наших пользователей. Одна лента даёт "
             "все тикеры. Нам нужно раздать её миллионам пользователей."),
            ("Storage: an order is under 1 KB, so 100M orders per day is under 100 GB per day. Sharding is "
             "needed for write rate and growth, not because one row is big.",
             "Хранилище: заявка меньше 1 КБ, поэтому 100 млн заявок в день - меньше 100 ГБ в день. Шардирование "
             "нужно из-за скорости записи и роста, а не из-за размера строки."),
        ],
    ),
    api=dict(
        text=("Prices use a subscription: the client lists the symbols it cares about, and the server keeps one "
              "connection open and pushes updates. Orders use plain REST. Prices are integers in cents, never "
              "floats, because floating point rounding errors are unacceptable with money. The user id comes "
              "from the session token, never from the request body.",
              "Для цен используется подписка: клиент перечисляет нужные тикеры, а сервер держит одно соединение "
              "открытым и присылает обновления. Для заявок - обычный REST. Цены - целые числа в центах, "
              "никогда не дробные, ведь ошибки округления с деньгами недопустимы. Id пользователя берётся из "
              "токена сессии, а не из тела запроса."),
        code="""\
GET /subscribe?symbols=META,AAPL     -> SSE stream: { "symbol": "META", "priceInCents": 52210 }

POST /order
{ "position": "buy", "symbol": "META", "type": "limit",
  "priceInCents": 52210, "numShares": 10 }
-> Order { id, status }

DELETE /order/{id}                   -> { "ok": true }
GET /orders?cursor=                  -> Order[]   (paginated)""",
    ),
    data_model=dict(
        text=("The order table is the heart. `status` tells us where the order is. `externalOrderId` is the id "
              "the exchange gives us, filled in after the exchange accepts the order. The table is sharded by "
              "`userId`, so listing a user's orders hits one shard.",
              "Таблица заявок - сердце системы. `status` показывает, на каком этапе заявка. `externalOrderId` - "
              "id, который даёт биржа, он заполняется после того, как биржа приняла заявку. Таблица "
              "шардирована по `userId`, поэтому список заявок пользователя читается с одного шарда."),
        code="""\
orders (id, user_id, symbol, position, type, price_cents, num_shares,
        status, external_order_id, created_at)
        -- status: pending | submitted | filled | failed | pending_cancel | cancelled
        -- sharded by user_id

order_index (external_order_id -> user_id, order_id)    -- key-value store""",
    ),
    solutions=[
        dict(name=("Weak: every client talks to the exchange", "Слабо: каждый клиент говорит с биржей"),
             text=("The app polls the exchange for the price of each symbol every few seconds and sends orders "
                   "straight to the exchange.\n\n"
                   "It is the shortest path, and it breaks the main requirement.",
                   "Приложение раз в несколько секунд опрашивает биржу по каждому тикеру и отправляет заявки "
                   "прямо на биржу.\n\n"
                   "Это самый короткий путь, и он ломает главное требование."),
             points=[
                 ("20M users would mean millions of exchange connections, and they are expensive.",
                  "20 млн пользователей - это миллионы соединений с биржей, а они дорогие."),
                 ("Many clients ask the same price, most answers say \"unchanged\", and the update is as slow "
                  "as the poll interval.",
                  "Много клиентов спрашивают одну и ту же цену, большинство ответов \"без изменений\", а "
                  "обновление медленное, как интервал опроса."),
                 ("There is no place on our side to store an order, so users cannot list or trust their orders.",
                  "У нас нет места, где хранятся заявки, поэтому пользователи не могут ни получить список, ни "
                  "доверять ему."),
             ]),
        dict(name=("Good: price cache and an order service with a queue",
                   "Хорошо: кэш цен и сервис заявок с очередью"),
             text=("A single `Symbol Price Processor` listens to the exchange feed and writes the latest price "
                   "of each symbol into a cache. A `Symbol Service` answers clients from that cache. One feed "
                   "connection serves everybody.\n\n"
                   "Orders go to an `Order Service`, which saves them to an order database and puts them on a "
                   "queue. An `Order Dispatch Service` reads the queue and calls the exchange. The queue lets "
                   "dispatch scale in bursts.",
                   "Единственный `Symbol Price Processor` слушает ленту биржи и пишет последнюю цену каждого "
                   "тикера в кэш. `Symbol Service` отвечает клиентам из этого кэша. Одно соединение с лентой "
                   "обслуживает всех.\n\n"
                   "Заявки идут в `Order Service`, который сохраняет их в базу заявок и ставит в очередь. "
                   "`Order Dispatch Service` читает очередь и вызывает биржу. Очередь позволяет сервису "
                   "рассылки масштабироваться при всплесках."),
             points=[
                 ("Clients still poll, so updates are slow and traffic is wasted.",
                  "Клиенты всё ещё опрашивают, поэтому обновления медленные, а трафик тратится впустую."),
                 ("When the queue is long (market open) and dispatch has not scaled yet, an order may wait "
                  "and miss the 200 ms goal. A user who wants to sell fast gets a bad price.",
                  "Когда очередь длинная (открытие рынка), а рассылка ещё не выросла, заявка может ждать и "
                  "не уложиться в 200 мс. Пользователь, который хочет быстро продать, получит плохую цену."),
             ]),
        dict(name=("Strong: SSE with Redis pub/sub and a gateway to the exchange",
                   "Сильно: SSE с Redis pub/sub и шлюз к бирже"),
             text=("Prices are pushed with Server-Sent Events (SSE): one HTTP connection per client, server to "
                   "client only. Redis pub/sub moves each price from the processor to the symbol servers that "
                   "have a watching client.\n\n"
                   "Orders skip the queue. The `Order Service` itself saves the order and calls the exchange "
                   "through an outbound gateway (a NAT gateway), so the exchange sees only a few IP addresses "
                   "however many order servers we run. A trade processor reads the exchange's trade feed and "
                   "updates orders, using a key-value index. A clean-up job repairs half-finished orders.",
                   "Цены рассылаются по Server-Sent Events (SSE): одно HTTP-соединение на клиента, только "
                   "от сервера к клиенту. Redis pub/sub доставляет каждую цену от процессора к серверам "
                   "символов, у которых есть слушающий клиент.\n\n"
                   "Заявки идут без очереди. Сам `Order Service` сохраняет заявку и вызывает биржу через "
                   "исходящий шлюз (NAT gateway), поэтому биржа видит лишь несколько IP-адресов, сколько бы "
                   "серверов заявок мы ни запускали. Процессор сделок читает ленту сделок биржи и обновляет "
                   "заявки через индекс в key-value. Фоновая очистка чинит недоделанные заявки."),
             points=[
                 ("Trade-off: the order service now handles both client traffic and exchange calls, so it "
                  "must be written carefully, for example batching calls.",
                  "Компромисс: сервис заявок теперь обрабатывает и клиентский трафик, и вызовы биржи, поэтому "
                  "его нужно писать аккуратно, например, группируя вызовы."),
                 ("SSE needs sticky sessions, and the app must handle reconnects and re-send current prices.",
                  "SSE требует sticky-сессий, а приложение должно переживать переподключения и заново "
                  "присылать текущие цены."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we scale live price updates?", "Как масштабировать цены в реальном времени?"),
             text=("The question: how does a price from the exchange reach exactly the servers that hold "
                   "connections of interested users?\n\n"
                   "Use Redis pub/sub (publish and subscribe: a sender publishes to a named channel, everyone "
                   "subscribed receives it). Each symbol has its own channel.\n\n"
                   "Flow. 1) A user subscribes. The symbol server remembers `symbol -> set of users`. 2) If the "
                   "server has no Redis subscription for that symbol yet, it subscribes. 3) The price "
                   "processor publishes a new price to the symbol's channel. Every subscribed server receives "
                   "it and sends it to its users. 4) When a user disconnects (found through heartbeats, small "
                   "\"I am alive\" signals), the server removes them. If nobody is left for a symbol, it "
                   "unsubscribes.",
                   "Вопрос: как цена с биржи попадает ровно на те серверы, где держат соединения "
                   "заинтересованные пользователи?\n\n"
                   "Используем Redis pub/sub (публикация и подписка: отправитель публикует в именованный "
                   "канал, получают все подписанные). У каждого тикера свой канал.\n\n"
                   "Поток. 1) Пользователь подписывается. Сервер запоминает `тикер -> множество "
                   "пользователей`. 2) Если у сервера ещё нет подписки Redis на этот тикер, он подписывается. "
                   "3) Процессор цен публикует новую цену в канал тикера. Каждый подписанный сервер получает её "
                   "и рассылает своим пользователям. 4) Когда пользователь отключается (узнаём по heartbeat - "
                   "маленьким сигналам \"я жив\"), сервер его удаляет. Если у тикера никого не осталось, "
                   "сервер отписывается."),
             points=[
                 ("Load spreads evenly across symbol servers, and the system only moves prices somebody "
                  "actually watches.",
                  "Нагрузка равномерно распределяется по серверам символов, а система передаёт только те "
                  "цены, за которыми кто-то следит."),
                 ("Busy symbols may flood a client. Consider sending at most a few updates per second per "
                  "symbol.",
                  "Оживлённые тикеры могут завалить клиента. Подумайте о лимите в несколько обновлений в "
                  "секунду на тикер."),
             ]),
        dict(title=("How do we track order updates from the exchange?",
                    "Как отслеживать обновления заявок с биржи?"),
             text=("A trade arrives from the exchange with an `externalOrderId`. But our orders table is "
                   "sharded by `userId`. The processor cannot find the right shard from an exchange id.\n\n"
                   "Fix: add a key-value store (like DynamoDB or Redis) from `externalOrderId` to `(userId, "
                   "orderId)`. We write it when the exchange accepts an order. The trade processor looks up "
                   "the key. If it is missing, the trade is not ours and we ignore it. If it exists, go to the "
                   "shard by `userId`, load the order by `orderId`, and update it (filled, partially filled).",
                   "Сделка приходит с биржи с `externalOrderId`. Но таблица заявок шардирована по `userId`. "
                   "Процессор не может найти нужный шард по id биржи.\n\n"
                   "Решение: добавить key-value хранилище (вроде DynamoDB или Redis) `externalOrderId -> "
                   "(userId, orderId)`. Мы пишем в него, когда биржа приняла заявку. Процессор сделок ищет "
                   "ключ. Если его нет, сделка не наша, и мы её игнорируем. Если есть - идём на шард по "
                   "`userId`, загружаем заявку по `orderId` и обновляем (исполнена, частично исполнена)."),
             points=[
                 ("The order table is relational (Postgres) for ACID, and all reads and writes of one order "
                  "happen on one shard.",
                  "Таблица заявок реляционная (Postgres) ради ACID, и все чтения и записи одной заявки "
                  "происходят на одном шарде."),
             ]),
        dict(title=("How do we keep orders consistent when things fail?",
                    "Как сохранить консистентность заявок при сбоях?"),
             text=("Our database and the exchange are two systems, and we cannot update both in one "
                   "transaction. So we order the steps so that a failure never leaves an order we do not know "
                   "about.\n\n"
                   "Create: 1) save the order as `pending` first (if we crash after the exchange accepted it "
                   "but before saving, we would have an invisible order). 2) Call the exchange, which "
                   "returns `externalOrderId` immediately. 3) Save `externalOrderId` in the key-value store "
                   "and update the order to `submitted`. 4) Answer the client.\n\n"
                   "Failures: step 1 fails, answer an error and stop. Step 2 fails, mark `failed`. Step 3 "
                   "fails, the order sits `pending` while it is live on the exchange. A clean-up job scans old "
                   "`pending` orders and asks the exchange about them. We send our own id as `clientOrderId` "
                   "when placing the order, and most exchanges can look an order up by it.\n\n"
                   "Cancel is the same: first set `pending_cancel`, then call the exchange, then save "
                   "`cancelled`. The clean-up job also handles stuck `pending_cancel` orders (cancel, or just "
                   "record that it is already cancelled).",
                   "Наша база и биржа - две разные системы, и обновить обе одной транзакцией нельзя. Поэтому "
                   "мы расставляем шаги так, чтобы сбой никогда не оставлял заявку, о которой мы не знаем.\n\n"
                   "Создание: 1) сначала сохраняем заявку как `pending` (если упасть после того, как биржа "
                   "приняла заявку, но до сохранения, получится невидимая заявка). 2) Вызываем биржу, она "
                   "сразу возвращает `externalOrderId`. 3) Сохраняем `externalOrderId` в key-value и "
                   "обновляем заявку до `submitted`. 4) Отвечаем клиенту.\n\n"
                   "Сбои: шаг 1 упал - отвечаем ошибкой и останавливаемся. Шаг 2 упал - помечаем `failed`. "
                   "Шаг 3 упал - заявка висит как `pending`, хотя на бирже уже живёт. Фоновая очистка "
                   "просматривает старые `pending` и спрашивает у биржи. Мы передаём свой id как "
                   "`clientOrderId` при размещении, и большинство бирж умеют искать заявку по нему.\n\n"
                   "Отмена устроена так же: сначала `pending_cancel`, потом вызов биржи, потом `cancelled`. "
                   "Очистка обрабатывает и застрявшие `pending_cancel` (отменить или просто записать, что "
                   "уже отменена)."),
             points=[
                 ("The rule: write down our intent before acting on the outside world.",
                  "Правило: записывай своё намерение, прежде чем действовать во внешнем мире."),
             ]),
    ],
    hints=[
        ("20 million users want a live price. How many connections to the exchange do you need? Who should "
         "open them?",
         "20 миллионов пользователей хотят цену в реальном времени. Сколько нужно соединений с биржей? Кто "
         "должен их открывать?"),
        ("Polling or pushing? What do you lose with each when 99% of answers say \"no change\"?",
         "Опрос или push? Что теряем в каждом случае, когда 99% ответов \"без изменений\"?"),
        ("If your server crashes right after the exchange accepted an order, how do you find out that order "
         "exists?",
         "Если сервер упал сразу после того, как биржа приняла заявку, как узнать, что заявка существует?"),
        ("A trade has only the exchange's order id. Your table is sharded by userId. How do you find the row?",
         "В сделке есть только id заявки биржи. Ваша таблица шардирована по userId. Как найти строку?"),
    ],
    rubric=[
        ("Junior: endpoints, an orders table, a cache of prices, and the idea that exchange connections are "
         "costly.",
         "Начинающий: запросы, таблица заявок, кэш цен и понимание, что соединения с биржей стоят дорого."),
        ("Mid-level: one price processor, SSE or WebSocket for pushing prices, orders saved before sending to "
         "the exchange.",
         "Middle: один процессор цен, SSE или WebSocket для рассылки цен, заявки сохраняются до отправки на "
         "биржу."),
        ("Senior: Redis pub/sub with symbol -> users map, sharding by userId, key-value index for "
         "externalOrderId, create and cancel flows with failure analysis and a clean-up job.",
         "Senior: Redis pub/sub с картой тикер -> пользователи, шардирование по userId, key-value индекс по "
         "externalOrderId, сценарии создания и отмены с разбором сбоев и фоновая очистка."),
        ("Staff: argues queue vs direct dispatch with the 200 ms SLA, batching and exchange limits, live order "
         "updates, and historical data.",
         "Staff: спорит об очереди и прямой отправке на фоне SLA в 200 мс, говорит о группировке и "
         "ограничениях биржи, живых обновлениях заявок и исторических данных."),
    ],
    pitfalls=[
        ("Opening one exchange connection per user, or polling the exchange from clients.",
         "Открывать по соединению с биржей на пользователя или опрашивать биржу с клиентов."),
        ("Calling the exchange before saving the order, so a crash creates an order we cannot see.",
         "Вызывать биржу до сохранения заявки: после сбоя появится заявка, которую мы не видим."),
        ("Putting orders behind a queue and ignoring the 200 ms goal during bursts.",
         "Ставить заявки за очередь и забывать про цель в 200 мс во время всплесков."),
        ("Using floating-point prices, or trusting a userId sent by the client.",
         "Использовать дробные цены или доверять userId, присланному клиентом."),
    ],
    followups=[
        ("How would users see their orders get filled live in the app?",
         "Как пользователи увидят исполнение своих заявок в приложении вживую?"),
        ("How would you show a price chart over a day, week or year?",
         "Как показать график цены за день, неделю или год?"),
        ("How would you reduce the number of calls to the exchange further?",
         "Как ещё сократить число обращений к бирже?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.5, "Millions\nof clients", "client"), "e": (1.8, 0.5, "Exchange", "ext")},
                      [("c", "e", "poll price + place order", "both")], cw=190),
             caption=("The weak design: every client talks to the exchange, so exchange connections explode.",
                      "Слабый вариант: каждый клиент говорит с биржей, и число соединений с биржей взрывается."),
             after=1),
        dict(svg=arch({"c": (0, 0.8, "Clients", "client"), "ss": (1.3, 0, "Symbol\nservice", "worker"),
                       "k": (2.6, 0, "Price\ncache", "cache"), "pp": (3.9, 0, "Price\nprocessor", "worker"),
                       "os": (1.3, 1.6, "Order\nservice", "worker"), "q": (2.6, 1.6, "Queue", "queue"),
                       "od": (3.9, 1.6, "Order dispatch", "worker"), "db": (1.3, 2.6, "Order DB", "db"),
                       "x": (5.3, 0.8, "Exchange", "ext")},
                      [("c", "ss", "poll"), ("ss", "k"), ("pp", "k"), ("c", "os"), ("os", "q"), ("q", "od"),
                       ("os", "db", "", "both"), ("pp", "x", "feed", "dash"), ("od", "x", "orders", "both")],
                      cw=122, rh=70),
             caption=("Good design: one price processor feeds a cache, orders are stored and dispatched through "
                      "a queue. Clients still poll.",
                      "Хорошее решение: один процессор цен питает кэш, заявки сохраняются и отправляются через "
                      "очередь. Клиенты всё ещё опрашивают."),
             after=2),
        dict(svg=arch({"c": (0, 0.3, "Clients", "client"), "ss": (1.5, 0, "Symbol servers\n(SSE)", "worker"),
                       "r": (3, 0, "Redis\npub/sub", "cache"), "pp": (4.5, 0, "Price\nprocessor", "worker"),
                       "os": (1.5, 1.6, "Order service", "worker"), "db": (0, 2.4, "Order DB\n(by userId)", "db"),
                       "kv": (1.5, 2.6, "Key-value\nindex", "cache"), "g": (3, 1.6, "NAT gateway", "lb"),
                       "tp": (3, 2.6, "Trade\nprocessor", "worker"), "x": (4.5, 1.6, "Exchange", "ext")},
                      [("c", "ss", "SSE", "both"), ("r", "ss", "price"), ("pp", "r", "publish"), ("c", "os", "orders"),
                       ("os", "db", "", "both"), ("os", "g"), ("g", "x", "", "both"), ("x", "tp", "trades", "dash"),
                       ("tp", "kv", "lookup", "both"), ("pp", "x", "feed", "dash")], cw=130, rh=64),
             caption=("Strong design: prices are pushed over SSE through Redis pub/sub. Orders go out through one "
                      "gateway. The trade processor uses a key-value index to find orders.",
                      "Сильное решение: цены рассылаются по SSE через Redis pub/sub. Заявки уходят через один "
                      "шлюз. Процессор сделок находит заявки по key-value индексу."),
             after=3),
        dict(svg=arch({"pp": (0, 0.8, "Price processor", "worker"), "r": (1.4, 0.8, "Redis\nchannels", "cache"),
                       "a": (2.9, 0, "Symbol server A", "worker"), "b": (2.9, 1.6, "Symbol server B", "worker"),
                       "u1": (4.3, 0, "Users of AAPL", "client"), "u2": (4.3, 1.6, "Users of META", "client")},
                      [("pp", "r", "AAPL, META"), ("r", "a", "AAPL"), ("r", "b", "META"), ("a", "u1"), ("b", "u2")],
                      cw=125),
             caption=("Each symbol server subscribes only to the symbols its users watch, and pushes the price to "
                      "them.",
                      "Каждый сервер символов подписан только на те тикеры, которые смотрят его пользователи, и "
                      "рассылает им цену."),
             after="d1"),
        dict(svg=sequence(["Client", "Order service", "Order DB", "Exchange", "Key-value"],
                          [(0, 1, "POST /order"), (1, 2, "1. save: pending"), (1, 3, "2. place order"),
                           (3, 1, "externalOrderId", "dash"), (1, 4, "3. index id -> user, order"),
                           (1, 2, "3. status: submitted"), (1, 0, "4. ok", "dash")], cw=120),
             caption=("Create-order flow: save as pending first, call the exchange, then record the exchange id. "
                      "A clean-up job repairs orders stuck in pending.",
                      "Создание заявки: сначала сохраняем как pending, затем вызываем биржу и записываем id "
                      "биржи. Фоновая очистка чинит заявки, застрявшие в pending."),
             after="d3"),
    ],
)
