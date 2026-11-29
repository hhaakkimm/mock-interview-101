"""Flash Sale (source: 24-breakdowns/11-flash-sale). Shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def _units():
    """Pool of unit rows: three buyers claim three different rows in parallel (SKIP LOCKED)."""
    return array([37, 38, 39, 40, 41, 42], marks={0: "d", 1: "d", 2: "d"}, above={0: "A", 1: "B", 2: "C"},
                 below={0: "locked", 1: "locked", 2: "locked"}, cell=64, start=0, idx=False)


def _fair():
    """Timeline: join any time before noon, random order at noon, then FIFO for latecomers."""
    out = []
    segs = [(4, 190, "g", "Before noon", "join any time, no advantage"),
            (200, 110, "w", "Noon", "shuffle everyone"),
            (316, 220, "g", "After noon", "newcomers: first come, first served")]
    for x, w, f, a, b in segs:
        out += [rect(x, 8, w, 54, f, rx=4), text(x + w / 2, 26, a, 12.5, bold=True), text(x + w / 2, 45, b, 10.5)]
    out += [line(4, 82, 536, 82, arrow=True), text(4, 98, "11:55", 10.5, anchor="start"),
            text(250, 98, "12:00", 10.5), text(536, 98, "time", 10.5, anchor="end")]
    return svg(544, 108, *out)


TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Contention", "Inventory", "Admission control", "Queues", "Fairness"],
    title=("Design a Flash Sale System", "Система flash-распродаж"),
    statement=(
        "A shoe brand will release 10,000 pairs of a limited sneaker at noon. Tens of millions of people will try to "
        "buy them within a few seconds. Design the system that lets them compete for the pairs and pay, and that "
        "never sells more pairs than exist.\n\n"
        "This is not a whole shop. Focus on one hard thing: selling very little stock under extreme demand.",
        "Бренд выпускает 10 000 пар лимитированных кроссовок в полдень. Десятки миллионов людей попробуют купить "
        "их за несколько секунд. Спроектируйте систему, где они борются за пары и платят, и которая никогда не "
        "продаёт больше пар, чем есть.\n\n"
        "Это не весь магазин. Сосредоточьтесь на одной сложной вещи: продать очень мало товара при огромном "
        "спросе.",
    ),
    examples="""\
