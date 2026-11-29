"""Facebook News Feed (source: 24-breakdowns/09-fb-news-feed). Shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def _follow_tables():
    """Follow table and its reverse index, side by side, with the three lookups it supports."""
    out = []

    def tbl(x, y, title, head, rows, marks):
        cw, ch = 74, 24
        out.append(text(x, y - 12, title, 11, anchor="start", bold=True))
        for r, row in enumerate([head] + rows):
            for c, v in enumerate(row):
                m = "g" if r == 0 else marks.get((r, c), "w")
                out.append(rect(x + c * cw, y + r * ch, cw, ch, m))
                out.append(text(x + c * cw + cw / 2, y + r * ch + ch / 2, v, 11.5, bold=(r == 0)))

    rows = [("Ann", "Bob"), ("Ann", "Cat"), ("Ann", "Dan"), ("Eve", "Bob")]
    tbl(4, 24, "Follow  (PK follower, SK followee)", ("follower", "followee"), rows, {(1, 0): "g", (2, 0): "g", (3, 0): "g"})
    tbl(290, 24, "Reverse index (PK followee, SK follower)", ("followee", "follower"),
        [("Bob", "Ann"), ("Bob", "Eve"), ("Cat", "Ann"), ("Dan", "Ann")], {(1, 0): "g", (2, 0): "g"})
    ys = 24 + 5 * 24 + 16
    out.append(text(4, ys, "Does Ann follow Bob?   exact key (Ann, Bob): one lookup", 11, anchor="start"))
    out.append(text(4, ys + 17, "Whom does Ann follow?   all rows with follower = Ann (shaded left)", 11, anchor="start"))
    out.append(text(4, ys + 34, "Who follows Bob?   all rows with followee = Bob in the reverse index (shaded right)", 11, anchor="start"))
    return svg(560, ys + 48, *out)


TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Fan-out", "Feed generation", "Caching", "Queues", "Key-value stores"],
    title=("Design Facebook News Feed", "Лента новостей Facebook"),
    statement=(
        "Design the news feed of a social network. Users write posts and follow other users. When a user opens the "
        "app, they see a feed: the latest posts of the people they follow, newest first. They can keep scrolling to "
        "see older posts.\n\n"
        "The network has 2 billion users. Some people follow thousands of accounts, and some accounts have tens of "
        "millions of followers.",
        "Спроектируйте ленту новостей социальной сети. Пользователи пишут посты и подписываются на других. "
        "Когда пользователь открывает приложение, он видит ленту: свежие посты тех, на кого он подписан, "
        "сначала новые. Он может листать дальше и видеть старые посты.\n\n"
        "В сети 2 миллиарда пользователей. Кто-то подписан на тысячи аккаунтов, а у некоторых аккаунтов десятки "
        "миллионов подписчиков.",
    ),
    examples="""\
