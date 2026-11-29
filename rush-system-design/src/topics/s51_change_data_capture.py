"""Key technologies: Change Data Capture, framed as keeping search and a warehouse in sync with Postgres."""
from figs import *
from sdfigs import *


def _grid(rows, widths, rh=30, size=11.5):
    """Text table with custom column widths; the first row is the header (grey, bold)."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            out.append(rect(x, y, widths[c], rh, "g" if r == 0 else "w"))
            out.append(text(x + widths[c] / 2, y + rh / 2, s, size, bold=(r == 0 or c == 1)))
            x += widths[c]
        y += rh
    return svg(sum(widths) + 4, y + 2, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Change Data Capture", "Replication log", "Outbox pattern", "Kafka"],
    title=("Change Data Capture (CDC)", "Change Data Capture (CDC)"),
    statement=(
        "Your online shop keeps products and orders in PostgreSQL. It is the source of truth. Three teams now "
        "want data from it:\n\n"
        "- Search wants an Elasticsearch index of the products that follows every change within a few seconds.\n"
        "- Analytics wants a copy of the data in a warehouse (for example Snowflake).\n"
        "- Notifications wants to email the customer when an order ships.\n\n"
        "A colleague says: \"Use CDC for all three.\" Explain what CDC is, how you would build the pipeline, "
        "and for which of the three it is the wrong tool.",
        "Ваш интернет-магазин хранит товары и заказы в PostgreSQL. Это источник истины. Теперь данные из неё "
        "нужны трём командам:\n\n"
        "- Поиск хочет индекс товаров в Elasticsearch, который отражает каждое изменение за несколько секунд.\n"
        "- Аналитика хочет копию данных в хранилище (warehouse), например в Snowflake.\n"
        "- Уведомления хотят отправлять клиенту письмо, когда заказ отправлен.\n\n"
        "Коллега говорит: \"Берём CDC для всех трёх\". Объясните, что такое CDC, как вы построите конвейер и для "
        "чего из трёх он не подходит.",
    ),
    examples="""\
