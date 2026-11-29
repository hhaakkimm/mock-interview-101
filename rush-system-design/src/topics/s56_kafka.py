"""Key technologies: Kafka, framed as the event backbone of a food-delivery app."""
from figs import *
from sdfigs import *


def _logs():
    """Three partitions as append-only rows of events, read by a consumer group of two."""
    parts = [("P0", ["o7 placed", "o7 accepted", "o7 picked up", "o7 delivered"]),
             ("P1", ["o3 placed", "o3 accepted", "o3 picked up"]),
             ("P2", ["o9 placed", "o9 accepted", "o5 placed"])]
    cw, ch, x0, y0 = 78, 28, 40, 30
    ends = []
    out = [text(x0 + 2 * cw - 40, 12, "offset 0 is the oldest, new events are appended at the right", 10.5, italic=True)]
    for r, (name, evs) in enumerate(parts):
        y = y0 + r * (ch + 14)
        out.append(text(18, y + ch / 2, name, 12, bold=True))
        for i, e in enumerate(evs):
            out.append(rect(x0 + i * cw, y, cw, ch, "w"))
            out.append(text(x0 + i * cw + cw / 2, y + ch / 2, e, 10))
        ends.append((x0 + len(evs) * cw + 2, y + ch / 2))
    cx = x0 + 4 * cw + 40
    cons = [("Consumer 1", y0 + (ch + 14) / 2 + ch / 2), ("Consumer 2", y0 + 2 * (ch + 14) + ch / 2)]
    for r, (ex, ey) in enumerate(ends):
        ty = cons[0][1] if r < 2 else cons[1][1]
        out.append(line(ex, ey, cx - 2, ty, arrow=True, dash=True))
    for name, yy in cons:
        out.append(rect(cx, yy - 14, 86, 28, "g", rx=4))
        out.append(text(cx + 43, yy, name, 11))
    out.append(text(cx + 43, 12, "one group", 10.5, italic=True))
    return svg(cx + 92, y0 + 3 * (ch + 14) + 6, *out)


def _brokers():
    """Which broker holds the leader and which hold followers of three example partitions."""
    hdr = ["", "Partition 0", "Partition 1", "Partition 2"]
    rows = [hdr, ["Broker 1", "leader", "follower", "follower"],
            ["Broker 2", "follower", "leader", "follower"],
            ["Broker 3", "follower", "follower", "leader"]]
    widths, rh = [86, 112, 112, 112], 28
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            lead = s == "leader"
            fill = "g" if (r == 0 or c == 0) else ("#cfcfcf" if lead else "w")
            out.append(rect(x, y, widths[c], rh, fill))
            out.append(text(x + widths[c] / 2, y + rh / 2, s, 11, bold=(r == 0 or c == 0 or lead)))
            x += widths[c]
        y += rh
    out.append(text(sum(widths) / 2 + 2, y + 14, "Each partition has 1 leader and 2 followers on different brokers (replication factor 3).", 10.5,
                    italic=True))
    return svg(sum(widths) + 4, y + 28, *out)


