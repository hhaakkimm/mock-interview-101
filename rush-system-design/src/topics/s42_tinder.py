"""Design Tinder (medium). Classic design: geo feed + atomic mutual swipes. Pairs are (English, Russian)."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Tinder", "Geo search", "Atomic operations", "Bloom filter"],
    title=("Design Tinder", "Дизайн Tinder"),
    statement=(
        "Design a dating app like Tinder. A user sets simple preferences (age range, who they are interested in, "
        "maximum distance). The app then shows a stack of nearby profiles. The user swipes right for \"yes\" and "
        "left for \"no\", one profile at a time.\n\n"
        "If two people both swipe right on each other, it is a match, and both of them must be told about it.",
        "Спроектируйте приложение для знакомств вроде Tinder. Пользователь задаёт простые настройки (возраст, кто "
        "ему интересен, максимальное расстояние). Приложение показывает стопку анкет поблизости. Свайп вправо - "
        "\"да\", влево - \"нет\", анкеты оцениваются по одной.\n\n"
        "Если двое свайпнули вправо друг на друга, это матч, и оба должны о нём узнать.",
    ),
    examples="""\
Scale / Масштаб:
  20M daily active users / 20 млн активных пользователей в день
  ~100 swipes per user per day / ~100 свайпов на пользователя в день
  stack of profiles loads in < 300 ms / стопка анкет грузится < 300 мс
  never show a profile twice / не показывать одну анкету дважды""",
    clarify=[
        ("What is in scope? The profile with preferences, the stack of profiles, swiping and the match "
         "notification. Photo upload, chat after a match and premium features are out of scope.",
         "Что входит в задачу? Профиль с предпочтениями, стопка анкет, свайпы и уведомление о матче. Загрузка "
         "фото, чат после матча и платные функции - за рамками."),
        ("How strict must matching be? Strict. If A already said yes to B and now B says yes to A, B must see "
         "\"You matched!\" right away. A match must never be lost.",
         "Насколько строго считаем матчи? Строго. Если A уже сказал \"да\" для B и теперь B говорит \"да\" для A, "
         "B сразу видит \"Это матч!\". Терять матч нельзя."),
        ("Can we show the same person twice? No. A repeated profile makes users think the swipe was lost.",
         "Можно ли показывать одного человека дважды? Нет. Повтор анкеты наводит на мысль, что свайп потерялся."),
        ("How is distance chosen? The phone sends its current location with each feed request, because people "
         "travel. Age and interests are saved on the server.",
         "Как задаётся расстояние? Телефон присылает текущее положение при каждом запросе ленты, ведь люди "
         "перемещаются. Возраст и интересы хранятся на сервере."),
    ],
    requirements=dict(
        functional=[
            ("Create a profile with preferences (age range, interested in, interests) and a maximum distance.",
             "Создать профиль с предпочтениями (возраст, кого ищу, интересы) и максимальным расстоянием."),
            ("Get a stack of profiles that fit the preferences and are close to the user's current location.",
             "Получить стопку анкет, которые подходят под предпочтения и находятся рядом с пользователем."),
            ("Swipe yes or no on a profile.", "Свайпнуть \"да\" или \"нет\" по анкете."),
            ("Get a match notification when two users swipe yes on each other.",
             "Получить уведомление о матче, когда двое сказали друг другу \"да\"."),
        ],
        nonfunctional=[
            ("Strong consistency for swiping: no mutual \"yes\" is ever missed.",
             "Строгая согласованность свайпов: ни одно взаимное \"да\" не теряется."),
            ("The stack of profiles loads in under 300 ms.", "Стопка анкет грузится быстрее 300 мс."),
            ("Do not show profiles the user has already swiped on.",
             "Не показывать анкеты, которые пользователь уже оценил."),
            ("Scale to 20 million daily users and a very high write rate.",
             "Масштаб: 20 млн пользователей в день и очень много записей."),
        ],
        estimates=[
            ("Swipes: 20M users x 100 swipes = 2B per day, about 23,000 per second on average (86,400 seconds "
             "in a day). Peaks are several times higher.",
             "Свайпы: 20 млн пользователей x 100 свайпов = 2 млрд в день, в среднем около 23 000 в секунду (в "
             "сутках 86 400 секунд). В пики в несколько раз больше."),
            ("Storage: 2B swipes x about 100 bytes = 200 GB per day, about 73 TB per year. One database node "
             "cannot hold this, so swipes must be partitioned, and old ones archived.",
             "Хранилище: 2 млрд свайпов x около 100 байт = 200 ГБ в день, около 73 ТБ в год. Одна база это не "
             "вместит, поэтому свайпы нужно разбивать на части, а старые архивировать."),
            ("Feed: if each user loads the stack about 5 times a day, that is 100M requests per day, roughly "
             "1,200 per second. This is far less than swipes, but each request is an expensive geo search.",
             "Лента: если каждый пользователь грузит стопку около 5 раз в день, получается 100 млн запросов в "
             "сутки, примерно 1 200 в секунду. Это намного меньше, чем свайпов, но каждый запрос - дорогой "
             "поиск по карте."),
        ],
    ),
    api=dict(
        text=("Three endpoints. The server knows who is calling from the session token or JWT (a signed token "
              "that proves who you are). Never trust a user id sent in the body: the client can fake it. The "
              "`userId` in `/swipe/{userId}` is the person being swiped on, not the caller.",
              "Три запроса. Кто вызывает, сервер узнаёт из токена сессии или JWT (подписанный токен, который "
              "подтверждает, кто вы). Никогда не доверяйте id пользователя из тела запроса: клиент может его "
              "подделать. `userId` в `/swipe/{userId}` - это тот, кого оценивают, а не тот, кто вызывает."),
        code="""\