Scale / Масштаб:
  2M products, ~50 changes per second, peaks of 500 (sales) / 2 млн товаров, ~50 изменений в секунду, пики 500 (распродажи)
  100K orders per day / 100 тыс. заказов в день
  search lag < 5 s, warehouse lag < 5 min / отставание поиска < 5 с, склада < 5 мин
  a shipping email must be sent exactly once / письмо об отправке уходит ровно один раз""",
    clarify=[
        ("Is Postgres the only source of truth? Yes. The search index and the warehouse are copies and can be "
         "rebuilt from it.",
         "Postgres - единственный источник истины? Да. Поисковый индекс и склад - копии, их можно "
         "перестроить из неё."),
        ("How fresh must the copies be? Search: a few seconds. Warehouse: a few minutes.",
         "Насколько свежими должны быть копии? Поиск: несколько секунд. Склад: несколько минут."),
        ("Can we change the application code? Yes, but many services and scripts write products, so we would "
         "rather not touch every one of them.",
         "Можно ли менять код приложения? Да, но товары пишут многие сервисы и скрипты, поэтому трогать каждый "
         "из них не хочется."),
        ("What if an email is sent twice, or never? Both are bad. Customers complain.",
         "Что если письмо уйдёт дважды или не уйдёт совсем? Плохо и то и другое. Клиенты будут жаловаться."),
    ],
    requirements=dict(
        functional=[
            ("Every insert, update and delete of a product reaches the search index.",
             "Каждая вставка, изменение и удаление товара попадает в поисковый индекс."),
            ("The same changes reach the warehouse.", "Те же изменения попадают в хранилище."),
            ("When an order ships, the customer gets one email.",
             "Когда заказ отправлен, клиент получает одно письмо."),
        ],
        nonfunctional=[
            ("No change is lost, and changes to the same row arrive in order.",
             "Ни одно изменение не теряется, а изменения одной строки приходят по порядку."),
            ("The pipeline does not slow down the main database.",
             "Конвейер не замедляет основную базу."),
            ("After a crash the pipeline continues from where it stopped.",
             "После сбоя конвейер продолжает с того места, где остановился."),
            ("A new consumer can be added without changing the application.",
             "Нового потребителя можно добавить, не меняя приложение."),
        ],
        estimates=[
            ("Volume: 500 changes per second at peak x 1 KB = 0.5 MB per second. That is tiny for Kafka.",
             "Объём: 500 изменений в секунду в пике x 1 КБ = 0,5 МБ в секунду. Для Kafka это мелочь."),
            ("Initial copy: 2M products x 1 KB = 2 GB, a one-time backfill.",
             "Первичная копия: 2 млн товаров x 1 КБ = 2 ГБ, разовая заливка."),
            ("Polling for comparison: one query every 5 seconds is 17,280 queries per day just to ask "
             "\"anything new?\", and it still misses deletes.",
             "Для сравнения, опрос: один запрос раз в 5 секунд - это 17 280 запросов в день только чтобы "
             "спросить \"есть что новое?\", и удаления он всё равно пропускает."),
        ],
    ),
    data_model=dict(
        text=("Two shapes matter. First, a CDC record: what the connector produces for each row change. It says "
              "what happened (`op`), the row before and after, and the position in the database log "
              "(`lsn`), so the pipeline can resume. Second, an `outbox_events` table that the application "
              "writes itself, for the business events that CDC cannot know about (more on this in the "
              "second deep dive).",
              "Важны две формы данных. Первая - запись CDC: то, что коннектор выдаёт на каждое изменение строки. "
              "В ней указано, что произошло (`op`), строка до и после и позиция в журнале базы (`lsn`), по "
              "которой конвейер может продолжить. Вторая - таблица `outbox_events`, которую приложение пишет "
              "само для бизнес-событий, о которых CDC знать не может (подробнее во втором deep dive)."),
        code="""\
-- one CDC record / одна запись CDC
{ "table": "products", "op": "UPDATE",
  "before": { "id": 7, "price": 100 },
  "after":  { "id": 7, "price": 80 },
  "lsn": "24023128" }

