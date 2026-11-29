"""Design Uber (hard). Location updates, geo search, driver locks, durable matching. Pairs are (EN, RU)."""
from figs import *
from sdfigs import *


def geo_fig():
    """3x3 geohash tiles around a rider, with drivers (black dots) and the exact search radius (dashed)."""
    cell, pad = 84, 10
    names = [["dr5rt", "dr5rw", "dr5rx"], ["dr5rm", "dr5rq", "dr5rr"], ["dr5rj", "dr5rn", "dr5rp"]]
    o = []
    for r in range(3):
        for c in range(3):
            x, y = pad + c * cell, pad + r * cell
            o.append(rect(x, y, cell, cell, "g" if (r, c) == (1, 1) else "w"))
            o.append(text(x + 4, y + 9, names[r][c], 10, anchor="start", fill="#555"))
    cx, cy = pad + 1.5 * cell, pad + 1.5 * cell
    o.append(circle(cx, cy, 82, "none", stroke="#444", sw=1.1, dash=True))
    for (dx, dy, lab) in [(26, 20, "D1"), (-72, -22, "D2"), (62, -90, "D3"), (-100, 98, "D4")]:
        o.append(circle(cx + dx, cy + dy, 7, "k"))
        o.append(text(cx + dx + 15, cy + dy, lab, 10, anchor="start"))
    o.append(circle(cx, cy, 9, "w"))
    o.append(text(cx, cy, "R", 11, bold=True))
    return svg(2 * pad + 3 * cell + 70, 2 * pad + 3 * cell, *o)


TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Uber", "Geo search", "Distributed lock", "Durable workflow"],
    title=("Design Uber", "Дизайн Uber"),
    statement=(
        "Design a ride-hailing service like Uber. A rider enters a pickup point and a destination and sees an "
        "estimated fare. If the rider agrees, the system finds a nearby free driver and asks them to take the "
        "ride. The driver accepts or declines and then drives to the pickup point.\n\n"
        "The hard parts are: millions of drivers moving all the time, finding the nearest ones fast, and never "
        "giving one driver two rides.",
        "Спроектируйте сервис такси вроде Uber. Пассажир вводит точку посадки и пункт назначения и видит "
        "примерную стоимость. Если он согласен, система находит свободного водителя поблизости и предлагает "
        "ему заказ. Водитель принимает или отклоняет, а потом едет к пассажиру.\n\n"
        "Сложность в том, что миллионы водителей постоянно двигаются, ближайших нужно находить быстро, а одному "
        "водителю нельзя дать два заказа.",
    ),
    examples="""\
Scale / Масштаб:
  10M drivers, one location update every 5 s / 10 млн водителей, обновление позиции раз в 5 с
  match within 1 minute or fail / подбор водителя за 1 минуту или отказ
  a driver has 10 s to answer / у водителя 10 с на ответ
  100K requests from one place after an event / 100 тыс. заказов из одного места после события""",
    clarify=[
        ("What is in scope? Fare estimate, ride request, matching with a nearby free driver, and accept or "
         "decline with navigation. Ratings, scheduled rides and ride categories are out of scope.",
         "Что входит в задачу? Оценка стоимости, заказ поездки, подбор свободного водителя рядом, принять или "
         "отклонить и навигация. Рейтинги, заказ на потом и классы машин - за рамками."),
        ("How fast must matching be? A match or a clear failure within 1 minute.",
         "Как быстро нужен подбор? Водитель найден или понятный отказ - за минуту."),
        ("What about consistency? Strong, for matching. One driver must never get two requests at once, and "
         "one request must go to one driver at a time.",
         "Что с согласованностью? Строгая - для подбора. Один водитель не должен получить два заказа "
         "одновременно, и один заказ уходит одному водителю за раз."),
        ("What about peaks? Concerts and holidays can bring 100K requests from the same place. The system "
         "must not drop them.",
         "Что с пиками? Концерты и праздники могут дать 100 тыс. заказов из одного места. Система не должна "
         "их терять."),
    ],
    requirements=dict(
        functional=[
            ("A rider enters a pickup point and destination and gets a fare estimate.",
             "Пассажир вводит точку посадки и назначения и получает оценку стоимости."),
            ("A rider requests a ride using that estimate.",
             "Пассажир заказывает поездку по этой оценке."),
            ("The system matches the rider with a nearby available driver.",
             "Система подбирает пассажиру свободного водителя поблизости."),
            ("A driver accepts or declines and then navigates to the pickup and drop-off.",
             "Водитель принимает или отклоняет, а затем едет к точке посадки и к месту назначения."),
        ],
        nonfunctional=[
            ("Matching is fast: a match or a failure in under 1 minute.",
             "Подбор быстрый: водитель или отказ меньше чем за минуту."),
            ("Strong consistency in matching: a driver is never assigned two rides at once.",
             "Строгая согласованность при подборе: водителю никогда не назначают два заказа сразу."),
            ("High throughput in peak hours and special events.",
             "Высокая пропускная способность в часы пик и на особых событиях."),
        ],
        estimates=[
            ("Location writes: 10M drivers / 5 seconds = 2M updates per second. At about 100 bytes that is "
             "200 MB per second of tiny writes.",
             "Записи позиций: 10 млн водителей / 5 секунд = 2 млн обновлений в секунду. При примерно 100 байтах "
             "это 200 МБ в секунду мелких записей."),
            ("Cost check: 2M writes x 86,400 seconds = about 173B writes per day. At about $1.25 per million "
             "writes in a managed database like DynamoDB that is over $200,000 per day. The location path "
             "needs something cheaper.",
             "Проверка стоимости: 2 млн записей x 86 400 секунд = около 173 млрд записей в день. При примерно "
             "$1,25 за миллион записей в управляемой базе вроде DynamoDB это больше $200 000 в день. Для "
             "позиций нужно что-то дешевле."),
            ("Matching budget: 1 minute in total and 10 seconds per driver means we can ask at most about 6 "
             "drivers one after another, so the order of the candidate list matters.",
             "Бюджет подбора: в сумме минута и по 10 секунд на водителя, значит, мы успеем спросить не больше "
             "6 водителей подряд, поэтому порядок списка кандидатов важен."),
            ("Rides (an assumption): 20M per day is about 230 per second on average. That is small. The hard "
             "load is location writes and the burst after an event.",
             "Заказы (допущение): 20 млн в день - это в среднем около 230 в секунду. Это мало. Тяжёлая "
             "нагрузка - записи позиций и всплеск после события."),
        ],
    ),
    api=dict(
        text=("Four endpoints. The caller's identity (rider or driver) comes from the session token, never from "
              "the request body or URL: anything the client sends can be forged. The fare is saved on the "
              "server, so the rider only sends `fareId`, not a price.",
              "Четыре запроса. Кто вызывает (пассажир или водитель), берём из токена сессии, а не из тела или "
              "URL: всё, что присылает клиент, можно подделать. Цена сохраняется на сервере, поэтому "
              "пассажир присылает только `fareId`, а не сумму."),
        code="""\
POST /fare             { pickup, destination }  -> Fare { fareId, price, eta }
POST /rides            { fareId }               -> Ride  { rideId, status }
POST /drivers/location { lat, long }            -> ok       (every ~5 s)
PATCH /rides/{rideId}  { "accept" | "deny" }    -> Ride  (with pickup point)""",
    ),
    data_model=dict(
        text=("Entities: Rider, Driver, Fare, Ride and Location. A ride moves through statuses. Locations are not "
              "kept in the main database (see the first deep dive).",
              "Сущности: пассажир, водитель, оценка (Fare), поездка (Ride) и позиция. Поездка проходит через "
              "статусы. Позиции не хранятся в основной базе (см. первый разбор)."),
        code="""\
Fare    fareId PK, rider_id, pickup, destination, price, eta
Ride    rideId PK, rider_id, driver_id, fareId, status, created_at
        status: requested -> matched -> accepted -> in_progress -> completed
Driver  driver_id PK, car info, status: available | outstanding_request | in_ride
Location (in Redis geo index)   driver_id -> (lat, long)""",
    ),
    solutions=[
        dict(name=("Weak: locations in the SQL database, matching in memory",
                   "Слабо: позиции в SQL-базе, подбор в памяти"),
             text=("Everything goes through one Ride service and one SQL database. Every driver update writes a "
                   "row (`driver_id, lat, long`). To find drivers, the Ride service queries the table for rows "
                   "inside a box around the rider. It then asks the nearest driver and remembers in memory "
                   "that the driver is busy.\n\n"
                   "Simple, and enough for a toy city.",
                   "Всё идёт через один сервис поездок и одну SQL-базу. Каждое обновление водителя пишет строку "
                   "(`driver_id, lat, long`). Чтобы найти водителей, сервис ищет в таблице строки внутри "
                   "квадрата вокруг пассажира. Затем спрашивает ближайшего и помнит в памяти, что тот занят.\n\n"
                   "Просто и годится для игрушечного города."),
             points=[
                 ("2M writes per second would melt a SQL database, and would cost a fortune in a managed one.",
                  "2 млн записей в секунду расплавят SQL-базу, а в управляемой стоят целое состояние."),
                 ("A range query on `lat` and `long` scans a huge table for every request.",
                  "Запрос по диапазонам `lat` и `long` на каждый заказ сканирует огромную таблицу."),
                 ("A lock in one server's memory is invisible to other servers and is lost if the server dies.",
                  "Блокировка в памяти одного сервера не видна другим серверам и пропадает, если сервер упал."),
             ]),
        dict(name=("Good: Redis geo index, a lock per driver, push notifications",
                   "Хорошо: гео-индекс в Redis, блокировка на водителя, push-уведомления"),
             text=("Keep live positions in Redis, an in-memory store with built-in geo commands. `GEOADD` "
                   "overwrites a driver's last point and `GEOSEARCH` returns drivers within a radius. No SQL "
                   "for locations at all.\n\n"
                   "Add a Location service (receives the 5-second updates) and a Matching service (builds a "
                   "ranked list of candidates). To offer the ride, a Notification service sends a push through "
                   "APNS or FCM (Apple and Google push services). Before asking a driver, Matching takes a lock "
                   "on that driver in Redis with a 10-second TTL (time to live: the lock vanishes by itself "
                   "after 10 s).",
                   "Живые позиции храним в Redis - хранилище в памяти со встроенными гео-командами. `GEOADD` "
                   "перезаписывает последнюю точку водителя, а `GEOSEARCH` возвращает водителей в радиусе. SQL "
                   "для позиций вообще не нужен.\n\n"
                   "Добавляем сервис позиций (принимает обновления раз в 5 секунд) и сервис подбора (строит "
                   "ранжированный список кандидатов). Чтобы предложить заказ, сервис уведомлений шлёт push через "
                   "APNS или FCM (push-сервисы Apple и Google). Перед тем как спросить водителя, подбор берёт "
                   "на него блокировку в Redis с TTL 10 секунд (time to live: блокировка сама исчезнет через "
                   "10 с)."),
             points=[
                 ("Position data is fine to lose: drivers re-send it every 5 seconds.",
                  "Позиции не жалко потерять: водители присылают их заново каждые 5 секунд."),
                 ("A request in flight is still lost if the Matching service crashes.",
                  "Но если сервис подбора упадёт, заказ в процессе всё равно потеряется."),
                 ("Peak load can overwhelm Matching because there is nothing in front of it.",
                  "В пик сервис подбора может не выдержать: перед ним ничего нет."),
             ]),
        dict(name=("Strong: request queue, durable matching workflow, smart clients",
                   "Сильно: очередь заказов, устойчивый процесс подбора, умные клиенты"),
             text=("Put a queue (Kafka or SQS) between the Ride service and Matching. Matching workers take a "
                   "request, and the offset is committed only after a driver has accepted. If a worker dies, "
                   "another worker re-reads the request. Workers scale automatically with queue length.\n\n"
                   "Run each match as a durable workflow (Temporal or AWS Step Functions): code that remembers "
                   "its place and its timers, even if a server restarts. It asks driver 1, waits 10 seconds, "
                   "asks driver 2, and so on, until one accepts or the minute is over.\n\n"
                   "On the client side, drivers' apps send location less often when they stand still, so total "
                   "writes drop.",
                   "Между сервисом поездок и подбором ставим очередь (Kafka или SQS). Рабочие процессы подбора "
                   "берут заказ, а смещение фиксируется (commit) только после того, как водитель принял. Если "
                   "рабочий упал, другой перечитает заказ. Число рабочих растёт и падает вместе с длиной "
                   "очереди.\n\n"
                   "Каждый подбор запускаем как устойчивый workflow (Temporal или AWS Step Functions): код, "
                   "который помнит своё место и свои таймеры даже после перезапуска сервера. Он спрашивает "
                   "водителя 1, ждёт 10 секунд, спрашивает водителя 2 и так далее, пока кто-то не примет или не "
                   "кончится минута.\n\n"
                   "На стороне клиента приложение водителя шлёт позицию реже, когда машина стоит, и общее число "
                   "записей падает."),
             points=[
                 ("No request is lost on crashes or bursts, and a silent driver never blocks a rider.",
                  "Ни один заказ не теряется при сбоях и всплесках, а молчащий водитель не блокирует пассажира."),
                 ("A strict first-come-first-served queue can get stuck behind a slow request. A priority queue "
                  "helps (for example by waiting time).",
                  "Строгая очередь \"первым пришёл - первым обслужен\" может застрять за медленным заказом. "
                  "Помогает приоритетная очередь (например, по времени ожидания)."),
                 ("More parts to run: a managed queue and a managed workflow service reduce the burden.",
                  "Больше частей для эксплуатации: управляемая очередь и управляемый сервис workflow снижают "
                  "нагрузку."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we store 2M location updates per second and search nearby drivers?",
                    "Как хранить 2 млн обновлений позиций в секунду и искать водителей поблизости?"),
             text=("Two problems: too many writes, and slow \"who is near me?\" queries.\n\n"
                   "Batching updates in a database fixes the writes a bit, but positions become stale. A "
                   "database with a quadtree index helps the search. A quadtree cuts the map into four "
                   "squares, then cuts crowded squares again, so dense cities get small cells. PostgreSQL can "
                   "do this with PostGIS.\n\n"
                   "The best fit is Redis geo. Redis turns a (lat, long) into one number called a geohash, "
                   "and stores it as the score of a member in a sorted set. A geohash is a code for a map "
                   "tile: nearby places get nearby codes. So `GEOSEARCH` can read the rider's tile and the 8 "
                   "tiles around it, then drop drivers outside the exact radius.\n\n"
                   "Each `GEOADD` replaces the driver's old point, so we always hold the newest position. A "
                   "periodic job removes drivers who went silent.",
                   "Две проблемы: слишком много записей и медленный запрос \"кто рядом со мной?\".\n\n"
                   "Пакетная запись в базу немного помогает с записями, но позиции устаревают. С поиском "
                   "помогает база с квадродеревом (quadtree). Оно режет карту на четыре квадрата, потом "
                   "переполненные квадраты режет ещё раз, так что в плотных городах ячейки мелкие. В "
                   "PostgreSQL это умеет PostGIS.\n\n"
                   "Лучше всего подходит гео-функция Redis. Redis превращает (lat, long) в одно число, "
                   "которое называется geohash, и хранит его как оценку (score) элемента в отсортированном "
                   "множестве. Geohash - это код плитки карты: близкие места получают близкие коды. Поэтому "
                   "`GEOSEARCH` читает плитку пассажира и 8 плиток вокруг, а затем отбрасывает водителей вне "
                   "точного радиуса.\n\n"
                   "Каждый `GEOADD` заменяет прежнюю точку водителя, так что у нас всегда самая свежая "
                   "позиция. Периодическая задача удаляет водителей, которые замолчали."),
             points=[
                 ("Durability: Redis is in memory. Turn on persistence (RDB or AOF) and use Sentinel for "
                  "failover to a replica. Even a total loss costs only about 5 seconds, until drivers send "
                  "their next update.",
                  "Надёжность: Redis хранит всё в памяти. Включите сохранение (RDB или AOF) и Sentinel для "
                  "переключения на реплику. Даже полная потеря стоит лишь около 5 секунд, пока водители не "
                  "пришлют новые позиции."),
                 ("Shard the Redis geo index by region or city if one node is not enough.",
                  "Если одного узла мало, шардируйте гео-индекс Redis по регионам или городам."),
             ]),
        dict(title=("How do we cut the load of location updates?", "Как снизить нагрузку от обновлений позиций?"),
             text=("Do not forget the client. The driver's phone knows its speed and direction. It can choose "
                   "how often to send a point, which is called an adaptive interval.\n\n"
                   "- Standing still or crawling in traffic: update rarely, say every 15 to 30 seconds.\n"
                   "- Moving fast or turning often: update every 2 to 5 seconds.\n"
                   "- Close to a pending ride request: update more often, because accuracy matters most.\n\n"
                   "The cost is client logic that must be tuned and tested well. If it works, it removes a large "
                   "part of the 2M writes per second.",
                   "Не забывайте про клиент. Телефон водителя знает свою скорость и направление. Он может сам "
                   "выбирать, как часто слать точку, - это называется адаптивным интервалом.\n\n"
                   "- Стоит на месте или ползёт в пробке: обновлять редко, скажем, раз в 15-30 секунд.\n"
                   "- Едет быстро или часто поворачивает: обновлять раз в 2-5 секунд.\n"
                   "- Рядом с ожидающим заказом: обновлять чаще, потому что тут точность важнее всего.\n\n"
                   "Цена - клиентская логика, которую надо хорошо настроить и протестировать. Если она "
                   "работает, она убирает заметную часть из 2 млн записей в секунду."),
             points=[
                 ("Idle drivers (parked, offline) should send nothing at all.",
                  "Простаивающие водители (на стоянке, не на линии) вообще не должны ничего слать."),
             ]),
        dict(title=("How do we stop two requests going to one driver?",
                    "Как не дать двум заказам попасть к одному водителю?"),
             text=("We need a lock: while one request is offered to a driver, no other request may offer them "
                   "anything. Think of it as a \"busy\" sign on the driver.\n\n"
                   "Weak: a flag in each Matching server's memory. Servers do not see each other's flags, so "
                   "two servers lock the same driver. A crash leaves the flag forever.\n\n"
                   "Medium: a `status` column in the database (`outstanding_request`). The database makes the "
                   "change atomic, so only one server wins. But the 10-second timeout lives in a server's "
                   "memory. If the server restarts, nothing unlocks the driver.\n\n"
                   "Strong: a distributed lock in Redis with a TTL. `SET driver:42 ride:7 NX EX 10` means: set the "
                   "key only if it does not exist (`NX`) and delete it after 10 seconds (`EX 10`). Only one "
                   "caller gets OK. If the driver says nothing, the key expires and the next ride can use "
                   "them. If they accept, we delete the key.",
                   "Нужна блокировка: пока один заказ предложен водителю, никакой другой заказ не может "
                   "предложить ему ничего. Представьте табличку \"занят\" на водителе.\n\n"
                   "Слабо: флаг в памяти каждого сервера подбора. Серверы не видят чужие флаги, поэтому два "
                   "сервера заблокируют одного водителя. После сбоя флаг остаётся навсегда.\n\n"
                   "Средне: столбец `status` в базе (`outstanding_request`). База делает изменение атомарным, "
                   "поэтому выигрывает только один сервер. Но 10-секундный таймаут живёт в памяти сервера. Если "
                   "сервер перезапустится, водителя никто не разблокирует.\n\n"
                   "Сильно: распределённая блокировка в Redis с TTL. `SET driver:42 ride:7 NX EX 10` значит: "
                   "создать ключ, только если его нет (`NX`), и удалить через 10 секунд (`EX 10`). Только один "
                   "вызов получит OK. Если водитель молчит, ключ истекает, и следующий заказ может его "
                   "использовать. Если принял, ключ удаляем."),
             points=[
                 ("A lock only lives 10 seconds, so a Redis failure hurts for a very short time. Still, monitor "
                  "Redis and keep a replica.",
                  "Блокировка живёт всего 10 секунд, поэтому сбой Redis вредит очень недолго. Всё равно "
                  "мониторьте Redis и держите реплику."),
                 ("The same idea applies per ride: one request is offered to one driver at a time.",
                  "Та же идея работает и для заказа: заказ предлагается одному водителю за раз."),
             ]),
        dict(title=("What if requests burst or a driver does not answer?",
                    "Что если заказы приходят всплеском или водитель не отвечает?"),
             text=("Burst: without a queue, a spike drops requests, and a crashed Matching server loses the "
                   "ones it held. Add a queue (Kafka or SQS). With Kafka, the worker commits the offset only "
                   "after a driver accepted, so a dead worker's request is picked up by another one. Scale the "
                   "workers with queue length.\n\n"
                   "Silent driver: drivers drop their phone and walk away. After 10 seconds we must move to "
                   "the next driver. A delay queue (a message that becomes visible after N seconds) can "
                   "wake Matching up after 10 seconds, but you must cancel it when the driver accepts and "
                   "avoid races.\n\n"
                   "The cleaner answer is a durable workflow (Temporal, born at Uber as Cadence). The matching "
                   "logic is plain code: ask driver, wait up to 10 seconds for accept, else ask the next. The "
                   "engine saves progress, so a crash does not lose the state or the timer.",
                   "Всплеск: без очереди пик теряет заказы, а упавший сервер подбора теряет те, что держал. "
                   "Добавляем очередь (Kafka или SQS). С Kafka рабочий фиксирует смещение только после того, "
                   "как водитель принял, поэтому заказ упавшего рабочего подхватит другой. Число рабочих "
                   "меняется вслед за длиной очереди.\n\n"
                   "Молчащий водитель: водитель бросил телефон и ушёл. Через 10 секунд мы обязаны перейти к "
                   "следующему. Очередь с задержкой (сообщение становится видимым через N секунд) может "
                   "разбудить подбор через 10 секунд, но её нужно отменять, когда водитель принял, и избегать "
                   "гонок.\n\n"
                   "Чище - устойчивый workflow (Temporal, он родился в Uber под именем Cadence). Логика "
                   "подбора - обычный код: спросить водителя, ждать до 10 секунд ответа, иначе спросить "
                   "следующего. Движок сохраняет прогресс, поэтому сбой не теряет ни состояние, ни таймер."),
             points=[
                 ("Use a priority queue so that a request waiting long, or a request near many drivers, is "
                  "not stuck behind a slow one.",
                  "Используйте приоритетную очередь, чтобы давно ждущий заказ или заказ рядом с множеством "
                  "водителей не застревал за медленным."),
                 ("If no driver accepts in 1 minute, tell the rider clearly and let them retry.",
                  "Если за минуту никто не принял, честно скажите пассажиру и дайте повторить."),
             ]),
    ],
    hints=[
        ("How many location updates arrive per second? What would that cost in a normal database?",
         "Сколько обновлений позиций приходит в секунду? Сколько это стоило бы в обычной базе?"),
        ("Why is a latitude/longitude range query slow, and how can a map be cut into tiles?",
         "Почему запрос по диапазонам широты и долготы медленный и как можно нарезать карту на плитки?"),
        ("What happens if two Matching servers pick the same driver at the same moment?",
         "Что будет, если два сервера подбора выберут одного водителя в один момент?"),
        ("If the server holding a 10-second timer dies, who wakes up and moves to the next driver?",
         "Если сервер, который держит 10-секундный таймер, упал, кто проснётся и перейдёт к следующему водителю?"),
    ],
    rubric=[
        ("Junior: four clear endpoints, entities, a simple flow from fare to ride, and push to a driver.",
         "Начинающий: четыре понятных запроса, сущности, простой путь от оценки до поездки и push водителю."),
        ("Mid-level: sees that raw location writes and range queries do not scale and proposes a geospatial "
         "index.",
         "Middle: видит, что запись позиций и запросы по диапазонам не масштабируются, и предлагает "
         "геопространственный индекс."),
        ("Senior: does the numbers (2M per second), picks Redis geo with a justification, adds a Redis lock "
         "with TTL and a request queue.",
         "Senior: считает цифры (2 млн в секунду), обоснованно выбирает гео-индекс Redis, добавляет "
         "блокировку Redis с TTL и очередь заказов."),
        ("Staff: uses a durable workflow for driver timeouts, adaptive client updates, priority queues and "
         "describes failure modes of each part.",
         "Staff: использует устойчивый workflow для таймаутов водителей, адаптивные обновления на клиенте, "
         "приоритетные очереди и описывает режимы отказа каждой части."),
    ],
    pitfalls=[
        ("Writing every location update to SQL or DynamoDB.",
         "Писать каждое обновление позиции в SQL или DynamoDB."),
        ("Passing riderId, driverId or the price from the client and trusting it.",
         "Принимать riderId, driverId или цену от клиента и верить им."),
        ("Holding the driver lock or the 10-second timer only in a server's memory.",
         "Держать блокировку водителя или 10-секундный таймер только в памяти сервера."),
        ("Drawing the clients as small boxes and forgetting that they can reduce server load.",
         "Рисовать клиенты маленькими прямоугольниками и забывать, что они могут снижать нагрузку на серверы."),
    ],
    followups=[
        ("How would you add different ride types such as XL or Comfort?",
         "Как бы вы добавили разные классы поездок, например XL или Comfort?"),
        ("How would you do surge pricing in a busy area?",
         "Как бы вы реализовали повышенный тариф в загруженном районе?"),
        ("How would you show the driver's live position to the rider during the trip?",
         "Как бы вы показывали пассажиру живую позицию водителя во время поездки?"),
    ],
    figures=[
        dict(svg=arch({"r": (0, 0, "Rider app", "client"), "d": (0, 1.2, "Driver app", "client"),
                       "s": (1, 0.6, "Ride service", "worker"), "db": (2, 0.6, "SQL database", "db")},
                      [("r", "s"), ("d", "s"), ("s", "db", "", "both")], cw=160),
             caption=("The first version: one service and one SQL database hold rides and every location "
                      "update.",
                      "Первая версия: один сервис и одна SQL-база хранят и поездки, и каждое обновление "
                      "позиции."),
             after=1),
        dict(svg=arch({"r": (0, 0, "Rider app", "client"), "d": (0, 2, "Driver app", "client"),
                       "g": (1, 1, "API\ngateway", "lb"), "rs": (2, 0, "Ride\nservice", "worker"),
                       "db": (3, 0, "Ride DB", "db"), "ms": (2, 1.5, "Matching\nservice", "worker"),
                       "ls": (3, 3, "Location\nservice", "worker"), "re": (3, 1.5, "Redis\ngeo + locks", "cache"),
                       "ns": (2, 3, "Notification\nservice", "worker")},
                      [("r", "g"), ("d", "g"), ("g", "rs"), ("g", "ls"), ("rs", "db", "", "both"),
                       ("rs", "ms"), ("ms", "re", "", "both"), ("ls", "re"), ("ms", "ns", "", "dash")],
                      cw=150),
             caption=("Redis keeps live positions and driver locks. Matching asks Redis for nearby drivers and "
                      "uses the Notification service to push the offer.",
                      "Redis хранит живые позиции и блокировки водителей. Подбор спрашивает у Redis ближайших "
                      "водителей и через сервис уведомлений отправляет предложение."),
             after=2),
        dict(svg=arch({"rs": (0, 0, "Ride\nservice", "worker"), "q": (1, 0, "Request queue\n(Kafka / SQS)"),
                       "w": (2, 0, "Matching workflow\n(Temporal)", "worker"),
                       "re": (3, 0, "Redis\ngeo + locks", "cache"),
                       "ns": (2, 1.3, "Notification\nservice", "worker"), "dr": (3, 1.3, "Driver app", "client")},
                      [("rs", "q"), ("q", "w"), ("w", "re", "", "both"), ("w", "ns"), ("ns", "dr")], cw=160, bw=120),
             caption=("Strong version: a queue absorbs bursts, and a durable workflow asks drivers one by one "
                      "with timers that survive crashes.",
                      "Сильная версия: очередь гасит всплески, а устойчивый workflow спрашивает водителей по "
                      "одному, и его таймеры переживают сбои."),
             after=3),
        dict(svg=geo_fig(),
             caption=("Geohash tiles (codes are illustrative). The search reads the rider's tile R and its 8 "
                      "neighbours, then keeps drivers inside the dashed radius: D1 and D2. D3 and D4 are "
                      "dropped by the exact distance check.",
                      "Плитки geohash (коды условные). Поиск читает плитку пассажира R и 8 соседних, а затем "
                      "оставляет водителей внутри пунктирного радиуса: D1 и D2. D3 и D4 отсекаются точной "
                      "проверкой расстояния."),
             after="d1"),
        dict(svg=sequence(["Matching", "Redis", "Driver app", "Ride service"],
                          [(0, 1, "SET driver:42 NX EX 10"), (1, 0, "OK (locked)", "dash"),
                           (0, 2, "push: new ride"), (2, 3, "PATCH accept"),
                           (3, 1, "DEL driver:42"), (3, 0, "ride accepted", "dash")]),
             caption=("The happy path of a driver lock. If the driver stays silent, Redis deletes the key after "
                      "10 seconds and Matching moves to the next driver.",
                      "Удачный сценарий блокировки водителя. Если водитель молчит, Redis удаляет ключ через 10 "
                      "секунд, и подбор переходит к следующему."),
             after="d3"),
    ],
)