POST /profile
{ "age_min": 20, "age_max": 30, "distance": 10,
  "interestedIn": "female" | "male" | "both" }

GET /feed?lat=..&long=..&distance=..   -> User[]
  (no pagination: when the stack ends, call it again)

POST /swipe/{userId}
{ "decision": "yes" | "no" }
-> { "match": true | false }""",
    ),
    data_model=dict(
        text=("Two kinds of data with very different needs. Profiles are few and read often. Swipes are huge "
              "in number and mostly written. So they live in different stores.",
              "Два вида данных с очень разными потребностями. Анкет немного, и их часто читают. Свайпов "
              "огромное количество, и их в основном пишут. Поэтому хранилища разные."),
        code="""\
users   (profile store: SQL, a few hundred bytes per row)
  user_id PK, name, age, gender, interested_in,
  age_min, age_max, max_distance, interests, lat, long

swipes  (write-heavy store, e.g. Cassandra)
  from_user, to_user, decision, created_at

matches
  user_a, user_b, created_at""",
    ),
    solutions=[
        dict(name=("Weak: one service, one SQL database", "Слабо: один сервис, одна SQL-база"),
             text=("One service and one SQL database. The feed is a plain query: take users with the right age "
                   "and gender whose `lat` and `long` are inside a square around me. A swipe is an `INSERT`, "
                   "followed by a `SELECT` that looks for the opposite swipe.\n\n"
                   "It is correct for a demo, but it breaks quickly.",
                   "Один сервис и одна SQL-база. Лента - обычный запрос: берём пользователей с нужным "
                   "возрастом и полом, у которых `lat` и `long` попадают в квадрат вокруг меня. Свайп - это "
                   "`INSERT`, а следом `SELECT`, который ищет встречный свайп.\n\n"
                   "Для демо это верно, но быстро ломается."),
             points=[
                 ("A range filter on latitude and longitude cannot use a normal index well. The database scans "
                  "huge parts of the table on every feed request.",
                  "Фильтр по диапазонам широты и долготы плохо ложится на обычный индекс. На каждый запрос ленты "
                  "база просматривает огромную часть таблицы."),
                 ("2B swipes a day in the same database as profiles would crush it.",
                  "2 млрд свайпов в день в той же базе, где лежат анкеты, её раздавят."),
                 ("Race: if A and B swipe at the same moment, both checks see nothing and the match is lost "
                  "(see the first deep dive).",
                  "Гонка: если A и B свайпают одновременно, обе проверки ничего не находят, и матч теряется "
                  "(см. первый разбор)."),
             ]),
        dict(name=("Good: split swipes out, search index for the feed, push for matches",
                   "Хорошо: свайпы отдельно, поисковый индекс для ленты, push для матчей"),
             text=("Split the work. A Profile service owns profiles in SQL. A separate Swipe service writes "
                   "swipes into Cassandra, a database built for very many writes, partitioned by the user who "
                   "swiped. This way \"did A already swipe on B?\" reads one partition and is fast.\n\n"
                   "For the feed we add a search index (Elasticsearch) that understands maps. It is kept in sync "
                   "with the profile database by change data capture (CDC): every change in the database is "
                   "published as an event, and a consumer copies it into the index.\n\n"
                   "When someone gets a match while the app is closed, we notify them with a push through APNS "
                   "(Apple) or FCM (Google).",
                   "Разделяем работу. Сервис профилей владеет анкетами в SQL. Отдельный сервис свайпов пишет "
                   "свайпы в Cassandra - базу, рассчитанную на очень много записей, - с разбиением по тому, кто "
                   "свайпнул. Тогда вопрос \"A уже свайпал B?\" читает одну партицию и отвечает быстро.\n\n"
                   "Для ленты добавляем поисковый индекс (Elasticsearch), который понимает карту. Он "
                   "синхронизируется с базой профилей через change data capture (CDC): каждое изменение в базе "
                   "публикуется как событие, а потребитель копирует его в индекс.\n\n"
                   "Если матч случился, пока приложение закрыто, шлём push через APNS (Apple) или FCM (Google)."),
             points=[
                 ("Cassandra is eventually consistent: two replicas may briefly disagree. That is a problem "
                  "for matches.",
                  "Cassandra согласована в конечном счёте: две реплики могут ненадолго расходиться. Для матчей "
                  "это проблема."),
                 ("Swipes A->B and B->A live in two different partitions, so we cannot check both atomically.",
                  "Свайпы A->B и B->A лежат в разных партициях, поэтому проверить оба атомарно нельзя."),
                 ("The index is a copy, so it can lag behind a little.",
                  "Индекс - это копия, поэтому он может немного отставать."),
             ]),
        dict(name=("Strong: one key per pair in Redis, precomputed feed, Bloom filter",
                   "Сильно: один ключ на пару в Redis, заранее собранная лента, фильтр Блума"),
             text=("Matches. Put both users of a pair under one key, e.g. `swipes:123:456` (the smaller id "
                   "first). A small Lua script in Redis writes my swipe and reads the other person's swipe in "
                   "one step. Redis runs one command at a time on a key, so nobody can slip in between. The "
                   "second person always sees the first. Cassandra keeps the long-term history.\n\n"
                   "Feed. A background job builds a stack in advance and caches it for each active user, so the "
                   "app opens instantly. When about 50 profiles are left, the app asks for more and the "
                   "server fills the stack from Elasticsearch in real time.\n\n"
                   "Never show twice. Exclude profiles the user swiped on (see the third deep dive).",
                   "Матчи. Оба пользователя пары лежат под одним ключом, например `swipes:123:456` (меньший id "
                   "первым). Небольшой Lua-скрипт в Redis записывает мой свайп и читает свайп второго человека "
                   "за один шаг. Redis выполняет по одной команде за раз на ключ, поэтому никто не влезет между "
                   "ними. Второй всегда увидит первого. Cassandra хранит долгую историю.\n\n"
                   "Лента. Фоновая задача заранее собирает стопку и кэширует её для каждого активного "
                   "пользователя, поэтому приложение открывается мгновенно. Когда остаётся около 50 анкет, "
                   "приложение просит ещё, и сервер добирает стопку из Elasticsearch в реальном времени.\n\n"
                   "Не показывать дважды. Исключаем анкеты, которые пользователь уже оценил (см. третий разбор)."),
             points=[
                 ("If Redis loses recent data, we lose only the chance to detect a match for very fresh swipes. "
                  "History stays in Cassandra, and users can swipe again.",
                  "Если Redis потеряет свежие данные, мы потеряем лишь возможность поймать матч по самым новым "
                  "свайпам. История остаётся в Cassandra, а пользователь может свайпнуть снова."),
                 ("Cached feeds get stale: keep their TTL short (under 1 hour) and refresh after a move or a "
                  "filter change.",
                  "Кэшированная лента устаревает: держите TTL коротким (меньше часа) и обновляйте её после "
                  "перемещения или смены фильтров."),
                 ("Trade-off: more moving parts (Redis, Cassandra, Elasticsearch, feed cache) to run and monitor.",
                  "Компромисс: больше движущихся частей (Redis, Cassandra, Elasticsearch, кэш ленты), которые "
                  "надо эксплуатировать и мониторить."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we never miss a match?", "Как никогда не пропустить матч?"),
             text=("Look at what goes wrong. A and B swipe right at nearly the same time.\n\n"
                   "- Server checks: did B swipe on A? Nothing yet.\n"
                   "- Server checks: did A swipe on B? Nothing yet.\n"
                   "- Server saves A's swipe. Server saves B's swipe.\n\n"
                   "Each check ran before the other swipe was saved. Both swipes exist, but nobody was told. "
                   "The match is lost forever.\n\n"
                   "The cure: make \"save my swipe\" and \"read the other swipe\" one atomic step (atomic means "
                   "it happens fully or not at all, with no gap). That works only if both swipes are in one "
                   "place. So we build one key from both ids, with the smaller id first: `swipes:123:456`. "
                   "Whether 123 swipes on 456 or the other way round, the key is the same.\n\n"
                   "The key lives in Redis. A Lua script (a tiny program Redis runs as a single unit) does "
                   "`HSET` of my decision and `HGET` of theirs. If both are \"right\", we create the match.",
                   "Посмотрим, что ломается. A и B свайпают вправо почти одновременно.\n\n"
                   "- Сервер проверяет: B свайпал A? Пока нет.\n"
                   "- Сервер проверяет: A свайпал B? Пока нет.\n"
                   "- Сервер сохраняет свайп A. Сервер сохраняет свайп B.\n\n"
                   "Каждая проверка прошла раньше, чем сохранился встречный свайп. Оба свайпа есть, но никого "
                   "не оповестили. Матч потерян навсегда.\n\n"
                   "Лекарство: сделать \"сохранить мой свайп\" и \"прочитать чужой свайп\" одним атомарным шагом "
                   "(атомарно - значит выполняется целиком или никак, без промежутка). Это работает, только "
                   "если оба свайпа лежат в одном месте. Поэтому строим один ключ из двух id, меньший первым: "
                   "`swipes:123:456`. Свайпает 123 на 456 или наоборот - ключ один и тот же.\n\n"
                   "Ключ живёт в Redis. Lua-скрипт (крошечная программа, которую Redis выполняет как единое "
                   "целое) делает `HSET` моего решения и `HGET` чужого. Если оба \"right\", создаём матч."),
             points=[
                 ("Cassandra can do the same inside one partition (partition key = the pair). It works, but "
                  "a pair partition grows over time and a very active user makes hot partitions, so you need "
                  "cleanup.",
                  "Cassandra умеет то же самое внутри одной партиции (ключ партиции - пара). Это работает, но "
                  "партиция пары растёт со временем, а очень активный пользователь создаёт горячие партиции, "
                  "так что нужна очистка."),
                 ("Cheaper alternative: allow eventual consistency and run a periodic job that finds missed "
                  "pairs and notifies both users. They will not know the difference. This trades consistency "
                  "for availability and is a good point to discuss.",
                  "Дешёвая альтернатива: допустить согласованность в конечном счёте и периодически запускать "
                  "задачу, которая находит пропущенные пары и оповещает обоих. Разницы они не заметят. Это "
                  "обмен согласованности на доступность - хороший повод для обсуждения."),
                 ("Redis is sharded by this key (consistent hashing), so both swipes of a pair always hit the "
                  "same node.",
                  "Redis шардируется по этому ключу (консистентное хеширование), поэтому оба свайпа пары всегда "
                  "попадают на один узел."),
             ]),
        dict(title=("How do we load the stack in under 300 ms?", "Как грузить стопку быстрее 300 мс?"),
             text=("Two tools, and the best design uses both.\n\n"
                   "A geo search index. A normal index sorts by one value. A map needs two. A geospatial index "
                   "(geohash, quadtree or R-tree, which Elasticsearch has built in) cuts the map into cells, so "
                   "a search looks only at the cells near me. Combine it with the age and gender filters in one "
                   "query.\n\n"
                   "Precomputation. A background job runs the search ahead of time and stores the stack in a "
                   "cache. Opening the app is then one cache read. When about 50 of 200 profiles remain, the "
                   "client asks for a refill and the server runs a live search. To the user the stack looks "
                   "endless.\n\n"
                   "The danger is stale profiles: someone moved away, or changed their interests. Fixes: a "
                   "short TTL on the cached stack (under 1 hour), recompute only for recently active users, and "
                   "refresh after the user changes filters or moves far.",
                   "Два инструмента, и лучшее решение использует оба.\n\n"
                   "Гео-индекс для поиска. Обычный индекс сортирует по одному значению, а карте нужны два. "
                   "Геопространственный индекс (geohash, quadtree или R-tree, в Elasticsearch он встроен) "
                   "режет карту на ячейки, и поиск смотрит только ячейки рядом со мной. Его можно объединить "
                   "с фильтрами по возрасту и полу в одном запросе.\n\n"
                   "Предрасчёт. Фоновая задача заранее выполняет поиск и кладёт стопку в кэш. Открытие "
                   "приложения - это одно чтение из кэша. Когда из 200 анкет остаётся около 50, клиент просит "
                   "добавить, и сервер делает живой поиск. Пользователю стопка кажется бесконечной.\n\n"
                   "Опасность - устаревшие анкеты: человек уехал или поменял интересы. Решения: короткий TTL "
                   "кэша (меньше часа), пересчёт только для недавно активных пользователей и обновление после "
                   "смены фильтров или дальней поездки."),
             points=[
                 ("Elasticsearch is a read-optimised search engine, not a main database. Keep the truth in "
                  "SQL, copy changes in batches through CDC.",
                  "Elasticsearch - поисковый движок для чтения, а не основная база. Истину держим в SQL, а "
                  "изменения копируем пачками через CDC."),
             ]),
        dict(title=("How do we avoid showing the same profile twice?",
                    "Как не показывать одну анкету дважды?"),
             text=("Step 1. When the feed is built, ask the Swipe database for everything this user has "
                   "swiped on and filter those people out. The swipe table is partitioned by the swiping user, "
                   "so this reads one partition.\n\n"
                   "Problem: Cassandra replicas may not have the newest swipes yet, so a fresh swipe can be "
                   "missed. Fix: the app itself remembers the last K swipes on the phone and filters them out "
                   "before showing a card. We may assume one user uses one device.\n\n"
                   "Problem 2: a user with a huge history makes the \"already swiped?\" check slow. Fix: a Bloom "
                   "filter. It is a very compact bit array that answers \"definitely not seen\" or \"probably "
                   "seen\". It never says \"not seen\" about someone who was seen. Rarely it says \"seen\" about a "
                   "stranger, so a few profiles are never shown. That is acceptable.",
                   "Шаг 1. При сборке ленты просим базу свайпов выдать всех, кого пользователь уже оценил, и "
                   "отбрасываем их. Таблица свайпов разбита по тому, кто свайпает, поэтому читается одна "
                   "партиция.\n\n"
                   "Проблема: реплики Cassandra могут ещё не иметь самых свежих свайпов, и свежий свайп "
                   "проскочит. Решение: приложение само помнит на телефоне последние K свайпов и убирает эти "
                   "анкеты, прежде чем показать карточку. Можно считать, что пользователь сидит с одного "
                   "устройства.\n\n"
                   "Проблема 2: у пользователя огромная история, и проверка \"уже оценивал?\" замедляется. "
                   "Решение: фильтр Блума. Это очень компактный битовый массив, который отвечает \"точно не "
                   "видел\" или \"возможно видел\". Про увиденного он никогда не скажет \"не видел\". Изредка он "
                   "скажет \"видел\" про незнакомого, и пара анкет не покажется никогда. Это допустимо."),
             points=[
                 ("Build the Bloom filter only for users whose history is big. Rebuilding it after a cache "
                  "failure from the swipe data is possible but costly.",
                  "Строим фильтр Блума только для тех, у кого история большая. Пересобрать его из данных "
                  "свайпов после сбоя кэша можно, но это дорого."),
             ]),
    ],
    hints=[
        ("Where does the feed query spend its time, and what kind of index understands a map?",
         "Где запрос ленты тратит время и какой индекс понимает карту?"),
        ("Walk through two people swiping at the same instant. In which order can the steps run?",
         "Пройдите по ситуации, когда двое свайпают в один момент. В каком порядке могут выполниться шаги?"),
        ("How can the two swipes of one pair be forced onto the same machine?",
         "Как заставить оба свайпа одной пары попасть на одну машину?"),
        ("What does the user feel if a profile comes back after a left swipe? What can the phone itself "
         "remember?",
         "Что чувствует пользователь, если анкета вернулась после свайпа влево? Что может помнить сам телефон?"),
    ],
    rubric=[
        ("Junior: three clear endpoints, a users table and a swipes table, a working feed query and a match "
         "check on swipe.",
         "Начинающий: три понятных запроса, таблицы пользователей и свайпов, рабочий запрос ленты и проверка "
         "матча при свайпе."),
        ("Mid-level: sees that the lat/long query is slow and proposes a geo index; separates swipes into a "
         "write-friendly store; sends push notifications.",
         "Middle: видит, что запрос по широте и долготе медленный, и предлагает гео-индекс; выносит свайпы в "
         "хранилище для записи; шлёт push-уведомления."),
        ("Senior: finds the race on mutual swipes and fixes it with one key per pair and an atomic step; "
         "combines a precomputed feed with live search; handles stale feeds.",
         "Senior: находит гонку на встречных свайпах и чинит её одним ключом на пару и атомарным шагом; "
         "объединяет заранее собранную ленту с живым поиском; решает проблему устаревших лент."),
        ("Staff: argues consistency against availability for matches, designs Redis loss recovery, and uses the "
         "client cache and a Bloom filter with clear trade-offs.",
         "Staff: взвешивает согласованность против доступности для матчей, продумывает восстановление после "
         "потери Redis, использует клиентский кэш и фильтр Блума с понятными компромиссами."),
    ],
    pitfalls=[
        ("Checking for the opposite swipe and saving the swipe as two separate steps, so simultaneous swipes "
         "lose the match.",
         "Проверять встречный свайп и сохранять свой двумя отдельными шагами: при одновременных свайпах матч "
         "теряется."),
        ("Reading the user id from the request body instead of the session token.",
         "Брать id пользователя из тела запроса, а не из токена сессии."),
        ("Running the latitude/longitude range query on every feed load in a normal SQL table.",
         "Выполнять запрос по диапазонам широты и долготы в обычной SQL-таблице при каждой загрузке ленты."),
        ("Caching feeds without a TTL, so users see people who moved away.",
         "Кэшировать ленты без TTL: пользователи видят людей, которые уже уехали."),
    ],
    followups=[
        ("How would you add chat after a match?", "Как бы вы добавили чат после матча?"),
        ("How would you rank the stack instead of showing it in a random order?",
         "Как бы вы ранжировали стопку вместо случайного порядка?"),
        ("How would you detect fake profiles and bots that swipe right on everyone?",
         "Как бы вы находили фейковые анкеты и ботов, которые свайпают вправо на всех?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Phone app", "client"), "s": (1, 0, "One service"),
                       "d": (2, 0, "SQL database", "db")},
                      [("c", "s", "", "both"), ("s", "d", "", "both")], cw=160),
             caption=("The simple version: one service and one database hold profiles and swipes.",
                      "Простая версия: один сервис и одна база хранят и анкеты, и свайпы."),
             after=1),
        dict(svg=arch({"c": (0, 1.5, "Phone app", "client"), "g": (1, 1.5, "API\ngateway", "lb"),
                       "p": (2, 0, "Profile\nservice", "worker"), "pd": (3, 0, "Profile DB", "db"),
                       "es": (3, 1, "Elasticsearch\n(geo index)", "cache"),
                       "w": (2, 2, "Swipe\nservice", "worker"), "sd": (3, 2, "Cassandra", "db"),
                       "pu": (2, 3, "Push\n(APNS / FCM)", "ext")},
                      [("c", "g"), ("g", "p"), ("g", "w"), ("p", "pd", "", "both"), ("w", "sd", "", "both"),
                       ("pd", "es", "CDC", "dash"), ("w", "pu", "match")], cw=150),
             caption=("Split design: profiles in SQL copied by CDC into a geo index, swipes in Cassandra, "
                      "push messages for matches.",
                      "Разделённый дизайн: анкеты в SQL копируются через CDC в гео-индекс, свайпы в Cassandra, "
                      "push-сообщения для матчей."),
             after=2),
        dict(svg=arch({"c": (0, 1.5, "Phone app", "client"), "g": (1, 1.5, "API\ngateway", "lb"),
                       "w": (2, 0, "Swipe\nservice", "worker"), "r": (3, 0, "Redis\n(one key per pair)", "cache"),
                       "sd": (3, 1, "Cassandra", "db"),
                       "f": (2, 2, "Feed\nservice", "worker"), "fc": (3, 2, "Feed cache\n(precomputed)", "cache"),
                       "es": (3, 3, "Elasticsearch\n(live refill)")},
                      [("c", "g"), ("g", "w"), ("g", "f"), ("w", "r", "", "both"),
                       ("r", "sd", "flush", "dash"), ("f", "fc", "", "both"), ("fc", "es", "refill", "dash")],
                      cw=150),
             caption=("Strong design: one Redis key per pair for atomic matching, history in Cassandra, a cached "
                      "stack refilled from the search index.",
                      "Сильный дизайн: один ключ Redis на пару для атомарного матча, история в Cassandra, "
                      "кэшированная стопка, которую пополняет поисковый индекс."),
             after=3),
        dict(svg=sequence(["Person A", "Server", "Database", "Person B"],
                          [(0, 1, "A swipes yes on B"), (3, 1, "B swipes yes on A"),
                           (1, 2, "check: B swiped A?"), (2, 1, "nothing yet", "dash"),
                           (1, 2, "check: A swiped B?"), (2, 1, "nothing yet", "dash"),
                           (1, 2, "save A->B, save B->A"), (1, 1, "match lost")]),
             caption=("The race with two separate steps: both checks run before either swipe is saved, so "
                      "nobody hears about the match.",
                      "Гонка при двух раздельных шагах: обе проверки проходят раньше, чем сохранён любой из "
                      "свайпов, и о матче никто не узнаёт."),
             after="d1"),
        dict(svg=table([["key", "123_swipe", "456_swipe"], ["swipes:123:456", "right", "left"],
                        ["swipes:123:789", "right", "right"]], cw=130, ch=28,
                       marks={(2, 1): "g", (2, 2): "g"}),
             caption=("One Redis hash per pair. The last row has two \"right\" values: that pair is a match "
                      "(highlighted).",
                      "Один хеш Redis на пару. В последней строке два \"right\": эта пара - матч (выделена)."),
             after="d1"),
    ],
)
