"""Payment system (Hard). Shape follows s18_bitly.py."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Payment system", "Idempotency", "Event streaming", "Security"],
    title=("Design a Payment System", "Платёжная система"),
    statement=(
        "Design a payment system like Stripe. Online shops (we call them merchants) use it to take card payments "
        "from their customers without building payment infrastructure themselves. A merchant says \"charge this "
        "customer $24.99\". The customer types a card number. Our system talks to the card networks (Visa, "
        "Mastercard, banks) and tells the merchant whether the payment succeeded.\n\n"
        "Two things matter most: never lose or double-charge money, and never leak card data.",
        "Спроектируйте платёжную систему вроде Stripe. Интернет-магазины (будем называть их мерчантами) "
        "принимают через неё оплату картами, не строя платёжную инфраструктуру сами. Мерчант говорит "
        "\"спиши с этого клиента $24,99\". Клиент вводит номер карты. Наша система общается с платёжными "
        "сетями (Visa, Mastercard, банки) и сообщает мерчанту, прошёл ли платёж.\n\n"
        "Важнее всего две вещи: никогда не терять деньги и не списывать дважды, а также не допускать "
        "утечки данных карт.",
    ),
    examples="""\
Scale / Масштаб:
  10,000 transactions per second at peak / 10 000 транзакций в секунду в пике
  bursty traffic (holiday sales) / всплески трафика (праздничные распродажи)
  no transaction may be lost, ever / ни одна транзакция не должна потеряться
  card networks are slow and unreliable / платёжные сети медленные и ненадёжные""",
    clarify=[
        ("Which payment methods? Credit and debit cards only. Wallets, bank transfers, subscriptions, refunds "
         "and payouts are out of scope.",
         "Какие способы оплаты? Только кредитные и дебетовые карты. Кошельки, банковские переводы, подписки, "
         "возвраты и выплаты - за рамками."),
        ("How do merchants learn the result? They can ask for the status. Webhooks (we call the merchant's URL) "
         "are a nice extra if time permits.",
         "Как мерчант узнаёт результат? Он может запросить статус. Webhooks (мы сами вызываем адрес мерчанта) - "
         "приятное дополнение, если хватит времени."),
        ("What is the biggest risk? Double-charging a customer, or losing a record of a payment. Both are "
         "financial and legal disasters.",
         "Какой главный риск? Списать с клиента дважды или потерять запись о платеже. Оба случая - "
         "финансовая и юридическая катастрофа."),
        ("What is the peak load? About 10,000 transactions per second.",
         "Какая пиковая нагрузка? Около 10 000 транзакций в секунду."),
    ],
    requirements=dict(
        functional=[
            ("Merchants can start a payment request (charge a customer a given amount).",
             "Мерчант может создать запрос на платёж (списать с клиента заданную сумму)."),
            ("Customers can pay with a credit or debit card.",
             "Клиент может оплатить кредитной или дебетовой картой."),
            ("Merchants can see the status of a payment: pending, succeeded, failed.",
             "Мерчант видит статус платежа: в обработке, успешно, неуспешно."),
        ],
        nonfunctional=[
            ("Highly secure: only real merchants can charge, and card numbers are never exposed.",
             "Высокая безопасность: списывать могут только настоящие мерчанты, а номера карт нигде не "
             "раскрываются."),
            ("Durable and auditable: no transaction data is lost, and history can be proven later.",
             "Долговечность и аудит: данные транзакций не теряются, историю можно доказать позже."),
            ("Financial integrity even though card networks are asynchronous and may time out.",
             "Финансовая целостность, несмотря на то что платёжные сети асинхронны и могут не ответить."),
            ("Scale to 10K+ TPS with bursts.",
             "Масштаб: 10 тыс.+ TPS со всплесками."),
        ],
        estimates=[
            ("Peak: about 10,000 transactions per second (TPS). Each one writes to the database and to the event "
             "log, so expect about 10K writes per second to each.",
             "Пик: около 10 000 транзакций в секунду (TPS). Каждая пишет в базу и в журнал событий, поэтому "
             "ждём около 10 тыс. записей в секунду в каждое."),
            ("Data growth: a row is about 500 bytes. 10,000 x 500 B = 5 MB per second, x 100,000 seconds is about "
             "500 GB per day, about 180 TB per year.",
             "Рост данных: строка около 500 байт. 10 000 x 500 Б = 5 МБ в секунду, x 100 000 секунд - около "
             "500 ГБ в сутки, около 180 ТБ в год."),
            ("Kafka: one partition handles about 5-10K messages per second, so 10K TPS needs several partitions "
             "plus headroom, for example 10-20.",
             "Kafka: одна партиция тянет около 5-10 тыс. сообщений в секунду, поэтому для 10 тыс. TPS нужно "
             "несколько партиций с запасом, например 10-20."),
        ],
    ),
    api=dict(
        text=("Creating the payment and paying are separate steps. The merchant first creates a PaymentIntent, "
              "which is the record of \"I want to collect $24.99\". Then the card is attached to it. Every "
              "request carries an idempotency key (a unique id chosen by the merchant): if the same request is "
              "sent twice, we do the work only once. In real life the card number never goes to the merchant "
              "server (see the security deep dive).",
              "Создание платежа и оплата - отдельные шаги. Сначала мерчант создаёт PaymentIntent, то есть запись "
              "\"я хочу получить $24,99\". Затем к нему привязывается карта. Каждый запрос несёт ключ "
              "идемпотентности (уникальный id, который выбирает мерчант): если один и тот же запрос пришёл "
              "дважды, мы выполним работу только один раз. В реальности номер карты никогда не идёт на сервер "
              "мерчанта (см. раздел про безопасность)."),
        code="""\
