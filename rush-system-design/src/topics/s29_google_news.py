"""Google News aggregator (source: 24-breakdowns/13-google-news). Shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def _ties():
    """Articles 9,8,7 share one timestamp. A time-only cursor after page 1 (9,8) skips article 7."""
    rows = [["article id", "published_at", "page 1 (size 2)", "time-only cursor"],
            ["9", "10:30", "shown", ""],
            ["8", "10:30", "shown", "cursor = 10:30"],
            ["7", "10:30", "", "lost: time < 10:30"],
            ["6", "10:29", "", "page 2 starts here"]]
    return table(rows, marks={(3, 0): "d", (3, 1): "d", (3, 2): "d", (3, 3): "d"}, cw=120, ch=30)


TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Read-heavy systems", "Pagination", "Caching", "Change data capture", "Data ingestion", "CDN"],
    title=("Design Google News", "Агрегатор новостей (Google News)"),
    statement=(
        "Design a news aggregator like Google News. It collects articles from thousands of publishers around the "
        "world and shows them in one scrollable feed. When a user taps an article, they go to the publisher's "
        "own website to read it.\n\n"
        "The service has 100 million daily users, and during big news events there can be 500 million. A feed "
        "should open in under 200 ms, and a breaking story should appear within a few minutes.",
        "Спроектируйте агрегатор новостей вроде Google News. Он собирает статьи тысяч издателей со всего мира и "
        "показывает их в одной ленте, которую можно листать. Когда пользователь нажимает на статью, он "
        "переходит на сайт самого издателя, чтобы её прочитать.\n\n"
        "У сервиса 100 миллионов пользователей в день, а во время больших событий - до 500 миллионов. Лента "
        "должна открываться меньше чем за 200 мс, а срочная новость - появляться в течение нескольких минут.",
    ),
    examples="""\
Scale / Масштаб:
  10,000 publishers, ~30 articles each per day / 10 000 издателей, ~30 статей в день у каждого
  100M daily users (spikes to 500M), 5-10 feed opens each / 100 млн пользователей в день (всплески до 500 млн), 5-10 открытий ленты
  feed < 200 ms, new article visible in < 30 min / лента < 200 мс, новая статья видна за < 30 мин""",
    clarify=[
        ("What does a user do? Open an aggregated feed, scroll without end, tap an article and leave for the "
         "publisher's site. Personalisation, saving and sharing are out of scope.",
         "Что делает пользователь? Открывает общую ленту, бесконечно её листает, нажимает на статью и уходит на "
         "сайт издателя. Персонализация, сохранение и репосты вне рамок."),
        ("Do we host the article text? No. We store only title, summary, thumbnail and a link. This keeps storage "
         "small.",
         "Храним ли мы текст статьи? Нет. Мы храним только заголовок, краткое описание, миниатюру и ссылку. Так "
         "хранилище остаётся небольшим."),
        ("Availability or consistency? Availability. Users prefer a slightly old feed to no feed.",
         "Доступность или согласованность? Доступность. Пользователь предпочтёт немного устаревшую ленту "
         "отсутствию ленты."),
        ("How does the feed depend on the user? Only by region (for example US, UK): everyone in a region sees "
         "the same list. This will let us cache a lot.",
         "Как лента зависит от пользователя? Только от региона (например, US, UK): все в одном регионе видят "
         "один список. Это позволит много кэшировать."),
    ],
    requirements=dict(
        functional=[
            ("View an aggregated feed of articles from thousands of publishers worldwide.",
             "Видеть общую ленту статей тысяч издателей со всего мира."),
            ("Scroll through the feed endlessly.", "Бесконечно листать ленту."),
            ("Tap an article and be redirected to the publisher's site.",
             "Нажать на статью и перейти на сайт издателя."),
        ],
        nonfunctional=[
            ("Availability over consistency.", "Доступность важнее согласованности."),
            ("100M daily users, spikes up to 500M.", "100 млн пользователей в день, всплески до 500 млн."),
            ("Feed loads in under 200 ms.", "Лента загружается меньше чем за 200 мс."),
            ("New articles appear in the feed within 30 minutes.",
             "Новые статьи появляются в ленте в течение 30 минут."),
        ],
        estimates=[
            ("Reads: 100M users x 10 feed opens = 1B per day, about 12K per second on average. A spike to 500M "
             "users is about 5x more, so plan for about 60K per second.",
             "Чтения: 100 млн пользователей x 10 открытий = 1 млрд в сутки, в среднем около 12 тыс. в секунду. "
             "Всплеск до 500 млн пользователей - это примерно в 5 раз больше, поэтому закладываем около "
             "60 тыс. в секунду."),
            ("Writes: 10,000 publishers x 30 articles = 300K new articles per day, only about 3.5 per second. "
             "Reads are about 3,000 times more frequent than writes: a very read-heavy system.",
             "Записи: 10 000 издателей x 30 статей = 300 тыс. новых статей в сутки, всего около 3,5 в секунду. "
             "Чтений примерно в 3 000 раз больше, чем записей: система с очень сильным перекосом в чтение."),
            ("Storage: 300K articles x 2 KB = 600 MB per day, about 220 GB per year. Thumbnails: 300K x 30 KB = "
             "9 GB per day, about 3.3 TB per year. Small.",
             "Хранилище: 300 тыс. статей x 2 КБ = 600 МБ в сутки, около 220 ГБ в год. Миниатюры: 300 тыс. x "
             "30 КБ = 9 ГБ в сутки, около 3,3 ТБ в год. Это немного."),
            ("Regional feed cache: 200 regions x 2,000 articles x 100 bytes = 40 MB. It fits in memory with a "
             "huge margin.",
             "Кэш региональных лент: 200 регионов x 2 000 статей x 100 байт = 40 МБ. Он с огромным запасом "
             "помещается в память."),
        ],
    ),
    api=dict(
        text=("One endpoint for the feed. We start with page numbers and replace them with a cursor in the first "
              "deep dive. Opening an article needs no endpoint: the browser follows the article's `url`.",
              "Один эндпоинт для ленты. Мы начинаем с номеров страниц и в первом разборе заменяем их курсором. "
              "Для открытия статьи эндпоинт не нужен: браузер идёт по полю `url` статьи."),
        code="""\