-- written by the app, same transaction as the order update
-- пишет приложение, в той же транзакции, что и изменение заказа
outbox_events
  event_id    PRIMARY KEY      -- stable id, used to deduplicate
  event_type  ('OrderShipped')
  payload
  created_at""",
    ),
    solutions=[
        dict(name=("Weak: the application writes to both systems",
                   "Слабо: приложение пишет в обе системы"),
             text=("When a product changes, the code updates Postgres and then updates Elasticsearch. It is "
                   "easy to write and easy to understand. This is called a dual write.\n\n"
                   "The two writes are not one transaction. If the first succeeds and the second fails (or the "
                   "app crashes between them), the two systems disagree and nothing tells you.",
                   "Когда товар меняется, код обновляет Postgres, а потом Elasticsearch. Писать это легко и "
                   "понятно. Такой приём называется dual write (двойная запись).\n\n"
                   "Две записи не образуют одну транзакцию. Если первая прошла, а вторая упала (или приложение "
                   "упало между ними), системы расходятся, и никто об этом не узнает."),
             points=[
                 ("Retries need idempotency and a way to recover after a crash. You end up writing a small "
                  "replication system inside every service.",
                  "Повторам нужна идемпотентность и способ восстановиться после сбоя. В итоге в каждом "
                  "сервисе вы пишете маленькую систему репликации."),
                 ("Every writer (services, scripts, admin tools) must remember to do both writes.",
                  "Каждый, кто пишет (сервисы, скрипты, админки), обязан не забыть обе записи."),
             ]),
        dict(name=("Workable: poll the database", "Рабочий вариант: опрашивать базу"),
             text=("A cron job runs every few seconds, asks Postgres for rows with `updated_at` newer than the "
                   "last run and pushes them to Elasticsearch.\n\n"
                   "It works and is easy to operate, and nothing in the application changes. The costs are load "
                   "and delay.",
                   "Задача по расписанию каждые несколько секунд спрашивает у Postgres строки, где `updated_at` "
                   "новее прошлого запуска, и отправляет их в Elasticsearch.\n\n"
                   "Это работает и просто в эксплуатации, а приложение не меняется. Плата - нагрузка и "
                   "задержка."),
             points=[
                 ("It queries the main database all the time, even when nothing changed.",
                  "Она постоянно нагружает основную базу запросами, даже когда ничего не менялось."),
                 ("Deleted rows leave nothing behind, so polling never sees a delete unless you add soft-delete "
                  "flags. Freshness is only as good as the interval.",
                  "Удалённые строки ничего не оставляют, поэтому опрос не видит удаления, пока вы не добавите "
                  "флаги мягкого удаления. А свежесть не лучше интервала опроса."),
             ]),
        dict(name=("Strong: CDC from the database log", "Сильно: CDC из журнала базы"),
             text=("Postgres already writes every change into an ordered log (the write-ahead log, WAL) so that "
                   "it can recover from a crash and feed replicas. CDC reads that log instead of asking the "
                   "application to do anything.\n\n"
                   "A connector (Debezium is a popular open-source one) reads committed changes from the WAL "
                   "and publishes them to Kafka, one record per row change. Consumers read the topic: one "
                   "updates Elasticsearch, another loads the warehouse. The application only writes to "
                   "Postgres and does not know the consumers exist.",
                   "Postgres и так записывает каждое изменение в упорядоченный журнал (write-ahead log, WAL), "
                   "чтобы восстанавливаться после сбоя и кормить реплики. CDC читает этот журнал, и от "
                   "приложения ничего не требуется.\n\n"
                   "Коннектор (популярный открытый - Debezium) читает из WAL подтверждённые изменения и "
                   "публикует их в Kafka, по одной записи на изменение строки. Потребители читают топик: один "
                   "обновляет Elasticsearch, другой грузит склад. Приложение пишет только в Postgres и не знает "
                   "о существовании потребителей."),
             points=[
                 ("Misses nothing (deletes included), adds almost no load, and a new consumer is just one more "
                  "reader of the topic.",
                  "Ничего не пропускает (удаления тоже), почти не добавляет нагрузки, а новый потребитель - это "
                  "ещё один читатель топика."),
                 ("Trade-off: more moving parts (connector, Kafka, consumers), and the copies lag a little "
                  "behind the source.",
                  "Компромисс: больше движущихся частей (коннектор, Kafka, потребители), а копии немного "
                  "отстают от источника."),
             ]),
    ],
    deep_dives=[
        dict(title=("How does CDC work, and what can go wrong?",
                    "Как работает CDC и что может пойти не так?"),
             text=("The connector remembers its position in the log (the `lsn` in the record). After a "
                   "restart it continues from that position, so no change is skipped. Delivery is at least once: "
                   "after a crash the same record can arrive twice. So consumers must be idempotent. For "
                   "Elasticsearch this is free: writing the same final product document twice changes "
                   "nothing.\n\n"
                   "Order matters per row, not globally. Publish records with the primary key as the Kafka "
                   "key, so all changes of product 7 go to one partition and are applied in order.\n\n"
                   "To start with existing data, switch CDC on first and then backfill the old rows. Changes "
                   "made during the backfill are captured by CDC and applied afterwards, so nothing falls "
                   "between the two.\n\n"
                   "The main operational risk: Postgres keeps WAL files until the connector confirms it has read "
                   "them (this is called a replication slot). If the connector is down for long, the WAL piles up "
                   "and can fill the database disk. Monitor lag and alert on it.",
                   "Коннектор помнит свою позицию в журнале (`lsn` в записи). После перезапуска он "
                   "продолжает с неё, поэтому ни одно изменение не пропускается. Доставка at least once "
                   "(как минимум один раз): после сбоя одна и та же запись может прийти дважды. Поэтому "
                   "потребители должны быть идемпотентными. Для Elasticsearch это бесплатно: повторная запись "
                   "того же итогового документа товара ничего не меняет.\n\n"
                   "Порядок важен для каждой строки, а не глобально. Публикуйте записи с первичным ключом в "
                   "качестве ключа Kafka: тогда все изменения товара 7 попадают в одну партицию и применяются "
                   "по порядку.\n\n"
                   "Чтобы начать с уже существующими данными, сначала включите CDC, а потом залейте старые "
                   "строки. Изменения во время заливки CDC подхватит и применит после, так что между ними "
                   "ничего не потеряется.\n\n"
                   "Главный эксплуатационный риск: Postgres хранит файлы WAL, пока коннектор не подтвердит, что "
                   "прочитал их (это называется replication slot). Если коннектор долго лежит, WAL копится и может "
                   "забить диск базы. Следите за отставанием и настройте на него алерт."),
             points=[
                 ("Idempotent consumer: apply \"set document to this state\", not \"add 1 to the counter\".",
                  "Идемпотентный потребитель: применяйте \"установить документ в такое состояние\", а не "
                  "\"прибавить 1 к счётчику\"."),
             ]),
        dict(title=("When is CDC the wrong tool? The shipping email",
                    "Когда CDC не подходит? Письмо об отправке"),
             text=("It is tempting to watch the `orders` table and send an email when `status` becomes "
                   "`SHIPPED`. The problem: CDC knows that a row changed, not why. A migration that rewrites "
                   "old orders, or a repair script, produces the same change. The email service would send "
                   "a second shipping email to a customer whose order shipped last year.\n\n"
                   "Deduplication does not help either. To the database these are different writes at different "
                   "positions in the log. What is missing is a business fact with its own id.\n\n"
                   "The fix is the transactional outbox. In the same transaction that updates the order, the "
                   "application inserts a row into `outbox_events` with type `OrderShipped` and a unique "
                   "`event_id`. Either both rows are saved or neither is. A relay (it can even be a CDC "
                   "connector that reads only the outbox table) publishes these events, and the email service "
                   "deduplicates by `event_id`.",
                   "Соблазнительно следить за таблицей `orders` и отправлять письмо, когда `status` становится "
                   "`SHIPPED`. Проблема: CDC знает, что строка изменилась, но не знает почему. Миграция, "
                   "переписывающая старые заказы, или скрипт починки дают то же самое изменение. Сервис писем "
                   "отправит второе письмо об отправке клиенту, чей заказ уехал в прошлом году.\n\n"
                   "Дедупликация тоже не спасает. Для базы это разные записи в разных позициях журнала. Не "
                   "хватает бизнес-факта со своим id.\n\n"
                   "Решение - transactional outbox. В той же транзакции, что обновляет заказ, приложение "
                   "вставляет в `outbox_events` строку с типом `OrderShipped` и уникальным `event_id`. Либо "
                   "сохраняются обе строки, либо ни одной. Relay (им может быть даже CDC-коннектор, читающий "
                   "только таблицу outbox) публикует эти события, а сервис писем дедуплицирует по `event_id`."),
             points=[
                 ("Rule: the contract with consumers is an explicit event, not a change to a column.",
                  "Правило: договор с потребителями - явное событие, а не изменение колонки."),
                 ("Side effects (email, charging a card) are not idempotent, so they need a stable event id.",
                  "Побочные эффекты (письмо, списание с карты) не идемпотентны, поэтому им нужен стабильный "
                  "id события."),
             ]),
        dict(title=("A simple test: is the target a derived copy?",
                    "Простой тест: цель - производная копия?"),
             text=("CDC fits when one system is the source of truth and another keeps a derived copy: you "
                   "could throw the copy away and rebuild it from the source. Ask three questions. Does the "
                   "source stay authoritative? Is some staleness fine? Can the target be rebuilt? Search "
                   "index, warehouse and database migration all answer yes.\n\n"
                   "Two other tempting uses are usually better done directly. Cache invalidation: the code "
                   "that changed the row already knows which key is stale, so delete it right there, or use a "
                   "short TTL. Background jobs, such as cleanup after an account is deleted or a reservation "
                   "that expires in 30 minutes: a `DELETE` row does not say which job to run, and once a "
                   "consumer needs retries and timers you have built a job system by accident. Enqueue a "
                   "durable job, or use a workflow engine such as Temporal.",
                   "CDC подходит, когда один сервис - источник истины, а другой хранит производную копию: "
                   "копию можно выбросить и перестроить из источника. Задайте три вопроса. Остаётся ли "
                   "источник главным? Допустимо ли небольшое отставание? Можно ли перестроить цель? Поисковый "
                   "индекс, склад и миграция базы отвечают на всё \"да\".\n\n"
                   "Два других соблазнительных применения обычно лучше делать напрямую. Сброс кэша: код, "
                   "изменивший строку, уже знает, какой ключ устарел, поэтому удаляйте его прямо там или "
                   "используйте короткий TTL. Фоновые задачи, например очистка после удаления аккаунта или "
                   "бронь, истекающая через 30 минут: строка `DELETE` не говорит, какую задачу запускать, а как "
                   "только потребителю нужны повторы и таймеры, вы случайно построили систему задач. Ставьте "
                   "в очередь надёжную задачу или используйте движок воркфлоу вроде Temporal."),
             points=[
                 ("CDC is great at \"make this copy match the source\" and poor at \"make something happen "
                  "next\".",
                  "CDC отлично делает \"привести копию в соответствие с источником\" и плохо делает \"запустить "
                  "следующее действие\"."),
             ]),
    ],
    hints=[
        ("What can go wrong if the app writes to Postgres and Elasticsearch one after the other?",
         "Что может пойти не так, если приложение пишет в Postgres и в Elasticsearch одно за другим?"),
        ("Postgres already keeps an ordered record of every change for crash recovery. Could another system "
         "read it?",
         "Postgres уже хранит упорядоченную запись каждого изменения для восстановления после сбоя. Может ли "
         "другая система её читать?"),
        ("A migration script rewrites old orders to status SHIPPED. What would the email service do?",
         "Скрипт миграции переписывает старые заказы в статус SHIPPED. Что сделает сервис писем?"),
        ("How can the application record the business event in the same transaction as the order update?",
         "Как приложению записать бизнес-событие в той же транзакции, что и обновление заказа?"),
    ],
    rubric=[
        ("Junior: knows that two systems must stay in sync, and sees that two separate writes can disagree.",
         "Начинающий: понимает, что две системы нужно держать согласованными, и видит, что две отдельные записи "
         "могут разойтись."),
        ("Mid-level: explains CDC as reading the database log, names the connector, Kafka and consumer chain, "
         "and compares it with polling.",
         "Middle: объясняет CDC как чтение журнала базы, называет цепочку коннектор, Kafka, потребитель и "
         "сравнивает с опросом."),
        ("Senior: at-least-once delivery with idempotent consumers, ordering by key, backfill without gaps, "
         "WAL growth risk, and the outbox for business events.",
         "Senior: доставка at least once с идемпотентными потребителями, порядок по ключу, заливка без "
         "пропусков, риск роста WAL и outbox для бизнес-событий."),
        ("Staff: gives a clear rule for when CDC fits (derived copies) and when not, and plans schema changes, "
         "monitoring and zero-downtime migration.",
         "Staff: даёт чёткое правило, когда CDC подходит (производные копии), а когда нет, и планирует "
         "изменения схемы, мониторинг и миграцию без простоя."),
    ],
    pitfalls=[
        ("When NOT to use it: as a generic trigger for \"what happens next\" (emails, charges, jobs). The row "
         "change does not tell you why it happened.",
         "Когда НЕ использовать: как универсальный триггер для \"что делать дальше\" (письма, списания, задачи). "
         "Изменение строки не говорит, почему оно произошло."),
        ("Treating a column value as a contract with other teams, so `status = SHIPPED` now secretly means "
         "\"send an email\".",
         "Считать значение колонки договором с другими командами, так что `status = SHIPPED` тайно означает "
         "\"отправь письмо\"."),
        ("Forgetting that delivery is at least once and writing consumers that break on duplicates.",
         "Забыть, что доставка at least once, и написать потребителей, ломающихся на дубликатах."),
        ("Ignoring a stuck connector: the replication slot keeps WAL on disk until the disk is full.",
         "Не замечать застрявший коннектор: replication slot держит WAL на диске, пока диск не кончится."),
    ],
    followups=[
        ("The `products` table gets a new column. How does the pipeline survive a schema change?",
         "В таблицу `products` добавили колонку. Как конвейер переживает изменение схемы?"),
        ("How would you rebuild the search index from scratch while CDC keeps running?",
         "Как перестроить поисковый индекс с нуля, пока CDC продолжает работать?"),
        ("What would you use instead of CDC to start a workflow when an order is paid?",
         "Что вы возьмёте вместо CDC, чтобы запустить воркфлоу, когда заказ оплачен?"),
    ],
    figures=[
        dict(svg=arch({"a": (0, 0, "Application"), "p": (1.3, 0, "Postgres\n(WAL log)", "db"),
                       "c": (2.6, 0, "Debezium\nconnector", "worker"), "k": (2.6, 1.2, "Kafka topic\n(key = row id)"),
                       "s": (1.3, 1.2, "Search indexer\n+ Elasticsearch"), "w": (1.3, 2.4, "Warehouse loader\n+ Snowflake")},
                      [("a", "p", "write"), ("p", "c", "reads WAL"), ("c", "k", "events"),
                       ("k", "s"), ("k", "w")], rh=74, bh=52),
             caption=("The CDC pipeline: the application writes only to Postgres. The connector turns the log "
                      "into events and each consumer builds its own copy.",
                      "Конвейер CDC: приложение пишет только в Postgres. Коннектор превращает журнал в события, "
                      "а каждый потребитель строит свою копию."),
             after=3),
        dict(svg=arch({"a": (0, 0.65, "Application"), "o": (1.25, 0.3, "orders", "db"),
                       "b": (1.25, 1, "outbox_events", "db"), "r": (2.5, 1, "Relay\n(publishes)", "worker"),
                       "e": (3.75, 1, "Email\nservice")},
                      [("a", "o"), ("a", "b"), ("b", "r"), ("r", "e")],
                      groups=[(1.25, 0, 1, 2, "one transaction")], cw=114, bw=92, rh=72),
             caption=("Transactional outbox: the order update and the OrderShipped event are saved together, "
                      "and the email service deduplicates by event_id.",
                      "Transactional outbox: обновление заказа и событие OrderShipped сохраняются вместе, а сервис "
                      "писем дедуплицирует по event_id."),
             after="d2"),
        dict(svg=_grid([("Use case", "CDC?", "Why"),
                        ("Search index (Elasticsearch)", "Yes", "derived copy, small lag is fine, rebuildable"),
                        ("Warehouse (Snowflake)", "Yes", "derived copy, no extra load on the database"),
                        ("Move to a new database", "Yes", "backfill + changes, no dual writes"),
                        ("Email when an order ships", "No", "needs a business event: use the outbox"),
                        ("Invalidate a cache entry", "Usually no", "the writer knows the key, or use a TTL"),
                        ("Delayed cleanup job", "No", "needs a job queue or a workflow engine")],
                       [190, 80, 290]),
             caption=("Where CDC fits and where it does not.",
                      "Где CDC подходит, а где нет."),
             after="d3"),
    ],
)
