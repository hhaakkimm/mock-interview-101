"""Online auction (Medium). Shape follows s18_bitly.py."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Online auction", "Contention", "Real-time updates"],
    title=("Design an Online Auction", "Онлайн-аукцион"),
    statement=(
        "Design an online auction service. A seller lists an item with a starting price and an end date. Other "
        "users place bids. A bid is accepted only if it is higher than the current highest bid. Everyone who "
        "looks at the auction must see the current highest bid. When the auction ends, the highest bidder wins.\n\n"
        "Example: the highest bid is $10. Anna bids $100 and Ben bids $20 at almost the same moment. Anna must "
        "win, and Ben's bid must be rejected.",
        "Спроектируйте сервис онлайн-аукционов. Продавец выставляет товар со стартовой ценой и датой окончания. "
        "Остальные делают ставки. Ставка принимается, только если она выше текущей максимальной. Каждый, кто "
        "смотрит аукцион, должен видеть текущую максимальную ставку. Когда аукцион заканчивается, побеждает "
        "тот, чья ставка самая высокая.\n\n"
        "Пример: максимальная ставка $10. Аня ставит $100, а Боря почти в тот же момент ставит $20. Аня должна "
        "выиграть, а ставка Бори должна быть отклонена.",
    ),
    examples="""\
Scale / Масштаб:
  10M concurrent auctions / 10 млн одновременных аукционов
  ~100 bids per auction / ~100 ставок на аукцион
  average auction lasts 1 week / аукцион идёт в среднем неделю
  no bid may be lost / ни одна ставка не должна потеряться""",
    clarify=[
        ("Do we need search, categories and sorting? No, they are out of scope. Focus on creating, bidding and "
         "viewing.",
         "Нужны ли поиск, категории и сортировка? Нет, это за рамками. Сосредоточьтесь на создании аукциона, "
         "ставках и просмотре."),
        ("How strict must bids be? Strongly consistent: two people must never both think they hold the highest "
         "bid.",
         "Насколько строго с ставками? Нужна строгая консистентность: двое не должны одновременно считать, что "
         "их ставка максимальная."),
        ("Can we lose a bid? No. Losing a winning bid would destroy trust in the platform.",
         "Можно ли потерять ставку? Нет. Потерянная выигрышная ставка уничтожит доверие к платформе."),
        ("How fast must users see a new highest bid? In real time, so they know what they are bidding against.",
         "Как быстро пользователи должны видеть новую ставку? В реальном времени, чтобы понимать, против чего "
         "они ставят."),
    ],
    requirements=dict(
        functional=[
            ("Post an item for auction with a starting price and an end date.",
             "Выставить товар на аукцион со стартовой ценой и датой окончания."),
            ("Place a bid. It is accepted only if it is higher than the current highest bid.",
             "Сделать ставку. Она принимается, только если выше текущей максимальной."),
            ("View an auction, including the current highest bid.",
             "Посмотреть аукцион, включая текущую максимальную ставку."),
        ],
        nonfunctional=[
            ("Strong consistency for bids: everyone agrees on the highest bid.",
             "Строгая консистентность ставок: все согласны, какая ставка максимальная."),
            ("Fault tolerance and durability: no accepted bid is ever lost.",
             "Отказоустойчивость и долговечность: ни одна принятая ставка не теряется."),
            ("The highest bid is shown in real time.",
             "Максимальная ставка показывается в реальном времени."),
            ("The system scales to 10 million concurrent auctions.",
             "Система масштабируется до 10 млн одновременных аукционов."),
        ],
        estimates=[
            ("Bids per day: 10M auctions x 100 bids / 7 days is about 143M per day. At about 100K seconds in a day "
             "that is roughly 1,400 bids per second.",
             "Ставок в день: 10 млн аукционов x 100 ставок / 7 дней - около 143 млн в день. При примерно 100 тыс. "
             "секунд в сутках это около 1 400 ставок в секунду."),
            ("Peak: popular auctions end in the evening and bids arrive in bursts, so plan for 10x, about 15K bids "
             "per second.",
             "Пик: популярные аукционы заканчиваются вечером, и ставки приходят пачками, поэтому закладываем 10x, "
             "около 15 тыс. ставок в секунду."),
            ("Storage: an auction is about 1 KB, a bid about 0.5 KB. 520M auctions per year x (1 KB + 100 x 0.5 KB) "
             "is about 26 TB per year. Big, but fine for modern disks. The real limit is write throughput.",
             "Хранилище: аукцион около 1 КБ, ставка около 0,5 КБ. 520 млн аукционов в год x (1 КБ + 100 x 0,5 КБ) - "
             "около 26 ТБ в год. Много, но для современных дисков нормально. Настоящий предел - скорость записи."),
        ],
    ),
    api=dict(
        text=("Three endpoints, one per functional requirement. A bid belongs to an auction, so it lives under "
              "the auction's path. The real-time stream is a fourth, read-only endpoint.",
              "Три запроса, по одному на каждое функциональное требование. Ставка принадлежит аукциону, поэтому "
              "её адрес лежит внутри адреса аукциона. Поток обновлений в реальном времени - четвёртый запрос, "
              "только на чтение."),
        code="""\
