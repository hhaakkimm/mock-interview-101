"""Design Instagram: posts with big media, follows, and a fast chronological feed (fan-out on write + hybrid)."""
from figs import *
from sdfigs import *

BIG = dict(cw=170, bw=104, bh=52, rh=92)

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Social feed", "Fan-out", "Large files and CDN", "Scaling reads"],
    title=("Design Instagram", "Дизайн Instagram"),
    statement=(
        "Design a simplified Instagram. A user can publish a post with a photo or a video and a short caption. "
        "Users can follow other users. The home screen is a feed: the posts of everyone you follow, newest first.\n\n"
        "The system is huge: hundreds of millions of people open the feed every day, and a few accounts have "
        "tens of millions of followers.",
        "Спроектируйте упрощённый Instagram. Пользователь публикует пост с фото или видео и короткой подписью. "
        "Пользователи могут подписываться друг на друга. Главный экран - это лента: посты всех, на кого вы "
        "подписаны, сначала новые.\n\n"
        "Система огромная: сотни миллионов людей открывают ленту каждый день, а у некоторых аккаунтов десятки "
        "миллионов подписчиков.",
    ),
    examples="""\
Scale / Масштаб:
  500M daily active users / 500 млн активных пользователей в день
  100M new posts per day / 100 млн новых постов в день
  photo up to 8 MB, video up to 4 GB / фото до 8 МБ, видео до 4 ГБ
  feed < 500 ms, new post visible within 2 min / лента < 500 мс, новый пост виден за 2 мин""",
    clarify=[
        ("Do we need likes, comments, search, stories or live video? No, they are out of scope.",
         "Нужны ли лайки, комментарии, поиск, истории и прямые эфиры? Нет, это за рамками задачи."),
        ("How is the feed ordered? Newest first. No ranking by machine learning.",
         "В каком порядке лента? Сначала новые. Ранжирования машинным обучением нет."),
        ("What matters more, availability or consistency? Availability. A new post may appear in followers' feeds "
         "up to 2 minutes late.",
         "Что важнее: доступность или консистентность? Доступность. Новый пост может появиться в лентах "
         "подписчиков с опозданием до 2 минут."),
        ("How big can media be? Photos up to 8 MB, videos up to 4 GB, so uploads need special care.",
         "Какого размера бывает медиа? Фото до 8 МБ, видео до 4 ГБ, поэтому загрузке нужно особое внимание."),
    ],
    requirements=dict(
        functional=[
            ("Create a post with a photo or video and a caption.",
             "Создать пост с фото или видео и подписью."),
            ("Follow another user (a one-way relation: I follow her, she does not have to follow me).",
             "Подписаться на пользователя (связь в одну сторону: я на неё подписан, а она на меня необязательно)."),
            ("See a feed of posts from followed users, newest first, page by page.",
             "Видеть ленту постов из подписок, сначала новые, постранично."),
        ],
        nonfunctional=[
            ("Highly available. Eventual consistency is fine (up to 2 minutes).",
             "Высокая доступность. Согласованность в конечном счёте допустима (до 2 минут)."),
            ("Feed responds in under 500 ms.", "Лента отвечает быстрее 500 мс."),
            ("Photos and videos open almost instantly, anywhere in the world.",
             "Фото и видео открываются почти мгновенно в любой точке мира."),
            ("Scales to 500 million daily active users.", "Масштабируется до 500 млн активных пользователей в день."),
        ],
        estimates=[
            ("Posts: 100M per day / 100,000 seconds = about 1,000 new posts per second. Writes are modest.",
             "Посты: 100 млн в день / 100 000 секунд = около 1 000 новых постов в секунду. Записей немного."),
            ("Feed reads: 500M users x 5 refreshes = 2.5B per day, about 25,000 per second on average. Evening peaks "
             "are several times higher, so plan for about 150,000 per second.",
             "Чтения ленты: 500 млн пользователей x 5 обновлений = 2,5 млрд в день, около 25 000 в секунду в "
             "среднем. Вечерние пики в несколько раз выше, поэтому закладываем около 150 000 в секунду."),
            ("Storage: media 100M x 2 MB = 200 TB per day, about 730 PB in 10 years. Metadata 100M x 1 KB = 100 GB "
             "per day. Media lives in a blob store, not in the database.",
             "Хранилище: медиа 100 млн x 2 МБ = 200 ТБ в день, около 730 ПБ за 10 лет. Метаданные 100 млн x 1 КБ = "
             "100 ГБ в день. Медиа лежит в blob-хранилище, а не в базе."),
        ],
    ),
    api=dict(
        text=("Three endpoints, one per requirement. The user id comes from the login token, never from the body. "
              "The media bytes do not go through our servers: the client uploads them directly to the blob store "
              "using a temporary upload link (a presigned URL).",
              "Три запроса, по одному на требование. Id пользователя берётся из токена входа, а не из тела "
              "запроса. Сами байты медиа не идут через наши серверы: клиент загружает их прямо в blob-хранилище по "
              "временной ссылке для загрузки (presigned URL)."),
        code="""\
POST /posts
{ "caption": "My cool photo!", "media_type": "photo" }
-> { "post_id": "p1", "upload_url": "https://blob.../p1?signature=..." }

POST /follows
{ "followed_id": "u456" }

GET /feed?cursor={cursor}&limit=20
-> { "posts": [ ... ], "next_cursor": "..." }    // cursor, not page number""",
    ),
    data_model=dict(
        text=("Metadata sits in a key-value store such as DynamoDB (any scalable database works). Keys are chosen "
              "for the questions we ask: \"posts of user X, newest first\" and \"who does user X follow\". The "
              "ready-made feeds live in Redis.",
              "Метаданные лежат в key-value хранилище вроде DynamoDB (подойдёт любая масштабируемая база). Ключи "
              "выбираем под вопросы, которые задаём: \"посты пользователя X, сначала новые\" и \"на кого "
              "подписан X\". Готовые ленты лежат в Redis."),
        code="""\
posts      partition key: user_id   sort key: created_at + post_id
           caption, media_key, media_status (pending | ready)
follows    partition key: follower_id   sort key: followed_id
           + index by followed_id  ("who follows X?")
Redis      feed:{user_id}   sorted set: member = post_id, score = timestamp
           post:{post_id}   hash: short-lived copy of post metadata""",
    ),
    solutions=[
        dict(name=("Weak: build the feed when the user asks (fan-out on read)",
                   "Слабо: собирать ленту в момент запроса (fan-out on read)"),
             text=("On a feed request, the Post service reads the list of followed users, asks the Posts table for "
                   "the recent posts of each one, merges everything and sorts by time. Indexes (the keys above) "
                   "keep each single query fast.\n\n"
                   "\"Fan-out\" means one event spreading into many operations. Here the spread happens on every "
                   "read. It is simple and correct, but expensive.",
                   "При запросе ленты сервис постов читает список подписок, для каждого подписанного спрашивает у "
                   "таблицы постов свежие посты, склеивает всё и сортирует по времени. Индексы (ключи выше) делают "
                   "каждый отдельный запрос быстрым.\n\n"
                   "\"Fan-out\" - это когда одно событие разворачивается во много операций. Здесь разворот "
                   "происходит при каждом чтении. Просто и правильно, но дорого."),
             points=[
                 ("A user following 1,000 accounts costs 1,000 queries per refresh. At 150,000 refreshes per second "
                  "that is about 150 million queries per second.",
                  "Пользователь с 1 000 подписок - это 1 000 запросов на одно обновление. При 150 000 обновлений в "
                  "секунду выходит около 150 млн запросов в секунду."),
                 ("Two people who follow the same accounts repeat the same work. Latency depends on how many "
                  "accounts you follow, so it is unpredictable.",
                  "Двое с одинаковыми подписками повторяют одну и ту же работу. Время ответа зависит от числа "
                  "подписок, поэтому оно непредсказуемо."),
                 ("A cache in front of the Posts table helps, but the cache would need to be huge and we still do "
                  "the merge on every request. It treats the symptom, not the cause.",
                  "Кэш перед таблицей постов помогает, но он должен быть огромным, а склейку мы всё равно делаем на "
                  "каждый запрос. Это лечение симптома, а не причины."),
             ]),
        dict(name=("Good: precompute feeds (fan-out on write)",
                   "Хорошо: заранее готовить ленты (fan-out on write)"),
             text=("Move the work to the moment of posting, because posts are 25 times rarer than feed reads. When "
                   "someone publishes, the Post service saves the post and puts its id on a queue. A queue is a "
                   "line of messages: the sender drops a message and moves on, workers take messages one by one.\n\n"
                   "Fan-out workers take the message, look up all followers, and add the post id to each follower's "
                   "feed. Each feed is a Redis sorted set (a list kept ordered by a score, here the timestamp). A "
                   "feed request is now one fast Redis read of the top 20 ids. Then we hydrate: turn ids into full "
                   "posts using a short-lived Redis cache of post metadata, and read the misses from the database "
                   "in one batch.",
                   "Переносим работу на момент публикации, ведь постов в 25 раз меньше, чем чтений ленты. Когда "
                   "кто-то публикует, сервис постов сохраняет пост и кладёт его id в очередь. Очередь - это "
                   "вереница сообщений: отправитель бросил сообщение и пошёл дальше, а воркеры берут сообщения по "
                   "одному.\n\n"
                   "Воркеры fan-out берут сообщение, находят всех подписчиков и добавляют id поста в ленту каждого. "
                   "Лента - это sorted set в Redis (список, упорядоченный по оценке, у нас это время). Теперь запрос "
                   "ленты - одно быстрое чтение 20 верхних id из Redis. Затем гидратация: превращаем id в полные "
                   "посты через короткоживущий кэш метаданных в Redis, а промахи читаем из базы одним пакетом."),
             points=[
                 ("Reads become cheap and predictable. The queue absorbs bursts, and 2 minutes of lag is allowed.",
                  "Чтения дешёвые и предсказуемые. Очередь сглаживает всплески, а отставание в 2 минуты допустимо."),
                 ("Problem: a celebrity with 50 million followers turns one post into 50 million Redis writes. That "
                  "is write amplification.",
                  "Проблема: у знаменитости 50 млн подписчиков, и один пост превращается в 50 млн записей в Redis. "
                  "Это усиление записи."),
             ]),
        dict(name=("Strong: hybrid feed + direct media upload and CDN",
                   "Сильно: гибридная лента + прямая загрузка медиа и CDN"),
             text=("Use fan-out on write for ordinary authors and fan-out on read for celebrities. Pick a "
                   "threshold, say 100,000 followers. A post from an author below it is pushed into followers' "
                   "feeds. A post from a celebrity is only saved. When you open your feed, the server takes your "
                   "precomputed feed from Redis, also fetches the recent posts of the few celebrities you follow, "
                   "and merges the two lists by time.\n\n"
                   "Media is a separate path: upload straight to a blob store in chunks, and deliver through a CDN "
                   "(see the deep dives).",
                   "Для обычных авторов используем fan-out on write, для знаменитостей - fan-out on read. Выбираем "
                   "порог, скажем 100 000 подписчиков. Пост автора ниже порога рассылается в ленты подписчиков. Пост "
                   "знаменитости только сохраняется. Когда вы открываете ленту, сервер берёт вашу готовую ленту из "
                   "Redis, дополнительно достаёт свежие посты нескольких знаменитостей, на которых вы подписаны, и "
                   "склеивает два списка по времени.\n\n"
                   "Медиа идёт отдельным путём: загрузка напрямую в blob-хранилище кусками и раздача через CDN "
                   "(см. углубления)."),
             points=[
                 ("The threshold needs tuning. Too low: write amplification stays. Too high: too many users pay "
                  "the read-time merge.",
                  "Порог нужно подбирать. Слишком низкий: усиление записи остаётся. Слишком высокий: слишком много "
                  "пользователей платят за склейку при чтении."),
                 ("People who follow many celebrities get slightly slower feeds. Cache celebrity posts to soften "
                  "this. Instagram uses a similar hybrid.",
                  "У тех, кто подписан на многих знаменитостей, лента чуть медленнее. Кэшируйте посты "
                  "знаменитостей, чтобы смягчить это. Похожий гибрид использует сам Instagram."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we publish and read feeds without losing data?",
                    "Как публиковать и читать ленты, ничего не теряя?"),
             text=("Walk through the hybrid design with its failure modes.\n\n"
                   "On a post: save metadata, put `post_id` on the queue, return success. If a fan-out worker dies, "
                   "the message is not acknowledged and the queue gives it to another worker. A repeated add to a "
                   "sorted set is harmless (the same member is simply set again), so retries are safe.\n\n"
                   "Redis is memory, so it can be lost. Keep it replicated, and remember that a feed is only a "
                   "copy: if a feed is lost, rebuild it from `follows` and `posts`. Use a cursor (the timestamp and "
                   "id of the last post seen) for paging, because new posts arrive while the user scrolls and page "
                   "numbers would show duplicates.",
                   "Пройдём гибридный дизайн вместе с режимами отказа.\n\n"
                   "При публикации: сохранить метаданные, положить `post_id` в очередь, ответить успехом. Если "
                   "воркер fan-out упал, сообщение не подтверждено, и очередь отдаст его другому воркеру. Повторное "
                   "добавление в sorted set безвредно (тот же элемент просто выставляется снова), поэтому повторы "
                   "безопасны.\n\n"
                   "Redis - это память, её можно потерять. Держите реплики и помните, что лента - всего лишь копия: "
                   "если лента потеряна, пересоберите её из `follows` и `posts`. Для страниц используйте курсор "
                   "(время и id последнего увиденного поста), потому что новые посты приходят, пока пользователь "
                   "листает, а номера страниц дали бы дубли."),
             points=[
                 ("Posts are 25 times rarer than reads, so doing the work at write time is a good deal.",
                  "Постов в 25 раз меньше, чем чтений, поэтому работать при записи выгодно."),
                 ("Edit or delete a post: invalidate its `post:{id}` cache entry instead of touching every feed.",
                  "Изменение или удаление поста: сбросьте запись `post:{id}` в кэше, а не трогайте каждую ленту."),
             ]),
        dict(title=("How do we upload a 4 GB video reliably?", "Как надёжно загрузить видео на 4 ГБ?"),
             text=("One HTTP request cannot carry 4 GB comfortably, and our servers should not carry it at all. So:\n\n"
                   "- Step 1: The client calls `POST /posts`. We save the post with `media_status = pending` and return a "
                   "presigned URL, a temporary link that lets the client write one file straight into the blob "
                   "store (S3).\n"
                   "- Step 2: The client uploads in chunks (multipart upload). If the network drops, it resends only the "
                   "missing chunks.\n"
                   "- Step 3: When the last chunk arrives, the blob store itself sends an event to a background job, which "
                   "sets `media_status = ready`.\n\n"
                   "The server-driven step 3 is more reliable than trusting the client to say \"I am done\". Only "
                   "ready posts are fanned out into feeds.",
                   "Один HTTP-запрос неудобно гонять на 4 ГБ, а наши серверы не должны гонять их вообще. Поэтому:\n\n"
                   "- Шаг 1: Клиент вызывает `POST /posts`. Мы сохраняем пост с `media_status = pending` и возвращаем "
                   "presigned URL - временную ссылку, по которой клиент записывает один файл прямо в "
                   "blob-хранилище (S3).\n"
                   "- Шаг 2: Клиент грузит файл кусками (multipart upload). Если сеть оборвалась, он досылает только "
                   "недостающие куски.\n"
                   "- Шаг 3: Когда приходит последний кусок, само хранилище шлёт событие фоновой задаче, и та ставит "
                   "`media_status = ready`.\n\n"
                   "Шаг 3, который запускает сервер, надёжнее, чем верить клиенту, что \"я закончил\". В ленты "
                   "рассылаются только готовые посты."),
             points=[
                 ("App servers never touch the bytes, so uploads do not eat their bandwidth or CPU.",
                  "Серверы приложения не трогают байты, поэтому загрузки не съедают их канал и процессор."),
             ]),
        dict(title=("How do photos and videos load instantly everywhere?",
                    "Как фото и видео грузятся мгновенно по всему миру?"),
             text=("Serving files straight from the blob store is slow for far-away users (a Singapore user reading "
                   "from a US region waits seconds) and expensive. Put a CDN in front. A CDN is a network of cache "
                   "servers around the world: the first viewer in a region causes a fetch from the blob store, and "
                   "everyone after gets the file from a nearby edge.\n\n"
                   "Go one step further and make variants. After upload, a media processing job creates several "
                   "sizes of each photo (and WebP format) and several qualities of each video, with adaptive "
                   "streaming, where the player switches quality by network speed. The CDN serves the variant that "
                   "fits the phone. The cost is more storage and a processing step before a post becomes ready.",
                   "Отдавать файлы прямо из blob-хранилища медленно для далёких пользователей (житель Сингапура, "
                   "читающий из американского региона, ждёт секунды) и дорого. Ставим перед ним CDN. CDN - это сеть "
                   "кэширующих серверов по всему миру: первый зритель в регионе вызывает загрузку из хранилища, а "
                   "все следующие получают файл с ближайшего edge.\n\n"
                   "Идём дальше и делаем варианты. После загрузки задача обработки медиа создаёт несколько "
                   "размеров каждого фото (и формат WebP) и несколько качеств каждого видео с адаптивным "
                   "стримингом: плеер сам переключает качество по скорости сети. CDN отдаёт вариант, подходящий "
                   "телефону. Цена - больше места и шаг обработки перед тем, как пост станет готовым."),
             points=[
                 ("Old media rarely gets viewed, so move it to cheaper storage tiers to save money.",
                  "Старое медиа смотрят редко, поэтому переносите его на более дешёвые уровни хранения."),
             ]),
    ],
    hints=[
        ("How many database queries does one feed refresh cost if you follow 1,000 accounts? Multiply by 150,000 "
         "refreshes per second.",
         "Сколько запросов к базе стоит одно обновление ленты при 1 000 подписок? Умножьте на 150 000 обновлений "
         "в секунду."),
        ("Posts are 25 times rarer than feed reads. Which of the two should do more work?",
         "Постов в 25 раз меньше, чем чтений ленты. Кто из двоих должен делать больше работы?"),
        ("What happens when an account with 50 million followers posts?",
         "Что произойдёт, когда публикует аккаунт с 50 млн подписчиков?"),
        ("Why should a 4 GB video never pass through your app servers?",
         "Почему видео на 4 ГБ не должно проходить через серверы приложения?"),
    ],
    rubric=[
        ("Junior: three endpoints, a posts table, a follows table, and a simple feed query that merges followed "
         "users' posts.",
         "Начинающий: три запроса, таблицы постов и подписок и простой запрос ленты, склеивающий посты из "
         "подписок."),
        ("Mid-level: sees that fan-out on read does not scale, proposes precomputed feeds in Redis with a queue, "
         "stores media in a blob store.",
         "Middle: видит, что fan-out on read не масштабируется, предлагает готовые ленты в Redis с очередью, "
         "хранит медиа в blob-хранилище."),
        ("Senior: finds the celebrity problem and designs the hybrid, uses presigned and multipart uploads, adds a "
         "CDN, and does the math (150K reads per second, 730 PB).",
         "Senior: находит проблему знаменитостей и проектирует гибрид, использует presigned и multipart загрузку, "
         "добавляет CDN и считает цифры (150 тыс. чтений в секунду, 730 ПБ)."),
        ("Staff: handles Redis durability and feed rebuild, tunes the threshold, plans media variants and cold "
         "storage, and explains what to monitor (fan-out lag, cache hit rate).",
         "Staff: продумывает надёжность Redis и пересборку лент, подбирает порог, планирует варианты медиа и "
         "холодное хранилище, называет что мониторить (отставание fan-out, hit rate кэша)."),
    ],
    pitfalls=[
        ("Fan-out on write for everyone: one celebrity post melts the system.",
         "Fan-out on write для всех: один пост знаменитости убивает систему."),
        ("Sending big uploads through app servers instead of presigned URLs and chunks.",
         "Пускать большие загрузки через серверы приложения вместо presigned URL и кусков."),
        ("Paging the feed with page numbers, so scrolling shows duplicates or skips posts.",
         "Листать ленту номерами страниц, из-за чего при прокрутке появляются дубли или пропуски."),
        ("Treating Redis feeds as the only copy of the truth.",
         "Считать ленты в Redis единственной копией правды."),
    ],
    followups=[
        ("How would you add likes and a like counter for a post with millions of likes?",
         "Как добавить лайки и счётчик лайков для поста с миллионами лайков?"),
        ("How would the design change for a ranked feed instead of a chronological one?",
         "Как изменится дизайн для ранжированной ленты вместо хронологической?"),
        ("How would you add stories that disappear after 24 hours?",
         "Как добавить истории, которые исчезают через 24 часа?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 1, "Client", "client"), "ps": (1, 1, "Post service", "worker"),
                       "pd": (2, 0, "Posts\n(by user)", "db"), "fl": (2, 2, "Follows", "db")},
                      [("c", "ps", "GET /feed", "both"), ("ps", "fl", "1. follows?", "both"),
                       ("ps", "pd", "2. posts of\neach one", "both")], **BIG),
             caption=("Fan-out on read: every feed request reads the follow list, then asks for the posts of "
                      "each followed user (1,000 follows = 1,000 queries).",
                      "Fan-out on read: каждый запрос ленты читает список подписок, а потом спрашивает посты "
                      "каждого, на кого подписан (1 000 подписок = 1 000 запросов)."),
             after=1),
        dict(svg=arch({"pdb": (0, 0, "Posts DB", "db"), "ps": (1, 0, "Post service", "worker"),
                       "q": (2, 0, "Queue", "queue"), "c": (0, 1, "Client", "client"),
                       "fo": (2, 1, "Fan-out\nworkers", "worker"), "fs": (1, 2, "Feed service", "worker"),
                       "rf": (2, 2, "Redis feeds\nZSET per user", "cache")},
                      [("c", "ps", "1. new post"), ("ps", "pdb", "save"), ("ps", "q", "2. post_id"), ("q", "fo"),
                       ("fo", "rf", "3. add to each\nfollower's feed", "dash"), ("c", "fs", "GET /feed"),
                       ("fs", "rf", "top 20 ids", "both")], **BIG),
             caption=("Fan-out on write: a new post goes through a queue and is added to each follower's feed. "
                      "Reading a feed is one Redis call.",
                      "Fan-out on write: новый пост идёт через очередь и добавляется в ленту каждого подписчика. "
                      "Чтение ленты - один вызов Redis."),
             after=2),
        dict(svg=arch({"c": (0, 1, "Client", "client"), "fs": (1, 1, "Feed service", "worker"),
                       "rf": (2, 0, "Redis feeds\n(regular authors)", "cache"),
                       "pd": (2, 2, "Posts DB\n(celebrity posts)", "db")},
                      [("c", "fs", "GET /feed", "both"), ("fs", "rf", "1. my precomputed feed", "both"),
                       ("fs", "pd", "2. posts of\ncelebrities", "both")], **BIG),
             caption=("Hybrid read: merge the precomputed feed with the fresh posts of the few celebrities the user "
                      "follows, sorted by time.",
                      "Гибридное чтение: склеиваем готовую ленту со свежими постами нескольких знаменитостей из "
                      "подписок, сортируя по времени."),
             after=3),
        dict(svg=sequence(["Client", "Post service", "Blob store"],
                          [(0, 1, "POST /posts"), (1, 0, "post_id + upload URL", "dash"),
                           (0, 2, "upload chunk 1..N (multipart)"), (2, 1, "event: upload complete", "dash"),
                           (1, 1, "media_status = ready")], cw=190),
             caption=("Direct upload: the bytes go from the client straight to the blob store; the server only "
                      "learns that the upload is complete.",
                      "Прямая загрузка: байты идут от клиента сразу в blob-хранилище, а сервер лишь узнаёт, что "
                      "загрузка завершена."),
             after="d2"),
        dict(svg=arch({"c": (0, 0.5, "Phone", "client"), "cdn": (1, 0.5, "CDN\n(edge cache)", "cache"),
                       "s3": (2, 0, "Blob store\n(originals)", "blob"), "mp": (2, 1, "Media processor", "worker")},
                      [("c", "cdn", "GET image", "both"), ("cdn", "s3", "on miss", "dash both"),
                       ("s3", "mp", "originals / variants", "both")], **BIG),
             caption=("The CDN serves the right variant from a nearby edge; the origin is touched only on a miss. "
                      "The processor makes sizes and qualities.",
                      "CDN отдаёт нужный вариант с ближайшего edge, а к источнику обращается только при промахе. "
                      "Обработчик делает размеры и качества."),
             after="d3"),
    ],
)