Scale / Масштаб:
  2B users, 500M open the app each day / 2 млрд пользователей, 500 млн заходят в день
  100M new posts per day, ~50 feed reads per post / 100 млн новых постов в день, ~50 чтений ленты на пост
  feed returns in < 500 ms, a post may appear up to 1 min late / лента < 500 мс, пост может появиться с задержкой до 1 мин""",
    clarify=[
        ("Friends or follows? One-way follows: Ann can follow Bob without Bob following Ann.",
         "Друзья или подписки? Односторонние подписки: Аня может подписаться на Борю, а Боря на неё - нет."),
        ("Which order? Strictly newest first, no ranking by interest. Likes, comments and private posts are out "
         "of scope.",
         "Какой порядок? Строго от новых к старым, без ранжирования по интересам. Лайки, комментарии и "
         "приватные посты вне рамок."),
        ("How fresh must the feed be? A new post may take up to a minute to show up. Availability matters more "
         "than consistency.",
         "Насколько свежей должна быть лента? Новый пост может появляться до минуты. Доступность важнее "
         "согласованности."),
        ("Are there limits on follows? No: a user may follow anyone, and an account may have unlimited followers. "
         "(In the real product, you can propose a limit, as Facebook did with 5,000 friends.)",
         "Есть ли лимиты подписок? Нет: можно подписаться на кого угодно, а у аккаунта может быть сколько угодно "
         "подписчиков. (В реальном продукте можно предложить лимит, как у Facebook - 5000 друзей.)"),
    ],
    requirements=dict(
        functional=[
            ("Create a post.", "Создать пост."),
            ("Follow another user.", "Подписаться на другого пользователя."),
            ("View a feed of posts from followed users, newest first.",
             "Смотреть ленту постов тех, на кого подписан, сначала новые."),
            ("Page through the feed (infinite scroll).",
             "Листать ленту дальше (бесконечная прокрутка)."),
        ],
        nonfunctional=[
            ("High availability. Eventual consistency is fine: up to 1 minute of delay.",
             "Высокая доступность. Достаточно итоговой консистентности: задержка до 1 минуты."),
            ("Posting and reading the feed take under 500 ms.",
             "Публикация и чтение ленты занимают меньше 500 мс."),
            ("Scale: 2B users, unlimited follows and followers.",
             "Масштаб: 2 млрд пользователей, подписок и подписчиков без ограничений."),
        ],
        estimates=[
            ("Reads: 500M users x 10 feed opens = 5B reads per day, about 58K per second on average, say 170K at "
             "peak (3x).",
             "Чтения: 500 млн пользователей x 10 открытий ленты = 5 млрд чтений в сутки, в среднем около 58 тыс. "
             "в секунду, в пике примерно 170 тыс. (x3)."),
            ("Writes: 100M posts per day is about 1,150 per second. Reads are about 50 times more frequent, so "
             "this is a read-heavy system.",
             "Записи: 100 млн постов в сутки - это около 1 150 в секунду. Чтений примерно в 50 раз больше, "
             "значит система в основном читает."),
            ("Precomputed feeds: 200 post ids x 10 bytes = 2 KB per user. For 2B users that is 4 TB.",
             "Готовые ленты: 200 id постов x 10 байт = 2 КБ на пользователя. Для 2 млрд это 4 ТБ."),
            ("Fan-out on write: 1,150 posts/s x ~200 followers = about 230K feed writes per second. One celebrity "
             "post to 90M followers at 100K writes/s would take 15 minutes, far over our 1 minute.",
             "Fan-out при записи: 1 150 постов/с x ~200 подписчиков = около 230 тыс. записей в ленты в секунду. "
             "Один пост знаменитости на 90 млн подписчиков при 100 тыс. записей/с займёт 15 минут, намного "
             "дольше нашей минуты."),
        ],
    ),
    api=dict(
        text=("Three calls. The user id comes from the auth token, not from the body. `PUT` for follow is "
              "idempotent: pressing the button twice does the same as pressing it once.",
              "Три запроса. Id пользователя берётся из токена, а не из тела. `PUT` для подписки идемпотентен: "
              "двойное нажатие делает то же, что одно."),
        code="""\
POST /posts
{ "content": { ... } }
-> { "postId": "..." }

PUT /users/{id}/follow             // idempotent
-> 200 OK