Scale / Масштаб:
  10,000 units in stock / 10 000 единиц товара
  10M users arrive within ~10 s = ~1M requests/s / 10 млн пользователей за ~10 с = ~1 млн запросов/с
  one database handles ~10K reservations/s / одна база выдерживает ~10 тыс. резервов/с
  never oversell, give everyone a fair chance / никогда не продавать лишнее, дать всем честный шанс""",
    clarify=[
        ("What can a user do? See the product, reserve one pair for a few minutes, and pay for it. Catalog, "
         "shipping, refunds and admin tools are out of scope.",
         "Что может делать пользователь? Увидеть товар, зарезервировать одну пару на несколько минут и "
         "оплатить её. Каталог, доставка, возвраты и админка вне рамок."),
        ("Why a reservation step? Payment goes through a third party and takes seconds. We cannot hold a database "
         "lock that long, so we first take a unit off the shelf, then settle the money.",
         "Зачем нужен шаг резервирования? Оплата идёт через стороннюю систему и занимает секунды. Блокировку в "
         "базе столько держать нельзя, поэтому сначала снимаем единицу с полки, а потом проводим оплату."),
        ("What is the top priority? Never oversell, even if many people claim the last pair at the same moment. "
         "Fairness and surviving the crowd come next.",
         "Что важнее всего? Никогда не продавать лишнее, даже если многие хватают последнюю пару одновременно. "
         "Затем идут честность и устойчивость к толпе."),
        ("Is fault tolerance, GDPR and payment security in scope? No, mention them at the end.",
         "Нужны ли отказоустойчивость, GDPR и безопасность платежей? Нет, упомяните их в конце."),
    ],
    requirements=dict(
        functional=[
            ("View the sale item and how many units are left.",
             "Видеть товар распродажи и сколько единиц осталось."),
            ("Reserve one unit for a limited time (for example 10 minutes) while the sale is active.",
             "Зарезервировать одну единицу на ограниченное время (например, 10 минут), пока идёт распродажа."),
            ("Pay for the reserved unit and complete the purchase.",
             "Оплатить зарезервированную единицу и завершить покупку."),
        ],
        nonfunctional=[
            ("No overselling: each unit is given to exactly one buyer.",
             "Никакой перепродажи: каждая единица достаётся ровно одному покупателю."),
            ("Survive millions of users arriving within seconds.",
             "Выдержать миллионы пользователей, пришедших за секунды."),
            ("Fair chance to compete for the stock.",
             "Честный шанс побороться за товар."),
        ],
        estimates=[
            ("Traffic: 10M users in about 10 seconds is roughly 1M requests per second. One database commits about "
             "10K reservations per second, so we face a 100 times gap.",
             "Трафик: 10 млн пользователей за 10 секунд - примерно 1 млн запросов в секунду. Одна база проводит "
             "около 10 тыс. резервов в секунду, то есть разрыв в 100 раз."),
            ("One hot row: every reservation must update the same counter one after another. If each update holds "
             "the row lock for 1 ms, the ceiling is about 1,000 reservations per second, even with 1,000 servers.",
             "Одна горячая строка: каждый резерв обновляет один счётчик строго по очереди. Если каждое обновление "
             "держит блокировку 1 мс, потолок - около 1 000 резервов в секунду, даже при 1 000 серверов."),
            ("Stock is tiny: 10,000 units x about 20 bytes is 200 KB. Storage is not the problem; contention and "
             "admission are.",
             "Товара мало: 10 000 единиц x около 20 байт = 200 КБ. Проблема не в хранилище, а в состязании за "
             "строку и во входе."),
            ("Waiting room: admit about 8,000 users per second (80% of 10K, leaving headroom). The 10,000 units "
             "are claimed in about 1.25 seconds; the rest are told \"sold out\" at once.",
             "Зал ожидания: пускаем около 8 000 пользователей в секунду (80% от 10 тыс., с запасом). 10 000 "
             "единиц разберут за 1,25 секунды, остальным сразу скажут \"распродано\"."),
        ],
    ),
    api=dict(
        text=("Three calls, one per functional requirement. Reserving does not mean buying: it just gives the user "
              "a time window to pay.",
              "Три запроса, по одному на каждое функциональное требование. Резерв - это не покупка, а лишь окно "
              "времени, чтобы заплатить."),
        code="""\
GET  /products/{productId}                     -> Product (price, sale window, units left)
POST /products/{productId}/reservations        -> { reservationId, productId, expiresAt }
POST /reservations/{reservationId}/purchases   -> Purchase (starts the payment)""",
    ),
    data_model=dict(
        text=("The first version uses three tables in one relational database (Postgres) for strong ACID "
              "guarantees. The `reservation_units` table appears in the strong design.",
              "Первая версия использует три таблицы в одной реляционной базе (Postgres) ради строгих гарантий "
              "ACID. Таблица `reservation_units` появляется в сильном решении."),
        code="""\
products          product_id PK | price | sale_start | sale_end | inventory_count
reservations      reservation_id PK | user_id | product_id | status | expires_at
                  status: ACTIVE | PURCHASED | EXPIRED
purchases         purchase_id PK | reservation_id | status | payment_intent_id
                  status: PENDING | COMPLETE | FAILED