POST /payment-intents                          // header: Idempotency-Key
{ "amountInCents": 2499, "currency": "usd", "description": "Order #1234" }
-> { "paymentIntentId": "pi_123" }

POST /payment-intents/{id}/transactions        // header: Idempotency-Key
{ "type": "charge", "card": <encrypted token> }

GET  /payment-intents/{id}
-> { "status": "created|processing|succeeded|failed|pending_verification" }

POST {merchant_webhook_url}                    // optional, we call them
{ "type": "payment.succeeded", "data": { "paymentId": "pi_123", ... } }""",
    ),
    data_model=dict(
        text=("A PaymentIntent is one payment goal. A Transaction is one money movement for it. One intent can "
              "have many transactions: a failed attempt and a retry, or later a refund (a new row with a "
              "negative amount). Amounts are integers in cents, never floating point. `attempts` records every "
              "call to a card network before we make it.",
              "PaymentIntent - это одна цель платежа. Transaction - одно движение денег по ней. У одного intent "
              "может быть много транзакций: неудачная попытка и повтор, а позже возврат (новая строка с "
              "отрицательной суммой). Суммы - целые числа в центах, никогда не дробные. `attempts` фиксирует "
              "каждое обращение к платёжной сети до того, как мы его сделаем."),
        code="""\