POST /auctions
{ "item": { "name": "...", "description": "..." },
  "startDate": "...", "endDate": "...", "startingPrice": 10 }
-> Auction

POST /auctions/{auctionId}/bids
{ "amount": 100 }
-> { "bidId": "...", "status": "accepted" | "rejected" }

GET /auctions/{auctionId}
-> Auction + Item, with the current max_bid

GET /auctions/{auctionId}/bid-stream      // Server-Sent Events, later
-> stream of { "maxBid": 100 }""",
    ),
    data_model=dict(
        text=("Four entities. We keep every bid as its own row and never overwrite it. If a user says \"my bid "
              "was lost\", the bids table is the proof. The auction also keeps a copy of the highest bid so we "
              "can check a new bid without scanning the bids table.",
              "Четыре сущности. Каждую ставку храним отдельной строкой и никогда не перезаписываем. Если "
              "пользователь скажет \"моя ставка пропала\", таблица ставок - доказательство. Ещё аукцион хранит "
              "копию максимальной ставки, чтобы проверять новую ставку, не перебирая таблицу ставок."),
        code="""\
users     (id, name, ...)
items     (id, seller_id, name, description, image_url)
auctions  (id, item_id, start_date, end_date, starting_price,
           max_bid, status)               -- max_bid: copy of the leader
