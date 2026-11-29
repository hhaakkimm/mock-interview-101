"""Key technologies: DynamoDB, framed as the message store of a chat app."""
from figs import *
from sdfigs import *


def _parts(parts, colw=(54, 74, 52), rh=22, gap=14):
    """Partitions side by side. parts = [(title, [(pk, sk, val), ...])]; rows are already in sort-key order."""
    bw = sum(colw) + 12
    h = 26 + 22 + max(len(p[1]) for p in parts) * rh + 14
    W = len(parts) * bw + (len(parts) - 1) * gap + 4
    out = []
    for i, (title, rows) in enumerate(parts):
        x = 2 + i * (bw + gap)
        out.append(rect(x, 26, bw, h - 26, "w"))
        out.append(rect(x, 26, bw, 22, "g"))
        out.append(text(x + bw / 2, 37, title, 11, bold=True))
        for r, row in enumerate(rows):
            y = 48 + r * rh
            cx = x + 6
            for c, s in enumerate(row):
                out.append(text(cx + colw[c] / 2, y + rh / 2, s, 11, mono=True))
                cx += colw[c]
            if r:
                out.append(line(x, y, x + bw, y, sw=0.6, color="#999"))
        out.append(line(x + bw / 2, 4, x + bw / 2, 24, arrow=True))
        out.append(text(x + bw / 2 + 8, 12, "hash(chat_id)", 10, anchor="start"))
    return svg(W, h, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["DynamoDB", "Partition key", "Secondary indexes", "Hot partitions"],
    title=("DynamoDB", "DynamoDB"),
    statement=(
        "You build the message store of a chat app called Pigeon. About 10 million people use it every day and each "
        "sends about 30 messages, so the app gets 300 million new messages a day. Opening a chat must show the last "
        "50 messages in under 10 ms. The team does not want to run database servers or shard by hand, and a colleague "
        "says: \"Use DynamoDB.\"\n\n"
        "Explain how you would model the messages table, how you read it, what happens when one chat becomes "
        "extremely popular, and when you would not choose DynamoDB.",
        "Вы делаете хранилище сообщений для чат-приложения Pigeon. Им пользуются около 10 миллионов человек в день, "
        "каждый отправляет примерно 30 сообщений, то есть приложение получает 300 миллионов новых сообщений в день. "
        "Открывая чат, пользователь должен увидеть последние 50 сообщений быстрее чем за 10 мс. Команда не хочет "
        "сама администрировать серверы базы и шардировать вручную, а коллега говорит: \"Берите DynamoDB\".\n\n"
        "Объясните, как вы спроектируете таблицу сообщений, как будете из неё читать, что случится, когда один чат "
        "станет очень популярным, и когда вы бы DynamoDB не выбрали.",
    ),
    examples="""\
Scale / Масштаб:
  10M daily users x 30 messages = 300M writes/day / 10 млн пользователей x 30 сообщений = 300 млн записей в день
  peak ~17,500 writes/s, message ~1 KB / пик ~17 500 записей/с, сообщение ~1 КБ
  open chat: last 50 messages, < 10 ms / открыть чат: последние 50 сообщений, < 10 мс
  keep 90 days, then delete / хранить 90 дней, потом удалять""",
    clarify=[
        ("Which reads do we need? Two: the last 50 messages of a chat (plus older pages when the user scrolls), and, "
         "rarely, \"all messages sent by one user\".",
         "Какие чтения нужны? Два: последние 50 сообщений чата (и более старые страницы при прокрутке) и, редко, "
         "\"все сообщения одного пользователя\"."),
        ("Do we search inside message text? No, that is out of scope. A separate search system can be added later.",
         "Ищем ли мы по тексту сообщений? Нет, это за рамками. Отдельную систему поиска можно добавить позже."),
        ("Must a user see their own message at once? Yes. Other people may see it a second later.",
         "Должен ли пользователь сразу видеть своё сообщение? Да. Остальные могут увидеть его на секунду позже."),
        ("How long do we keep messages? 90 days, and old ones should disappear without a cleanup job. Are all chats "
         "equally busy? No, a few huge public channels are far busier than the rest.",
         "Как долго храним сообщения? 90 дней, старые должны исчезать без отдельной задачи очистки. Все ли чаты "
         "одинаково активны? Нет, несколько огромных публичных каналов намного активнее остальных."),
    ],
    requirements=dict(
        functional=[
            ("Send a message to a chat.", "Отправить сообщение в чат."),
            ("Read the last 50 messages of a chat and page back to older ones.",
             "Прочитать последние 50 сообщений чата и листать назад к старым."),
            ("List the messages sent by one user (rare).",
             "Показать сообщения одного пользователя (редко)."),
        ],
        nonfunctional=[
            ("Reading a chat page takes less than 10 ms.", "Чтение страницы чата занимает меньше 10 мс."),
            ("Writes scale out without manual sharding. A saved message is never lost.",
             "Запись масштабируется без ручного шардирования. Сохранённое сообщение не теряется."),
            ("The sender sees their message at once. Others may be slightly late.",
             "Отправитель видит своё сообщение сразу. Остальные могут увидеть его с небольшой задержкой."),
            ("Messages are deleted automatically after 90 days.",
             "Сообщения удаляются автоматически через 90 дней."),
        ],
        estimates=[
            ("Writes: 300M per day is about 3,500 per second on average. Peaks are about 5 times higher, so plan for "
             "roughly 17,500 per second.",
             "Запись: 300 млн в день - это в среднем около 3 500 в секунду. Пики примерно в 5 раз выше, поэтому "
             "закладываем порядка 17 500 в секунду."),
            ("Capacity units: DynamoDB bills a write in 1 KB steps (1 write unit, WCU) and a strongly consistent read "
             "in 4 KB steps (1 read unit, RCU). One 1 KB message costs 1 WCU, so we need about 17,500 WCU. One "
             "partition gives at most 1,000 WCU, so we need at least 18 partitions.",
             "Единицы ёмкости: DynamoDB считает запись шагами по 1 КБ (1 единица записи, WCU), а чтение с сильной "
             "согласованностью шагами по 4 КБ (1 единица чтения, RCU). Одно сообщение в 1 КБ стоит 1 WCU, значит "
             "нужно около 17 500 WCU. Одна партиция даёт не больше 1 000 WCU, поэтому партиций нужно не меньше 18."),
            ("Storage: 300M x 1 KB = 300 GB per day, times 90 days is about 27 TB. That is too big for one "
             "ordinary database server.",
             "Хранилище: 300 млн x 1 КБ = 300 ГБ в день, за 90 дней около 27 ТБ. Для одного обычного сервера базы "
             "это много."),
            ("One chat page: 50 messages x 1 KB = 50 KB, about 13 RCU for a strongly consistent read and about 7 for "
             "an eventually consistent one.",
             "Одна страница чата: 50 сообщений x 1 КБ = 50 КБ, около 13 RCU при сильно согласованном чтении и около "
             "7 при чтении с eventual-согласованностью."),
        ],
    ),
    api=dict(
        text=("DynamoDB has no SQL by default. You call it through an SDK with a few operations. Sending is "
              "`PutItem`, reading a page is `Query`.",
              "В DynamoDB по умолчанию нет SQL. Вы обращаетесь к ней через SDK с несколькими операциями. Отправка - "
              "это `PutItem`, чтение страницы - `Query`."),
        code="""\
PutItem  table=messages
{ chat_id: "c42", message_id: "01J9Z3K8...", user_id: "u7", text: "hi", ttl: 1767225600 }

Query    table=messages                      -- one page of a chat
  KeyConditionExpression: chat_id = "c42"
  ScanIndexForward: false                    -- newest first
  Limit: 50
  ExclusiveStartKey: <LastEvaluatedKey>      -- ask for the next (older) page
  ConsistentRead: true                       -- optional, costs 2x""",
    ),
    data_model=dict(
        text=("One table. The partition key says where an item lives, the sort key orders the items inside that "
              "place. One extra index answers the rare per-user question.",
              "Одна таблица. Ключ партиции определяет, где лежит запись, ключ сортировки упорядочивает записи внутри "
              "этого места. Один дополнительный индекс отвечает на редкий вопрос по пользователю."),
        code="""\
messages
  chat_id      PARTITION KEY       -- all messages of a chat live together
  message_id   SORT KEY            -- ULID: unique and sorted by time
  user_id, text, created_at
  ttl          -- unix time, DynamoDB deletes the item after it (free)

GSI by_user
  user_id      PARTITION KEY
  message_id   SORT KEY            -- "all messages of u7", newest first""",
    ),
    solutions=[
        dict(name=("Weak: one PostgreSQL server", "Слабо: один сервер PostgreSQL"),
             text=("Put everything into a `messages` table in one PostgreSQL server with an index on "
                   "`(chat_id, created_at)`. Reading a chat page is a fast indexed query and the schema is familiar.\n\n"
                   "This is the right answer for a small app. For Pigeon it is the wrong tool: the numbers are too "
                   "big for one machine.",
                   "Кладём всё в таблицу `messages` на одном сервере PostgreSQL с индексом по "
                   "`(chat_id, created_at)`. Чтение страницы чата - быстрый запрос по индексу, схема привычная.\n\n"
                   "Для маленького приложения это правильный ответ. Для Pigeon это не тот инструмент: цифры слишком "
                   "велики для одной машины."),
             points=[
                 ("17,500 writes per second and 27 TB of data do not fit on one server. A single server is also a "
                  "single point of failure.",
                  "17 500 записей в секунду и 27 ТБ данных не помещаются на один сервер. К тому же один сервер - "
                  "единая точка отказа."),
                 ("To grow you must shard by hand: choose a shard key, move data, rebalance, replicate. This is "
                  "exactly the work the team wanted to avoid.",
                  "Чтобы расти, придётся шардировать вручную: выбрать ключ шардирования, переносить данные, "
                  "перебалансировать, реплицировать. Именно этой работы команда и хотела избежать."),
             ]),
        dict(name=("Good: DynamoDB, but with a random `message_id` as the key",
                   "Хорошо: DynamoDB, но с ключом `message_id` из случайных значений"),
             text=("Move to DynamoDB and use the obvious key: a random message id (UUID) as the partition key. "
                   "Writes spread evenly over all partitions, so scaling writes is solved.\n\n"
                   "Now the main read breaks. \"Last 50 messages of chat c42\" has no key to look up, because the "
                   "messages of one chat are scattered over every partition. You have two options: a `Scan` "
                   "(read the whole 27 TB table and filter) or a global secondary index (GSI) on `chat_id`.",
                   "Переезжаем на DynamoDB и берём очевидный ключ: случайный id сообщения (UUID) как ключ партиции. "
                   "Записи равномерно расходятся по всем партициям, то есть масштабирование записи решено.\n\n"
                   "Но теперь ломается главное чтение. У запроса \"последние 50 сообщений чата c42\" нет ключа для "
                   "поиска, ведь сообщения одного чата разбросаны по всем партициям. Остаются два варианта: `Scan` "
                   "(прочитать всю таблицу на 27 ТБ и отфильтровать) или глобальный вторичный индекс (GSI) по "
                   "`chat_id`."),
             points=[
                 ("A Scan reads and bills every item. It is far too slow and expensive for the main screen.",
                  "Scan читает и тарифицирует каждую запись. Для главного экрана это слишком медленно и дорого."),
                 ("A GSI on `chat_id` works, but every message is now written twice (table + index) and the "
                  "index is updated a little later, so the sender may not see their own message.",
                  "GSI по `chat_id` работает, но каждое сообщение теперь пишется дважды (таблица и индекс), а индекс "
                  "обновляется чуть позже, так что отправитель может не увидеть своё сообщение."),
             ]),
        dict(name=("Strong: key the table by the question you ask",
                   "Сильно: ключ таблицы строим под главный вопрос"),
             text=("Ask first: what is our main query? \"Messages of one chat, newest first.\" So make "
                   "`chat_id` the partition key and a time-sortable id (ULID) the sort key. One `Query` then "
                   "reads one contiguous range on one partition: fast and cheap.\n\n"
                   "Add a GSI on `user_id` for the rare per-user list. Set a `ttl` attribute so DynamoDB deletes old "
                   "messages by itself. Use `ConsistentRead` only where it matters, for example when the sender "
                   "reloads the chat.",
                   "Сначала спросим себя: какой у нас главный запрос? \"Сообщения одного чата, новые сверху\". Значит "
                   "ключом партиции делаем `chat_id`, а ключом сортировки - id, который сортируется по времени "
                   "(ULID). Тогда один `Query` читает один непрерывный диапазон на одной партиции: быстро и "
                   "дёшево.\n\n"
                   "Для редкого списка по пользователю добавляем GSI по `user_id`. Атрибут `ttl` позволяет DynamoDB "
                   "самой удалять старые сообщения. `ConsistentRead` включаем только там, где это важно, например "
                   "когда отправитель перезагружает чат."),
             points=[
                 ("One chat page is one request of about 13 RCU, a few milliseconds.",
                  "Одна страница чата - это один запрос примерно на 13 RCU и несколько миллисекунд."),
                 ("Trade-off: a very busy chat sends all its writes to one partition. This is the hot partition "
                  "problem, see deep dive 3.",
                  "Компромисс: очень активный чат направляет все записи в одну партицию. Это проблема горячей "
                  "партиции, см. третий разбор."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do the partition key and the sort key work?",
                    "Как работают ключ партиции и ключ сортировки?"),
             text=("The primary key has one or two parts. DynamoDB runs a hash function on the partition key and the "
                   "result tells it which partition (a group of storage servers) holds the item. Inside a "
                   "partition, items are stored sorted by the sort key, in a B-tree. So \"chat c42, newest 50\" "
                   "means: hash `c42`, go to one partition, read one sorted range.\n\n"
                   "Why a ULID and not a timestamp as the sort key? Two messages can arrive in the same "
                   "millisecond and a sort key must be unique. A ULID (or UUID v7, or a Snowflake id) starts with "
                   "the time, so it sorts by time, and ends with random bits, so it is unique.",
                   "Первичный ключ состоит из одной или двух частей. DynamoDB считает хеш от ключа партиции, и "
                   "результат говорит, в какой партиции (группе серверов хранения) лежит запись. Внутри партиции "
                   "записи хранятся отсортированными по ключу сортировки, в B-дереве. Поэтому \"чат c42, последние "
                   "50\" значит: посчитать хеш `c42`, пойти в одну партицию, прочитать один отсортированный "
                   "диапазон.\n\n"
                   "Почему ключ сортировки - ULID, а не время? Два сообщения могут прийти в одну миллисекунду, а "
                   "ключ сортировки должен быть уникальным. ULID (или UUID v7, или Snowflake id) начинается со "
                   "времени, поэтому сортируется по времени, а заканчивается случайными битами, поэтому уникален."),
             points=[
                 ("A good partition key has many distinct values and similar traffic for each. \"Chat id\" is good, "
                  "\"country\" is bad.",
                  "Хороший ключ партиции имеет много разных значений и похожий трафик на каждое. \"Id чата\" - "
                  "хорошо, \"страна\" - плохо."),
                 ("You pay for the whole item even if you ask for one attribute. Keep big rarely-read data (such as "
                  "images) in S3 and store only a link.",
                  "Вы платите за запись целиком, даже если просите один атрибут. Большие редко читаемые данные "
                  "(например, картинки) держите в S3, а в записи храните только ссылку."),
             ]),
        dict(title=("How are writes replicated, and what do consistent reads and indexes cost?",
                    "Как реплицируются записи и что стоят согласованные чтения и индексы?"),
             text=("Each partition has 3 copies in 3 different data centres (availability zones). One copy is the "
                   "leader. A write goes to the leader, which sends it to the followers. DynamoDB answers \"saved\" "
                   "as soon as 2 of the 3 copies have it (a quorum).\n\n"
                   "A normal read may be served by any copy, so a follower that has not caught up can return old "
                   "data (eventually consistent, 0.5 RCU per 4 KB). With `ConsistentRead=true` the read goes to the "
                   "leader and always sees the latest write, but it costs twice as much (1 RCU per 4 KB).\n\n"
                   "A GSI is a hidden separate table with a different partition key. It is filled asynchronously, so "
                   "it lags a little and supports only eventually consistent reads. A local index (LSI) keeps the "
                   "same partition key and a different sort key, is updated together with the table, but must be "
                   "created with the table and is limited to 10 GB per partition key value.",
                   "У каждой партиции 3 копии в 3 разных дата-центрах (зонах доступности). Одна копия - лидер. "
                   "Запись идёт к лидеру, он рассылает её фолловерам. DynamoDB отвечает \"сохранено\", как только "
                   "запись есть у 2 из 3 копий (кворум).\n\n"
                   "Обычное чтение может обслужить любая копия, поэтому отставший фолловер вернёт старые данные "
                   "(eventual-согласованность, 0,5 RCU на 4 КБ). С `ConsistentRead=true` чтение идёт к лидеру и "
                   "всегда видит последнюю запись, но стоит вдвое дороже (1 RCU на 4 КБ).\n\n"
                   "GSI - это скрытая отдельная таблица с другим ключом партиции. Она заполняется асинхронно, "
                   "поэтому слегка отстаёт и поддерживает только eventual-чтение. Локальный индекс (LSI) оставляет "
                   "тот же ключ партиции и другой ключ сортировки, обновляется вместе с таблицей, но создаётся "
                   "только вместе с таблицей и ограничен 10 ГБ на одно значение ключа партиции."),
             points=[
             ]),
        dict(title=("What is a hot partition and how do we fix it?",
                    "Что такое горячая партиция и как её лечить?"),
             text=("One partition accepts at most about 1,000 writes per second and 3,000 reads per second "
                   "(1,000 WCU and 3,000 RCU). DynamoDB splits partitions for you when data or traffic grows, but it "
                   "cannot split one key: all items with the same partition key live together. A public channel with "
                   "5,000 messages per second hits one partition and gets throttled (requests are rejected).\n\n"
                   "Fix: write sharding. Store the channel under several keys: `c7#0`, `c7#1`, ... `c7#9`. A writer "
                   "picks a random suffix, so writes spread over 10 partitions. A reader queries all 10 and merges "
                   "the results by message id. Because ULIDs sort by time, the merge is simple.\n\n"
                   "Cost: on-demand mode charges per request (good for spiky load), provisioned mode is cheaper for steady "
                   "load. DAX, an in-memory cache for DynamoDB, gives microsecond reads.",
                   "Одна партиция принимает не больше примерно 1 000 записей в секунду и 3 000 чтений в секунду "
                   "(1 000 WCU и 3 000 RCU). DynamoDB сама делит партиции, когда растут данные или трафик, но "
                   "один ключ она разделить не может: все записи с одним ключом партиции лежат вместе. Публичный "
                   "канал с 5 000 сообщений в секунду упирается в одну партицию, и его начинают троттлить "
                   "(запросы отклоняются).\n\n"
                   "Решение: шардирование записи. Храним канал под несколькими ключами: `c7#0`, `c7#1`, ... `c7#9`. "
                   "Писатель выбирает случайный суффикс, поэтому записи расходятся по 10 партициям. Читатель "
                   "запрашивает все 10 и объединяет результаты по id сообщения. Так как ULID сортируются по "
                   "времени, слияние простое.\n\n"
                   "Цена: режим on-demand берёт плату за запрос (хорош для скачущей нагрузки), provisioned дешевле при ровной "
                   "нагрузке. DAX, кэш в памяти для DynamoDB, даёт чтение за микросекунды."),
             points=[
                 ("Cost of sharding: reads become 10 queries instead of 1. Do it only for the few channels that "
                  "need it.",
                  "Цена шардирования: чтение превращается в 10 запросов вместо одного. Делайте это только для "
                  "нескольких каналов, которым это нужно."),
             ]),
    ],
    hints=[
        ("Which two queries must be fast, and which one is the main screen?",
         "Какие два запроса должны быть быстрыми и какой из них - главный экран?"),
        ("If the key is a random id, how would you find all messages of chat c42 without reading everything?",
         "Если ключ - случайный id, как найти все сообщения чата c42, не читая всё подряд?"),
        ("What can you use as a sort key so messages come back in time order and two messages never tie?",
         "Что взять в ключ сортировки, чтобы сообщения возвращались по времени и два сообщения никогда не "
         "совпадали?"),
        ("One chat gets 5,000 messages per second but a partition takes about 1,000. What do you do?",
         "В один чат приходит 5 000 сообщений в секунду, а партиция принимает около 1 000. Что делать?"),
    ],
    rubric=[
        ("Junior: knows DynamoDB is a managed key-value store, names a partition key and a sort key, and prefers "
         "`Query` to `Scan`.",
         "Начинающий: знает, что DynamoDB - управляемое key-value хранилище, называет ключ партиции и ключ "
         "сортировки, предпочитает `Query` вместо `Scan`."),
        ("Mid-level: designs the key from the main query, adds a GSI for the second query and explains why a random "
         "key breaks the first one.",
         "Middle: проектирует ключ от главного запроса, добавляет GSI для второго и объясняет, почему случайный "
         "ключ ломает первый."),
        ("Senior: explains the 3 replicas and quorum, strong vs eventual reads and their cost, GSI lag, TTL, and "
         "estimates WCU and the number of partitions.",
         "Senior: объясняет 3 реплики и кворум, сильные и eventual-чтения и их цену, отставание GSI, TTL и "
         "оценивает WCU и число партиций."),
        ("Staff: handles hot keys with write sharding, compares on-demand and provisioned cost, plans Global Tables "
         "and says clearly when to choose something else.",
         "Staff: справляется с горячими ключами шардированием записи, сравнивает цену on-demand и provisioned, "
         "планирует Global Tables и чётко говорит, когда выбрать что-то другое."),
    ],
    pitfalls=[
        ("Using `Scan` for a normal user request, or designing the table first and thinking about queries later. "
         "In DynamoDB the queries come first.",
         "Использовать `Scan` для обычного пользовательского запроса или сначала проектировать таблицу, а о запросах "
         "думать потом. В DynamoDB запросы идут первыми."),
        ("A partition key with few values or one dominant value (a celebrity, a hot product). Traffic piles up on "
         "one partition and gets throttled.",
         "Ключ партиции с малым числом значений или одним доминирующим значением (знаменитость, хитовый товар). "
         "Трафик скапливается на одной партиции, и её троттлят."),
        ("When NOT to use it: ad-hoc queries, joins and analytics, a heavily relational model, extremely high "
         "steady write volume where the bill gets huge, or when you must avoid AWS lock-in.",
         "Когда НЕ брать: нерегулярные запросы, джойны и аналитика, сильно реляционная модель, очень высокий "
         "ровный поток записи, где счёт становится огромным, или когда нужно избежать привязки к AWS."),
    ],
    followups=[
        ("How would you add full-text search over messages? (Hint: DynamoDB Streams feed a search index.)",
         "Как добавить полнотекстовый поиск по сообщениям? (Подсказка: DynamoDB Streams питают поисковый индекс.)"),
        ("How would you serve users on two continents with low latency? (Global Tables, and what about conflicts?)",
         "Как обслуживать пользователей на двух континентах с низкой задержкой? (Global Tables, а что с "
         "конфликтами?)"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.55, "Client", "client"), "a": (1, 0.55, "App servers\nPutItem / Query", "worker"),
                       "t": (2, 0, "messages table\nPK chat_id\nSK message_id", "db"),
                       "g": (2, 1.3, "GSI by_user\n(hidden copy)", "db")},
                      [("c", "a"), ("a", "t", "", "both"), ("t", "g", "async\ncopy", "dash")],
                      cw=170, bw=124, bh=80, rh=100),
             caption=("The strong design: a chat page is one Query on one partition. The GSI answers the rare "
                      "per-user list.",
                      "Сильный вариант: страница чата - это один Query по одной партиции. GSI отвечает на редкий "
                      "список по пользователю."),
             after=3),
        dict(svg=_parts([("Partition 1", [("c42", "#001", "hi"), ("c42", "#002", "lunch?"), ("c42", "#003", "ok")]),
                         ("Partition 2", [("c7", "#001", "hey"), ("c7", "#002", "yo")]),
                         ("Partition 3", [("c19", "#001", "gm"), ("c19", "#002", "gn")])]),
             caption=("hash(chat_id) picks the partition. Inside it, items are sorted by the sort key (here a "
                      "short form of the ULID), so one chat is one contiguous range.",
                      "hash(chat_id) выбирает партицию. Внутри неё записи отсортированы по ключу сортировки (здесь "
                      "короткая форма ULID), поэтому один чат - это один непрерывный диапазон."),
             after="d1"),
        dict(svg=sequence(["Client", "Leader", "Follower 1", "Follower 2", "GSI"],
                          [(0, 1, "PutItem"), (1, 2, "replicate"), (1, 3, "replicate"), (2, 1, "ack", "dash"),
                           (1, 0, "saved (2 of 3)", "dash"), (1, 4, "update later", "dash")], cw=108),
             caption=("A write is acknowledged after 2 of 3 copies have it. Indexes are updated afterwards.",
                      "Запись подтверждается, когда она есть у 2 из 3 копий. Индексы обновляются позже."),
             after="d2"),
        dict(svg=arch({"w": (0, 1.5, "Writers\nrandom suffix", "worker"), "p0": (1.3, 0, "c7#0"), "p1": (1.3, 1, "c7#1"),
                       "p2": (1.3, 2, "c7#2"), "p3": (1.3, 3, "c7#3"), "r": (2.6, 1.5, "Reader\n(merge by id)", "client")},
                      [("w", "p0"), ("w", "p1"), ("w", "p2"), ("w", "p3"),
                       ("p0", "r", "", "dash"), ("p1", "r", "", "dash"),
                       ("p2", "r", "", "dash"), ("p3", "r", "", "dash")],
                      cw=150, rh=58, bw=116, bh=38),
             caption=("Write sharding for a hot channel (4 of the 10 shards are drawn). Writes pick a random "
                      "shard, reads merge them.",
                      "Шардирование записи для горячего канала (нарисованы 4 из 10 шардов). Запись выбирает "
                      "случайный шард, чтение их объединяет."),
             after="d3"),
    ],
)