merchants       (id, name, api_key, secret_key_hash, webhook_url)
payment_intents (id, merchant_id, amount_cents, currency, status, created_at)
transactions    (id, payment_intent_id, type, amount_cents, status, created_at)
attempts        (id, transaction_id, network, network_ref, status, created_at)
idempotency     (merchant_id, key, payment_intent_id)   -- UNIQUE (merchant_id, key)""",
    ),
    solutions=[
        dict(name=("Weak: update a row, call the network, timeout means failed",
                   "Слабо: обновить строку, позвать сеть, таймаут - значит неудача"),
             text=("A Payment Service receives the card, calls the card network and waits up to 30 seconds. If it "
                   "gets an answer, it overwrites `status` in one row. If it times out, it marks the payment "
                   "`failed`. The merchant's server passes the card number through.\n\n"
                   "It is simple, and dangerous.",
                   "Payment Service получает карту, обращается к платёжной сети и ждёт до 30 секунд. Если "
                   "ответ пришёл, он перезаписывает `status` в одной строке. Если таймаут - помечает платёж как "
                   "`failed`. Номер карты проходит через сервер мерчанта.\n\n"
                   "Просто, но опасно."),
             points=[
                 ("A timeout is not a failure. The bank may have charged the customer, but the answer got lost. "
                  "We mark \"failed\", the customer tries again, and pays twice.",
                  "Таймаут - это не неудача. Банк мог списать деньги, а ответ потерялся. Мы пишем \"failed\", "
                  "клиент пробует снова и платит дважды."),
                 ("Overwriting `status` destroys history. We cannot prove what happened when a customer "
                  "disputes a charge.",
                  "Перезапись `status` уничтожает историю. Мы не сможем доказать, что произошло, когда клиент "
                  "оспорит списание."),
                 ("Card numbers on merchant servers make every merchant a target.",
                  "Номера карт на серверах мерчантов делают целью каждого мерчанта."),
             ]),
        dict(name=("Good: PaymentIntent, idempotency, audit log, verify unknowns",
                   "Хорошо: PaymentIntent, идемпотентность, журнал аудита, проверка неизвестных исходов"),
             text=("Model the payment as a state machine: `created`, `processing`, `succeeded`, `failed` and a "
                   "new `pending_verification` for timeouts. Add the idempotency table with a UNIQUE "
                   "constraint, so a repeated request returns the existing payment instead of a new charge.\n\n"
                   "Every status change also inserts a row into an append-only `audit_log` in the same "
                   "transaction. On a timeout we do not guess. A background job asks the network what "
                   "happened, using the reference id we saved.",
                   "Моделируем платёж как конечный автомат: `created`, `processing`, `succeeded`, `failed` и "
                   "новый `pending_verification` для таймаутов. Добавляем таблицу идемпотентности с ограничением "
                   "UNIQUE, чтобы повторный запрос возвращал существующий платёж, а не создавал новое "
                   "списание.\n\n"
                   "Каждая смена статуса ещё и вставляет строку в журнал `audit_log`, куда только добавляют, "
                   "в той же транзакции. При таймауте мы не гадаем. Фоновая задача спрашивает у сети, что "
                   "случилось, по сохранённому номеру операции."),
             points=[
                 ("Better, but the app must remember to write both the row and the audit entry. One bug and "
                  "the audit trail has a hole.",
                  "Лучше, но приложение должно не забыть записать и строку, и запись аудита. Одна ошибка - и в "
                  "аудите дыра."),
                 ("The hot database also stores years of audit history, and reconciliation is manual work.",
                  "Горячая база хранит ещё и годы аудита, а сверка выполняется руками."),
             ]),
        dict(name=("Strong: encrypted card data, CDC event stream, reconciliation",
                   "Сильно: шифрование карт, поток событий через CDC, автоматическая сверка"),
             text=("Card data is entered in an iframe of ours and encrypted in the browser, so merchants never "
                   "see it. The operational database holds only current state. Change Data Capture (CDC) reads "
                   "the database's write-ahead log and publishes every committed change to Kafka, an immutable "
                   "event stream. Audit, reconciliation and webhooks are separate consumers of that stream.\n\n"
                   "Before calling a card network we write an attempt record. A reconciliation service reads "
                   "timeouts from the stream, asks the network, and fixes the status. The database is sharded "
                   "and old data moves to cold storage.",
                   "Данные карты вводятся во фрейме с нашего домена и шифруются прямо в браузере, поэтому "
                   "мерчанты их не видят. Рабочая база хранит только текущее состояние. Change Data Capture "
                   "(CDC) читает журнал предзаписи базы и публикует каждое зафиксированное изменение в Kafka - "
                   "неизменяемый поток событий. Аудит, сверка и webhooks - отдельные потребители этого "
                   "потока.\n\n"
                   "Перед обращением к платёжной сети мы записываем попытку. Сервис сверки читает таймауты из "
                   "потока, спрашивает сеть и исправляет статус. База шардирована, а старые данные уходят в "
                   "холодное хранилище."),
             points=[
                 ("CDC works at database level, so no application bug can skip an audit event.",
                  "CDC работает на уровне базы, поэтому ни одна ошибка приложения не пропустит событие аудита."),
                 ("CDC itself can fail. Run several independent CDC instances and compare them.",
                  "Сам CDC может отказать. Запускайте несколько независимых экземпляров и сравнивайте их."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we keep the system secure?", "Как обеспечить безопасность?"),
             text=("Two questions: is this really the merchant, and is card data protected?\n\n"
                   "Merchant identity. A plain static API key can leak from code or be replayed forever. Better: "
                   "request signing. The merchant has a public key id and a private secret. For each request it "
                   "computes an HMAC (a hash of the request mixed with the secret, so only someone with the "
                   "secret can produce it) over the method, path, body, a timestamp and a nonce (a one-time "
                   "random value). We recompute it, check the timestamp is recent (5-15 minutes) and check the "
                   "nonce was not used before. A replayed or edited request fails.\n\n"
                   "Card data. Worst: the card goes through the merchant server (PCI rules, big liability). "
                   "Better: our JavaScript SDK shows an iframe loaded from our domain, so the card goes straight "
                   "to us and the merchant page cannot read it. Best: the SDK also encrypts the card in the "
                   "browser with our public key. Only our servers hold the private key (in hardware security "
                   "modules). Even a compromised merchant page sees only ciphertext.",
                   "Два вопроса: действительно ли это мерчант и защищены ли данные карты?\n\n"
                   "Личность мерчанта. Обычный статический API-ключ может утечь из кода или быть использован "
                   "повторно навсегда. Лучше - подпись запросов. У мерчанта есть публичный id ключа и "
                   "приватный секрет. Для каждого запроса он считает HMAC (хеш запроса, смешанный с секретом, "
                   "так что получить его может только владелец секрета) от метода, пути, тела, времени и nonce "
                   "(одноразового случайного значения). Мы пересчитываем его, проверяем, что время свежее "
                   "(5-15 минут), и что nonce раньше не использовался. Повторённый или изменённый запрос не "
                   "пройдёт.\n\n"
                   "Данные карты. Хуже всего: карта идёт через сервер мерчанта (требования PCI, большая "
                   "ответственность). Лучше: наш JavaScript SDK показывает iframe с нашего домена, карта идёт "
                   "прямо к нам, и страница мерчанта не может её прочитать. Лучше всего: SDK ещё и шифрует "
                   "карту в браузере нашим публичным ключом. Приватный ключ есть только у наших серверов (в "
                   "аппаратных модулях безопасности). Даже взломанная страница мерчанта увидит лишь шифртекст."),
             points=[
                 ("Layers: if one protection fails (iframe, HTTPS), the others still hold.",
                  "Слои: если одна защита отказала (iframe, HTTPS), остальные работают."),
             ]),
        dict(title=("How do we never lose data and keep an audit trail?",
                    "Как не терять данные и вести аудит?"),
             text=("Updating a status in place loses the past. We must keep every step, because six months later "
                   "a customer may dispute a charge and we must show exactly what happened.\n\n"
                   "An audit table written by the application can be forgotten by a buggy code path and also "
                   "bloats the hot database. The robust answer is CDC. Postgres writes every committed change "
                   "to its write-ahead log first. CDC reads that log and publishes events with `before` and "
                   "`after` to Kafka, keyed by `payment_intent_id`. Kafka is replicated 3 times, keeps events "
                   "for weeks, and archives them to object storage (like S3) forever.\n\n"
                   "Result: the operational database stays small and fast, and the audit service, analytics, "
                   "reconciliation and webhooks each read the same stream without slowing the merchants' API.",
                   "Обновление статуса на месте теряет прошлое. Нужно хранить каждый шаг: через полгода клиент "
                   "может оспорить списание, и мы должны показать, что именно произошло.\n\n"
                   "Таблицу аудита, которую пишет приложение, может забыть заполнить кривая ветка кода, к тому "
                   "же она раздувает горячую базу. Надёжный ответ - CDC. Postgres сначала записывает каждое "
                   "зафиксированное изменение в журнал предзаписи. CDC читает этот журнал и публикует в Kafka "
                   "события с `before` и `after`, ключ - `payment_intent_id`. Kafka реплицируется в 3 копиях, "
                   "хранит события недели и архивирует их в объектное хранилище (например, S3) навсегда.\n\n"
                   "Итог: рабочая база остаётся маленькой и быстрой, а сервис аудита, аналитика, сверка и "
                   "webhooks читают один и тот же поток, не замедляя API мерчантов."),
             points=[
                 ("Idea behind it: the log of events is the truth, the table is just the latest view of it.",
                  "Идея: журнал событий - это правда, а таблица - лишь его последний срез."),
             ]),
        dict(title=("How do we stay correct when the card network is slow or silent?",
                    "Как оставаться корректными, когда платёжная сеть медлит или молчит?"),
             text=("Example: we send a $200 charge. The bank approves, but the reply is lost. After 30 seconds "
                   "we time out. If we mark \"failed\", the customer retries and pays $400. A timeout means "
                   "\"unknown\", not \"failed\".\n\n"
                   "Idempotency is the first guard. The merchant sends an idempotency key. A UNIQUE constraint "
                   "on `(merchant_id, key)` means that the same request returns the same payment, not a second "
                   "charge. This makes retries safe.\n\n"
                   "The second guard is to record our intent first. Step 1: insert an `attempt` row (network, "
                   "reference id, `pending`). This also produces a CDC event. Step 2: call the network. Step 3: "
                   "mark the attempt `succeeded`, `failed` or `timeout`. A reconciliation service consumes "
                   "`timeout` events, asks the network about our reference id, and also reads the networks' "
                   "daily settlement files, which list every real transaction. Authoritative data, not "
                   "guesses, decides the final status.",
                   "Пример: отправляем списание $200. Банк одобряет, но ответ теряется. Через 30 секунд у нас "
                   "таймаут. Если написать \"failed\", клиент повторит и заплатит $400. Таймаут означает "
                   "\"неизвестно\", а не \"неудача\".\n\n"
                   "Первая защита - идемпотентность. Мерчант присылает ключ идемпотентности. Ограничение UNIQUE "
                   "по `(merchant_id, key)` значит, что тот же запрос вернёт тот же платёж, а не второе "
                   "списание. Благодаря этому повторы безопасны.\n\n"
                   "Вторая защита - сначала записать намерение. Шаг 1: вставляем строку `attempt` (сеть, номер "
                   "операции, `pending`). Это тоже даёт событие CDC. Шаг 2: обращаемся к сети. Шаг 3: помечаем "
                   "попытку `succeeded`, `failed` или `timeout`. Сервис сверки читает события `timeout`, "
                   "спрашивает сеть по нашему номеру операции, а ещё читает ежедневные файлы расчётов сетей, "
                   "где перечислены все реальные транзакции. Итоговый статус определяют достоверные данные, а "
                   "не догадки."),
             points=[
                 ("A missing \"completed\" event usually means the network timed out before our database "
                  "write, not that event emission failed.",
                  "Отсутствие события \"completed\" обычно значит, что сеть не ответила до записи в нашу базу, "
                  "а не что событие не отправилось."),
             ]),
        dict(title=("How do we scale to 10K TPS and 180 TB a year?",
                    "Как масштабироваться до 10 тыс. TPS и 180 ТБ в год?"),
             text=("Services are stateless, so add servers behind load balancers.\n\n"
                   "Kafka: partition by `payment_intent_id`, so all events of one payment stay in order while "
                   "different payments run in parallel. 10K TPS needs more than one partition (each takes about "
                   "5-10K per second), so use 10-20 with replication factor 3. Scale consumers with consumer "
                   "groups.\n\n"
                   "Database: 10K writes per second is the edge of one tuned Postgres, so shard by "
                   "`payment_intent_id`. At 180 TB per year, move transactions older than 3-6 months to cold "
                   "storage and keep them queryable for audits. Add read replicas and a cache for status "
                   "checks.",
                   "Сервисы без состояния, поэтому добавляем серверы за балансировщиками.\n\n"
                   "Kafka: разбиваем по `payment_intent_id`, тогда все события одного платежа идут по порядку, "
                   "а разные платежи обрабатываются параллельно. Для 10 тыс. TPS нужно больше одной партиции "
                   "(каждая тянет около 5-10 тыс. в секунду), поэтому берём 10-20 с фактором репликации 3. "
                   "Потребителей масштабируем группами потребителей.\n\n"
                   "База: 10 тыс. записей в секунду - предел одного настроенного Postgres, поэтому шардируем по "
                   "`payment_intent_id`. При 180 ТБ в год переносим транзакции старше 3-6 месяцев в холодное "
                   "хранилище, оставляя их доступными для аудита. Добавляем реплики для чтения и кэш для "
                   "проверки статуса."),
             points=[
                 ("Bonus: webhooks are one more consumer of the event stream, with retries and exponential "
                  "backoff (wait 5 s, 25 s, 125 s, ...).",
                  "Бонус: webhooks - ещё один потребитель потока событий с повторами и экспоненциальной "
                  "задержкой (ждём 5 с, 25 с, 125 с, ...)."),
             ]),
    ],
    hints=[
        ("A call to the bank times out. What do you know about the payment? What do you write in the database?",
         "Запрос к банку завершился таймаутом. Что вы знаете о платеже? Что запишете в базу?"),
        ("The merchant's server crashes after sending the request and sends it again. How do you avoid charging "
         "twice?",
         "Сервер мерчанта упал после отправки запроса и отправил его снова. Как не списать дважды?"),
        ("In six months a customer disputes a charge. What data do you need, and does your table still have it?",
         "Через полгода клиент оспаривает списание. Какие данные вам нужны и сохранились ли они в таблице?"),
        ("Why must a card number never reach the merchant's server, and who can still read it in your design?",
         "Почему номер карты не должен попадать на сервер мерчанта и кто всё ещё может его прочитать в вашем "
         "дизайне?"),
    ],
    rubric=[
        ("Junior: three endpoints, PaymentIntent with statuses, and the idea that cards need protection.",
         "Начинающий: три запроса, PaymentIntent со статусами и понимание, что карты нужно защищать."),
        ("Mid-level: idempotency keys, a UNIQUE constraint, card data not touching merchant servers, a "
         "pending state for timeouts.",
         "Middle: ключи идемпотентности, ограничение UNIQUE, данные карт не касаются серверов мерчанта, "
         "состояние ожидания для таймаутов."),
        ("Senior: iframe plus encryption, request signing, CDC to Kafka for audit, attempt records and "
         "reconciliation, and scale numbers (180 TB per year, partitions).",
         "Senior: iframe плюс шифрование, подпись запросов, CDC в Kafka для аудита, записи попыток и сверка, "
         "а также цифры масштаба (180 ТБ в год, партиции)."),
        ("Staff: questions whether event sourcing is needed at all, plans fallback routes for network outages, "
         "a double-entry ledger, and reconciliation that guarantees eventual agreement.",
         "Staff: ставит под вопрос, нужен ли event sourcing вообще, продумывает запасные маршруты при отказе "
         "сетей, книгу двойной записи и сверку, гарантирующую итоговое согласие."),
    ],
    pitfalls=[
        ("Treating a network timeout as a failed payment.",
         "Считать таймаут сети неудачным платежом."),
        ("Overwriting statuses with no history, or relying on app code to remember audit writes.",
         "Перезаписывать статусы без истории или полагаться на то, что приложение не забудет записать аудит."),
        ("Storing money as floating-point numbers instead of integer cents.",
         "Хранить деньги дробными числами вместо целых центов."),
        ("Sending raw card numbers through the merchant's backend.",
         "Пропускать сырые номера карт через бэкенд мерчанта."),
    ],
    followups=[
        ("How would you add refunds and make the books balance (a double-entry ledger)?",
         "Как добавить возвраты и сделать так, чтобы учёт сходился (книга двойной записи)?"),
        ("How would you design the webhook system on its own: retries, ordering, a slow merchant?",
         "Как бы вы спроектировали отдельно систему webhooks: повторы, порядок, медленный мерчант?"),
        ("What do you do when a card network is fully down?",
         "Что делать, когда платёжная сеть полностью недоступна?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Customer", "client"), "m": (1.3, 0, "Merchant\nserver"), "p": (2.6, 0, "Payment\nservice"),
                       "d": (2.6, 1.3, "Database", "db"), "n": (3.9, 0, "Card network", "ext")},
                      [("c", "m", "card number"), ("m", "p", "card number"), ("p", "d", "UPDATE status", "both"),
                       ("p", "n", "wait 30 s", "both")], cw=130),
             caption=("The weak design: the card number crosses the merchant server, the status is overwritten, "
                      "and a timeout is treated as failure.",
                      "Слабый вариант: номер карты проходит через сервер мерчанта, статус перезаписывается, а "
                      "таймаут считается неудачей."),
             after=1),
        dict(svg=arch({"cr": (0, 0.8, "created", "cache"), "pr": (1.4, 0.8, "processing", "cache"),
                       "ok": (2.9, 0, "succeeded", "cache"), "pv": (2.9, 0.8, "pending_\nverification", "cache"),
                       "no": (2.9, 1.6, "failed", "cache")},
                      [("cr", "pr", "card sent"), ("pr", "ok", "approved"), ("pr", "no", "declined"),
                       ("pr", "pv", "timeout", "dash"), ("pv", "ok", "net: ok", "dash"),
                       ("pv", "no", "net: no", "dash")], cw=125),
             caption=("The PaymentIntent state machine. A timeout leads to pending_verification, not to failed.",
                      "Автомат состояний PaymentIntent. Таймаут ведёт в pending_verification, а не в failed."),
             after=2),
        dict(svg=arch({"b": (0, 0, "Customer\nbrowser", "client"), "i": (1.4, 0, "Our iframe\n(encrypts card)"),
                       "m": (0, 1.3, "Merchant page", "ext"), "o": (2.9, 0, "Our servers\n(key in HSM)", "worker"),
                       "t": (1.4, 1.3, "Merchant\nserver")},
                      [("b", "i", "types card"), ("i", "o", "ciphertext"), ("o", "t", "token", "dash"),
                       ("m", "t", "order id")], cw=130),
             caption=("The card goes from the iframe to us as ciphertext. The merchant only ever sees a token.",
                      "Карта идёт из iframe к нам шифртекстом. Мерчант видит только токен."),
             after="d1"),
        dict(svg=arch({"a": (0, 1, "Payment\nservices", "worker"), "d": (1.4, 1, "Main DB", "db"),
                       "c": (2.8, 1, "CDC", "box"), "k": (4.2, 1, "Kafka\n(by intent id)", "cache"),
                       "u": (5.6, 0, "Audit", "box"), "r": (5.6, 1, "Reconcile", "box"),
                       "w": (5.6, 2, "Webhooks", "box"), "n": (0, 2.2, "Card network", "ext")},
                      [("a", "d", "write"), ("d", "c", "WAL"), ("c", "k"), ("k", "u"), ("k", "r"), ("k", "w"),
                       ("a", "n", "call", "both")], cw=105, bw=92),
             caption=("Strong design: CDC turns every database change into an event in Kafka. Audit, "
                      "reconciliation and webhooks read the same stream.",
                      "Сильное решение: CDC превращает каждое изменение базы в событие Kafka. Аудит, сверка и "
                      "webhooks читают один поток."),
             after=3),
        dict(svg=sequence(["Merchant", "Payment svc", "Database", "Card network"],
                          [(0, 1, "pay (key K)"), (1, 2, "insert attempt: pending"), (1, 3, "charge $200"),
                           (3, 1, "timeout (no answer)", "dash"), (1, 2, "attempt = timeout"),
                           (0, 1, "retry (key K)"), (1, 0, "same payment", "dash"),
                           (1, 3, "reconcile: status of ref?"), (3, 1, "approved", "dash")], cw=135),
             caption=("A timeout does not mean failed. The retry with the same key is safe, and reconciliation "
                      "asks the network what really happened.",
                      "Таймаут не значит неудачу. Повтор с тем же ключом безопасен, а сверка спрашивает сеть, "
                      "что произошло на самом деле."),
             after="d3"),
    ],
)