GET /feed?region=US&limit=20&page=2                   // first version
GET /feed?region=US&limit=20&cursor={article_id}      // final version
-> { "articles": [Article], "nextCursor": "..." }

Article { id, title, summary, thumbnail_url, url, published_at, publisher_id, region }""",
    ),
    data_model=dict(
        text=("Three entities. Thumbnails are files, so they live in object storage (for example S3) and the "
              "database keeps only their URL. Article ids grow with time, which will help pagination.",
              "Три сущности. Миниатюры - это файлы, поэтому они лежат в объектном хранилище (например, S3), а "
              "база хранит только их URL. Id статей растут со временем, это поможет пагинации."),
        code="""\
articles    article_id PK (time-ordered, e.g. ULID) | title | summary | thumbnail_url | url
            | published_at | publisher_id | region
            index on (region, article_id)
publishers  publisher_id PK | name | site_url | feed_url | region | priority""",
    ),
    solutions=[
        dict(name=("Weak: query the database for every feed request",
                   "Слабо: на каждый запрос ленты идти в базу"),
             text=("A background Data Collection service visits each publisher's RSS feed every few hours, saves "
                   "new articles into the database and downloads thumbnails into object storage. RSS is a simple "
                   "XML file where a site lists its latest articles; you fetch it with a normal HTTP GET.\n\n"
                   "A Feed service answers `GET /feed` with a query: recent articles of the region, newest "
                   "first, with `OFFSET` and `LIMIT` for paging.",
                   "Фоновый сервис сбора данных раз в несколько часов заходит на RSS-ленту каждого издателя, "
                   "сохраняет новые статьи в базу и скачивает миниатюры в объектное хранилище. RSS - это простой "
                   "XML-файл, где сайт перечисляет свои последние статьи; его получают обычным HTTP GET.\n\n"
                   "Сервис ленты отвечает на `GET /feed` запросом: свежие статьи региона, сначала новые, с "
                   "`OFFSET` и `LIMIT` для страниц."),
             points=[
                 ("It works, but 60K feed requests per second would all hit the database.",
                  "Работает, но 60 тыс. запросов ленты в секунду все попадут в базу."),
                 ("`OFFSET` paging breaks while new articles arrive (see deep dive 1).",
                  "Пагинация через `OFFSET` ломается, пока приходят новые статьи (см. разбор 1)."),
                 ("A story that breaks now may show up only after 3-6 hours.",
                  "Срочная новость может появиться только через 3-6 часов."),
             ]),
        dict(name=("Good: cursor paging and a regional cache", "Хорошо: курсорная пагинация и кэш по регионам"),
             text=("Page with a cursor (the id of the last article the client saw) instead of page numbers. "
                   "Put a cache in front of the database: Redis keeps one sorted set per region (`feed:US`, "
                   "`feed:UK`), ordered by time. A feed request reads from Redis first and goes to the database "
                   "only on a miss, then stores the result with a TTL (expiry) of 30 minutes.\n\n"
                   "Reads become fast. But the cache can show old news for up to 30 minutes, and when a TTL "
                   "expires all users of a region hit the database together (a thundering herd).",
                   "Листаем курсором (id последней статьи, которую видел клиент) вместо номеров страниц. Перед "
                   "базой ставим кэш: Redis хранит по одному sorted set на регион (`feed:US`, `feed:UK`), "
                   "упорядоченному по времени. Запрос ленты сначала читает Redis и идёт в базу только при "
                   "промахе, затем сохраняет результат с TTL (временем жизни) 30 минут.\n\n"
                   "Чтение становится быстрым. Но кэш может показывать старые новости до 30 минут, а когда TTL "
                   "истекает, все пользователи региона одновременно идут в базу (thundering herd)."),
             points=[
                 ("This is the classic cache-aside pattern: check the cache, on a miss read the database and "
                  "fill the cache.",
                  "Это классический паттерн cache-aside: смотрим в кэш, при промахе читаем базу и заполняем кэш."),
                 ("Freshness and database protection fight each other here, because of the TTL.",
                  "Свежесть и защита базы здесь борются друг с другом из-за TTL."),
             ]),
        dict(name=("Strong: cache updated by change events, hybrid ingestion, CDN for images",
                   "Сильно: кэш обновляется событиями об изменениях, смешанный сбор данных, CDN для картинок"),
             text=("Remove the TTL: update the cache when data changes. The database publishes every new article "
                   "as an event (this is change data capture, CDC: a stream of \"this row was inserted\" "
                   "messages). Feed workers read the events and insert the article into the sorted set of its "
                   "region, then trim the set to the newest 1,000-2,000 articles. The feed is always fresh and "
                   "reads are a few milliseconds.\n\n"
                   "Collect faster with three sources: frequent RSS polling for big publishers, scraping for "
                   "sites without RSS, and webhooks that publishers call when they publish. Serve thumbnails "
                   "from object storage through a CDN.",
                   "Убираем TTL: обновляем кэш, когда меняются данные. База публикует каждую новую статью как "
                   "событие (это change data capture, CDC: поток сообщений \"в таблицу добавлена строка\"). "
                   "Воркеры ленты читают события и добавляют статью в sorted set её региона, затем обрезают "
                   "его до 1 000-2 000 новейших статей. Лента всегда свежая, а чтение занимает несколько "
                   "миллисекунд.\n\n"
                   "Собираем быстрее из трёх источников: частый опрос RSS для крупных издателей, скрейпинг для "
                   "сайтов без RSS и вебхуки, которые издатели вызывают при публикации. Миниатюры отдаём из "
                   "объектного хранилища через CDN."),
             points=[
                 ("Reads never touch the database, so a 5x spike is just more Redis reads. Redis handles that "
                  "easily, and replicas add more capacity.",
                  "Чтение не трогает базу, поэтому всплеск в 5 раз - это просто больше чтений Redis. Redis "
                  "справляется, а реплики добавляют мощность."),
                 ("Trade-off: more moving parts (CDC, workers, queue). We need monitoring and a way to rebuild a "
                  "cache from the database.",
                  "Компромисс: больше подвижных частей (CDC, воркеры, очередь). Нужны мониторинг и способ "
                  "пересобрать кэш из базы."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we page without repeats or gaps?",
                    "Как листать без повторов и пропусков?"),
             text=("Page numbers drift. A reader is on page 2 and 3 new articles arrive. Everything moves down, so "
                   "page 3 starts with articles the reader already saw. In a busy news hour (50-100 articles) "
                   "this happens all the time. Use a cursor: a bookmark of the last item seen, \"give me the 20 "
                   "articles older than this\".\n\n"
                   "Cursor by time: `WHERE published_at < cursor`. Many articles share one timestamp (batch "
                   "imports). Page 1 ends in the middle of such a group, the next query skips the rest of the "
                   "group, and those articles are lost (see the figure).\n\n"
                   "Cursor by time plus id: `WHERE (published_at, article_id) < (t, id)` with a composite "
                   "index. Correct, but the cursor has two parts.\n\n"
                   "Time-ordered ids: make `article_id` grow with time (a ULID, or an auto-increment id). Then "
                   "the id alone is the cursor: `WHERE article_id < cursor ORDER BY article_id DESC LIMIT 20`. "
                   "This is the simplest and the fastest, so we take it. We just have to decide this when we "
                   "design the ids.",
                   "Номера страниц \"плывут\". Читатель на странице 2, приходят 3 новые статьи. Всё сдвигается "
                   "вниз, и страница 3 начинается со статей, которые читатель уже видел. В горячий новостной час "
                   "(50-100 статей) это происходит постоянно. Используем курсор: закладку на последний "
                   "виденный элемент, \"дай 20 статей старше этой\".\n\n"
                   "Курсор по времени: `WHERE published_at < cursor`. У многих статей одно и то же время "
                   "(пакетный импорт). Страница 1 заканчивается в середине такой группы, следующий запрос "
                   "пропускает остаток группы, и эти статьи теряются (см. рисунок).\n\n"
                   "Курсор по времени и id: `WHERE (published_at, article_id) < (t, id)` с составным индексом. "
                   "Правильно, но у курсора две части.\n\n"
                   "Id, растущие со временем: делаем `article_id` растущим во времени (ULID или автоинкремент). "
                   "Тогда сам id и есть курсор: `WHERE article_id < cursor ORDER BY article_id DESC LIMIT 20`. "
                   "Это проще и быстрее всего, поэтому берём его. Нужно только решить это заранее, когда "
                   "проектируем id."),
             points=[
                 ("Changing id format later means migrating data, so choose time-ordered ids from the start.",
                  "Смена формата id позже означает миграцию данных, поэтому выбирайте id, растущие со временем, "
                  "с самого начала."),
             ]),
        dict(title=("How do we load the feed in under 200 ms?",
                    "Как загружать ленту быстрее 200 мс?"),
             text=("The feed is the same for everyone in a region, reads outnumber writes 3,000 to 1, and a little "
                   "staleness is acceptable. That is a gift for caching.\n\n"
                   "TTL cache (cache-aside): works, but has two flaws. New articles wait up to 30 minutes, and "
                   "when the TTL ends, many users miss at once and overload the database.\n\n"
                   "Precomputed feed with CDC: keep each region's newest 1,000-2,000 articles in a Redis sorted "
                   "set (score = article id or time). The Data Collection service writes to the database. The "
                   "database emits a CDC event for each new article. Feed Generation workers read it, `ZADD` the "
                   "article to the right region sets, and `ZREMRANGEBYRANK` the oldest ones away. A feed read is "
                   "`ZREVRANGEBYSCORE` with the cursor, a few milliseconds. No TTL means no mass expiry, and "
                   "no waiting.\n\n"
                   "If the client needs full article details, keep them in the cache entry or look them up by id "
                   "in a second cache.",
                   "Лента одинакова для всех в регионе, чтений в 3 000 раз больше, чем записей, и небольшая "
                   "устарелость допустима. Это подарок для кэша.\n\n"
                   "Кэш с TTL (cache-aside): работает, но у него два недостатка. Новые статьи ждут до 30 минут, "
                   "а когда TTL заканчивается, многие пользователи промахиваются сразу и перегружают базу.\n\n"
                   "Готовая лента с CDC: храним 1 000-2 000 новейших статей региона в Redis sorted set (оценка "
                   "- id или время статьи). Сервис сбора пишет в базу. База выдаёт CDC-событие на каждую новую "
                   "статью. Воркеры генерации ленты читают его, делают `ZADD` статьи в нужные региональные "
                   "наборы и `ZREMRANGEBYRANK` отбрасывают самые старые. Чтение ленты - это "
                   "`ZREVRANGEBYSCORE` с курсором, несколько миллисекунд. Нет TTL - нет массового истечения и "
                   "ожидания.\n\n"
                   "Если клиенту нужны полные данные статьи, храните их в записи кэша или ищите по id во "
                   "втором кэше."),
             points=[
                 ("Cap the set size: 1,000-2,000 per region. Anyone scrolling past it falls back to the "
                  "database.",
                  "Ограничьте размер набора: 1 000-2 000 на регион. Кто пролистал дальше, идёт в базу."),
                 ("Prepare a rebuild job that refills a region set from the database if a cache is lost.",
                  "Подготовьте задачу, которая пересобирает набор региона из базы, если кэш потерян."),
             ]),
        dict(title=("How do new articles reach the feed within 30 minutes?",
                    "Как новые статьи попадают в ленту за 30 минут?"),
             text=("Polling every 3-6 hours is far too slow. Three sources work together.\n\n"
                   "Tiered RSS polling: poll big publishers every 5 minutes and small ones hourly. Example: "
                   "1,000 big publishers every 5 minutes is 12K requests per hour, plus 9,000 small ones hourly "
                   "is 9K per hour, total about 6 per second. Send `If-Modified-Since` and ETag headers so "
                   "unchanged feeds cost almost nothing. Do not hammer small sites, or they will block us.\n\n"
                   "Scraping: many publishers have no RSS. A crawler visits their home and section pages, "
                   "finds new links by CSS selectors and remembers seen URLs by hash. It is slower, breaks "
                   "when the site changes layout, and may have legal limits, so use it only as a fallback.\n\n"
                   "Webhooks: publishers call `POST /webhooks/article-published` when they publish. A webhook "
                   "is an HTTP call that one system makes to another when something happens. The article "
                   "appears in seconds. It needs publishers to cooperate and the endpoint must be authenticated "
                   "(shared secret) and highly available. Keep polling as the fallback.\n\n"
                   "All three feed the same ingestion queue and pipeline.",
                   "Опрос раз в 3-6 часов слишком медленный. Работают вместе три источника.\n\n"
                   "Опрос RSS по уровням: крупных издателей опрашиваем каждые 5 минут, мелких раз в час. "
                   "Пример: 1 000 крупных издателей каждые 5 минут - это 12 тыс. запросов в час, плюс 9 000 "
                   "мелких раз в час - 9 тыс. в час, всего около 6 в секунду. Шлём заголовки "
                   "`If-Modified-Since` и ETag, чтобы неизменённые ленты почти ничего не стоили. Не "
                   "бомбардируем мелкие сайты, иначе нас заблокируют.\n\n"
                   "Скрейпинг: у многих издателей нет RSS. Краулер заходит на их главную и страницы разделов, "
                   "находит новые ссылки по CSS-селекторам и помнит виденные URL по хешу. Это медленнее, "
                   "ломается при смене вёрстки и может иметь юридические ограничения, поэтому используем только "
                   "как запасной вариант.\n\n"
                   "Вебхуки: издатели вызывают `POST /webhooks/article-published`, когда публикуют статью. "
                   "Вебхук - это HTTP-запрос, который одна система делает другой, когда что-то произошло. "
                   "Статья появляется за секунды. Нужно сотрудничество издателей, а эндпоинт должен быть "
                   "аутентифицирован (общий секрет) и высокодоступен. Опрос остаётся запасным вариантом.\n\n"
                   "Все три источника кладут данные в одну очередь приёма и один конвейер."),
             points=[
                 ("Ask the interviewer first: may I treat ingestion as a black box? Do publishers keep RSS? "
                  "Would they implement webhooks?",
                  "Сначала спросите интервьюера: можно ли считать сбор данных чёрным ящиком? Есть ли у "
                  "издателей RSS? Согласятся ли они делать вебхуки?"),
             ]),
        dict(title=("How do we serve thumbnails fast and cheap?",
                    "Как быстро и дёшево отдавать миниатюры?"),
             text=("We store our own copies of thumbnails, because publisher images are slow, may change URL or "
                   "disappear. We resize each to about 300x200.\n\n"
                   "Bad: keep image bytes in the database. 20-50 KB per article makes backups huge and pushes "
                   "useful data out of memory. Databases are for structured data, not for blobs.\n\n"
                   "Okay: files in object storage (S3), URL in the database. Clean, but a user on another "
                   "continent loads from a far region, and egress traffic costs add up.\n\n"
                   "Best: put a CDN in front of object storage. A CDN is a network of caches near users. The "
                   "first viewer fills the nearby cache, later viewers load in tens of milliseconds, and the "
                   "origin sees few requests. We can also store a few sizes (retina and slow networks).",
                   "Мы храним собственные копии миниатюр, потому что картинки издателей медленные, могут сменить "
                   "URL или пропасть. Каждую уменьшаем примерно до 300x200.\n\n"
                   "Плохо: хранить байты картинок в базе. 20-50 КБ на статью делают бэкапы огромными и вытесняют "
                   "полезные данные из памяти. Базы нужны для структурированных данных, а не для блобов.\n\n"
                   "Нормально: файлы в объектном хранилище (S3), URL в базе. Чисто, но пользователь на другом "
                   "континенте грузит из далёкого региона, а плата за исходящий трафик растёт.\n\n"
                   "Лучше всего: поставить CDN перед объектным хранилищем. CDN - это сеть кэшей рядом с "
                   "пользователями. Первый зритель заполняет ближайший кэш, остальные грузят за десятки "
                   "миллисекунд, а к источнику приходит мало запросов. Можно также хранить несколько размеров "
                   "(для retina и медленных сетей)."),
             points=[]),
    ],
    hints=[
        ("Compute reads and writes per second. How many times more often is the feed read than written?",
         "Посчитайте чтения и записи в секунду. Во сколько раз чаще ленту читают, чем пишут?"),
        ("A reader is on page 2 and new articles arrive. What does page 3 contain? What could the client send "
         "instead of a page number?",
         "Читатель на странице 2, приходят новые статьи. Что будет на странице 3? Что клиент мог бы прислать "
         "вместо номера страницы?"),
        ("The feed is the same for all users in a region. What can you store once and serve to millions? How do "
         "you keep it fresh without a TTL?",
         "Лента одинакова для всех пользователей региона. Что можно хранить один раз и отдавать миллионам? "
         "Как держать её свежей без TTL?"),
        ("Polling every 3 hours is too slow and every minute is too costly. What other ways can news reach "
         "you?",
         "Опрос раз в 3 часа слишком медленный, а раз в минуту слишком дорогой. Какими ещё способами новости "
         "могут к вам прийти?"),
    ],
    rubric=[
        ("Junior: separates collecting data from serving the feed, and gives a simple query for the feed.",
         "Начинающий: разделяет сбор данных и выдачу ленты, даёт простой запрос для ленты."),
        ("Mid-level: sees the problem with offset paging, uses a cursor, and adds a Redis cache with a TTL.",
         "Middle: видит проблему offset-пагинации, использует курсор и добавляет кэш Redis с TTL."),
        ("Senior: precomputes regional feeds updated by CDC instead of a TTL, and explains the thundering herd.",
         "Senior: готовит региональные ленты, обновляемые через CDC вместо TTL, и объясняет thundering herd."),
        ("Staff: designs hybrid ingestion (tiered RSS, scraping, webhooks) with sizing, and a CDN for media.",
         "Staff: проектирует смешанный сбор данных (RSS по уровням, скрейпинг, вебхуки) с расчётами и CDN для "
         "медиа."),
    ],
    pitfalls=[
        ("Using `OFFSET` paging on a feed that gets new items all the time.",
         "Использовать `OFFSET`-пагинацию на ленте, в которую постоянно приходят новые элементы."),
        ("Using only the timestamp as a cursor and losing articles with the same time.",
         "Использовать только время как курсор и терять статьи с одинаковым временем."),
        ("Storing images in the database, or hotlinking the publisher's images.",
         "Хранить картинки в базе или подтягивать картинки напрямую с сайтов издателей."),
        ("Polling every publisher at the same high rate, which is expensive and gets us blocked.",
         "Опрашивать всех издателей одинаково часто: это дорого, и нас заблокируют."),
    ],
    followups=[
        ("How would you personalise the feed for each user without losing the cache benefits?",
         "Как персонализировать ленту для каждого пользователя, не потеряв выгоду от кэша?"),
        ("How would you detect the same story published by many outlets and group it together?",
         "Как обнаруживать одну историю, опубликованную многими изданиями, и группировать её?"),
        ("How would you handle a huge spike when a major story breaks?",
         "Как пережить огромный всплеск, когда выходит важная новость?"),
    ],
    figures=[
        dict(svg=arch({"p": (0, 0, "Publishers\n(RSS)", "ext"), "w": (1, 0, "Collection\nservice", "worker"),
                       "s": (2, 0, "Thumbnails", "blob"), "d": (2, 1.4, "Articles DB", "db"),
                       "c": (0, 1.4, "Users", "client"), "f": (1, 1.4, "Feed\nservice")},
                      [("p", "w", "poll"), ("w", "s", "images"), ("w", "d", "articles"),
                       ("c", "f", "GET /feed", "both"), ("f", "d", "query", "both")],
                      cw=160, bw=92),
             caption=("First design: a background service collects articles; the Feed service reads them from the "
                      "database on every request.",
                      "Первый вариант: фоновый сервис собирает статьи; сервис ленты читает их из базы на каждый "
                      "запрос."),
             after=1),
        dict(svg=arch({"w": (0, 0, "Collection\nservice", "worker"), "d": (1, 0, "Articles DB", "db"),
                       "q": (2, 0, "CDC events", "queue"), "g": (3, 0, "Feed\nworkers", "worker"),
                       "r": (3, 1.5, "Redis feeds", "cache"), "f": (2, 1.5, "Feed\nservice"),
                       "c": (1, 1.5, "Users", "client")},
                      [("w", "d"), ("d", "q"), ("q", "g"), ("g", "r", "ZADD"),
                       ("f", "r", "read", "both"), ("c", "f", "GET /feed", "both")],
                      cw=160, bw=92),
             caption=("Strong design: every new article goes through CDC to workers that update the regional "
                      "sorted sets. A feed read touches only Redis.",
                      "Сильный вариант: каждая новая статья через CDC попадает к воркерам, обновляющим "
                      "региональные sorted set. Чтение ленты обращается только к Redis."),
             after=3),
        dict(svg=_ties(),
             caption=("A time-only cursor loses article 7: it shares the timestamp 10:30 with the cursor, so "
                      "`time < 10:30` skips it. An id cursor never ties.",
                      "Курсор только по времени теряет статью 7: у неё то же время 10:30, что и у курсора, поэтому "
                      "`time < 10:30` её пропускает. У курсора по id совпадений не бывает."),
             after="d1"),
        dict(svg=arch({"r": (0, 0, "RSS polling", "worker"), "s": (0, 1.2, "Scrapers", "worker"),
                       "h": (0, 2.4, "Webhook\nendpoint"), "q": (1, 1.2, "Queue", "queue"),
                       "p": (2, 1.2, "Pipeline:\nparse, save", "worker"), "d": (3, 1.2, "Articles DB", "db")},
                      [("r", "q"), ("s", "q"), ("h", "q"), ("q", "p"), ("p", "d")],
                      cw=150, rh=75, bw=96),
             caption=("Three ways in, one pipeline: polling and scraping pull articles, webhooks let publishers "
                      "push them within seconds.",
                      "Три входа, один конвейер: опрос и скрейпинг забирают статьи, вебхуки позволяют издателям "
                      "присылать их за секунды."),
             after="d3"),
        dict(svg=arch({"u": (0, 0, "Users", "client"), "cdn": (1, 0, "CDN edges", "lb"),
                       "s": (2, 0, "Thumbnails", "blob"), "w": (2, 1.4, "Collection\nservice", "worker")},
                      [("u", "cdn", "GET image", "both"), ("cdn", "s", "on miss", "dash both"),
                       ("w", "s", "resize, upload")],
                      cw=165, rh=75, bw=92),
             caption=("Thumbnails: resized once on ingestion, stored in object storage, and served to users from "
                      "nearby CDN caches.",
                      "Миниатюры: уменьшаются один раз при приёме, хранятся в объектном хранилище и отдаются "
                      "пользователям из ближайших кэшей CDN."),
             after="d4"),
    ],
)