bids      (id, auction_id, user_id, amount, created_at,
           status)                        -- accepted | rejected""",
    ),
    solutions=[
        dict(name=("Weak: read the max, then insert", "Слабо: прочитать максимум, потом записать"),
             text=("A `Bidding Service` handles bids. For each bid it reads the highest bid of the auction from "
                   "the `bids` table. If the new amount is higher, it inserts the bid as accepted. Otherwise it "
                   "inserts it as rejected.\n\n"
                   "This looks right, but it has a race condition. A race condition is a bug that appears when "
                   "two requests run at the same time and their steps interleave. Both bids read the same old "
                   "maximum before either one is written. Both pass the check.",
                   "`Bidding Service` обрабатывает ставки. Для каждой ставки он читает максимальную ставку "
                   "аукциона из таблицы `bids`. Если новая сумма выше, ставка записывается как принятая. Иначе - "
                   "как отклонённая.\n\n"
                   "Выглядит верно, но здесь гонка (race condition). Это ошибка, которая возникает, когда два "
                   "запроса идут одновременно и их шаги перемешиваются. Обе ставки читают один и тот же старый "
                   "максимум, пока ни одна ещё не записана. Обе проходят проверку."),
             points=[
                 ("Example: max is $10. Anna reads 10, Ben reads 10. Anna writes $100, Ben writes $20. Both are "
                  "\"accepted\" and two people think they lead.",
                  "Пример: максимум $10. Аня читает 10, Боря читает 10. Аня пишет $100, Боря пишет $20. Обе "
                  "\"приняты\", и двое думают, что лидируют."),
                 ("Computing `MAX(amount)` over all bids gets slower as bids pile up.",
                  "Подсчёт `MAX(amount)` по всем ставкам замедляется по мере роста числа ставок."),
                 ("`SELECT ... FOR UPDATE` on the bid rows does not help: it locks existing rows, but a parallel "
                  "request can still insert a new row.",
                  "`SELECT ... FOR UPDATE` по строкам ставок не спасает: он блокирует существующие строки, а "
                  "параллельный запрос всё равно может вставить новую."),
             ]),
        dict(name=("Good: one row per auction guards the max", "Хорошо: одна строка аукциона охраняет максимум"),
             text=("Put the highest bid on the auction row itself: `auctions.max_bid`. Now the whole decision "
                   "touches one row.\n\n"
                   "Two ways to make it safe. Pessimistic: start a transaction, lock this one auction row, "
                   "compare, write the bid, update `max_bid`, commit. A transaction is a group of steps that "
                   "either all happen or none happen. Optimistic: do not lock. Update `max_bid` only if it is "
                   "still the value you read, and retry if not. Bid conflicts on the same auction are rare, so "
                   "optimistic is a good fit.",
                   "Кладём максимальную ставку прямо в строку аукциона: `auctions.max_bid`. Теперь всё решение "
                   "касается одной строки.\n\n"
                   "Два способа сделать это безопасно. Пессимистичный: начинаем транзакцию, блокируем эту одну "
                   "строку аукциона, сравниваем, пишем ставку, обновляем `max_bid`, фиксируем. Транзакция - это "
                   "группа шагов, которые либо выполняются все, либо ни один. Оптимистичный: без блокировки. "
                   "Обновляем `max_bid`, только если он всё ещё равен прочитанному значению, а если нет - "
                   "повторяем. Конфликты ставок на одном аукционе редки, поэтому оптимистичный вариант подходит."),
             points=[
                 ("We lock one row for a very short time, instead of all bids of the auction.",
                  "Мы блокируем одну строку на очень короткое время, а не все ставки аукциона."),
                 ("Still open: if the Bidding Service crashes, a bid is lost, and one database cannot take 15K "
                  "writes per second.",
                  "Остаётся открытым: если Bidding Service упадёт, ставка потеряется, а одна база не выдержит "
                  "15 тыс. записей в секунду."),
             ]),
        dict(name=("Strong: durable queue, sharded database, push updates",
                   "Сильно: надёжная очередь, шардированная база, push-обновления"),
             text=("The gateway writes each bid to a Kafka topic partitioned by `auctionId` and answers \"received\". "
                   "Kafka is a durable log: a message stays on disk even if consumers crash. All bids of one "
                   "auction go to one partition, so they are handled one by one, in order.\n\n"
                   "Bid Service instances read the queue and use the optimistic update from the previous step. "
                   "The database is sharded by auction id, so one auction always lives on one shard. Accepted "
                   "bids are published to a pub/sub channel, and every server pushes them to its watching "
                   "clients over SSE.",
                   "Шлюз кладёт каждую ставку в топик Kafka, разбитый на партиции по `auctionId`, и отвечает "
                   "\"принято в обработку\". Kafka - это надёжный журнал: сообщение лежит на диске, даже если "
                   "потребители упали. Все ставки одного аукциона попадают в одну партицию, поэтому "
                   "обрабатываются по очереди и по порядку.\n\n"
                   "Экземпляры Bid Service читают очередь и применяют оптимистичное обновление из предыдущего "
                   "шага. База шардирована по id аукциона, поэтому один аукцион всегда живёт на одном шарде. "
                   "Принятые ставки публикуются в pub/sub, и каждый сервер рассылает их своим подписчикам по "
                   "SSE."),
             points=[
                 ("Same-amount ties are fair: the earlier bid in the partition wins.",
                  "Равные суммы решаются честно: выигрывает более ранняя ставка в партиции."),
                 ("Cost: the queue adds a few milliseconds, and the client gets \"received\", then \"accepted\" "
                  "through the stream.",
                  "Цена: очередь добавляет несколько миллисекунд, а клиент получает сначала \"принято в "
                  "обработку\", а потом \"принята\" через поток."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we keep bids strongly consistent?", "Как обеспечить строгую консистентность ставок?"),
             text=("Three attempts.\n\n"
                   "1) Lock all bid rows of the auction. It does not stop new inserts, it gets slower with every "
                   "bid, and it holds locks too long.\n\n"
                   "2) Keep the max in Redis and update it atomically with a Lua script (a small script Redis "
                   "runs as one indivisible step). Redis is fast, but now Redis and the database can disagree "
                   "after a crash, and there is no clean transaction across them.\n\n"
                   "3) Keep `max_bid` on the auction row, the auction table acts as our cache. Lock just that "
                   "row, or use optimistic concurrency control (OCC): `UPDATE auctions SET max_bid = :new WHERE "
                   "id = :id AND max_bid = :old`. If zero rows changed, someone else won the race, so read again "
                   "and retry.",
                   "Три попытки.\n\n"
                   "1) Заблокировать все строки ставок аукциона. Это не мешает новым вставкам, с каждой ставкой "
                   "работает медленнее и держит блокировки слишком долго.\n\n"
                   "2) Хранить максимум в Redis и обновлять атомарно скриптом Lua (маленький скрипт, который "
                   "Redis выполняет как неделимый шаг). Redis быстрый, но после сбоя Redis и база могут "
                   "разойтись, а общей транзакции у них нет.\n\n"
                   "3) Хранить `max_bid` в строке аукциона, то есть таблица аукционов работает как кэш. "
                   "Блокируем только эту строку или используем оптимистичный контроль конкурентности (OCC): "
                   "`UPDATE auctions SET max_bid = :new WHERE id = :id AND max_bid = :old`. Если изменилось "
                   "ноль строк, кто-то нас опередил: читаем заново и повторяем."),
             points=[
                 ("Always insert the bid row as well, accepted or rejected, for the audit trail.",
                  "Всегда записывайте и строку ставки, принятой или отклонённой, для аудита."),
                 ("Some say eventual consistency is enough, because the highest bid wins anyway. Interviewers "
                  "usually still want the strong version.",
                  "Некоторые говорят, что хватит и eventual consistency: всё равно победит максимальная ставка. "
                  "Интервьюеры обычно всё же ждут строгий вариант."),
             ]),
        dict(title=("How do we never lose a bid?", "Как никогда не терять ставки?"),
             text=("Write the bid to a durable queue first, before any processing. Think of a waiting list at a "
                   "restaurant: your place is saved even if the host steps away.\n\n"
                   "The queue gives three things. Durability: Kafka keeps the message on disk and replicates it, "
                   "so a crashed Bid Service just resumes later. Buffering: in the last minutes of a hot auction "
                   "thousands of bids arrive per second, and the queue absorbs the burst. Ordering: one "
                   "partition per `auctionId` keeps bids of one auction in arrival order.",
                   "Сначала записываем ставку в надёжную очередь, до любой обработки. Это как список ожидания в "
                   "ресторане: ваше место сохранено, даже если администратор отошёл.\n\n"
                   "Очередь даёт три вещи. Надёжность: Kafka хранит сообщение на диске и реплицирует его, "
                   "поэтому упавший Bid Service просто продолжит позже. Буфер: в последние минуты горячего "
                   "аукциона приходят тысячи ставок в секунду, и очередь сглаживает всплеск. Порядок: одна "
                   "партиция на `auctionId` сохраняет порядок ставок одного аукциона."),
             points=[
                 ("A consumer may read the same message twice after a crash, so processing must be safe to "
                  "repeat: use the bid id as a unique key.",
                  "После сбоя потребитель может прочитать сообщение дважды, поэтому обработка должна быть "
                  "безопасной при повторе: используйте id ставки как уникальный ключ."),
                 ("Cost: about 2-10 ms of extra latency for a much stronger guarantee.",
                  "Цена: около 2-10 мс дополнительной задержки ради гораздо более сильной гарантии."),
             ]),
        dict(title=("How do users see the highest bid in real time?", "Как показать максимальную ставку в реальном времени?"),
             text=("Level 1, polling: the client asks every few seconds. Slow, and most answers say \"nothing "
                   "changed\".\n\n"
                   "Level 2, long polling: the server holds the request open until the bid changes or a timeout "
                   "passes, then the client asks again. Better, but it holds many open connections and causes a "
                   "thundering herd (everyone reconnects at once).\n\n"
                   "Level 3, Server-Sent Events (SSE): one long-lived HTTP connection, and the server pushes "
                   "every new max bid down it. SSE is one-way (server to client), which is all we need, and it "
                   "is lighter than WebSocket.\n\n"
                   "With many servers a problem appears: Anna is connected to Server A and Ben to Server B, and "
                   "a new bid lands on Server A. Fix it with pub/sub (publish and subscribe): the server that "
                   "accepted the bid publishes it to a channel, and every server listening to that channel "
                   "pushes it to its own clients.",
                   "Уровень 1, опрос: клиент спрашивает раз в несколько секунд. Медленно, и большинство ответов "
                   "\"ничего не изменилось\".\n\n"
                   "Уровень 2, long polling: сервер держит запрос открытым, пока ставка не изменится или не "
                   "истечёт таймаут, потом клиент спрашивает снова. Лучше, но много открытых соединений и "
                   "эффект thundering herd (все переподключаются одновременно).\n\n"
                   "Уровень 3, Server-Sent Events (SSE): одно долгое HTTP-соединение, и сервер проталкивает "
                   "по нему каждую новую максимальную ставку. SSE односторонний (сервер клиенту), нам этого "
                   "достаточно, и он легче WebSocket.\n\n"
                   "При нескольких серверах возникает проблема: Аня подключена к серверу A, Боря к серверу B, а "
                   "новая ставка пришла на сервер A. Решение - pub/sub (публикация и подписка): сервер, "
                   "принявший ставку, публикует её в канал, а каждый сервер, слушающий канал, рассылает её "
                   "своим клиентам."),
             points=[
                 ("100M users watching could mean 100M connections, so SSE servers are a separate, "
                  "horizontally scaled layer.",
                  "100 млн наблюдателей могут означать 100 млн соединений, поэтому SSE-серверы - отдельный "
                  "слой, который масштабируется горизонтально."),
                 ("The stream is only a display. The source of truth stays in the database.",
                  "Поток - это только отображение. Источник истины остаётся в базе."),
             ]),
        dict(title=("How does it scale to 10M auctions?", "Как масштабироваться до 10 млн аукционов?"),
             text=("Go left to right and ask at each box: what is the peak load, does the box hold it, and if "
                   "not, how do we scale it?\n\n"
                   "Kafka: 15K messages per second is easy with a modest number of partitions, and "
                   "partitioning by `auctionId` also gives parallelism. Services: stateless, so add servers and "
                   "auto-scale. Database: 26 TB per year fits on disks, but 15K writes per second is more than "
                   "one Postgres can take, so shard by `auctionId`. No query ever needs two shards, because all "
                   "reads and writes of one auction stay together.",
                   "Идём слева направо и у каждого блока спрашиваем: какая нагрузка в пике, выдержит ли блок и, "
                   "если нет, как его масштабировать?\n\n"
                   "Kafka: 15 тыс. сообщений в секунду - легко при умеренном числе партиций, а разбиение по "
                   "`auctionId` ещё и даёт параллелизм. Сервисы: без состояния, поэтому добавляем серверы и "
                   "включаем автомасштабирование. База: 26 ТБ в год помещаются на диски, но 15 тыс. записей в "
                   "секунду - больше, чем выдержит один Postgres, поэтому шардируем по `auctionId`. Ни одному "
                   "запросу не нужны два шарда, потому что все чтения и записи одного аукциона лежат вместе."),
             ),
    ],
    hints=[
        ("Two users bid at the same time. Walk through every read and write. Where can both be accepted?",
         "Двое ставят одновременно. Пройдите по каждому чтению и записи. Где могут принять обеих?"),
        ("Do we really need to scan all bids to know the max? Where could we keep it so that one row is enough?",
         "Правда ли нужно перебирать все ставки, чтобы узнать максимум? Где его хранить, чтобы хватало одной "
         "строки?"),
        ("What if the Bidding Service crashes right after the user pressed the button? What stores the bid?",
         "Что, если Bidding Service упал сразу после нажатия кнопки? Что хранит ставку?"),
        ("The server that accepted a bid is not the server that holds Ben's connection. How does Ben find out?",
         "Сервер, принявший ставку, - не тот, у которого соединение Бори. Как Боря узнает?"),
    ],
    rubric=[
        ("Junior: the three endpoints, a bids table, and polling for the highest bid.",
         "Начинающий: три запроса, таблица ставок и опрос для максимальной ставки."),
        ("Mid-level: spots the race condition and fixes it with a lock on one row or a conditional update.",
         "Middle: замечает гонку и чинит её блокировкой одной строки или условным обновлением."),
        ("Senior: durable queue partitioned by auction, SSE with pub/sub, and numbers for peak and sharding.",
         "Senior: надёжная очередь с партициями по аукциону, SSE с pub/sub и цифры для пика и шардирования."),
        ("Staff: discusses ending auctions (late bids that extend the end time, idempotent close), failures of "
         "Redis or Kafka, and trade-offs of eventual consistency.",
         "Staff: обсуждает завершение аукционов (поздние ставки продлевают срок, идемпотентное закрытие), "
         "отказы Redis и Kafka и компромиссы eventual consistency."),
    ],
    pitfalls=[
        ("Storing only `max_bid` and throwing away the bid history. You cannot audit or settle disputes.",
         "Хранить только `max_bid` и выбрасывать историю ставок. Нельзя ни проверить, ни разобрать спор."),
        ("Putting the max in Redis and the bids in SQL and assuming they stay in sync.",
         "Класть максимум в Redis, а ставки в SQL и считать, что они всегда согласованы."),
        ("Locking all bid rows, or locking for a long time.",
         "Блокировать все строки ставок или блокировать надолго."),
        ("Polling the database from every viewer instead of pushing one update to all of them.",
         "Опрашивать базу из каждого зрителя вместо одной рассылки обновления всем."),
    ],
    followups=[
        ("How would you end an auction one hour after the last bid, instead of at a fixed time?",
         "Как завершать аукцион через час после последней ставки, а не в фиксированное время?"),
        ("How would you charge the winner, and what if they do not pay?",
         "Как списать деньги с победителя и что делать, если он не заплатил?"),
        ("How would you show a live bid history, not only the maximum?",
         "Как показывать историю ставок вживую, а не только максимум?"),
    ],
    figures=[
        dict(svg=sequence(["Anna", "Ben", "Database"],
                          [(0, 2, "read max"), (2, 0, "10", "dash"), (1, 2, "read max"), (2, 1, "10", "dash"),
                           (0, 2, "insert $100 ok"), (1, 2, "insert $20 ok (wrong!)")]),
             caption=("The race: both bids read the old max $10 before either writes, so both are accepted.",
                      "Гонка: обе ставки прочитали старый максимум $10 раньше, чем кто-то записал, и обе "
                      "приняты."),
             after=1),
        dict(svg=sequence(["Bid service", "Database"],
                          [(0, 1, "read auction: max_bid = 10"), (1, 0, "10", "dash"),
                           (0, 0, "100 > 10, ok"),
                           (0, 1, "UPDATE ... SET max_bid=100 WHERE max_bid=10"),
                           (1, 0, "1 row changed", "dash"), (0, 1, "INSERT bid (accepted)")],
                          cw=270),
             caption=("Optimistic update: it works only if max_bid is still 10. If 0 rows change, read again and "
                      "retry.",
                      "Оптимистичное обновление: срабатывает, только если max_bid всё ещё 10. Если изменилось 0 "
                      "строк, читаем заново и повторяем."),
             after=2),
        dict(svg=arch({"c": (0, 0.5, "Clients", "client"), "g": (1.2, 0.5, "API gateway", "lb"),
                       "k": (2.4, 0.5, "Kafka\n(by auctionId)", "cache"), "b": (3.6, 0.5, "Bid service\n(stateless)", "worker"),
                       "d": (3.6, 1.7, "DB shards\n(by auctionId)", "db"), "p": (2.4, 1.7, "Pub/sub", "cache"),
                       "s": (1.2, 1.7, "SSE servers", "worker")},
                      [("c", "g", "POST bid"), ("g", "k", "publish"), ("k", "b", "consume"), ("b", "d", "OCC write"),
                       ("b", "p", "new max", "dash"), ("p", "s"), ("s", "c", "push", "dash")], cw=135),
             caption=("Final design: bids go through a durable queue and one DB shard; new maxima are broadcast "
                      "through pub/sub to SSE servers.",
                      "Итоговый дизайн: ставки идут через надёжную очередь на один шард базы, а новые максимумы "
                      "рассылаются через pub/sub на SSE-серверы."),
             after=3),
        dict(svg=arch({"n": (0, 0.7, "New bid", "ext"), "a": (1.4, 0, "Server A\n(Anna)", "worker"),
                       "b": (1.4, 1.4, "Server B\n(Ben)", "worker"), "p": (2.8, 0.7, "Pub/sub\nchannel", "cache")},
                      [("n", "a", "accept"), ("a", "p", "publish"), ("p", "b", "deliver\nto all")]),
             caption=("Pub/sub: every server hears about the new bid and pushes it to its own SSE clients.",
                      "Pub/sub: каждый сервер узнаёт о новой ставке и рассылает её своим SSE-клиентам."),
             after="d3"),
    ],
)