reservation_units (product_id, unit_id) PK     -- one row per unit still available""",
    ),
    solutions=[
        dict(name=("Weak: read the count, then write it", "Слабо: прочитать счётчик, потом записать"),
             text=("The Sale service reads `inventory_count`. If it is above 0, it creates a reservation and writes "
                   "the count minus one.\n\n"
                   "The read and the write are two separate steps. Two users can both read 1, both see \"one pair "
                   "left\", and both reserve it. That is overselling, the one thing we must never do.",
                   "Сервис читает `inventory_count`. Если он больше 0, создаёт резерв и записывает счётчик минус "
                   "один.\n\n"
                   "Чтение и запись - два отдельных шага. Двое пользователей могут оба прочитать 1, оба увидеть "
                   "\"осталась одна пара\" и оба её зарезервировать. Это перепродажа, то единственное, чего "
                   "делать нельзя."),
             points=[
                 ("The check and the decrement must be one atomic step: either both happen or neither.",
                  "Проверка и уменьшение должны быть одним атомарным шагом: либо происходят оба, либо ни одно."),
             ]),
        dict(name=("Good: one transaction with a conditional update", "Хорошо: одна транзакция с условным обновлением"),
             text=("A transaction is a group of database steps that succeed or fail together. In one transaction the "
                   "Sale service runs `UPDATE products SET inventory_count = inventory_count - 1 WHERE "
                   "product_id = ? AND inventory_count > 0` and inserts a reservation row with `expires_at` 10 "
                   "minutes ahead. If the update touched 1 row, we won a unit. If it touched 0 rows, it is sold "
                   "out.\n\n"
                   "To pay, the service creates a `PENDING` purchase and asks Stripe for a PaymentIntent. The "
                   "client pays Stripe directly, and Stripe calls our webhook (an HTTP request one system sends to "
                   "another when something happens). The webhook marks the purchase `COMPLETE`. A cron job returns "
                   "expired reservations to the stock.",
                   "Транзакция - это группа шагов в базе, которые либо выполняются все, либо ни один. В одной "
                   "транзакции сервис выполняет `UPDATE products SET inventory_count = inventory_count - 1 WHERE "
                   "product_id = ? AND inventory_count > 0` и добавляет строку резерва с `expires_at` через 10 "
                   "минут. Если обновилась 1 строка, мы получили единицу. Если 0 строк - распродано.\n\n"
                   "Для оплаты сервис создаёт покупку `PENDING` и просит у Stripe PaymentIntent. Клиент платит "
                   "прямо Stripe, а Stripe вызывает наш webhook (HTTP-запрос, который одна система шлёт другой, "
                   "когда что-то произошло). Webhook помечает покупку `COMPLETE`. Cron-задача возвращает "
                   "просроченные резервы на склад."),
             points=[
                 ("Correct: never oversells. But every request fights for one row, so the ceiling is about 1,000 "
                  "reservations per second.",
                  "Правильно: перепродажи нет. Но все запросы дерутся за одну строку, поэтому потолок - около "
                  "1 000 резервов в секунду."),
                 ("Cron frees expired units late: a buyer may see \"sold out\" while stock is already free.",
                  "Cron освобождает просроченные единицы с опозданием: покупатель может увидеть \"распродано\", "
                  "хотя товар уже свободен."),
                 ("Millions of users hit the database directly: it will time out.",
                  "Миллионы пользователей идут прямо в базу: она не выдержит."),
             ]),
        dict(name=("Strong: row per unit, on-demand reclaim, waiting room",
                   "Сильно: строка на единицу, возврат по требованию, зал ожидания"),
             text=("Three changes. First, remove the hot row: store one row per unit in `reservation_units` and let "
                   "each buyer claim any free row with `FOR UPDATE SKIP LOCKED`. Second, return expired units "
                   "only when buyers need them. Third, put a waiting room in front: users wait there and are let "
                   "in at a rate the database can take.\n\n"
                   "A reservation is then a short transaction: pick one free unit row, delete it, insert the "
                   "reservation row, commit. Because the unit and the reservation are in the same database they "
                   "change atomically.",
                   "Три изменения. Первое: убираем горячую строку. Храним по строке на единицу в "
                   "`reservation_units`, и каждый покупатель занимает любую свободную строку через `FOR UPDATE "
                   "SKIP LOCKED`. Второе: возвращаем просроченные единицы только когда они нужны покупателям. "
                   "Третье: ставим перед системой зал ожидания: пользователи ждут там, и их пускают с такой "
                   "скоростью, которую выдержит база.\n\n"
                   "Резерв - это короткая транзакция: взять одну свободную строку-единицу, удалить её, вставить "
                   "строку резерва, закоммитить. Единица и резерв лежат в одной базе, поэтому меняются "
                   "атомарно."),
             points=[
                 ("The 10,000 unit rows can be claimed in parallel instead of one after another.",
                  "10 000 строк-единиц можно занимать параллельно, а не одну за другой."),
                 ("The database sees only about 8,000 admitted users per second, however big the crowd is.",
                  "База видит только около 8 000 допущенных пользователей в секунду, какой бы большой ни была "
                  "толпа."),
                 ("Trade-off: more rows, and a waiting room is a new service to run. Both are cheap compared to "
                  "failing on the sale day.",
                  "Компромисс: больше строк, а зал ожидания - ещё один сервис. Оба варианта дешёвые по сравнению "
                  "со сбоем в день распродажи."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we handle the hot inventory row?", "Как справиться с горячей строкой остатка?"),
             text=("The conditional update is correct, but a database serializes writers to one row: the second "
                   "request waits until the first commits. Think of a shop with one cashier and 10,000 pairs. "
                   "More servers do not help, because they all queue at the same row.\n\n"
                   "Option 1: move the counter to Redis. A Redis command runs one at a time in memory, so the "
                   "counter is much faster, about 100K operations per second. We also need a sorted set of "
                   "reservations by expiry time. Check, decrement and record the reservation must be one Lua "
                   "script (Redis runs it atomically). Downsides: it is still one hot key, and Redis is now part of "
                   "the source of truth, split from the database.\n\n"
                   "Option 2: make many rows. Instead of one counter that holds 10,000, keep 10,000 rows, one per unit. Each "
                   "buyer locks one row. Plain `FOR UPDATE LIMIT 1` makes everyone pick the same first row and "
                   "wait. `SKIP LOCKED` tells the database to skip rows locked by others: buyer A locks unit 37, "
                   "B skips it and locks 38, C locks 39. They work in parallel. Everything stays in one "
                   "transactional database. This is the idea Shopify uses.\n\n"
                   "We choose option 2.",
                   "Условное обновление правильное, но база выстраивает писателей одной строки в очередь: второй "
                   "запрос ждёт, пока первый закоммитится. Представьте магазин с одним кассиром и 10 000 парами. "
                   "Больше серверов не поможет: все стоят в очереди к одной строке.\n\n"
                   "Вариант 1: вынести счётчик в Redis. Команды Redis выполняются по одной в памяти, поэтому "
                   "счётчик намного быстрее, около 100 тыс. операций в секунду. Нужен ещё sorted set резервов по "
                   "времени истечения. Проверка, уменьшение и запись резерва должны быть одним Lua-скриптом (Redis "
                   "выполняет его атомарно). Минусы: это всё ещё один горячий ключ, а Redis становится частью "
                   "источника истины, отдельной от базы.\n\n"
                   "Вариант 2: сделать много строк. Вместо одного счётчика со значением 10 000 храним 10 000 строк, по одной "
                   "на единицу. Каждый покупатель блокирует одну строку. Простой `FOR UPDATE LIMIT 1` заставляет "
                   "всех выбрать одну и ту же первую строку и ждать. `SKIP LOCKED` говорит базе пропускать "
                   "строки, заблокированные другими: покупатель A блокирует единицу 37, B пропускает её и "
                   "блокирует 38, C блокирует 39. Они работают параллельно. Всё остаётся в одной "
                   "транзакционной базе. Так делает Shopify.\n\n"
                   "Выбираем вариант 2."),
             points=[
                 ("If the keyword is not on the tip of your tongue, say: \"one row per unit, claim any row that "
                  "nobody else holds\".",
                  "Если слово не вспомнилось, скажите так: \"строка на единицу, берём любую строку, которую "
                  "никто не держит\"."),
                 ("For a huge catalog, keep only a bounded pool of rows and refill it, instead of one row per "
                  "physical unit.",
                  "Для огромного каталога держите ограниченный пул строк и пополняйте его, а не создавайте "
                  "строку на каждую физическую единицу."),
             ]),
        dict(title=("How do we return expired reservations fast?",
                    "Как быстро возвращать просроченные резервы?"),
             text=("A cron job every 10 seconds frees a unit up to 10 seconds late. In a flash sale that is "
                   "unacceptable: a buyer could hear \"sold out\" while units are free.\n\n"
                   "Delayed jobs: when we reserve, we also put a message `ExpireReservation(id)` into a queue "
                   "with a 10-minute delay. When it arrives, a worker checks that the reservation is still "
                   "`ACTIVE` and returns the unit. It works, but millions of reservations make millions of "
                   "messages, and delivery is never exactly on time.\n\n"
                   "Reclaim on demand: what we really need is that nobody is told \"sold out\" wrongly. So "
                   "reclaim only when the pool is empty. A buyer that finds no free unit first looks for "
                   "reservations that already expired, marks a batch (say 50) `EXPIRED`, keeps one unit for "
                   "itself and returns the other 49 to the pool. Only one request per product may do this at a "
                   "time, using a short per-product lock, so thousands of buyers do not all run the same "
                   "cleanup.",
                   "Cron раз в 10 секунд освобождает единицу с опозданием до 10 секунд. В flash-распродаже это "
                   "недопустимо: покупатель услышит \"распродано\", когда есть свободные единицы.\n\n"
                   "Отложенные задачи: при резерве кладём в очередь сообщение `ExpireReservation(id)` с задержкой "
                   "10 минут. Когда оно приходит, воркер проверяет, что резерв всё ещё `ACTIVE`, и возвращает "
                   "единицу. Работает, но миллионы резервов - это миллионы сообщений, и доставка никогда не бывает "
                   "ровно вовремя.\n\n"
                   "Возврат по требованию: на самом деле нужно, чтобы никому не сказали \"распродано\" ошибочно. "
                   "Поэтому возвращаем только когда пул пуст. Покупатель, не нашедший свободной единицы, сначала "
                   "ищет уже просроченные резервы, помечает пачку (скажем, 50) как `EXPIRED`, оставляет одну "
                   "единицу себе, а остальные 49 возвращает в пул. Это может делать только один запрос на товар "
                   "одновременно, через короткую блокировку на товар, чтобы тысячи покупателей не запускали одну "
                   "и ту же уборку."),
             points=[
                 ("The reclaiming buyer keeps one unit. Otherwise it frees all 50 and then races everybody else "
                  "for one.",
                  "Покупатель, выполняющий возврат, оставляет одну единицу себе. Иначе он освободит все 50 и "
                  "потом будет состязаться со всеми за одну."),
                 ("Always check `ACTIVE` before expiring: the user may have paid a moment before.",
                  "Всегда проверяйте `ACTIVE` перед истечением: пользователь мог заплатить за миг до этого."),
             ]),
        dict(title=("How do we survive millions of users at once?",
                    "Как выдержать миллионы пользователей одновременно?"),
             text=("Even with the hot row gone, the database commits about 10K reservations per second. There "
                   "is no clever query that fixes a capacity limit. We must control how fast users reach it.\n\n"
                   "Rate limit at the gateway: allow 10K requests per second and answer others with `429 Too Many "
                   "Requests`. It protects the database, but millions of users immediately retry, and the "
                   "retries make another spike (a thundering herd).\n\n"
                   "Virtual waiting room: users first go to a separate Waiting Room service that stores each "
                   "user's place in Redis. The client polls its status. An admission controller lets users "
                   "through at about 8,000 per second and gives each a short-lived signed admission token. The "
                   "gateway checks the token (it verifies the signature without a database call) before "
                   "letting `POST /reservations` through, so nobody can skip the line. The waiting room is a "
                   "separate service because it takes far more traffic than the Sale service and scales alone.",
                   "Даже без горячей строки база проводит около 10 тыс. резервов в секунду. Никакой хитрый "
                   "запрос не устранит предел мощности. Нужно управлять тем, как быстро пользователи до неё "
                   "доходят.\n\n"
                   "Лимит на шлюзе: пропускаем 10 тыс. запросов в секунду, остальным отвечаем `429 Too Many "
                   "Requests`. Это защищает базу, но миллионы пользователей сразу повторяют запрос, и повторы "
                   "создают новый всплеск (thundering herd, лавина).\n\n"
                   "Виртуальный зал ожидания: пользователи сначала попадают в отдельный сервис Waiting Room, "
                   "который хранит место каждого в Redis. Клиент опрашивает свой статус. Контроллер допуска "
                   "пропускает пользователей со скоростью около 8 000 в секунду и выдаёт каждому короткоживущий "
                   "подписанный токен допуска. Шлюз проверяет токен (подпись проверяется без обращения к базе) "
                   "перед тем, как пропустить `POST /reservations`, поэтому проскочить очередь нельзя. Зал "
                   "ожидания - отдельный сервис, потому что трафика у него намного больше, чем у сервиса "
                   "продажи, и он масштабируется сам по себе."),
             points=[
                 ("Choosing the rate is a balance: too fast overloads the database, too slow wastes capacity.",
                  "Скорость допуска - это баланс: слишком быстро перегрузит базу, слишком медленно потратит "
                  "ресурс зря."),
                 ("When the stock is gone, set one \"sold out\" flag so every waiting user hears it at once.",
                  "Когда товар закончился, ставьте один флаг \"распродано\", чтобы все ожидающие узнали об этом "
                  "сразу."),
             ]),
        dict(title=("How do we make the line fair?", "Как сделать очередь честной?"),
             text=("Plain first-come-first-served turns the first milliseconds into a race of network speed and "
                   "bots. Better: open the waiting room before the sale, but admit nobody before noon. At noon, "
                   "shuffle everyone who is already waiting in random order. Joining at 11:55 gives no advantage "
                   "over 11:59:59. People who arrive after noon join the back of the line in normal order.\n\n"
                   "Also fight cheating. Require a logged-in account and allow one place per user per sale. Add a "
                   "CAPTCHA against bots. The signed token stops anyone from jumping ahead. If the waiting room "
                   "uses several Redis shards, give each user a global order value so the shards do not decide "
                   "separately.",
                   "Простая очередь \"первый пришёл - первый обслужен\" превращает первые миллисекунды в гонку "
                   "скорости сети и ботов. Лучше: открыть зал ожидания до начала, но никого не пускать до "
                   "полудня. В полдень перемешиваем в случайном порядке всех, кто уже ждёт. Вход в 11:55 не "
                   "даёт преимущества перед 11:59:59. Те, кто пришёл после полудня, встают в конец очереди в "
                   "обычном порядке.\n\n"
                   "Ещё нужно бороться с обманом. Требуем вход в аккаунт и одно место на пользователя на "
                   "распродажу. Ставим CAPTCHA против ботов. Подписанный токен не даёт никому прыгнуть вперёд. "
                   "Если зал ожидания использует несколько шардов Redis, у каждого пользователя должно быть "
                   "глобальное значение порядка, чтобы шарды не решали по отдельности."),
             points=[
                 ("Being there on time matters; being the fastest request does not.",
                  "Важно прийти вовремя, но не важно быть самым быстрым запросом."),
             ]),
    ],
    hints=[
        ("Two users read \"1 pair left\" at the same time. What goes wrong, and which single step prevents it?",
         "Двое одновременно читают \"осталась 1 пара\". Что идёт не так и какой единственный шаг это "
         "предотвращает?"),
        ("Why does adding more app servers not help when everyone updates one row?",
         "Почему больше серверов приложения не помогает, если все обновляют одну строку?"),
        ("If each unit had its own row, how would two buyers avoid picking the same row without waiting?",
         "Если у каждой единицы своя строка, как двум покупателям не выбрать одну строку и не ждать?"),
        ("The database takes 10K per second but 1M requests arrive. Where must you slow people down, and "
         "how do you avoid retry storms?",
         "База принимает 10 тыс. в секунду, а приходит 1 млн запросов. Где нужно притормозить людей и как "
         "избежать лавины повторов?"),
    ],
    rubric=[
        ("Junior: three clear endpoints, a reservation step, and a database transaction for the decrement.",
         "Начинающий: три понятных запроса, шаг резервирования и транзакция в базе для уменьшения остатка."),
        ("Mid-level: explains why the check and decrement must be atomic, handles payment with a webhook, and "
         "expires reservations with a job.",
         "Middle: объясняет, почему проверка и уменьшение должны быть атомарными, обрабатывает оплату через "
         "webhook и истекает резервы задачей."),
        ("Senior: spots the hot row, compares Redis with one-row-per-unit and `SKIP LOCKED`, and sees the "
         "database ceiling.",
         "Senior: замечает горячую строку, сравнивает Redis со строкой на единицу и `SKIP LOCKED`, видит "
         "потолок базы."),
        ("Staff: adds a waiting room with signed tokens, on-demand reclaim, a fair randomized queue, and sizes "
         "everything from load tests.",
         "Staff: добавляет зал ожидания с подписанными токенами, возврат по требованию, честную "
         "рандомизированную очередь и считает всё по нагрузочным тестам."),
    ],
    pitfalls=[
        ("Reading the stock and writing it back in two steps: overselling is guaranteed.",
         "Читать остаток и записывать его двумя шагами: перепродажа гарантирована."),
        ("Holding a database transaction open while the user pays through a third party.",
         "Держать транзакцию в базе открытой, пока пользователь платит через стороннюю систему."),
        ("Using a rate limiter alone: rejected users retry at once and create a bigger spike.",
         "Использовать только ограничитель скорости: отклонённые пользователи сразу повторяют запрос и "
         "создают ещё больший всплеск."),
        ("Returning expired units with a slow cron, so buyers see \"sold out\" while stock is free.",
         "Возвращать просроченные единицы медленным cron, из-за чего покупатели видят \"распродано\" при "
         "свободном товаре."),
    ],
    followups=[
        ("What happens if the payment webhook is delayed or arrives twice?",
         "Что будет, если webhook об оплате задержался или пришёл дважды?"),
        ("How would you serve the product page itself to 10M users without touching the database?",
         "Как отдать саму страницу товара 10 млн пользователей, не трогая базу?"),
        ("How would you detect and block bots that open thousands of accounts?",
         "Как обнаруживать и блокировать ботов, которые открывают тысячи аккаунтов?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "g": (1, 0, "API\ngateway", "lb"),
                       "s": (2, 0, "Sale\nservice"), "d": (3, 0, "Postgres", "db"),
                       "x": (2, 1.4, "Stripe", "ext")},
                      [("c", "g", "", "both"), ("g", "s", "", "both"), ("s", "d", "one tx", "both"),
                       ("s", "x", "PaymentIntent,\nwebhook", "dash both")], cw=150, bw=90),
             caption=("Good design: one database transaction per reservation; Stripe confirms the payment later "
                      "with a webhook.",
                      "Хорошее решение: одна транзакция в базе на резерв; Stripe позже подтверждает оплату через "
                      "webhook."),
             after=2),
        dict(svg=arch({"c": (0, 0, "Users", "client"), "w": (1, 0, "Waiting room\nservice"),
                       "r": (2, 0, "Redis\n(queue)", "cache"), "a": (3, 0, "Admission\ncontroller"),
                       "g": (0, 1.4, "API\ngateway", "lb"), "s": (1, 1.4, "Sale\nservice"),
                       "d": (2, 1.4, "Postgres", "db")},
                      [("c", "w", "join, poll"), ("w", "r", "", "both"), ("a", "r", "admit"),
                       ("c", "g", "token", "dash"), ("g", "s", "token ok"), ("s", "d", "claim row")],
                      cw=150, bw=90),
             caption=("Strong design: users wait in the waiting room; only admitted users with a signed token reach "
                      "the Sale service and the unit rows.",
                      "Сильное решение: пользователи ждут в зале ожидания; к сервису продажи и строкам-единицам "
                      "доходят только допущенные пользователи с подписанным токеном."),
             after=3),
        dict(svg=_units(),
             caption=("Row per unit: A locks 37, B skips it and locks 38, C locks 39. Three buyers work in "
                      "parallel, nobody waits.",
                      "Строка на единицу: A блокирует 37, B пропускает её и блокирует 38, C блокирует 39. Трое "
                      "покупателей работают параллельно, никто не ждёт."),
             after="d1"),
        dict(svg=sequence(["User", "Waiting room", "Gateway", "Sale service"],
                          [(0, 1, "join the room"), (1, 0, "place id", "dash"), (0, 1, "poll: status?"),
                           (1, 0, "waiting", "dash"), (0, 1, "poll again"), (1, 0, "admitted + token", "dash"),
                           (0, 2, "POST reservation + token"), (2, 3, "token valid"),
                           (3, 0, "reservation, expiresAt", "dash")], cw=140),
             caption=("Waiting room flow: the user polls until admitted, then calls the gateway with a signed "
                      "token that it can verify without the database.",
                      "Поток зала ожидания: пользователь опрашивает статус до допуска, затем идёт на шлюз с "
                      "подписанным токеном, который можно проверить без базы."),
             after="d3"),
        dict(svg=_fair(),
             caption=("A fair line: everybody present at noon is shuffled randomly, so being first by milliseconds "
                      "gives no edge. Latecomers queue in normal order.",
                      "Честная очередь: всех, кто пришёл к полудню, перемешивают случайно, поэтому быть первым на "
                      "миллисекунды не даёт преимущества. Опоздавшие встают в обычную очередь."),
             after="d4"),
    ],
)
