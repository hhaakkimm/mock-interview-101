"""Fundamentals: data modeling, framed as fixing the schema of a small social network."""
from figs import *
from sdfigs import *


def _grid(rows, widths, rh=30, size=11):
    """Text table with custom column widths; first row is the header (grey, bold)."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            out.append(rect(x, y, widths[c], rh, "g" if r == 0 else "w"))
            ls = s.split("\n")
            for k, t in enumerate(ls):
                out.append(text(x + widths[c] / 2, y + rh / 2 + (k - (len(ls) - 1) / 2) * (size + 2), t, size,
                                bold=(r == 0)))
            x += widths[c]
        y += rh
    return svg(sum(widths) + 4, y + 2, *out)


TOPIC = dict(
    level="Medium",
    group="Fundamentals",
    topics=["Data modeling", "SQL", "Normalization", "Indexes", "Sharding key"],
    title=("Data Modeling", "Моделирование данных"),
    statement=(
        "A small social network (users write short posts, follow each other and like posts) has a first schema "
        "that one developer put together in an afternoon: a single `posts` table. Each row has the post text, "
        "and also the author's username, email and avatar, plus a `liked_by` column with a list of user ids.\n\n"
        "It has already hurt. A popular user renamed herself and the team had to rewrite 50,000 of her posts. "
        "Nothing stops the same person from liking a post twice. And \"show the latest posts from people I "
        "follow\" takes about 3 seconds.\n\n"
        "Design a better data model: choose the database, define the tables and keys, add indexes, and say what "
        "you would copy (denormalize) on purpose and what you would shard by.",
        "У небольшой социальной сети (пользователи пишут короткие посты, подписываются друг на друга и лайкают "
        "посты) есть первая схема, которую один разработчик собрал за вечер: одна таблица `posts`. В каждой строке "
        "лежит текст поста, а ещё имя автора, его email и аватар, плюс колонка `liked_by` со списком id "
        "пользователей.\n\n"
        "Это уже больно аукнулось. Популярная пользовательница сменила имя, и команде пришлось переписывать 50 "
        "000 её постов. Ничто не мешает одному человеку лайкнуть пост дважды. А запрос \"покажи свежие посты "
        "тех, на кого я подписан\" занимает около 3 секунд.\n\n"
        "Спроектируйте модель данных лучше: выберите базу, определите таблицы и ключи, добавьте индексы и "
        "скажите, что вы скопируете (денормализуете) намеренно и по чему будете шардировать.",
    ),
    examples="""\
Scale / Масштаб:
  10M users, 100M posts (~500 B each) / 10 млн пользователей, 100 млн постов (~500 Б)
  1B likes, 200M follow links (~24 B each) / 1 млрд лайков, 200 млн подписок (~24 Б)
  feed opened ~2,300 times per second / ленту открывают ~2 300 раз в секунду
  ~25 new posts and ~600 likes per second / ~25 новых постов и ~600 лайков в секунду""",
    clarify=[
        ("What can users do? Write posts, follow and unfollow people, like posts, and see a feed of the latest "
         "posts from people they follow. Comments and media are out of scope.",
         "Что могут делать пользователи? Писать посты, подписываться и отписываться, лайкать посты и видеть ленту "
         "свежих постов тех, на кого подписаны. Комментарии и медиа за рамками."),
        ("Which queries matter most? Open the feed, open one user's profile with their posts, and count likes "
         "on a post.",
         "Какие запросы важнее всего? Открыть ленту, открыть профиль пользователя с его постами и посчитать "
         "лайки поста."),
        ("How exact must counters be? A like count a few seconds late is fine. A double like is a bug.",
         "Насколько точны должны быть счётчики? Счётчик лайков с опозданием в пару секунд - нормально. Двойной "
         "лайк - ошибка."),
        ("Is the data still growing fast? Yes, but 5x growth is the planning horizon. Do not design for "
         "10 billion users.",
         "Данные ещё быстро растут? Да, но горизонт планирования - рост в 5 раз. Не нужно проектировать под "
         "10 миллиардов пользователей."),
    ],
    requirements=dict(
        nonfunctional=[
            ("Every fact is stored once: a rename changes one row, not 50,000.",
             "Каждый факт хранится один раз: переименование меняет одну строку, а не 50 000."),
            ("One user can like one post only once, guaranteed by the database.",
             "Один пользователь может лайкнуть пост только один раз, и это гарантирует база."),
            ("The feed opens in well under 100 ms.", "Лента открывается заметно быстрее 100 мс."),
            ("The model fits one database today and has a clear plan for when it does not.",
             "Модель сегодня умещается в одну базу и имеет понятный план на случай, когда перестанет."),
        ],
        estimates=[
            ("Size: posts 100M x 500 B = 50 GB; likes 1B x 24 B = 24 GB; follows 200M x 24 B = about 5 GB; users "
             "10M x 300 B = 3 GB. Total about 80 GB.",
             "Объём: посты 100 млн x 500 Б = 50 ГБ; лайки 1 млрд x 24 Б = 24 ГБ; подписки 200 млн x 24 Б = около 5 "
             "ГБ; пользователи 10 млн x 300 Б = 3 ГБ. Итого около 80 ГБ."),
            ("80 GB fits on one modern database server. So sharding is not needed today, even at 5x growth "
             "(400 GB).",
             "80 ГБ умещаются на одном современном сервере базы. Значит, шардирование сегодня не нужно, даже при "
             "росте в 5 раз (400 ГБ)."),
            ("Load: 10M users x 20 feed opens per day = 200M per day, about 2,300 per second. Writes are small: "
             "about 25 posts and 600 likes per second.",
             "Нагрузка: 10 млн x 20 открытий ленты в день = 200 млн в день, около 2 300 в секунду. Записей мало: "
             "около 25 постов и 600 лайков в секунду."),
        ],
    ),
    api=dict(
        text=("The queries come from the API. Every table and index below exists to make one of these fast.",
              "Запросы берутся из API. Каждая таблица и каждый индекс ниже существует, чтобы ускорить один из них."),
        code="""\