GET /feed?pageSize=20&cursor={timestamp}
-> { "items": [Post], "nextCursor": "..." }   // posts older than the cursor""",
    ),
    data_model=dict(
        text=("Three key-value tables (for example DynamoDB). The follow graph is just rows, a graph database is "
              "not needed for these simple lookups. A global secondary index (GSI) is a copy of the table sorted by "
              "a different key.",
              "Три key-value таблицы (например, DynamoDB). Граф подписок - это просто строки, графовая база для "
              "таких простых запросов не нужна. Глобальный вторичный индекс (GSI) - это копия таблицы, "
              "отсортированная по другому ключу."),
        code="""\
posts    post_id PK | creator_id | content | created_at
         GSI: creator_id PK, created_at SK      -- posts of one author, by time
follows  follower_id PK, followee_id SK | precomputed (bool)
         GSI: followee_id PK, follower_id SK    -- all followers of one user
feeds    user_id PK | post_ids (newest 200)     -- added in the improved design""",
    ),
    solutions=[
        dict(name=("Weak: build the feed when the user asks (fan-out on read)",
                   "Слабо: собирать ленту в момент запроса (fan-out при чтении)"),
             text=("On `GET /feed` the feed service does three steps. One: read from the follow table everyone this "
                   "user follows. Two: for each of them read their recent posts through the author index. Three: "
                   "merge all posts, sort by time and return the first page.\n\n"
                   "It is correct and simple. The name is fan-out on read: one read request turns into many "
                   "database requests.",
                   "На `GET /feed` сервис ленты делает три шага. Первый: читает из таблицы подписок всех, на кого "
                   "подписан пользователь. Второй: для каждого читает его свежие посты через индекс по автору. "
                   "Третий: объединяет все посты, сортирует по времени и отдаёт первую страницу.\n\n"
                   "Это правильно и просто. Такой подход называется fan-out при чтении: один запрос на чтение "
                   "превращается во множество запросов к базе."),
             points=[
                 ("A user who follows 1,000 accounts causes 1,000 post queries on every refresh. That cannot fit "
                  "in 500 ms.",
                  "Пользователь с 1000 подписок вызывает 1000 запросов за постами при каждом обновлении. В 500 мс "
                  "это не уложится."),
                 ("We sort a huge set of posts on every read, and 99% of them are never shown.",
                  "Мы сортируем огромное число постов при каждом чтении, а 99% из них никогда не покажем."),
             ]),
        dict(name=("Good: precompute feeds (fan-out on write) with queue workers",
                   "Хорошо: готовить ленты заранее (fan-out при записи) через воркеры из очереди"),
             text=("Move the work from reading to writing. Keep a `feeds` table: for every user, a short list of "
                   "the newest 200 post ids (that is 2 KB per user). Reading a feed becomes one key lookup.\n\n"
                   "When someone posts, we must add the post to the feed of every follower. One server cannot do "
                   "that for a big account, so the post service only saves the post and puts a message "
                   "`(postId, creatorId)` into a queue. A queue is a buffer that holds work until a worker takes "
                   "it. A fleet of workers takes messages, loads the followers of the author and prepends the post "
                   "to each follower's feed.\n\n"
                   "We use a queue with at-least-once delivery (a message may come twice, never zero times). Adding "
                   "the same post id twice is harmless if we skip ids already in the list.",
                   "Переносим работу с чтения на запись. Заводим таблицу `feeds`: для каждого пользователя короткий "
                   "список id 200 последних постов (это 2 КБ на человека). Чтение ленты превращается в один "
                   "запрос по ключу.\n\n"
                   "Когда кто-то публикует пост, его нужно добавить в ленту каждого подписчика. Один сервер "
                   "с большим аккаунтом не справится, поэтому сервис постов только сохраняет пост и кладёт в очередь "
                   "сообщение `(postId, creatorId)`. Очередь - это буфер, который хранит задачи, пока воркер их "
                   "не заберёт. Парк воркеров берёт сообщения, загружает подписчиков автора и добавляет пост в "
                   "начало ленты каждого из них.\n\n"
                   "Нужна очередь с доставкой at-least-once (сообщение может прийти дважды, но не ноль раз). "
                   "Повторное добавление того же id безвредно, если пропускать id, которые уже есть в списке."),
             points=[
                 ("Reads are now fast and cheap: one lookup, no sorting. This matches 50 times more reads than "
                  "writes.",
                  "Чтение теперь быстрое и дешёвое: один запрос, без сортировки. Это подходит под в 50 раз "
                  "большее число чтений."),
                 ("Problem: a post by an account with 90M followers creates 90M writes. Workers need 15 minutes "
                  "at 100K writes/s.",
                  "Проблема: пост аккаунта с 90 млн подписчиков порождает 90 млн записей. Воркерам нужно 15 "
                  "минут при 100 тыс. записей/с."),
                 ("Problem: a hot post is read millions of times, and the posts table has a hot key.",
                  "Проблема: популярный пост читают миллионы раз, и в таблице постов появляется горячий ключ."),
             ]),
        dict(name=("Strong: hybrid fan-out + replicated post cache",
                   "Сильно: гибридный fan-out + реплицированный кэш постов"),
             text=("Use both ideas, per account. For normal accounts push posts into followers' feeds, as above. "
                   "For celebrities (above a threshold like 100K followers) do not push at all. We mark the follow "
                   "row with `precomputed = false` and workers skip it.\n\n"
                   "At read time the feed service loads the precomputed feed (one lookup), then fetches the recent "
                   "posts of the few celebrities this user follows, merges both lists by time and returns a page. "
                   "Most users follow few celebrities, so this is cheap.\n\n"
                   "In front of the posts table we put a cache made of replicated copies behind a load balancer "
                   "(deep dive 4). Post ids in the feed are turned into full posts through this cache.",
                   "Используем обе идеи, отдельно для каждого аккаунта. Для обычных аккаунтов пушим посты в ленты "
                   "подписчиков, как выше. Для знаменитостей (выше порога вроде 100 тыс. подписчиков) не пушим "
                   "вообще. Строку подписки помечаем `precomputed = false`, и воркеры её пропускают.\n\n"
                   "При чтении сервис ленты загружает готовую ленту (один запрос), затем берёт свежие посты "
                   "нескольких знаменитостей, на которых подписан пользователь, объединяет оба списка по времени "
                   "и отдаёт страницу. Большинство пользователей подписано на нескольких знаменитостей, поэтому "
                   "это дёшево.\n\n"
                   "Перед таблицей постов ставим кэш из реплицированных копий за балансировщиком (разбор 4). "
                   "Id постов из ленты превращаются в полные посты через этот кэш."),
             points=[
                 ("The expensive case (one post to millions) becomes cheap, and the common case stays fast. "
                  "The threshold is a tuning knob.",
                  "Дорогой случай (один пост миллионам) становится дешёвым, а частый случай остаётся быстрым. "
                  "Порог - это ручка настройки."),
                 ("Trade-off: the read path has more logic (merge) and is a little slower for users who follow "
                  "many celebrities.",
                  "Компромисс: путь чтения сложнее (слияние) и чуть медленнее для тех, кто подписан на многих "
                  "знаменитостей."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we store the follow graph?", "Как хранить граф подписок?"),
             text=("A follow is a link between two users, so it is a graph. A graph database (Neo4j) is made for "
                   "walking through friends of friends. We only need three simple questions, so a plain key-value "
                   "table is enough and much easier to scale.\n\n"
                   "Table `follows` with partition key `follower` and sort key `followee`. Plus a reverse index "
                   "with the keys swapped. Then: \"does Ann follow Bob\" is an exact-key lookup, \"whom does Ann "
                   "follow\" is a range read on the table, and \"who follows Bob\" is a range read on the reverse "
                   "index.",
                   "Подписка - это связь между двумя пользователями, то есть граф. Графовая база (Neo4j) создана "
                   "для обхода друзей друзей. Нам нужны лишь три простых вопроса, поэтому хватит обычной "
                   "key-value таблицы, которую намного проще масштабировать.\n\n"
                   "Таблица `follows` с ключом партиции `follower` и ключом сортировки `followee`. Плюс обратный "
                   "индекс с поменянными ключами. Тогда \"подписана ли Аня на Борю\" - запрос по точному ключу, "
                   "\"на кого подписана Аня\" - диапазонное чтение таблицы, а \"кто подписан на Борю\" - "
                   "диапазонное чтение обратного индекса."),
             points=[
                 ("Posts need an index too: author id + creation time, so \"latest posts of author X\" is one "
                  "range read.",
                  "Постам тоже нужен индекс: id автора + время создания, чтобы \"последние посты автора X\" было "
                  "одним диапазонным чтением."),
             ]),
        dict(title=("What if a user follows a huge number of accounts?",
                    "Что, если пользователь подписан на огромное число аккаунтов?"),
             text=("With fan-out on read, 5,000 follows mean 5,000 queries per feed load. The fix is to move the "
                   "work to write time: the precomputed `feeds` table from solution 2.\n\n"
                   "Check the cost: 200 ids x 10 bytes = 2 KB per user, 4 TB for 2B users. That is small. "
                   "Why only 200? Nobody scrolls 100 pages deep. If someone reaches the end, fall back to the "
                   "slow path (follow table + posts index) for older posts.\n\n"
                   "Another answer is a product answer: ask the interviewer if we can limit follows. Facebook "
                   "limits friends to 5,000.",
                   "При fan-out на чтении 5000 подписок - это 5000 запросов на каждую загрузку ленты. Решение: "
                   "перенести работу на момент записи, то есть таблица `feeds` из решения 2.\n\n"
                   "Проверим цену: 200 id x 10 байт = 2 КБ на пользователя, 4 ТБ на 2 млрд. Это мало. Почему "
                   "только 200? Никто не листает на 100 страниц вглубь. Если кто-то дошёл до конца, переходим "
                   "на медленный путь (таблица подписок + индекс постов) за более старыми постами.\n\n"
                   "Есть и продуктовый ответ: спросите интервьюера, можно ли ограничить число подписок. "
                   "У Facebook друзей не больше 5000.")),
        dict(title=("What if an account has millions of followers?",
                    "Что, если у аккаунта миллионы подписчиков?"),
             text=("Pushing a post to 90M feeds is the hard case. Three levels:\n\n"
                   "Blast from the post service: one server opens millions of connections. It fails, and the "
                   "load is uneven.\n\n"
                   "Queue and workers: spread the writes across many workers. Better, but one message with 90M "
                   "followers is a huge job. Split it into chunks (for example 1,000 followers each) so many "
                   "workers share it.\n\n"
                   "Hybrid: do not push for celebrities at all. Workers ignore follows marked "
                   "`precomputed = false`. On read, the feed service merges the precomputed feed with the "
                   "recent posts of the celebrities. The choice (push or pull) is made per account.\n\n"
                   "The principle: do not look for one solution for all cases. Solve each case with its own "
                   "tool and combine them.",
                   "Пуш поста в 90 млн лент - самый трудный случай. Три уровня:\n\n"
                   "Рассылка из сервиса постов: один сервер открывает миллионы соединений. Это падает, нагрузка "
                   "неравномерна.\n\n"
                   "Очередь и воркеры: разносим записи по многим воркерам. Лучше, но одно сообщение с 90 млн "
                   "подписчиков - огромная задача. Режем её на куски (например, по 1000 подписчиков), чтобы её "
                   "делили многие воркеры.\n\n"
                   "Гибрид: для знаменитостей не пушим вообще. Воркеры игнорируют подписки с "
                   "`precomputed = false`. При чтении сервис ленты сливает готовую ленту со свежими постами "
                   "знаменитостей. Выбор (пуш или пул) делается отдельно для каждого аккаунта.\n\n"
                   "Принцип: не ищите одно решение на все случаи. Решайте каждый случай своим инструментом и "
                   "комбинируйте."),
             points=[
                 ("We tolerate up to 1 minute of delay, which is exactly why a queue is allowed here.",
                  "Мы допускаем задержку до минуты, поэтому очередь здесь уместна."),
                 ("The threshold (for example 100K followers) can be tuned by watching write load and read "
                  "latency.",
                  "Порог (например, 100 тыс. подписчиков) можно настраивать, наблюдая за нагрузкой записи и "
                  "задержкой чтения."),
             ]),
        dict(title=("How do we survive a post that everyone reads?",
                    "Как пережить пост, который читают все?"),
             text=("A viral post is read millions of times in a few hours. A key-value store spreads data across "
                   "machines by key, and works well only if the load is even. One post key with 500 requests per "
                   "second while the others get none is a hot key.\n\n"
                   "Posts are almost never edited, so cache them with a long TTL (time to live) and LRU eviction "
                   "(drop the least recently used). On edit, delete the cache entry.\n\n"
                   "A sharded cache (each post lives on exactly one node) has the same hot key problem: the node "
                   "with the viral post is overloaded. Better is a replicated cache: N identical instances behind "
                   "a load balancer, each can serve any post, they never talk to each other. A viral post may be "
                   "fetched from the database N times instead of once, but N is tiny compared to millions.",
                   "Вирусный пост читают миллионы раз за несколько часов. Key-value хранилище раскладывает данные "
                   "по машинам по ключу и хорошо работает, только если нагрузка равномерна. Один ключ поста "
                   "с 500 запросами в секунду, когда у остальных ноль, - это горячий ключ.\n\n"
                   "Посты почти не редактируют, поэтому кэшируем их с длинным TTL (время жизни) и вытеснением LRU "
                   "(выбрасываем давно не использованные). При редактировании удаляем запись из кэша.\n\n"
                   "У шардированного кэша (каждый пост на одном узле) та же проблема с горячим ключом: узел с "
                   "вирусным постом перегружен. Лучше реплицированный кэш: N одинаковых экземпляров за "
                   "балансировщиком, каждый может отдать любой пост, друг с другом они не общаются. Вирусный пост "
                   "может N раз запрашиваться из базы вместо одного, но N мало по сравнению с миллионами."),
             points=[
                 ("Trade-off: each replica holds the same hot posts, so the total number of different posts in "
                  "cache is smaller. The database can absorb the misses.",
                  "Компромисс: каждая реплика хранит одни и те же горячие посты, поэтому разных постов в кэше "
                  "меньше. База переживёт промахи."),
             ]),
    ],
    hints=[
        ("A user follows 1,000 accounts. How many queries does one feed load cost if you build the feed on read?",
         "Пользователь подписан на 1000 аккаунтов. Сколько запросов стоит одна загрузка ленты, если собирать её "
         "при чтении?"),
        ("Could you prepare each user's feed before they ask? What would you store, and how much space is it?",
         "Можно ли подготовить ленту каждого пользователя заранее? Что хранить и сколько это места?"),
        ("An account has 90M followers. How long do 90M writes take, and do you need all of them right away?",
         "У аккаунта 90 млн подписчиков. Сколько займут 90 млн записей и нужны ли они все сразу?"),
        ("One post gets 500 reads per second while others get none. What happens to a sharded store or cache?",
         "Один пост читают 500 раз в секунду, а остальные ни разу. Что будет с шардированным хранилищем или "
         "кэшем?"),
    ],
    rubric=[
        ("Junior: three clear endpoints, tables for posts and follows, and a working but naive read path.",
         "Начинающий: три понятных запроса, таблицы постов и подписок и рабочий, но наивный путь чтения."),
        ("Mid-level: sees that fan-out on read does not scale and proposes precomputed feeds with a queue and "
         "workers, with a size estimate.",
         "Middle: видит, что fan-out при чтении не масштабируется, и предлагает готовые ленты с очередью и "
         "воркерами, с оценкой размера."),
        ("Senior: designs the hybrid push/pull for celebrities and explains at-least-once delivery and the "
         "hot key problem.",
         "Senior: проектирует гибрид push/pull для знаменитостей, объясняет доставку at-least-once и проблему "
         "горячего ключа."),
        ("Staff: reasons from numbers (15 minutes for 90M writes), chunks big jobs, proposes product limits and "
         "a tunable threshold with metrics.",
         "Staff: рассуждает от цифр (15 минут на 90 млн записей), режет большие задачи, предлагает продуктовые "
         "ограничения и настраиваемый порог с метриками."),
    ],
    pitfalls=[
        ("Starting with a graph database or microservices before the simple key-value lookups are covered.",
         "Начинать с графовой базы или микросервисов, не рассмотрев простые key-value запросы."),
        ("Pushing every post to every follower, ignoring accounts with millions of followers.",
         "Пушить каждый пост каждому подписчику, не учитывая аккаунты с миллионами подписчиков."),
        ("Storing whole posts in every feed instead of just ids, which multiplies storage.",
         "Хранить в каждой ленте посты целиком вместо id, что множит объём хранилища."),
        ("Using a sharded cache for viral posts: the hot key just moves to the cache.",
         "Использовать шардированный кэш для вирусных постов: горячий ключ просто переезжает в кэш."),
    ],
    followups=[
        ("How would you add ranking by interest instead of pure time order?",
         "Как добавить ранжирование по интересам вместо чистого порядка по времени?"),
        ("What happens to feeds when a user unfollows someone, or deletes a post?",
         "Что происходит с лентами, когда пользователь отписывается или удаляет пост?"),
        ("How would you keep the feed of an inactive user from wasting storage and workers?",
         "Как не тратить хранилище и воркеры на ленты неактивных пользователей?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "f": (1, 0, "Feed\nservice"),
                       "fo": (2, 0, "Follows", "db"), "po": (1, 1.4, "Posts", "db")},
                      [("c", "f", "GET /feed", "both"), ("f", "fo", "1. follows", "both"),
                       ("f", "po", "2. posts of\neach one", "both")], cw=150, bw=90),
             caption=("Fan-out on read: one feed request becomes a read of the follows table plus one post query "
                      "per followed account.",
                      "Fan-out при чтении: один запрос ленты превращается в чтение таблицы подписок плюс один "
                      "запрос постов на каждого, на кого подписан пользователь."),
             after=1),
        dict(svg=arch({"c": (0, 0, "Client", "client"), "ps": (1, 0, "Post\nservice"), "q": (2, 0, "Queue", "queue"),
                       "w": (3, 0, "Feed\nworkers", "worker"), "fs": (0, 1.4, "Feed\nservice"),
                       "fe": (3, 1.4, "Feeds", "db"), "po": (0, 2.7, "Posts", "db")},
                      [("c", "ps", "POST"), ("ps", "q", "enqueue"), ("q", "w"), ("w", "fe", "prepend to\nfeeds"),
                       ("c", "fs", "GET /feed", "both"), ("fs", "fe", "1 lookup of ids", "both"),
                       ("fs", "po", "bodies", "both")], cw=150, bw=90),
             caption=("Fan-out on write: the post service only enqueues work. Workers fill the feeds table, "
                      "so reading a feed is one lookup.",
                      "Fan-out при записи: сервис постов только ставит задачу в очередь. Воркеры заполняют "
                      "таблицу лент, поэтому чтение ленты - один запрос."),
             after=2),
        dict(svg=_follow_tables(),
             caption=("The follow graph as two sorted tables. Each of the three questions is a single lookup or "
                      "range read.",
                      "Граф подписок в виде двух отсортированных таблиц. Каждый из трёх вопросов - один запрос "
                      "по ключу или диапазону."),
             after="d1"),
        dict(svg=sequence(["Client", "Feed service", "Feeds table", "Posts (cache)"],
                          [(0, 1, "GET /feed"), (1, 2, "feed of user 7"), (2, 1, "post ids (pushed)", "dash"),
                           (1, 3, "posts of followed\ncelebrities"), (3, 1, "celebrity post ids", "dash"),
                           (1, 1, "merge by time"), (1, 3, "bodies of ids"), (3, 1, "posts", "dash"),
                           (1, 0, "page + nextCursor", "dash")], cw=140),
             caption=("Hybrid read: pushed ids and the celebrity posts are merged by time. Only the few celebrities "
                      "a user follows are fetched on read.",
                      "Гибридное чтение: пушнутые id и посты знаменитостей сливаются по времени. На чтении "
                      "запрашиваются только несколько знаменитостей, на которых подписан пользователь."),
             after=3),
        dict(svg=arch({"fs": (0, 0.7, "Feed\nservice"), "lb": (1.2, 0.7, "Load\nbalancer", "lb"),
                       "c1": (2.4, 0, "Cache copy 1", "cache"), "c2": (2.4, 0.9, "Cache copy 2", "cache"),
                       "c3": (2.4, 1.8, "Cache copy 3", "cache"), "d": (3.7, 0.9, "Posts DB", "db")},
                      [("fs", "lb"), ("lb", "c1"), ("lb", "c2"), ("lb", "c3"), ("c1", "d", "miss", "dash"),
                       ("c2", "d", "", "dash"), ("c3", "d", "", "dash")], cw=130),
             caption=("Replicated cache: any copy can serve any post, so a viral post is spread over all copies "
                      "and the database sees at most N misses.",
                      "Реплицированный кэш: любая копия отдаёт любой пост, поэтому вирусный пост распределяется "
                      "по всем копиям, а база видит не больше N промахов."),
             after="d4"),
    ],
)
