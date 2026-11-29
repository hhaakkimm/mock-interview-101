"""Design Gopuff (local delivery): availability across nearby warehouses + orders without double booking."""
from figs import *
from sdfigs import *


def _nearby_fig():
    """Map: the user, a 60-mile circle, and distribution centers (DCs) with travel times."""
    out = []
    cx, cy, R = 260, 130, 105
    out.append(circle(cx, cy, R, "none", stroke="#666", dash=True))
    out.append(text(cx + 70, cy - R + 4, "60 miles", 11, italic=True, fill="#444"))
    out.append(circle(cx, cy, 7, "k"))
    out.append(text(cx, cy + 18, "customer", 11))
    inside = [(210, 90, "A", "25 min", "g"), (330, 75, "B", "70 min", "w"), (300, 190, "C", "40 min", "g")]
    outside = [(55, 55, "D"), (470, 215, "E"), (70, 220, "F"), (465, 40, "G")]
    for x, y, n, t, f in inside:
        out.append(rect(x - 14, y - 12, 28, 24, f, rx=3))
        out.append(text(x, y, n, 13, bold=True))
        out.append(text(x, y + 22, t, 11))
    out.append(text(330, 107, "(river)", 10, italic=True, fill="#444"))
    for x, y, n in outside:
        out.append(rect(x - 14, y - 12, 28, 24, "w", rx=3, dash=True))
        out.append(text(x, y, n, 13, fill="#666"))
    out.append(text(260, 262, "Inside the circle: ask the travel-time service. Outside: skip. Grey = deliverable in 60 min.",
                    11, fill="#222"))
    return svg(540, 276, *out)


