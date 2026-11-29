"""Reference topic: copy this shape for every system-design rush (sNN_slug.py).

Pairs are (English, Russian). Inline code with `backticks`; a text block that is only lines starting with "- "
becomes a bullet list. `after` for a figure: "question" | solution number | "d1", "d2", ... (deep dive number).
Write for a reader who has never seen the topic: short sentences, explain every term once, no jargon dumps.
"""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Easy",  # Easy | Medium | Hard
    group="Classic designs",  # Fundamentals | Patterns | Classic designs
    topics=["URL shortener", "Caching", "Read-heavy systems"],
    title=("Design a URL Shortener (Bitly)", "Сервис коротких ссылок (Bitly)"),
    statement=(
        "Design a service like Bit.ly. A user gives it a long URL and gets back a short link such as "
        "`short.ly/abc123`. When anyone opens the short link, the browser is sent to the original long URL.\n\n"
        "Optionally, the user can choose their own alias for the link and an expiration date.",
        "Спроектируйте сервис вроде Bit.ly. Пользователь отдаёт ему длинный адрес и получает короткую ссылку, "
        "например `short.ly/abc123`. Когда кто-нибудь открывает короткую ссылку, браузер переходит на исходный "
        "длинный адрес.\n\n"
        "По желанию пользователь может выбрать собственное имя ссылки и срок её жизни.",
    ),
    examples="""\
Scale / Масштаб:
  100M daily active users / 100 млн активных пользователей в день
  1B short URLs stored / 1 млрд сохранённых ссылок
  ~1000 redirects per 1 new link / ~1000 переходов на 1 новую ссылку
  redirect < 100 ms, availability 99.99% / переход < 100 мс, доступность 99.99%""",
    clarify=[
        ("Do we need custom aliases and expiration dates? Yes, both are optional when a link is created.",
         "Нужны ли свои имена ссылок и срок жизни? Да, оба параметра необязательные, их задают при создании ссылки."),
        ("Do we need user accounts and click analytics? No, they are out of scope. Mention them at the end if there "
         "is time.",
         "Нужны ли аккаунты и статистика кликов? Нет, это за рамками задачи. Если останется время, упомяните их в "
         "конце."),
        ("What matters more, availability or consistency? Availability: a redirect should almost never fail. A new "
         "link may take a moment to appear everywhere.",
         "Что важнее: доступность или согласованность? Доступность: переход почти никогда не должен падать. Если "
         "новая ссылка появится везде не сразу, это нормально."),
        ("How many reads compared to writes? About 1000 redirects for every new link, so the design must be "
         "optimised for reads.",
         "Сколько чтений на одну запись? Около 1000 переходов на одну новую ссылку, поэтому дизайн нужно "
         "оптимизировать под чтение."),
    ],
    requirements=dict(
        functional=[
            ("Create a short URL from a long URL, optionally with a custom alias and an expiration date.",
             "Создать короткую ссылку из длинной, при желании со своим именем и сроком жизни."),
            ("Open a short URL and be redirected to the original long URL.",
             "Открыть короткую ссылку и попасть на исходный длинный адрес."),
        ],
        nonfunctional=[
            ("Short codes are unique: one code points to exactly one long URL.",
             "Короткие коды уникальны: один код ведёт ровно на один длинный адрес."),
            ("A redirect takes less than 100 ms.", "Переход занимает меньше 100 мс."),
            ("Availability is 99.99%. Availability matters more than consistency.",
             "Доступность 99.99%. Доступность важнее согласованности."),
            ("The system holds 1 billion links and serves 100 million daily users.",
             "Система хранит 1 млрд ссылок и обслуживает 100 млн пользователей в день."),
        ],
        estimates=[
            ("Traffic: 100M users x 5 redirects = 500M per day, about 5,800 per second on average. Peaks can be "
             "100 times higher, so plan for roughly 600K reads per second.",
             "Трафик: 100 млн пользователей x 5 переходов = 500 млн в день, в среднем около 5 800 в секунду. Пики "
             "бывают в 100 раз выше, поэтому закладываем порядка 600 тыс. чтений в секунду."),
            ("Storage: 1B links x about 500 bytes is roughly 500 GB. That fits on one modern disk, so the hard part "
             "is read throughput, not size.",
             "Хранилище: 1 млрд ссылок x около 500 байт - примерно 500 ГБ. Это помещается на один современный диск, "
             "так что сложность не в объёме, а в количестве чтений."),
            ("Code length: base62 (a-z, A-Z, 0-9) with 6 characters gives 62^6, about 56 billion codes. With 8 "
             "characters it is about 218 trillion.",
             "Длина кода: base62 (a-z, A-Z, 0-9) из 6 символов даёт 62^6, то есть около 56 млрд кодов. Из 8 "
             "символов - около 218 трлн."),
        ],
    ),
    api=dict(
        text=("Two endpoints cover the whole product: POST creates a link, GET follows it.",
              "Весь продукт закрывают два запроса: POST создаёт ссылку, GET по ней переходит."),
        code="""\
POST /urls
{ "long_url": "https://example.com/some/very/long/path",
  "custom_alias": "my-link",            // optional
  "expiration_date": "2027-01-01" }     // optional
-> { "short_url": "http://short.ly/abc123" }

GET /{short_code}
-> 302 Found, Location: <long_url>
   (410 Gone if the link expired, 404 if the code is unknown)""",
    ),
    data_model=dict(
        text=("One table is enough. Making the short code the primary key gives uniqueness and a fast lookup index "
              "in one step.",
              "Хватит одной таблицы. Если сделать короткий код первичным ключом, мы сразу получаем и уникальность, и "
              "быстрый индекс для поиска."),
        code="""\
urls
  short_code   PRIMARY KEY      -- uniqueness + index / уникальность + индекс
  long_url
  user_id      (optional)
  created_at
  expires_at   (nullable)""",
    ),
    solutions=[
        dict(name=("Weak: one server, one database, random codes", "Слабо: один сервер, одна база, случайные коды"),
             text=("Everything lives on one app server and one database. To create a link the server makes a random "
                   "or hashed code, checks that it is free and inserts a row. To redirect, it reads the row from "
                   "the database.\n\n"
                   "It works and it is correct, but it cannot survive the load.",
                   "Всё живёт на одном сервере и в одной базе. Чтобы создать ссылку, сервер делает случайный или "
                   "хешированный код, проверяет, что он свободен, и добавляет строку. Чтобы выполнить переход, он "
                   "читает строку из базы.\n\n"
                   "Работает и даже правильно, но нагрузку не выдержит."),
             points=[
                 ("Every redirect is a database read. About 600K reads per second at peak is too much for one "
                  "database.",
                  "Каждый переход - это чтение из базы. Около 600 тыс. чтений в секунду в пике одна база не вытянет."),
                 ("One server is a single point of failure, so 99.99% availability is impossible.",
                  "Один сервер - единая точка отказа, поэтому 99.99% доступности не получить."),
                 ("Random codes collide more often as the table fills up, and every collision costs an extra "
                  "lookup.",
                  "Случайные коды сталкиваются всё чаще по мере заполнения таблицы, и каждая коллизия стоит "
                  "дополнительного запроса."),
             ]),
        dict(name=("Good: stateless servers, an index and a cache", "Хорошо: серверы без состояния, индекс и кэш"),
             text=("Put several identical app servers behind a load balancer. They keep no state, so adding more is "
                   "easy. The primary key on the short code makes lookups fast. In front of the database we add a "
                   "cache (for example Redis) and use it like this: check the cache first, on a miss read the "
                   "database and store the answer in the cache.\n\n"
                   "Now most redirects are answered from memory and the database sees only the misses.",
                   "Ставим несколько одинаковых серверов за балансировщиком нагрузки. Состояния они не хранят, "
                   "поэтому добавлять новые легко. Первичный ключ по короткому коду делает поиск быстрым. Перед "
                   "базой добавляем кэш (например, Redis) и работаем так: сначала смотрим в кэш, при промахе "
                   "читаем базу и кладём ответ в кэш.\n\n"
                   "Теперь большинство переходов отвечается из памяти, а база видит только промахи."),
             points=[
                 ("Set the cache TTL no longer than the link's expiration, so expired links disappear by "
                  "themselves.",
                  "Ставьте TTL кэша не дольше срока жизни ссылки, тогда просроченные ссылки пропадут сами."),
                 ("Still open: how to generate codes without collisions, and the cold cache right after a start.",
                  "Остаётся открытым: как создавать коды без коллизий и что делать с пустым кэшем сразу после "
                  "запуска."),
             ]),
        dict(name=("Strong: counter-based codes, cache and edge", "Сильно: коды из счётчика, кэш и edge"),
             text=("Stop guessing codes. Keep one global counter (Redis `INCR` is atomic, so two callers never get "
                   "the same number). Each app server takes a block of numbers, say 1000 at a time, and hands them "
                   "out locally. A number is turned into a short code with base62.\n\n"
                   "There are no collisions and no database check on create. For redirects, add a CDN or edge "
                   "workers that cache popular codes close to users, and database replicas for availability.",
                   "Хватит угадывать коды. Держим один общий счётчик (команда Redis `INCR` атомарная, два вызова "
                   "никогда не получат одно число). Каждый сервер берёт пачку чисел, скажем по 1000, и раздаёт их "
                   "локально. Число превращается в короткий код через base62.\n\n"
                   "Коллизий нет, и при создании не нужно проверять базу. Для переходов добавляем CDN или edge-воркеры, "
                   "которые кэшируют популярные коды рядом с пользователем, и реплики базы для доступности."),
             points=[
                 ("6 characters are enough for 1 billion links, and codes grow to 7 only after 56 billion.",
                  "Для 1 млрд ссылок хватает 6 символов, а до 7 коды вырастут лишь после 56 млрд."),
                 ("Trade-off: sequential codes are guessable. If that matters, scramble the number with a "
                  "reversible function before encoding.",
                  "Компромисс: последовательные коды можно угадать. Если это важно, перед кодированием "
                  "перемешайте число обратимой функцией."),
                 ("The counter is a single point of failure: replicate it, or give each server a fixed range.",
                  "Счётчик - единая точка отказа: реплицируйте его или выдайте каждому серверу свой диапазон."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we make short codes unique?", "Как сделать короткие коды уникальными?"),
             text=("Three ideas, from worst to best.\n\n"
                   "Prefix of the URL: the first 8 characters of the address. Two links that start the same get the "
                   "same code, so this fails at once.\n\n"
                   "Random number or hash plus base62: a hash looks random, so collisions are rare, but they never "
                   "reach zero. With `n` codes taken out of `S` possible, the next one collides with probability "
                   "`n / S`. You need a UNIQUE constraint and a few retries.\n\n"
                   "Counter plus base62: every number is used once, so a collision is impossible.",
                   "Три идеи, от худшей к лучшей.\n\n"
                   "Начало адреса: первые 8 символов ссылки. Два адреса с одинаковым началом получат один код, "
                   "так что это не работает сразу.\n\n"
                   "Случайное число или хеш плюс base62: хеш выглядит случайным, поэтому коллизии редки, но "
                   "нулевыми они не становятся. Если из `S` возможных кодов занято `n`, следующий совпадёт с "
                   "вероятностью `n / S`. Нужны ограничение UNIQUE и несколько повторных попыток.\n\n"
                   "Счётчик плюс base62: каждое число используется один раз, поэтому коллизия невозможна."),
             points=[
                 ("Why base62 and not base64? Base64 has `+` and `/`, which break URLs.",
                  "Почему base62, а не base64? В base64 есть `+` и `/`, они ломают адреса."),
                 ("A custom alias is checked against the table. Keep generated codes in their own format so an "
                  "alias can never clash with a future code.",
                  "Своё имя ссылки проверяется по таблице. Делайте сгенерированные коды в отдельном формате, чтобы "
                  "имя никогда не совпало с будущим кодом."),
             ]),
        dict(title=("How do we make redirects fast?", "Как сделать переходы быстрыми?"),
             text=("Go layer by layer. First an index, so the database does not scan the whole table. Then a cache in "
                   "memory: reading from memory takes about 0.0001 ms, from an SSD about 0.1 ms, a thousand times "
                   "slower. Finally a CDN or edge, so popular redirects are answered near the user without reaching "
                   "our servers.\n\n"
                   "One more choice: the redirect status. `301` is permanent and browsers remember it, so later "
                   "visits skip our server. `302` is temporary, so every visit comes to us. Use `302`: it lets us "
                   "expire or change a link and count clicks.",
                   "Идём слой за слоем. Сначала индекс, чтобы база не перебирала всю таблицу. Потом кэш в памяти: "
                   "чтение из памяти занимает около 0,0001 мс, с SSD около 0,1 мс, то есть в тысячу раз дольше. "
                   "И наконец CDN или edge, чтобы популярные переходы отвечались рядом с пользователем и не "
                   "доходили до наших серверов.\n\n"
                   "Ещё один выбор: статус редиректа. `301` - постоянный, браузеры его запоминают, и следующие "
                   "визиты обходят наш сервер. `302` - временный, и каждый визит приходит к нам. Берите `302`: он "
                   "позволяет отключить или изменить ссылку и считать клики."),
             points=[
                 ("A cache miss costs one database read, then the code is cached for next time.",
                  "Промах кэша стоит одного чтения из базы, потом код остаётся в кэше на будущее."),
                 ("A cache needs time to warm up, and an eviction policy such as LRU decides what to keep.",
                  "Кэшу нужно время, чтобы прогреться, а политика вытеснения вроде LRU решает, что хранить."),
             ]),
        dict(title=("How do we scale to 1B links and 100M users?",
                    "Как масштабироваться до 1 млрд ссылок и 100 млн пользователей?"),
             text=("Check the numbers first. 500 GB of data fits on one database, so we do not need sharding yet. "
                   "The problem is reads, and we already attack it with a cache and replicas.\n\n"
                   "Scale each layer on its own: add stateless app servers behind the load balancer, add cache "
                   "nodes, add read replicas, and keep the write path small because there are about 1000 times "
                   "fewer writes. For the counter, block allocation means servers talk to Redis once per 1000 links "
                   "instead of once per link.",
                   "Сначала проверим цифры. 500 ГБ данных помещаются в одну базу, поэтому шардирование пока не "
                   "нужно. Проблема в чтении, и с ним мы уже боремся кэшем и репликами.\n\n"
                   "Масштабируем каждый слой отдельно: добавляем серверы без состояния за балансировщик, узлы "
                   "кэша и реплики для чтения, а путь записи держим небольшим, ведь записей примерно в 1000 раз "
                   "меньше. Для счётчика выдача пачками означает, что сервер обращается в Redis раз на 1000 "
                   "ссылок, а не на каждую."),
             points=[
                 ("Availability: replicate the database across zones, replicate Redis, keep several app servers.",
                  "Доступность: реплицируйте базу по зонам и Redis, держите несколько серверов приложения."),
                 ("If the data ever outgrows one machine, shard by short code.",
                  "Если данные когда-нибудь перестанут помещаться на одну машину, шардируйте по короткому коду."),
             ]),
    ],
    hints=[
        ("How many redirects happen per second, and can one database serve them?",
         "Сколько переходов происходит в секунду и справится ли с ними одна база?"),
        ("Why not take the first characters of the URL as the code? Give two links where it breaks.",
         "Почему нельзя взять первые символы адреса как код? Приведите два адреса, на которых это ломается."),
        ("If you generate a code with a hash, what is the chance of a collision after a billion links?",
         "Если генерировать код хешем, какова вероятность коллизии после миллиарда ссылок?"),
        ("How could many servers share one counter without asking it for every single link?",
         "Как нескольким серверам делить один счётчик, не обращаясь к нему на каждую ссылку?"),
    ],
    rubric=[
        ("Junior: clean two-endpoint API, a table with the short code as primary key, and the idea of a cache.",
         "Начинающий: чистый API из двух запросов, таблица с коротким кодом как первичным ключом и идея кэша."),
        ("Mid-level: reasons from the numbers (read-heavy, 500 GB), explains base62 and why prefixes and hashes "
         "collide.",
         "Middle: рассуждает от цифр (много чтений, 500 ГБ), объясняет base62 и почему префиксы и хеши "
         "сталкиваются."),
        ("Senior: chooses a counter with block allocation, discusses 301 vs 302 and cache TTL, and names the "
         "counter as a failure point.",
         "Senior: выбирает счётчик с выдачей пачками, обсуждает 301 и 302 и TTL кэша, называет счётчик точкой "
         "отказа."),
        ("Staff: adds edge or CDN redirects, multi-region availability and a plan for abuse or enumeration.",
         "Staff: добавляет редиректы на edge или в CDN, доступность в нескольких регионах и план против "
         "злоупотреблений и перебора."),
    ],
    pitfalls=[
        ("Jumping to sharding or microservices before checking that 500 GB fits on one machine.",
         "Прыгать к шардированию или микросервисам, не проверив, что 500 ГБ помещаются на одну машину."),
        ("Using `301` without noticing that browsers cache it, so the link can never be changed or counted.",
         "Использовать `301`, не заметив, что браузеры его кэшируют: ссылку потом нельзя ни изменить, ни "
         "посчитать."),
        ("Forgetting that two users may shorten the same URL, or that an alias can clash with generated codes.",
         "Забыть, что два пользователя могут сократить один адрес и что своё имя может совпасть со "
         "сгенерированным кодом."),
        ("Leaving the counter as a single point of failure.",
         "Оставить счётчик единой точкой отказа."),
    ],
    followups=[
        ("How would you add click analytics without slowing down redirects?",
         "Как добавить статистику кликов, не замедляя переходы?"),
        ("How would you block spam and malicious links?",
         "Как бы вы защитились от спама и вредных ссылок?"),
        ("How would the design change if you needed an unguessable code?",
         "Как изменится дизайн, если нужен код, который нельзя угадать?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "s": (1.4, 0, "Primary\nserver"), "d": (2.8, 0, "Database", "db")},
                      [("c", "s", "POST /urls\nGET /{code}", "both"), ("s", "d", "read / write", "both")]),
             caption=("The first working design: a client, one server and one database.",
                      "Первый рабочий вариант: клиент, один сервер и одна база данных."),
             after=1),
        dict(svg=arch({"c": (0, 0.8, "Client", "client"), "lb": (1.25, 0.8, "Load\nbalancer", "lb"),
                       "a": (2.5, 0.8, "App servers\n(stateless)", "worker"), "k": (3.75, 0, "Cache", "cache"),
                       "d": (3.75, 1.7, "Database\n+ replicas", "db")},
                      [("c", "lb"), ("lb", "a"), ("a", "k", "1. lookup", "both"), ("a", "d", "2. on miss", "dash both")]),
             caption=("With a cache: the app server asks the cache first and goes to the database only on a miss.",
                      "С кэшем: сервер сначала спрашивает кэш и идёт в базу, только если там пусто."),
             after=2),
        dict(svg=arch({"a1": (0, 0, "App server 1"), "a2": (0, 1, "App server 2"), "a3": (0, 2, "App server 3"),
                       "k": (1.7, 1, "Counter\n(Redis INCR)", "cache"), "d": (3.2, 1, "Database", "db")},
                      [("a1", "k", "block of 1000"), ("a2", "k"), ("a3", "k"), ("a2", "d", "insert row")]),
             caption=("Counter with block allocation: servers take 1000 numbers at a time and encode them in base62 "
                      "on their own.",
                      "Счётчик с выдачей пачками: серверы берут по 1000 чисел и сами кодируют их в base62."),
             after="d1"),
        dict(svg=sequence(["Browser", "App server", "Cache", "Database"],
                          [(0, 1, "GET /abc123"), (1, 2, "get abc123"), (2, 1, "miss", "dash"),
                           (1, 3, "SELECT by code"), (3, 1, "long_url", "dash"), (1, 2, "set abc123 (TTL)"),
                           (1, 0, "302 + Location", "dash")]),
             caption=("One redirect on a cache miss. On a hit, the server answers right after the cache.",
                      "Один переход при промахе кэша. При попадании сервер отвечает сразу после кэша."),
             after="d2"),
    ],
)