TOPIC = dict(
    level="Hard",
    group="Key technologies",
    topics=["Kafka", "Partitions and consumer groups", "Message ordering", "Delivery guarantees"],
    title=("Kafka", "Kafka"),
    statement=(
        "You work on the backend of a food-delivery app called Zippy. Every order produces events: placed, accepted, "
        "picked up, delivered. At peak the app produces 20,000 events per second (8,000 on average), each about 1 KB. "
        "Four services need these events: push notifications, analytics, fraud detection and a search indexer. The "
        "events of one order must be handled in order. The notification service is slow (about 500 events per second "
        "per instance, because it calls a phone-push provider). A slow or crashed service must never slow down "
        "orders. A new service must be able to read the last 7 days, and no event may be lost.\n\n"
        "A colleague says: \"Put Kafka in the middle.\" Why Kafka and not a plain queue? How do you scale the "
        "consumers, and what are the failure cases?",
        "Вы работаете над бэкендом приложения доставки еды Zippy. Каждый заказ порождает события: создан, принят, "
        "забран, доставлен. В пике приложение создаёт 20 000 событий в секунду (в среднем 8 000), каждое около 1 КБ. "
        "Эти события нужны четырём сервисам: push-уведомления, аналитика, антифрод и поисковый индексатор. События "
        "одного заказа нужно обрабатывать по порядку. Сервис уведомлений медленный (около 500 событий в секунду на "
        "экземпляр, потому что он обращается к провайдеру push-сообщений). Медленный или упавший сервис никогда не "
        "должен тормозить заказы. Новый сервис должен уметь прочитать последние 7 дней, и ни одно событие нельзя "
        "потерять.\n\n"
        "Коллега говорит: \"Поставьте посередине Kafka\". Почему Kafka, а не обычная очередь? Как масштабировать "
        "потребителей и какие бывают сбои?",
    ),
    examples="""\
Scale / Масштаб:
  peak 20,000 events/s, avg 8,000/s, ~1 KB each / пик 20 000 событий/с, в среднем 8 000/с, ~1 КБ
  4 independent consumer services / 4 независимых сервиса-потребителя
  notification consumer: ~500 events/s per instance / потребитель уведомлений: ~500 событий/с на экземпляр
  keep 7 days, no event lost / хранить 7 дней, ни одно событие не теряется""",
    clarify=[
        ("Does every service need every event? Yes, each of the four services reads the full stream on its own.",
         "Нужны ли каждому сервису все события? Да, каждый из четырёх сервисов читает весь поток сам по себе."),
        ("What order do we need? Events of the same order must stay in order (placed before delivered). Events of "
         "different orders do not need any order.",
         "Какой порядок нужен? События одного заказа должны идти по порядку (создан раньше, чем доставлен). События "
         "разных заказов в порядке не нуждаются."),
        ("Is a duplicate acceptable? A rare duplicate is acceptable if the consumer can detect it. A lost event is "
         "not.",
         "Допустим ли дубликат? Редкий дубликат допустим, если потребитель может его распознать. Потерянное "
         "событие недопустимо."),
        ("Do we need to replay old events? Yes. A new service, or one that had a bug, must be able to re-read the "
         "last 7 days.",
         "Нужно ли перечитывать старые события? Да. Новый сервис или сервис, в котором была ошибка, должен уметь "
         "заново прочитать последние 7 дней."),
    ],
    requirements=dict(
        functional=[
            ("Publish an event for every order step.", "Публиковать событие на каждый шаг заказа."),
            ("Each of the four services receives every event.",
             "Каждый из четырёх сервисов получает каждое событие."),
            ("A service can re-read any event of the last 7 days.",
             "Сервис может заново прочитать любое событие за последние 7 дней."),
        ],
        nonfunctional=[
            ("Events of one order are processed in order.", "События одного заказа обрабатываются по порядку."),
            ("No event is lost, even if a server dies.", "Ни одно событие не теряется, даже если умер сервер."),
            ("Producers are never slowed by a slow consumer.",
             "Производителей никогда не тормозит медленный потребитель."),
            ("Consumers scale out by adding instances.", "Потребители масштабируются добавлением экземпляров."),
        ],
        estimates=[
            ("Throughput: 20,000 events per second x 1 KB = 20 MB per second. One broker can handle about 1M small "
             "messages per second, so throughput is not the problem. Consumers are.",
             "Пропускная способность: 20 000 событий в секунду x 1 КБ = 20 МБ в секунду. Один брокер выдерживает "
             "порядка 1 млн мелких сообщений в секунду, так что упираемся не в пропускную способность, а в "
             "потребителей."),
            ("Consumers: the notification service needs 20,000 / 500 = 40 instances. One partition is read by at most "
             "one instance of a group, so we need at least 40 partitions. Take 48 for headroom.",
             "Потребители: сервису уведомлений нужно 20 000 / 500 = 40 экземпляров. Одну партицию читает не больше "
             "одного экземпляра группы, значит партиций нужно не меньше 40. Берём 48 с запасом."),
            ("Storage: 8,000 per second x 1 KB x 86,400 s is about 690 GB per day, about 4.8 TB for 7 days, and "
             "about 14.5 TB with 3 copies. At roughly 1 TB per broker that is about 15 brokers.",
             "Хранилище: 8 000 в секунду x 1 КБ x 86 400 с - около 690 ГБ в сутки, около 4,8 ТБ за 7 дней и около "
             "14,5 ТБ с 3 копиями. При примерно 1 ТБ на брокер это около 15 брокеров."),
        ],
    ),
    data_model=dict(
        text=("A Kafka message is small and has four parts. The key decides the partition. Here the key is the "
              "order id, so all events of one order go to the same partition and stay in order.",
              "Сообщение Kafka небольшое и состоит из четырёх частей. Ключ определяет партицию. Здесь ключ - id "
              "заказа, поэтому все события одного заказа попадают в одну партицию и остаются по порядку."),
        code="""\
topic: order-events      -- 48 partitions, replication factor 3, retention 7 days
message
  key        order_id                                  -- hash(key) % 48 picks the partition
  value      { order_id, type: "picked_up", at, ... }  -- the event, kept small (< 1 MB)
  timestamp, headers

consumer groups: notifications, analytics, fraud, search-indexer   -- each has its own offsets
failed events:   order-events.dlq        -- a dead letter topic""",
    ),
    solutions=[
        dict(name=("Weak: the order service calls every service directly",
                   "Слабо: сервис заказов сам вызывает каждый сервис"),
             text=("When an order changes, the order service makes an HTTP call to notifications, analytics, fraud "
                   "and the indexer, one after another.\n\n"
                   "It is simple and has no extra system. But the order service now depends on four other services, "
                   "and each of them must be fast and always up.",
                   "Когда заказ меняется, сервис заказов по очереди делает HTTP-вызовы в уведомления, аналитику, "
                   "антифрод и индексатор.\n\n"
                   "Это просто и не требует лишней системы. Но сервис заказов теперь зависит от четырёх других "
                   "сервисов, и каждый из них должен быть быстрым и всегда доступным."),
             points=[
                 ("A slow or dead notification service slows or breaks order processing. This is exactly what we "
                  "must avoid.",
                  "Медленный или упавший сервис уведомлений тормозит или ломает обработку заказов. Именно этого "
                  "мы и хотим избежать."),
             ]),
        dict(name=("Good: a classic message queue", "Хорошо: классическая очередь сообщений"),
             text=("Put a queue (RabbitMQ or SQS) between the order service and the consumers. The order service "
                   "just drops a message and moves on. A slow consumer only makes its queue longer. Retries and "
                   "dead letter queues come built in.\n\n"
                   "Good for background jobs. Our case needs more.",
                   "Ставим очередь (RabbitMQ или SQS) между сервисом заказов и потребителями. Сервис заказов "
                   "просто кладёт сообщение и идёт дальше. Медленный потребитель лишь удлиняет свою очередь. Повторы "
                   "и очереди недоставленных сообщений уже встроены.\n\n"
                   "Хорошо для фоновых задач. Нашему случаю нужно больше."),
             points=[
                 ("A message is removed once one worker takes it. To give all 4 services every event you need 4 "
                  "queues, and each new service needs a new queue that starts empty.",
                  "Сообщение удаляется, как только его взял один воркер. Чтобы все 4 сервиса получили каждое "
                  "событие, нужно 4 очереди, а новый сервис получает новую очередь, которая начинается пустой."),
                 ("There is no replay of the last 7 days. With many workers on one queue, events of one order are "
                  "handled in parallel and can finish out of order.",
                  "Перечитать последние 7 дней нельзя. Когда на одной очереди много воркеров, события одного "
                  "заказа обрабатываются параллельно и могут закончиться не по порядку."),
             ]),
        dict(name=("Strong: Kafka, keyed by order id, one consumer group per service",
                   "Сильно: Kafka, ключ - id заказа, одна consumer group на сервис"),
             text=("Kafka is a distributed append-only log. Producers append events to a topic. Events are kept for "
                   "7 days and not deleted when read. Each consumer group has its own bookmark (an offset) per "
                   "partition, so the four services read the same events independently, at their own speed, and a "
                   "new service can start from the beginning.\n\n"
                   "Use `order_id` as the key. Kafka hashes the key to a partition, so one order always lands in "
                   "one partition, which keeps its order. Run 40-48 notification instances in one group. They share "
                   "the 48 partitions.",
                   "Kafka - это распределённый лог только на добавление. Производители дописывают события в топик. "
                   "События хранятся 7 дней и не удаляются при чтении. У каждой consumer group свой маркер "
                   "(офсет) на каждую партицию, поэтому четыре сервиса читают одни и те же события независимо, "
                   "со своей скоростью, а новый сервис может начать с самого начала.\n\n"
                   "В качестве ключа берём `order_id`. Kafka хеширует ключ в партицию, поэтому один заказ всегда "
                   "попадает в одну партицию, а значит сохраняет порядок. Запускаем 40-48 экземпляров уведомлений в "
                   "одной группе. Они делят между собой 48 партиций."),
             points=[
                 ("Producers never wait for consumers. A slow consumer only grows its own lag (how far behind it "
                  "is).",
                  "Производители никогда не ждут потребителей. Медленный потребитель лишь увеличивает собственное "
                  "отставание (lag)."),
                 ("Trade-offs: you run a cluster, ordering exists only inside one partition, and Kafka has no "
                  "per-message retry, so you build retry and dead letter topics.",
                  "Компромиссы: нужно эксплуатировать кластер, порядок есть только внутри одной партиции, а "
                  "повторов для отдельных сообщений в Kafka нет, поэтому retry- и dead letter-топики вы делаете сами."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do partitions, keys and consumer groups work?",
                    "Как работают партиции, ключи и consumer groups?"),
             text=("A topic is split into partitions. A partition is an ordered, append-only log on a broker (a Kafka "
                   "server). Every event gets an offset: its position number in the partition. Ordering exists "
                   "only inside one partition.\n\n"
                   "The producer picks the partition from the key: `hash(key) % 48`. Same key means same partition "
                   "means the same order. Without a key, Kafka spreads events over partitions and you lose per-order "
                   "ordering.\n\n"
                   "In a consumer group, each partition is read by exactly one consumer. With 48 partitions you can "
                   "have up to 48 useful consumers. A 49th one sits idle. If a consumer dies, Kafka rebalances: it "
                   "hands the dead consumer's partitions to the others. Different groups never affect each other.",
                   "Топик делится на партиции. Партиция - это упорядоченный лог только на добавление, лежащий на "
                   "брокере (сервере Kafka). Каждое событие получает офсет: номер своей позиции в партиции. Порядок "
                   "существует только внутри одной партиции.\n\n"
                   "Производитель выбирает партицию по ключу: `hash(key) % 48`. Один ключ - одна партиция - один "
                   "порядок. Без ключа Kafka раскидывает события по партициям, и порядок внутри заказа теряется.\n\n"
                   "В consumer group каждую партицию читает ровно один потребитель. При 48 партициях полезных "
                   "потребителей не больше 48. 49-й будет простаивать. Если потребитель умирает, Kafka делает "
                   "ребалансировку: отдаёт партиции умершего остальным. Разные группы друг на друга не влияют."),
             points=[
                 ("Adding partitions later changes `hash(key) % N`, so old and new events of one order may land in "
                  "different partitions. Choose the count with growth in mind.",
                  "Добавление партиций позже меняет `hash(key) % N`, поэтому старые и новые события одного заказа "
                  "могут оказаться в разных партициях. Выбирайте число с запасом на рост."),
                 ("A bad key creates a hot partition. If the key were `restaurant_id`, one huge chain would overload "
                  "one partition. Fixes: a better key, a compound key (restaurant + order), or salting.",
                  "Плохой ключ создаёт горячую партицию. Будь ключом `restaurant_id`, одна огромная сеть "
                  "перегрузила бы одну партицию. Решения: лучший ключ, составной ключ (ресторан + заказ) или соль."),
             ]),
        dict(title=("How are events kept safe, and what do consumers get?",
                    "Как события хранятся надёжно и что получают потребители?"),
             text=("Each partition has a leader and followers on other brokers. With replication factor 3, there "
                   "is one leader and two followers. The producer writes to the leader, and with `acks=all` the "
                   "leader answers only after the in-sync followers have the event too. Add "
                   "`min.insync.replicas=2` so that a write fails rather than being kept on one copy. If the leader "
                   "dies, a fully synced follower becomes the new leader. Enable the idempotent producer so a retry "
                   "after a timeout does not store the event twice.\n\n"
                   "A consumer reads (pulls) a batch, processes it, and only then commits "
                   "the offset. If it crashes before the commit, it re-reads the batch: this is at-least-once "
                   "delivery, so duplicates are possible. Make the handler idempotent (for example, remember the "
                   "event id). Kafka transactions give exactly-once only between Kafka topics, not for a push "
                   "message or an email.",
                   "У каждой партиции есть лидер и фолловеры на других брокерах. При replication factor 3 это один "
                   "лидер и два фолловера. Производитель пишет лидеру, а при `acks=all` лидер отвечает только "
                   "после того, как событие есть и у синхронизированных фолловеров. Добавьте "
                   "`min.insync.replicas=2`, чтобы запись лучше завершилась ошибкой, чем осталась на одной копии. "
                   "Если лидер умирает, новым лидером становится полностью синхронизированный фолловер. Включите "
                   "идемпотентного producer, чтобы повтор после таймаута не сохранил событие дважды.\n\n"
                   "Потребитель читает (pull) пачку, обрабатывает её и только потом фиксирует офсет. "
                   "Если он упал до фиксации, он перечитает пачку: это доставка at-least-once, поэтому дубликаты "
                   "возможны. Делайте обработчик идемпотентным (например, помните id события). Транзакции Kafka дают "
                   "exactly-once только между топиками Kafka, но не для push-сообщения или письма."),
             points=[
                 ("Kafka has no per-message retry. Send a failing event to a retry topic, and after a few "
                  "attempts to a dead letter topic, so one bad event does not block the partition.",
                  "В Kafka нет повторов для отдельных сообщений. Отправляйте падающее событие в retry-топик, а "
                  "после нескольких попыток в dead letter-топик, чтобы одно плохое событие не блокировало "
                  "партицию."),
             ]),
        dict(title=("How does the cluster scale, and what should not go into Kafka?",
                    "Как масштабируется кластер и что не стоит класть в Kafka?"),
             text=("Check the numbers before scaling. One broker takes roughly 1 TB and about 1M small messages per "
                   "second. Our 20 MB per second is easy. What forces us to add brokers is storage with 3 copies: "
                   "about 14.5 TB, so about 15 brokers. Partitions and their copies are spread over the brokers, "
                   "so adding brokers adds both space and capacity, as long as the topic has enough partitions to "
                   "use them.\n\n"
                   "What matters most is the partition count and the key, because they limit consumer "
                   "parallelism. Watch consumer lag: if it grows, add consumers (up to the partition count) or fix "
                   "the slow handler.\n\n"
                   "Keep messages small (under 1 MB). Kafka is not a file store. Put a large file in S3 and send "
                   "only its link in the event.",
                   "Сначала проверьте цифры. Один брокер выдерживает примерно 1 ТБ и около 1 млн мелких сообщений "
                   "в секунду. Наши 20 МБ в секунду - это легко. Брокеры приходится добавлять из-за хранилища с 3 "
                   "копиями: около 14,5 ТБ, то есть около 15 брокеров. Партиции и их копии распределяются по "
                   "брокерам, поэтому новые брокеры добавляют и место, и мощность, если в топике достаточно "
                   "партиций, чтобы их использовать.\n\n"
                   "Важнее всего число партиций и ключ, ведь они ограничивают параллелизм потребителей. "
                   "Следите за consumer lag: если он растёт, добавляйте потребителей (до числа партиций) или "
                   "чините медленный обработчик.\n\n"
                   "Держите сообщения маленькими (меньше 1 МБ). Kafka - не файловое хранилище. Большой файл "
                   "кладите в S3, а в событии передавайте только ссылку."),
             points=[
                 ("Retention is set per topic: 7 days here. Keeping data longer costs more disk.",
                  "Срок хранения задаётся на топик: здесь 7 дней. Хранить дольше - значит платить больше за диск."),
             ]),
    ],
    hints=[
        ("What happens to the order service if the notification service is slow? How do we avoid that?",
         "Что происходит с сервисом заказов, если сервис уведомлений медленный? Как этого избежать?"),
        ("When a worker takes a message from a classic queue, the message disappears. Why is that a problem for "
         "four services and for replay?",
         "Когда воркер берёт сообщение из классической очереди, оно исчезает. Почему это проблема для четырёх "
         "сервисов и для перечитывания?"),
        ("Events of one order must stay in order. What can you use as a key, and what is the weakness of a bad one?",
         "События одного заказа должны идти по порядку. Что взять в качестве ключа и чем плох неудачный ключ?"),
        ("A consumer crashes in the middle of a batch. When did it commit the offset, and what does it see on restart?",
         "Потребитель падает посреди пачки. Когда он зафиксировал офсет и что увидит после перезапуска?"),
    ],
    rubric=[
        ("Junior: explains why a queue decouples producer and consumer, and names topic, producer and consumer.",
         "Начинающий: объясняет, почему очередь развязывает производителя и потребителя, называет топик, "
         "производителя и потребителя."),
        ("Mid-level: explains partitions, keys and ordering, consumer groups, and why a Kafka log differs from a "
         "queue (several readers, replay).",
         "Middle: объясняет партиции, ключи и порядок, consumer groups и чем лог Kafka отличается от очереди "
         "(много читателей, перечитывание)."),
        ("Senior: sizes partitions from consumer speed, explains replication and `acks`, offset commit timing, "
         "idempotent consumers, retry and dead letter topics.",
         "Senior: считает партиции по скорости потребителей, объясняет репликацию и `acks`, момент фиксации "
         "офсета, идемпотентных потребителей, retry- и dead letter-топики."),
        ("Staff: handles hot partitions, rebalancing, lag monitoring, retention and storage cost, and the "
         "limits of exactly-once with outside systems.",
         "Staff: справляется с горячими партициями, ребалансировкой, мониторингом lag, сроком хранения и стоимостью "
         "диска и знает границы exactly-once с внешними системами."),
    ],
    pitfalls=[
        ("Using Kafka for everything. When NOT to use it: a simple job queue with per-message retries and a delay "
         "(a classic queue fits better), a small system with low traffic, or request-reply calls that need an answer "
         "right now.",
         "Использовать Kafka для всего. Когда НЕ брать: простая очередь задач с повторами для каждого сообщения "
         "и задержкой (классическая очередь подходит лучше), маленькая система с малым трафиком или вызовы "
         "запрос-ответ, где ответ нужен немедленно."),
        ("Expecting global order. Order exists only inside a partition, so choose the key by what must stay "
         "ordered.",
         "Ждать глобального порядка. Порядок есть только внутри партиции, поэтому ключ выбирают по тому, что "
         "должно оставаться упорядоченным."),
        ("Committing the offset before the work is done (an event is lost on crash), or never making the handler "
         "idempotent (duplicates break results).",
         "Фиксировать офсет до окончания работы (событие теряется при падении) или не делать обработчик "
         "идемпотентным (дубликаты портят результат)."),
        ("Putting big files in Kafka, or setting too few partitions and then being unable to add consumers.",
         "Класть в Kafka большие файлы или задать слишком мало партиций, а потом не суметь добавить потребителей."),
    ],
    followups=[
        ("A new service needs all events since the app launched, not only 7 days. What do you do?",
         "Новому сервису нужны все события с запуска приложения, а не только за 7 дней. Что вы сделаете?"),
        ("The fraud service sees a delivered event before the placed event of the same order. How could that "
         "happen, and how do you prevent it?",
         "Антифрод видит событие \"доставлен\" раньше события \"создан\" того же заказа. Как это могло "
         "произойти и как это предотвратить?"),
    ],
    figures=[
        dict(svg=arch({"o": (0, 1.5, "Order\nservice", "worker"), "t": (1.4, 1.5, "Kafka topic\norder-events"),
                       "n": (2.9, 0, "Notifications\n(48 instances)"), "a": (2.9, 1, "Analytics"),
                       "f": (2.9, 2, "Fraud"), "s": (2.9, 3, "Search indexer")},
                      [("o", "t", "key =\norder_id"), ("t", "n"), ("t", "a"), ("t", "f"), ("t", "s")],
                      cw=120, rh=58, bw=100, bh=40),
             caption=("One topic, four independent consumer groups. Each group reads every event at its own speed "
                      "and keeps its own offsets.",
                      "Один топик, четыре независимые consumer groups. Каждая группа читает все события со своей "
                      "скоростью и хранит свои офсеты."),
             after=3),
        dict(svg=_logs(),
             caption=("Three partitions, each an append-only log. Events of one order (o7, o3, o9) stay in one "
                      "partition, so their order is kept. A group's consumers split the partitions between them.",
                      "Три партиции, каждая - лог только на добавление. События одного заказа (o7, o3, o9) лежат "
                      "в одной партиции, поэтому порядок сохраняется. Потребители группы делят партиции между "
                      "собой."),
             after="d1"),
        dict(svg=sequence(["Producer", "Leader", "Follower", "Consumer"],
                          [(0, 1, "send (acks=all)"), (1, 2, "replicate"), (2, 1, "ack", "dash"),
                           (1, 0, "ack: saved", "dash"), (3, 1, "poll"), (1, 3, "batch of events", "dash"),
                           (3, 3, "process"), (3, 1, "commit offset")], cw=130),
             caption=("A write is acknowledged after the followers have it. A consumer commits its offset only after "
                      "processing, so a crash causes repeats, not losses.",
                      "Запись подтверждается после того, как событие есть у фолловеров. Потребитель фиксирует офсет "
                      "только после обработки, поэтому падение вызывает повторы, а не потери."),
             after="d2"),
        dict(svg=_brokers(),
             caption=("Partitions and their copies are spread over brokers, so every broker leads some partitions "
                      "and follows others.",
                      "Партиции и их копии распределены по брокерам, поэтому каждый брокер для одних партиций "
                      "лидер, а для других фолловер."),
             after="d3"),
    ],
)