TOPIC = dict(
    level="Easy",
    group="Classic designs",
    topics=["Local delivery", "Inventory", "Strong consistency", "Read-heavy systems"],
    title=("Design Gopuff (Local Delivery)", "Сервис быстрой доставки (Gopuff)"),
    statement=(
        "Design the backend of Gopuff, an app that delivers things from a convenience store in about an hour. "
        "Gopuff has many small warehouses close to customers. We call each one a distribution center, or DC.\n\n"
        "A customer opens the app and sees which items can reach them within 1 hour. An item counts as available "
        "if some DC close enough has it in stock. Then the customer orders several items at once. Two customers "
        "must never buy the same physical item.",
        "Спроектируйте бэкенд Gopuff - приложения, которое привозит товары как из магазина у дома примерно за час. "
        "У Gopuff много маленьких складов рядом с клиентами. Каждый такой склад называем распределительным "
        "центром, или DC.\n\n"
        "Клиент открывает приложение и видит, какие товары ему успеют привезти за 1 час. Товар считается "
        "доступным, если он есть на складе какого-то из достаточно близких DC. Потом клиент заказывает сразу "
        "несколько товаров. Два клиента не должны купить один и тот же физический товар.",
    ),
    examples="""\
Scale / Масштаб:
  10,000 DCs, 100,000 items in the catalog / 10 000 складов, 100 000 товаров в каталоге
  10M orders per day / 10 млн заказов в день
  availability answer < 100 ms / ответ о наличии < 100 мс
  orders: strongly consistent / заказы: строгая консистентность""",
    clarify=[
        ("Do we handle payments, driver routing, search and returns? No. We only do availability and ordering.",
         "Нужны ли оплата, маршруты курьеров, поиск и возвраты? Нет. Мы делаем только наличие товаров и заказы."),
        ("What does \"available\" mean exactly? The item is in stock in at least one DC that can deliver within 1 "
         "hour. The quantity shown is the sum over all such DCs.",
         "Что значит \"доступен\"? Товар есть на складе хотя бы одного DC, который успевает за 1 час. Показываем "
         "сумму остатков по всем таким DC."),
        ("How fresh must availability be? About a minute old is fine. The order itself must use exact numbers.",
         "Насколько свежим должно быть наличие? Устаревание на минуту допустимо. А сам заказ должен опираться на "
         "точные цифры."),
        ("If one item of an order is sold out, do we ship the rest? No. The order is all or nothing, and the "
         "customer gets a clear message.",
         "Если один товар из заказа закончился, привозим остальное? Нет. Заказ либо целиком, либо никак, а клиент "
         "получает понятное сообщение."),
    ],
    requirements=dict(
        functional=[
            ("A customer sees which items can be delivered within 1 hour to their location, with quantities.",
             "Клиент видит, какие товары можно привезти ему за 1 час, и в каком количестве."),
            ("A customer orders several items in one order.",
             "Клиент заказывает несколько товаров одним заказом."),
        ],
        nonfunctional=[
            ("Availability requests are fast: under 100 ms (they power browsing and search).",
             "Запросы о наличии быстрые: меньше 100 мс (на них держится просмотр каталога и поиск)."),
            ("Orders are strongly consistent: the same physical item is never sold twice.",
             "Заказы строго консистентны: один физический товар никогда не продаётся дважды."),
            ("Scale: 10,000 DCs, 100,000 catalog items, about 10 million orders per day.",
             "Масштаб: 10 000 DC, 100 000 товаров в каталоге, около 10 млн заказов в день."),
        ],
        estimates=[
            ("Orders: 10M per day / 100,000 seconds (a day rounded) = about 100 orders per second. This is small.",
             "Заказы: 10 млн в день / 100 000 секунд (сутки, округлённо) = около 100 заказов в секунду. Это немного."),
            ("Availability reads: a shopper looks at about 10 pages, and only 5% of visits end in an order. "
             "So 100 x 10 / 0.05 = 20,000 reads per second. Reads outnumber orders 200 to 1.",
             "Чтения наличия: покупатель смотрит около 10 страниц, и только 5% визитов заканчиваются заказом. "
             "Значит, 100 x 10 / 0.05 = 20 000 чтений в секунду. Чтений в 200 раз больше, чем заказов."),
            ("Storage: if each DC stocks about 10,000 of the 100,000 items, that is 10,000 x 10,000 = 100M inventory "
             "rows x about 50 bytes = 5 GB. One database holds this easily. The hard part is read traffic.",
             "Хранилище: если каждый DC держит около 10 000 из 100 000 товаров, это 10 000 x 10 000 = 100 млн строк "
             "остатков x около 50 байт = 5 ГБ. Одна база это вмещает. Сложность - в потоке чтений."),
        ],
    ),
    api=dict(
        text=("Two endpoints. Both take the customer's location, because \"available\" depends on where the "
              "customer is.",
              "Два запроса. Оба получают координаты клиента, ведь \"доступно\" зависит от того, где он находится."),
        code="""\
GET /availability?lat=40.7&long=-74.0&keyword=chips&page=1
-> { "items": [ { "item_id": 42, "name": "Cheetos", "quantity": 17 }, ... ],
     "next_page": 2 }

POST /orders
{ "lat": 40.7, "long": -74.0,
  "items": [ { "item_id": 42, "qty": 2 }, { "item_id": 7, "qty": 1 } ] }
-> 201 { "order_id": "o123", "status": "CONFIRMED" }
   409 { "sold_out": [ 7 ] }       // all or nothing""",
    ),
    data_model=dict(
        text=("An Item is a kind of product (Cheetos). Inventory is how many of that item lie in one DC. It is like "
              "a class and its instances. Orders and inventory go into the same database, which matters later.",
              "Item - это вид товара (Cheetos). Inventory - сколько штук этого товара лежит в одном DC. Это как "
              "класс и его экземпляры. Заказы и остатки лежат в одной базе, и дальше это окажется важным."),
        code="""\
distribution_centers
  dc_id PK, lat, long, region_id     -- region_id = first 3 digits of the zip code
items
  item_id PK, name, description
inventory
  dc_id, item_id, quantity, region_id    PRIMARY KEY (dc_id, item_id)
orders
  order_id PK, user_id, lat, long, status, created_at
order_items
  order_id, item_id, dc_id, qty""",
    ),
    solutions=[
        dict(name=("Weak: straight-line distance, orders and inventory in two stores",
                   "Слабо: расстояние по прямой, заказы и остатки в двух хранилищах"),
             text=("To find nearby DCs we measure the straight-line distance from the customer to every DC and keep "
                   "those within some number of miles. Inventory lives in a key-value store (fast, simple) and "
                   "orders live in a SQL database.\n\n"
                   "To place an order the server locks the inventory records, creates the order, decreases the "
                   "stock, and releases the lock. Each store is a good fit for its own job. But the steps happen "
                   "in two different systems, and that hurts.",
                   "Чтобы найти ближние DC, считаем расстояние по прямой от клиента до каждого DC и берём те, что "
                   "ближе заданного числа миль. Остатки лежат в key-value хранилище (быстро и просто), а заказы - в "
                   "SQL базе.\n\n"
                   "Чтобы оформить заказ, сервер блокирует записи остатков, создаёт заказ, уменьшает остаток и "
                   "снимает блокировку. Каждое хранилище хорошо для своей задачи. Но шаги идут в двух разных "
                   "системах, и это больно."),
             points=[
                 ("Crash after the order is created but before the stock is decreased: the same item can be "
                  "promised to the next customer. You need a sweeper that finds and reverses such orders.",
                  "Сбой после создания заказа, но до уменьшения остатка: тот же товар обещают следующему клиенту. "
                  "Нужен сборщик, который находит и откатывает такие заказы."),
                 ("Deadlock: customer 1 holds the lock on item A and waits for B, customer 2 holds B and waits for "
                  "A. Nobody moves.",
                  "Взаимная блокировка: клиент 1 держит блокировку на товаре A и ждёт B, клиент 2 держит B и ждёт A. "
                  "Никто не двигается."),
             ]),
        dict(name=("Good: one Postgres, one transaction per order",
                   "Хорошо: одна Postgres, одна транзакция на заказ"),
             text=("Put orders and inventory in the same Postgres. A transaction is a group of steps that either "
                   "all happen or none happen. We run the whole order as one transaction: check stock, decrease it, "
                   "write the order, commit. If two customers want the last item, only one commit wins and the "
                   "other one fails cleanly.\n\n"
                   "We split the app into three services. The Availability service answers browsing requests. The "
                   "Orders service places orders. A shared Nearby service says which DCs can reach a location. "
                   "Availability reads from replicas, orders write to the leader.",
                   "Кладём заказы и остатки в одну Postgres. Транзакция - это группа шагов, которые выполняются либо "
                   "все, либо ни один. Весь заказ идёт одной транзакцией: проверить остаток, уменьшить его, записать "
                   "заказ, зафиксировать. Если двое хотят последний товар, фиксация удастся только одному, а второй "
                   "аккуратно получит отказ.\n\n"
                   "Делим приложение на три сервиса. Availability отвечает на запросы просмотра. Orders оформляет "
                   "заказы. Общий сервис Nearby говорит, какие DC достают до точки. Availability читает с реплик, "
                   "заказы пишутся в лидера."),
             points=[
                 ("No custom locking code, no sweeper: the database guarantees atomicity.",
                  "Нет своего кода блокировок и нет сборщика: атомарность гарантирует база."),
                 ("Cost: inventory and orders now scale together, and we cannot pick the best store for each. At "
                  "100 orders per second this is acceptable.",
                  "Цена: остатки и заказы теперь масштабируются вместе, и нельзя выбрать лучшее хранилище для "
                  "каждого. При 100 заказах в секунду это терпимо."),
                 ("Still weak: 20,000 availability reads per second hit the database, and we call the travel-time "
                  "service for far too many DCs.",
                  "Всё ещё слабо: 20 000 чтений наличия в секунду бьют по базе, а сервис времени в пути мы "
                  "спрашиваем про слишком много DC."),
             ]),
        dict(name=("Strong: pruned nearby search, regional partitions, replicas and a cache",
                   "Сильно: отсев ближних DC, региональные партиции, реплики и кэш"),
             text=("The Nearby service keeps the DC list in memory (refreshed every 5 minutes, because buildings do "
                   "not move). For a customer it first keeps only DCs inside a 60-mile circle, then asks a "
                   "travel-time service for real drive times, and keeps those up to 60 minutes.\n\n"
                   "The inventory table is partitioned by region, which is the first 3 digits of the zip code, so "
                   "one query touches only one or two partitions. Availability reads go to read replicas, and a "
                   "Redis cache with a 1-minute TTL answers repeated questions from memory. Orders still use the "
                   "leader and one transaction.",
                   "Сервис Nearby держит список DC в памяти (обновляем раз в 5 минут, здания же не переезжают). Для "
                   "клиента он сначала оставляет только DC внутри круга в 60 миль, потом спрашивает сервис времени "
                   "в пути про реальное время езды и берёт те, где выходит до 60 минут.\n\n"
                   "Таблицу остатков партиционируем по региону - это первые 3 цифры почтового индекса, поэтому "
                   "запрос трогает одну-две партиции. Чтения наличия идут на реплики, а кэш Redis с TTL 1 минута "
                   "отвечает на повторяющиеся вопросы из памяти. Заказы по-прежнему идут в лидера одной "
                   "транзакцией."),
             points=[
                 ("Reads scale by adding replicas and cache nodes. The write path stays small: 100 orders per second.",
                  "Чтения масштабируются репликами и узлами кэша. Путь записи остаётся небольшим: 100 заказов в "
                  "секунду."),
                 ("Stale availability is safe: the order transaction checks the exact stock anyway.",
                  "Устаревшее наличие не страшно: транзакция заказа всё равно проверяет точный остаток."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we stop two customers buying the same item?",
                    "Как не дать двум клиентам купить один товар?"),
             text=("This problem is called double booking. It appears in many designs: tickets, hotel rooms, seats.\n\n"
                   "The simplest correct tool is a guarded update inside one transaction. The `WHERE` condition makes "
                   "the database refuse to go below zero:\n\n"
                   "`UPDATE inventory SET quantity = quantity - 2 WHERE dc_id = 7 AND item_id = 42 AND quantity >= 2`\n\n"
                   "If the statement changes 0 rows, the item is out of stock: roll the whole transaction back and "
                   "return 409. If it changes 1 row, continue. Postgres locks that row until commit, so a second "
                   "customer waits and then sees the new, smaller quantity.\n\n"
                   "Deadlocks come from taking locks in different order. Fix it with one rule: every order updates "
                   "rows sorted by `(dc_id, item_id)`. Alternatively use isolation level `SERIALIZABLE` and retry "
                   "when the database aborts a transaction.",
                   "Эта проблема называется double booking (двойное бронирование). Она встречается везде: билеты, "
                   "номера в отеле, места.\n\n"
                   "Самый простой правильный инструмент - защищённый UPDATE внутри одной транзакции. Условие `WHERE` "
                   "не даёт базе уйти ниже нуля:\n\n"
                   "`UPDATE inventory SET quantity = quantity - 2 WHERE dc_id = 7 AND item_id = 42 AND quantity >= 2`\n\n"
                   "Если команда изменила 0 строк, товара нет: откатываем всю транзакцию и отвечаем 409. Если "
                   "изменила 1 строку, идём дальше. Postgres держит блокировку на строке до фиксации, поэтому второй "
                   "клиент подождёт и увидит уже уменьшенный остаток.\n\n"
                   "Взаимные блокировки возникают из-за разного порядка захвата. Лечится одним правилом: каждый "
                   "заказ обновляет строки в порядке `(dc_id, item_id)`. Другой вариант - уровень изоляции "
                   "`SERIALIZABLE` и повтор, когда база отменила транзакцию."),
             points=[
                 ("Two stores need two-phase tricks. One database turns the problem into one `COMMIT`.",
                  "Два хранилища требуют сложных приёмов. Одна база превращает задачу в один `COMMIT`."),
             ]),
        dict(title=("How do we find DCs that can deliver within 1 hour?",
                    "Как найти DC, которые успевают за 1 час?"),
             text=("Straight-line distance is not enough, because of rivers, borders and traffic. We need real "
                   "drive time, and a separate travel-time service can estimate it (even with live traffic).\n\n"
                   "But asking it about all 10,000 DCs for every request is silly: most are hundreds of miles "
                   "away. So we prune first. A driver cannot go farther than about 60 miles in an hour, so we keep "
                   "only DCs inside a 60-mile circle (a quick cheap math check on the DC list in memory). Maybe a "
                   "few dozen remain. Only these go to the travel-time service, and we keep those with drive time up "
                   "to 60 minutes.\n\n"
                   "In the picture: A (25 min) and C (40 min) qualify, B is close on the map but 70 minutes away "
                   "because of a river.",
                   "Расстояния по прямой мало: есть реки, границы и пробки. Нужно реальное время езды, и его может "
                   "оценить отдельный сервис времени в пути (даже с учётом текущих пробок).\n\n"
                   "Но спрашивать его про все 10 000 DC на каждый запрос глупо: большинство лежат за сотни миль. "
                   "Поэтому сначала отсеиваем. За час нельзя уехать дальше примерно 60 миль, так что оставляем "
                   "только DC внутри круга в 60 миль (быстрая дешёвая проверка по списку DC в памяти). Остаётся "
                   "может быть пара десятков. Только их отправляем в сервис времени в пути и берём те, где езды "
                   "до 60 минут.\n\n"
                   "На рисунке: A (25 мин) и C (40 мин) подходят, а B на карте рядом, но из-за реки до него 70 "
                   "минут."),
             points=[
                 ("Cache the DC list in memory and refresh it every 5 minutes: DCs almost never change.",
                  "Кэшируйте список DC в памяти и обновляйте раз в 5 минут: DC почти не меняются."),
             ]),
        dict(title=("How do we serve 20,000 availability reads per second in under 100 ms?",
                    "Как отдавать 20 000 чтений наличия в секунду быстрее 100 мс?"),
             text=("Three tools, each one removes load.\n\n"
                   "Partitioning: a customer only ever needs DCs from one area. Give each DC a `region_id` (first 3 "
                   "digits of its zip code) and partition `inventory` by it. A query touches one or two partitions "
                   "instead of all 100M rows.\n\n"
                   "Read replicas: availability may be slightly stale, so it can read from replicas. Only orders need "
                   "the leader.\n\n"
                   "Cache: neighbours ask almost the same question. Key the cache by the list of nearby DC ids and "
                   "the query, and store the answer for 1 minute. The Orders service can also delete the affected "
                   "keys after a write, to keep numbers closer to the truth.",
                   "Три инструмента, каждый снимает нагрузку.\n\n"
                   "Партиционирование: клиенту всегда нужны DC из одной области. Даём каждому DC `region_id` (первые "
                   "3 цифры индекса) и партиционируем `inventory` по нему. Запрос трогает одну-две партиции вместо "
                   "всех 100 млн строк.\n\n"
                   "Реплики для чтения: наличие может слегка устареть, поэтому его можно читать с реплик. Лидер "
                   "нужен только заказам.\n\n"
                   "Кэш: соседи задают почти один и тот же вопрос. Ключ кэша - список id ближних DC плюс запрос, "
                   "ответ хранится 1 минуту. Сервис заказов может ещё и удалять затронутые ключи после записи, чтобы "
                   "цифры были ближе к правде."),
             points=[
                 ("Cache TTL is the freshness knob: shorter means more accurate and more load.",
                  "TTL кэша - ручка свежести: короче значит точнее и больше нагрузки."),
             ]),
    ],
    hints=[
        ("Estimate: how many orders per second, and how many availability reads per second? Which one is the "
         "problem?",
         "Прикиньте: сколько заказов в секунду и сколько чтений наличия в секунду? Какая цифра - проблема?"),
        ("What goes wrong if the order and the stock change live in two different databases and the server dies "
         "in the middle?",
         "Что пойдёт не так, если заказ и остаток меняются в двух разных базах, а сервер падает посередине?"),
        ("Do you need to ask the travel-time service about every DC? How can a cheap check shrink the list "
         "first?",
         "Нужно ли спрашивать сервис времени в пути про каждый DC? Чем дешёвая проверка может сократить список?"),
        ("Which reads must be exact and which may be a minute old? What follows from that?",
         "Какие чтения должны быть точными, а какие могут отставать на минуту? Что из этого следует?"),
    ],
    rubric=[
        ("Junior: defines the two endpoints and the Item / Inventory / DC / Order entities, and sums stock over "
         "nearby DCs.",
         "Начинающий: описывает два запроса и сущности Item / Inventory / DC / Order, суммирует остатки по ближним "
         "DC."),
        ("Mid-level: puts orders and inventory in one database with a transaction, explains double booking, and "
         "knows straight-line distance is not enough.",
         "Middle: кладёт заказы и остатки в одну базу и использует транзакцию, объясняет double booking и понимает, "
         "что расстояния по прямой мало."),
        ("Senior: estimates 20K reads per second, prunes DCs before the travel-time call, adds replicas, cache and "
         "regional partitions, and avoids deadlocks by lock ordering.",
         "Senior: оценивает 20 тыс. чтений в секунду, отсеивает DC перед вызовом сервиса времени в пути, добавляет "
         "реплики, кэш и региональные партиции и избегает взаимных блокировок упорядочиванием."),
        ("Staff: argues when splitting orders and inventory becomes worth the pain, handles partial fulfilment "
         "across DCs, and plans for cache and replica lag.",
         "Staff: объясняет, когда разделение заказов и остатков стоит боли, учитывает частичное выполнение заказа "
         "из нескольких DC и продумывает отставание кэша и реплик."),
    ],
    pitfalls=[
        ("Using straight-line distance as the final answer and ignoring rivers, borders and traffic.",
         "Принять расстояние по прямой за окончательный ответ и забыть про реки, границы и пробки."),
        ("Calling the travel-time service for every DC instead of pruning first.",
         "Вызывать сервис времени в пути для каждого DC вместо предварительного отсева."),
        ("Splitting orders and inventory across two stores without a plan for crashes and deadlocks.",
         "Развести заказы и остатки по двум хранилищам без плана на сбои и взаимные блокировки."),
    ],
    followups=[
        ("An order needs items that sit in two different DCs. How do you reserve them in one transaction?",
         "Заказ требует товары из двух разных DC. Как зарезервировать их одной транзакцией?"),
        ("How would you split the catalog away from inventory and add search?",
         "Как бы вы отделили каталог от остатков и добавили поиск?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.5, "Customer", "client"), "a": (1, 0.5, "App server", "worker"),
                       "k": (2, 0, "Inventory\n(key-value)", "db"), "o": (2, 1, "Orders\n(SQL)", "db")},
                      [("c", "a"), ("a", "k", "1. lock, decrease", "both"), ("a", "o", "2. create order", "both")],
                      cw=170, bw=104, bh=52, rh=92),
             caption=("The weak design: stock and orders live in two stores, so a crash between the steps breaks "
                      "the promise.",
                      "Слабый вариант: остатки и заказы в двух хранилищах, поэтому сбой между шагами ломает "
                      "обещание."),
             after=1),
        dict(svg=arch({"c": (0, 1, "Customer", "client"), "av": (1, 0, "Availability\nservice", "worker"),
                       "os": (1, 2, "Orders\nservice", "worker"), "nb": (2, 0, "Nearby\nservice"),
                       "tt": (2, 1, "Travel time\nservice", "ext"), "pg": (2.4, 2, "Postgres\norders + stock", "db")},
                      [("c", "av"), ("c", "os"), ("av", "nb", "which DCs?"), ("nb", "tt", "drive time", "both"),
                       ("av", "pg", "", "dash"), ("os", "pg", "1 transaction", "both")],
                      cw=170, bw=104, bh=52, rh=92),
             caption=("One Postgres holds orders and stock. The Orders service uses one transaction; Availability "
                      "asks Nearby which DCs to read.",
                      "Одна Postgres хранит заказы и остатки. Сервис заказов работает одной транзакцией, а "
                      "Availability спрашивает у Nearby, какие DC читать."),
             after=2),
        dict(svg=arch({"c": (0, 1, "Customer", "client"), "nb": (1, 0, "Nearby\nservice"),
                       "tt": (2, 0, "Travel time\nservice", "ext"), "av": (1, 1, "Availability\nservice", "worker"),
                       "k": (1, 2, "Redis cache\nTTL 1 min", "cache"), "rep": (2, 2, "Read replicas\n(by region)", "db"),
                       "os": (0, 3, "Orders\nservice", "worker"), "pg": (2, 3, "Postgres\nleader", "db")},
                      [("c", "av"), ("c", "os"), ("av", "nb", "which DCs?"), ("nb", "tt", "drive time", "both"),
                       ("av", "k", "1. lookup", "both"), ("k", "rep", "2. on miss", "dash both"),
                       ("os", "pg", "1 transaction", "both"), ("pg", "rep", "replication", "dash")],
                      cw=170, bw=104, bh=52, rh=92),
             caption=("The strong design: availability reads go through a cache to regional replicas; orders go to "
                      "the leader.",
                      "Сильный вариант: чтения наличия идут через кэш на региональные реплики, а заказы - в "
                      "лидера."),
             after=3),
        dict(svg=sequence(["Orders service", "Postgres leader"],
                          [(0, 1, "BEGIN"), (0, 1, "UPDATE item A: qty-1 if qty>=1"), (1, 0, "1 row changed", "dash"),
                           (0, 1, "UPDATE item B: qty-1 if qty>=1"), (1, 0, "0 rows: sold out", "dash"),
                           (0, 1, "ROLLBACK (A is restored)")], cw=250),
             caption=("One order as one transaction. When item B has no stock the whole transaction rolls back and "
                      "the customer gets 409.",
                      "Один заказ как одна транзакция. Когда товара B нет, вся транзакция откатывается, а клиент "
                      "получает 409."),
             after="d1"),
        dict(svg=_nearby_fig(),
             caption=("Pruning: only DCs inside the 60-mile circle go to the travel-time service. A and C can "
                      "deliver in time, B cannot (river).",
                      "Отсев: в сервис времени в пути идут только DC внутри круга в 60 миль. A и C успевают, B "
                      "нет (река)."),
             after="d2"),
    ],
)