GET  /users/{id}/posts?limit=20     -- a profile
GET  /feed?limit=20                 -- latest posts from people I follow
POST /posts                         -- write a post
PUT  /posts/{id}/like               -- like (idempotent)
PUT  /users/{id}/follow             -- follow (idempotent)""",
    ),
    data_model=dict(
        text=("The target model. Each entity is a table with a system-generated primary key (PK). The two "
              "many-to-many links (follow, like) get their own tables.",
              "Целевая модель. Каждая сущность - это таблица с первичным ключом (PK), который создаёт система. Две "
              "связи многие-ко-многим (подписка, лайк) получают собственные таблицы."),
        code="""\
users    id PK, username UNIQUE, email UNIQUE, avatar_url, created_at
posts    id PK, user_id FK -> users.id, text, like_count, created_at
follows  follower_id FK, followee_id FK, created_at        PK (follower_id, followee_id)
likes    user_id FK, post_id FK, created_at                PK (user_id, post_id)

indexes: posts (user_id, created_at DESC)   -- profile and feed
         follows (followee_id)              -- who follows me
         likes (post_id)                    -- who liked this post""",
    ),
    solutions=[
        dict(name=("Weak: one big table, copies everywhere", "Слабо: одна большая таблица, копии повсюду"),
             text=("Everything lives in `posts`: the text, and also the author's name, email, avatar and a "
                   "`liked_by` list such as `\"5,9,12\"`. One table means no joins, so reading a post is simple.\n\n"
                   "But the same facts are now stored many times, and a list inside a column is not data the "
                   "database can check or search.",
                   "Всё лежит в `posts`: текст, а ещё имя автора, email, аватар и список `liked_by` вроде "
                   "`\"5,9,12\"`. Одна таблица - это ни одного join, поэтому читать пост просто.\n\n"
                   "Но те же факты теперь хранятся много раз, а список внутри колонки - это не те данные, которые "
                   "база умеет проверять и искать."),
             points=[
                 ("Update anomaly: a rename must touch every post of that user. Miss one row and the data "
                  "disagrees with itself.",
                  "Аномалия обновления: переименование должно затронуть каждый пост пользователя. Пропустите одну "
                  "строку, и данные начнут противоречить сами себе."),
                 ("`liked_by` as text cannot enforce \"one like per person\" and grows without limit.",
                  "`liked_by` в виде текста не может гарантировать \"один лайк на человека\" и растёт без "
                  "ограничений."),
                 ("There is nowhere to ask \"who follows whom\", so the feed query has no good form.",
                  "Нет места, где можно спросить \"кто на кого подписан\", поэтому у запроса ленты нет хорошей "
                  "формы."),
             ]),
        dict(name=("Good: a normalized relational schema", "Хорошо: нормализованная реляционная схема"),
             text=("Store each fact in exactly one place, in a relational database such as PostgreSQL.\n\n"
                   "Users, posts, follows and likes become four tables. A post points to its author with a foreign "
                   "key (`posts.user_id`). A follow is one row (`follower_id`, `followee_id`). A like is one row "
                   "(`user_id`, `post_id`), and its primary key is the pair, so the same person cannot like the "
                   "same post twice. Use generated ids, not emails, as primary keys.\n\n"
                   "Then add indexes for the queries from the API, starting from a feed query that joins `follows` "
                   "with `posts`.",
                   "Каждый факт хранится ровно в одном месте, в реляционной базе вроде PostgreSQL.\n\n"
                   "Пользователи, посты, подписки и лайки становятся четырьмя таблицами. Пост ссылается на автора "
                   "через внешний ключ (`posts.user_id`). Подписка - одна строка (`follower_id`, `followee_id`). "
                   "Лайк - одна строка (`user_id`, `post_id`), и первичный ключ - это пара, поэтому один человек "
                   "не может лайкнуть один пост дважды. Первичными ключами делайте сгенерированные id, а не "
                   "email.\n\n"
                   "Затем добавляем индексы под запросы из API, начиная с запроса ленты, который соединяет "
                   "`follows` с `posts`."),
             points=[
                 ("A rename changes one row in `users`. The database itself guarantees unique likes.",
                  "Переименование меняет одну строку в `users`. Уникальность лайков гарантирует сама база."),
                 ("The feed is a join: `posts WHERE user_id IN (people I follow) ORDER BY created_at DESC LIMIT "
                  "20`. Fine for 20 follows, slow for 2,000.",
                  "Лента - это join: `posts WHERE user_id IN (на кого я подписан) ORDER BY created_at DESC LIMIT "
                  "20`. Нормально для 20 подписок, медленно для 2 000."),
                 ("Counting likes with `COUNT(*)` on 1B rows is too slow to do on every page view.",
                  "Считать лайки через `COUNT(*)` по 1 млрд строк слишком медленно, чтобы делать это при каждом "
                  "показе."),
             ]),
        dict(name=("Strong: normalized truth, denormalized speed", "Сильно: нормализованная правда, денормализованная скорость"),
             text=("Keep the normalized tables as the source of truth. Then copy data only where a measured read "
                   "problem needs it.\n\n"
                   "Put a `like_count` column on `posts`, so showing a post needs no counting. Build a ready-made "
                   "feed in a cache: for each user a Redis list of the latest post ids, filled when people post. "
                   "The feed becomes one cache read. If the cache is wrong or lost, we rebuild it from the clean "
                   "tables.\n\n"
                   "Today 80 GB fits on one machine, so we do not shard. When we must, we shard by `user_id`, so one "
                   "user's posts stay together.",
                   "Нормализованные таблицы остаются источником правды. Копируем данные только там, где этого "
                   "требует измеренная проблема чтения.\n\n"
                   "Добавляем в `posts` колонку `like_count`, чтобы для показа поста не нужно было считать. "
                   "Готовую ленту строим в кэше: для каждого пользователя список Redis из id свежих постов, который "
                   "заполняется, когда люди пишут. Лента превращается в одно чтение из кэша. Если кэш ошибся или "
                   "потерян, мы пересобираем его из чистых таблиц.\n\n"
                   "Сегодня 80 ГБ помещаются на одну машину, поэтому не шардируем. Когда придётся, будем "
                   "шардировать по `user_id`, чтобы посты одного пользователя лежали вместе."),
             points=[
                 ("A viral post can get thousands of likes per second on one row. Buffer counter updates (in Redis) "
                  "and write them to the row in batches.",
                  "Вирусный пост может получать тысячи лайков в секунду на одной строке. Буферизуйте обновления "
                  "счётчика (в Redis) и записывайте их в строку пачками."),
                 ("The copy may be a few seconds stale. That is acceptable for a feed and a counter, which we agreed "
                  "on in the clarifying questions.",
                  "Копия может отставать на пару секунд. Для ленты и счётчика это допустимо, мы это согласовали в "
                  "уточняющих вопросах."),
             ]),
    ],
    deep_dives=[
        dict(title=("Which kind of database?", "Какой тип базы выбрать?"),
             text=("Default to a relational database (PostgreSQL). It stores tables with fixed columns, links them "
                   "with keys and gives ACID transactions. Most interview problems have clear entities and "
                   "relations, which fits. Its reputation for \"not scaling\" is overrated: read replicas, "
                   "caching and sharding take it very far, and very big companies run on relational systems.\n\n"
                   "Pick another type only when the requirements point to it. A document database (MongoDB) "
                   "for data whose shape changes all the time. A key-value store (Redis, DynamoDB) for lookups by one "
                   "key. A wide-column store (Cassandra) for huge write streams such as logs and sensor data. A "
                   "graph database (Neo4j) almost never: even big social networks keep their follow graph in "
                   "MySQL.",
                   "По умолчанию берите реляционную базу (PostgreSQL). Она хранит таблицы с фиксированными "
                   "колонками, связывает их ключами и даёт ACID-транзакции. В большинстве задач на интервью есть "
                   "понятные сущности и связи, и это подходит. Репутация \"плохо масштабируется\" преувеличена: "
                   "реплики для чтения, кэш и шардирование уводят её очень далеко, и очень большие компании "
                   "работают на реляционных системах.\n\n"
                   "Другой тип берите, только когда требования на него указывают. Документная база (MongoDB) - для "
                   "данных, форма которых постоянно меняется. Хранилище ключ-значение (Redis, DynamoDB) - для "
                   "поиска по одному ключу. Колоночное хранилище (Cassandra) - для огромных потоков записи, вроде "
                   "логов и данных датчиков. Графовая база (Neo4j) - почти никогда: даже крупные соцсети держат "
                   "граф подписок в MySQL."),
             points=[
                 ("Do not choose an exotic database to look clever. Say why the default is enough.",
                  "Не выбирайте экзотическую базу, чтобы казаться умным. Скажите, почему стандартной достаточно."),
                 ("Using two is normal: SQL as the source of truth plus Redis in front for hot reads.",
                  "Использовать две - нормально: SQL как источник правды и Redis спереди для горячих чтений."),
             ]),
        dict(title=("When do we normalize, and when do we copy data on purpose?",
                    "Когда нормализуем, а когда копируем данные намеренно?"),
             text=("Normalizing means each fact lives in one place. The username lives only in `users`. A rename "
                   "touches one row, and the data cannot disagree with itself. Start every design this way.\n\n"
                   "Denormalizing means copying a fact so that a read gets cheaper. It buys speed and costs "
                   "consistency: now every copy must be updated.\n\n"
                   "Good reasons to copy: a counter you read far more than you change (`like_count`); a snapshot "
                   "that must not change later (the price on an order, the username shown in an old message); "
                   "reports and search indexes. A neat trick is to leave the tables clean and copy only into the "
                   "cache: your source of truth stays normalized and the cache holds ready-made views.",
                   "Нормализация означает, что каждый факт живёт в одном месте. Имя пользователя лежит только в "
                   "`users`. Переименование трогает одну строку, и данные не могут противоречить сами себе. С "
                   "этого начинайте любой дизайн.\n\n"
                   "Денормализация означает копирование факта, чтобы чтение стало дешевле. Она покупает скорость и "
                   "платит согласованностью: теперь надо обновлять каждую копию.\n\n"
                   "Хорошие причины копировать: счётчик, который читают гораздо чаще, чем меняют (`like_count`); "
                   "снимок, который не должен меняться потом (цена в заказе, имя в старом сообщении); отчёты и "
                   "поисковые индексы. Удобный приём - оставить таблицы чистыми и копировать только в кэш: "
                   "источник правды остаётся нормализованным, а кэш хранит готовые представления."),
             points=[
                 ("Always say the price of a copy: \"who updates it, and what if it is late?\"",
                  "Всегда называйте цену копии: \"кто её обновляет и что будет, если она опоздала?\""),
                 ("Tie it to a requirement: \"the feed must open in 100 ms, so I will cache a ready feed\".",
                  "Привязывайте к требованию: \"лента должна открываться за 100 мс, поэтому я закэширую готовую "
                  "ленту\"."),
             ]),
        dict(title=("How do indexes and the shard key follow the queries?",
                    "Как индексы и ключ шардирования следуют за запросами?"),
             text=("Start from the API. For each endpoint ask: \"which query does it run?\" Then add the index "
                   "that makes that query cheap.\n\n"
                   "An index is a sorted lookup structure, like the index of a book: the database jumps to the "
                   "right place instead of reading every row. A composite index `(user_id, created_at DESC)` "
                   "finds one user's latest posts with no sorting. Indexes are not free: each one uses disk (a few "
                   "GB here) and slows every write a little. Add only the ones a query needs.\n\n"
                   "If data ever outgrows one machine, shard by the main access pattern. Our main pattern is "
                   "\"posts of one user\", so shard by `user_id`: one user's posts sit on one shard. Sharding by "
                   "time looks tempting for \"recent posts\", but then all new writes hit the newest shard (a hot "
                   "shard). The shard key is hard to change later, so choose it carefully. A feed reads many users, "
                   "so it touches many shards: another reason to cache it.",
                   "Начинайте с API. Для каждого эндпоинта спросите: \"какой запрос он выполняет?\" Затем "
                   "добавьте индекс, который делает этот запрос дешёвым.\n\n"
                   "Индекс - это отсортированная структура поиска, как оглавление книги: база сразу прыгает в "
                   "нужное место, а не читает каждую строку. Составной индекс `(user_id, created_at DESC)` находит "
                   "свежие посты одного пользователя без сортировки. Индексы не бесплатны: каждый занимает диск "
                   "(здесь несколько ГБ) и чуть замедляет каждую запись. Добавляйте только те, что нужны "
                   "запросам.\n\n"
                   "Если данные когда-нибудь перестанут помещаться на одну машину, шардируйте по основному "
                   "шаблону доступа. У нас основной шаблон - \"посты одного пользователя\", поэтому шардируем по "
                   "`user_id`: посты одного пользователя лежат на одном шарде. Шардирование по времени "
                   "кажется заманчивым для \"свежих постов\", но тогда все новые записи бьют в самый новый шард "
                   "(горячий шард). Ключ шардирования потом сложно менять, поэтому выбирайте его внимательно. Лента "
                   "читает многих пользователей, значит, затрагивает много шардов: ещё одна причина кэшировать её."),
             ),
    ],
    hints=[
        ("Which facts are repeated in every row of the first table? What happens when one of them changes?",
         "Какие факты повторяются в каждой строке первой таблицы? Что происходит, когда один из них меняется?"),
        ("A user can like many posts and a post can have many likes. How do you store that, and what should be "
         "the primary key?",
         "Пользователь может лайкнуть много постов, и у поста может быть много лайков. Как это хранить и каким "
         "должен быть первичный ключ?"),
        ("Take `GET /feed`. Write the query. Which index would make it fast?",
         "Возьмите `GET /feed`. Напишите запрос. Какой индекс его ускорит?"),
        ("The feed is slow even with indexes. What would you copy, where, and how stale may it be?",
         "Лента медленная даже с индексами. Что вы скопируете, куда и насколько устаревшей она может быть?"),
    ],
    rubric=[
        ("Junior: splits the data into users, posts, follows and likes, and uses primary and foreign keys.",
         "Начинающий: делит данные на пользователей, посты, подписки и лайки и использует первичные и внешние "
         "ключи."),
        ("Mid-level: chooses SQL with a reason, models many-to-many with a join table and a composite key, and "
         "adds an index per query.",
         "Middle: выбирает SQL с обоснованием, моделирует многие-ко-многим через связующую таблицу с составным "
         "ключом и добавляет индекс под каждый запрос."),
        ("Senior: starts normalized and denormalizes on purpose (counter, cached feed) while naming the "
         "consistency cost.",
         "Senior: начинает с нормализации и денормализует намеренно (счётчик, кэш ленты), называя цену по "
         "согласованности."),
        ("Staff: computes that 80 GB needs no sharding yet, picks the shard key from the access pattern, and "
         "foresees hot rows and hot shards.",
         "Staff: считает, что 80 ГБ пока не требуют шардирования, выбирает ключ шардирования по шаблону доступа и "
         "предвидит горячие строки и горячие шарды."),
    ],
    pitfalls=[
        ("Picking a graph or document database to look clever when SQL fits the problem.",
         "Брать графовую или документную базу, чтобы выглядеть умным, когда SQL подходит."),
        ("Storing lists inside a column (`liked_by = \"5,9,12\"`) instead of a link table.",
         "Хранить списки внутри колонки (`liked_by = \"5,9,12\"`) вместо связующей таблицы."),
        ("Denormalizing from the start, so every update has to fix many copies.",
         "Денормализовать с самого начала, так что каждое обновление приходится исправлять во многих копиях."),
        ("Sharding before checking the size (80 GB fits on one machine), or sharding by time and creating a hot "
         "shard.",
         "Шардировать, не проверив объём (80 ГБ помещаются на одну машину), или шардировать по времени и получить "
         "горячий шард."),
    ],
    followups=[
        ("How would you handle a celebrity with 10 million followers when you build the cached feeds?",
         "Как быть со знаменитостью с 10 миллионами подписчиков, когда вы строите кэшированные ленты?"),
        ("How would you add comments and media to the model?",
         "Как добавить в модель комментарии и медиа?"),
        ("How would you change the schema without downtime when you need a new column on a 100M-row table?",
         "Как изменить схему без простоя, если нужна новая колонка в таблице на 100 млн строк?"),
    ],
    figures=[
        dict(svg=_grid([["id", "username", "email", "text", "liked_by"],
                        ["1", "john_doe", "john@x.com", "Hello!", "5,9,12"],
                        ["2", "john_doe", "john@x.com", "My 1st post", "5"],
                        ["3", "jane_doe", "jane@x.com", "Hi all", "1,1,7"]],
                       [40, 100, 100, 110, 90]),
             caption=("The first draft. The same username and email repeat in every row, and `liked_by` is a text "
                      "list (even with user 1 listed twice).",
                      "Первый вариант. Одни и те же имя и email повторяются в каждой строке, а `liked_by` - "
                      "текстовый список (причём пользователь 1 записан дважды)."),
             after="question"),
        dict(svg=arch({"u": (0, 0, "users"), "p": (1, 0, "posts"), "f": (0, 1, "follows"), "l": (1, 1, "likes")},
                      [("u", "p", "1 : N\nposts.user_id"), ("u", "f", "N : M\nfollower / followee"),
                       ("u", "l", "likes.user_id"), ("p", "l", "likes.post_id")],
                      cw=230, rh=100),
             caption=("The normalized model. `follows` and `likes` are link tables that turn \"many to many\" into "
                      "rows with a composite primary key.",
                      "Нормализованная модель. `follows` и `likes` - связующие таблицы, превращающие \"многие ко "
                      "многим\" в строки с составным первичным ключом."),
             after=2),
        dict(svg=_grid([["Type", "Pick it when", "Example"],
                        ["Relational", "default: clear entities and links", "PostgreSQL"],
                        ["Document", "shape changes all the time", "MongoDB"],
                        ["Key-value", "lookup by one key, cache", "Redis, DynamoDB"],
                        ["Wide-column", "huge write streams, logs", "Cassandra"],
                        ["Graph", "almost never in interviews", "Neo4j"]],
                       [100, 230, 130]),
             caption=("Database types and when to pick them. Start with relational.",
                      "Типы баз данных и когда их выбирать. Начинайте с реляционной."),
             after="d1"),
        dict(svg=arch({"a": (0, 0.6, "App server", "worker"), "p": (1.6, 0, "PostgreSQL\n(source of truth)", "db"),
                       "r": (1.6, 1.4, "Redis\n(ready feeds)", "cache")},
                      [("a", "p", "write post", "both"), ("p", "r", "build feed", "dash"), ("a", "r", "read feed", "both")],
                      cw=190, rh=96, bh=54),
             caption=("Clean tables hold the truth. The cache holds a copy shaped for fast reads and can be rebuilt "
                      "at any time.",
                      "Чистые таблицы хранят правду. Кэш хранит копию, подогнанную под быстрое чтение, и его можно "
                      "пересобрать в любой момент."),
             after="d2"),
        dict(svg=_grid([["API call", "Query", "Index that helps"],
                        ["GET /users/{id}/posts", "posts of one user, newest first", "posts (user_id, created_at DESC)"],
                        ["GET /feed", "posts of people I follow", "follows PK (follower_id, ...) + above"],
                        ["who liked this?", "likes of one post", "likes (post_id)"],
                        ["did I like it?", "one exact pair", "primary key (user_id, post_id)"]],
                       [130, 170, 230], rh=34),
             caption=("Every index answers a query that comes from the API.",
                      "Каждый индекс отвечает на запрос, который приходит из API."),
             after="d3"),
    ],
)
