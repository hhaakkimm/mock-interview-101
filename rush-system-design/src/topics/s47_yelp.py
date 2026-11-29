"""Design Yelp (easy). Search by location+name+category, average rating, one review per user. Pairs are (EN, RU)."""
from figs import *
from sdfigs import *


def quadtree_fig():
    """Map square split in four; crowded squares split again (quadtree). Dots = businesses."""
    S, x0, y0 = 240, 10, 10
    o = [rect(x0, y0, S, S, "w")]
    h = S / 2
    o += [line(x0 + h, y0, x0 + h, y0 + S, sw=1.3), line(x0, y0 + h, x0 + S, y0 + h, sw=1.3)]
    # NE quadrant is crowded: split again
    q = h / 2
    o += [line(x0 + h + q, y0, x0 + h + q, y0 + h, sw=1), line(x0 + h, y0 + q, x0 + S, y0 + q, sw=1)]
    # the NE-of-NE square split once more
    r = q / 2
    o += [line(x0 + h + q + r, y0, x0 + h + q + r, y0 + q, sw=0.8), line(x0 + h + q, y0 + r, x0 + S, y0 + r, sw=0.8)]
    pts = [(40, 50), (80, 90), (50, 170), (190, 190), (150, 160),                       # sparse areas
           (135, 20), (150, 45), (165, 70), (170, 100), (140, 105),                      # NE quadrant
           (205, 15), (222, 28), (212, 40), (228, 12)]                                   # crowded corner
    for (px, py) in pts:
        o.append(circle(x0 + px, y0 + py, 3.5, "k"))
    o.append(text(x0 + S + 12, y0 + 18, "crowded: tiny cells", 11, anchor="start", italic=True))
    o.append(text(x0 + S + 12, y0 + S - 40, "sparse: big cell", 11, anchor="start", italic=True))
    return svg(S + 160, S + 20, *o)


TOPIC = dict(
    level="Easy",
    group="Classic designs",
    topics=["Yelp", "Geo search", "Search index", "Optimistic locking"],
    title=("Design Yelp", "Дизайн Yelp"),
    statement=(
        "Design a service like Yelp. People search for local businesses (restaurants, cafes, shops) by name, "
        "location and category, open a business page with its reviews, and leave their own review: a rating "
        "from 1 to 5 stars and optional text.\n\n"
        "Each user can leave only one review per business.",
        "Спроектируйте сервис вроде Yelp. Люди ищут местные заведения (рестораны, кафе, магазины) по названию, "
        "расположению и категории, открывают страницу заведения с отзывами и оставляют свой отзыв: оценку от "
        "1 до 5 звёзд и необязательный текст.\n\n"
        "Каждый пользователь может оставить только один отзыв на заведение.",
    ),
    examples="""\
Scale / Масштаб:
  100M daily users / 100 млн пользователей в день
  10M businesses, ~100 reviews each / 10 млн заведений, ~100 отзывов у каждого
  search < 500 ms / поиск < 500 мс
  ~1000 reads per 1 review written / ~1000 чтений на 1 написанный отзыв""",
    clarify=[
        ("What is in scope? Search by name, location and category; the business page with reviews; leaving a "
         "review. Admin tools for businesses, map view and recommendations are out of scope.",
         "Что входит в задачу? Поиск по названию, расположению и категории; страница заведения с отзывами; "
         "написание отзыва. Админка для заведений, карта и рекомендации - за рамками."),
        ("Availability or consistency? Availability. A new review may show up a little later. Eventual "
         "consistency is fine.",
         "Доступность или согласованность? Доступность. Новый отзыв может появиться чуть позже. Согласованность "
         "в конечном счёте допустима."),
        ("Any constraint on reviews? One review per user per business. It stops competitors from posting many "
         "1-star reviews on a rival.",
         "Есть ли ограничения на отзывы? Один отзыв от пользователя на заведение. Это не даёт конкурентам "
         "ставить сопернику много однозвёздочных отзывов."),
        ("What is the read to write ratio? Very read-heavy, up to 1000 reads for 1 write.",
         "Каково соотношение чтений и записей? Сильно в пользу чтения, до 1000 чтений на 1 запись."),
    ],
    requirements=dict(
        functional=[
            ("Search businesses by name, location (lat/long) and category.",
             "Искать заведения по названию, расположению (широта/долгота) и категории."),
            ("View a business and its reviews.", "Смотреть заведение и его отзывы."),
            ("Leave a review: a required 1 to 5 star rating and optional text.",
             "Оставить отзыв: обязательная оценка от 1 до 5 и необязательный текст."),
        ],
        nonfunctional=[
            ("Search responds in under 500 ms.", "Поиск отвечает быстрее 500 мс."),
            ("High availability. Eventual consistency is fine.",
             "Высокая доступность. Согласованность в конечном счёте допустима."),
            ("Scale to 100M daily users and 10M businesses.",
             "Масштаб: 100 млн пользователей в день и 10 млн заведений."),
            ("One review per user per business.", "Один отзыв от пользователя на заведение."),
        ],
        estimates=[
            ("Data size: 10M businesses x 100 reviews = 1B reviews. At about 1 KB a review that is about 1 TB. "
             "One modern database holds this, so we do not need sharding yet.",
             "Объём: 10 млн заведений x 100 отзывов = 1 млрд отзывов. При примерно 1 КБ на отзыв это около "
             "1 ТБ. Такое вмещает одна современная база, поэтому шардирование пока не нужно."),
            ("Reads: if each of 100M users does about 5 searches or views a day, that is 500M per day, "
             "about 5,800 per second on average (86,400 seconds in a day). Peaks may be several times higher.",
             "Чтения: если каждый из 100 млн пользователей делает около 5 поисков или просмотров в день, "
             "получается 500 млн в день, в среднем около 5 800 в секунду (в сутках 86 400 секунд). Пики "
             "могут быть в несколько раз выше."),
            ("Writes: with a 1000:1 ratio, 100M daily users produce about 100,000 reviews per day, which is "
             "about 1 write per second. A database handles thousands of writes per second, so writes are "
             "not the problem. Search is.",
             "Записи: при соотношении 1000:1 100 млн пользователей в день дают около 100 000 отзывов в день, "
             "то есть около 1 записи в секунду. База выдерживает тысячи записей в секунду, так что проблема "
             "не в записи. Проблема - поиск."),
        ],
    ),
    api=dict(
        text=("Three calls. Search returns many results, so it takes a `page` parameter (pagination: results come "
              "in small pages). Reviews can also be paginated if we split them into their own endpoint. The "
              "user id comes from the session token, not from the request.",
              "Три запроса. Поиск возвращает много результатов, поэтому принимает параметр `page` "
              "(пагинация: результаты приходят небольшими страницами). Отзывы тоже можно разбить на страницы, "
              "если вынести их в отдельный запрос. Id пользователя берётся из токена сессии, а не из "
              "запроса."),
        code="""\
GET  /businesses?query=&location=&category=&page=   -> Business[]
GET  /businesses/{businessId}                       -> Business + Review[]
     (or split: GET /businesses/{id}/reviews?page=)
POST /businesses/{businessId}/reviews
{ "rating": 1..5, "text": "optional" }""",
    ),
    data_model=dict(
        text=("Three tables. The average rating and the number of reviews live on the business row, so search "
              "results never have to compute them. The unique constraint on reviews enforces one review per "
              "user.",
              "Три таблицы. Средний рейтинг и число отзывов лежат прямо в строке заведения, поэтому поиску не "
              "приходится их считать. Ограничение unique на отзывах гарантирует один отзыв на пользователя."),
        code="""\
businesses  business_id PK, name, category, lat, long, avg_rating, num_reviews
users       user_id PK, name
reviews     review_id PK, business_id, user_id, rating, text, created_at
            UNIQUE (user_id, business_id)       -- one review per user per business""",
    ),
    solutions=[
        dict(name=("Weak: one service, SQL range query, average computed on the fly",
                   "Слабо: один сервис, SQL-запрос по диапазонам, среднее считается на лету"),
             text=("One Business service and one SQL database. Search is a query with a box on latitude and "
                   "longitude plus `name LIKE '%coffee%'`. The average rating comes from a `JOIN` with reviews "
                   "and `AVG(rating)` on every request.\n\n"
                   "Correct and simple, and it works for a small city.",
                   "Один сервис заведений и одна SQL-база. Поиск - это запрос с квадратом по широте и долготе "
                   "и `name LIKE '%coffee%'`. Средний рейтинг берётся через `JOIN` с отзывами и `AVG(rating)` "
                   "на каждый запрос.\n\n"
                   "Верно и просто, для небольшого города работает."),
             points=[
                 ("A B-tree index on `(lat, long)` is weak for 2-dimensional ranges. Most of the table is "
                  "still scanned.",
                  "Индекс B-tree по `(lat, long)` слаб для двумерных диапазонов. Большая часть таблицы всё "
                  "равно сканируется."),
                 ("`LIKE '%coffee%'` cannot use an index at all.", "`LIKE '%coffee%'` вообще не использует индекс."),
                 ("`AVG` over a join recalculates the same numbers on every search.",
                  "`AVG` по join пересчитывает одни и те же числа при каждом поиске."),
             ]),
        dict(name=("Good: a stored rating and a database constraint, plus a cron job or sync updates",
                   "Хорошо: рейтинг хранится в строке и ограничение в базе, плюс cron или синхронное обновление"),
             text=("Keep `avg_rating` and `num_reviews` in the business row. When a review arrives, update both "
                   "in the same transaction: `new_avg = (old_avg x n + rating) / (n + 1)`. It is a few CPU "
                   "cycles, so we can do it synchronously. Two reviews at the same moment could overwrite "
                   "each other, so use optimistic locking (see the first deep dive).\n\n"
                   "Enforce \"one review per user\" with `UNIQUE (user_id, business_id)`. Split the code into a "
                   "Business service (search and view) and a Review service (write), because they have "
                   "very different loads.\n\n"
                   "Search is still on the SQL database. That is the next step.",
                   "Держим `avg_rating` и `num_reviews` в строке заведения. Когда приходит отзыв, обновляем "
                   "оба в одной транзакции: `new_avg = (old_avg x n + rating) / (n + 1)`. Это несколько "
                   "тактов процессора, поэтому делаем синхронно. Два отзыва в один момент могут затереть друг "
                   "друга, поэтому используем оптимистическую блокировку (см. первый разбор).\n\n"
                   "Правило \"один отзыв на пользователя\" обеспечиваем через `UNIQUE (user_id, business_id)`. "
                   "Делим код на сервис заведений (поиск и просмотр) и сервис отзывов (запись), потому что "
                   "нагрузка у них очень разная.\n\n"
                   "Поиск пока на SQL-базе. Это следующий шаг."),
             points=[
                 ("A daily cron job that recomputes averages is simpler, but a new 5-star review does not "
                  "move the rating until tomorrow. Users notice.",
                  "Ежедневный cron, пересчитывающий средние, проще, но новый отзыв на 5 звёзд не меняет "
                  "рейтинг до завтра. Пользователи это замечают."),
                 ("Searching by location and name is still slow.",
                  "Поиск по расположению и названию всё ещё медленный."),
             ]),
        dict(name=("Strong: a search engine for search, the database as the source of truth",
                   "Сильно: поисковый движок для поиска, база как источник истины"),
             text=("Add Elasticsearch (a search engine built for fast text and geo queries) next to the SQL "
                   "database. It has the three index types we need: a geo index for location, an inverted "
                   "index for name (like the index at the back of a book: word -> list of businesses that "
                   "contain it) and a normal index for category. One query combines all three filters and "
                   "returns ranked results.\n\n"
                   "The SQL database stays the source of truth. Changes are copied into Elasticsearch by "
                   "change data capture (CDC): each change in the database becomes an event in a stream, and "
                   "a consumer applies it to the search index. Add caching for popular business pages, and "
                   "read replicas of the database.",
                   "Рядом с SQL-базой добавляем Elasticsearch (поисковый движок для быстрых текстовых и "
                   "гео-запросов). В нём есть три нужных типа индексов: гео-индекс для расположения, "
                   "инвертированный индекс для названия (как предметный указатель в конце книги: слово -> "
                   "список заведений, где оно есть) и обычный индекс для категории. Один запрос объединяет "
                   "все три фильтра и возвращает ранжированный результат.\n\n"
                   "SQL-база остаётся источником истины. Изменения копируются в Elasticsearch через change "
                   "data capture (CDC): каждое изменение в базе становится событием в потоке, а потребитель "
                   "применяет его к поисковому индексу. Добавляем кэш для популярных страниц заведений и "
                   "реплики базы для чтения."),
             points=[
                 ("Never use Elasticsearch as the main database: it is not made for transactions and strict "
                  "durability.",
                  "Никогда не используйте Elasticsearch как основную базу: он не рассчитан на транзакции и "
                  "строгую сохранность."),
                 ("The index lags a little behind the database. This is fine because eventual consistency is "
                  "allowed.",
                  "Индекс немного отстаёт от базы. Это нормально, потому что допустима согласованность в "
                  "конечном счёте."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we keep the average rating correct and fast?",
                    "Как держать средний рейтинг верным и быстрым?"),
             text=("Weak: compute `AVG` on every search. It joins big tables and repeats the same work.\n\n"
                   "Medium: a cron job stores `avg_rating` once an hour or day. Reads are fast, but a new "
                   "review is not visible until the next run.\n\n"
                   "Strong: update the average on each new review with the formula `(old_avg x n + new) / "
                   "(n + 1)`. Store `num_reviews` for this.\n\n"
                   "A race appears. Business A has 100 reviews and an average of 4.0. User 1 and user 2 both "
                   "read that. User 1 writes (4.0 x 100 + 5) / 101 = 4.01. User 2 writes (4.0 x 100 + 3) / "
                   "101 = 3.99. The second write wins and the 5-star review is lost. The correct result is "
                   "(400 + 5 + 3) / 102 = 4.00.\n\n"
                   "Fix with optimistic locking: update only if `num_reviews` still has the value you "
                   "read (`UPDATE ... WHERE business_id = ? AND num_reviews = 100`). If another review got "
                   "in first, zero rows change, so read again and retry.",
                   "Слабо: считать `AVG` на каждый поиск. Это join больших таблиц и повтор одной и той же "
                   "работы.\n\n"
                   "Средне: cron раз в час или сутки сохраняет `avg_rating`. Чтение быстрое, но новый отзыв "
                   "не виден до следующего запуска.\n\n"
                   "Сильно: обновлять среднее при каждом новом отзыве по формуле `(old_avg x n + new) / "
                   "(n + 1)`. Для этого храним `num_reviews`.\n\n"
                   "Появляется гонка. У заведения A 100 отзывов и среднее 4,0. Пользователь 1 и пользователь "
                   "2 оба это прочитали. Первый пишет (4,0 x 100 + 5) / 101 = 4,01. Второй пишет "
                   "(4,0 x 100 + 3) / 101 = 3,99. Выигрывает вторая запись, и отзыв на 5 звёзд потерян. "
                   "Правильно (400 + 5 + 3) / 102 = 4,00.\n\n"
                   "Решение - оптимистическая блокировка: обновляем, только если `num_reviews` всё ещё "
                   "равно прочитанному значению (`UPDATE ... WHERE business_id = ? AND num_reviews = 100`). "
                   "Если другой отзыв успел раньше, не изменится ни одной строки: читаем заново и "
                   "повторяем."),
             points=[
                 ("A message queue is a tempting answer, but at about 1 write per second it only adds "
                  "moving parts. Pointing this out is a sign of seniority: simplicity beats a clever "
                  "design.",
                  "Очередь сообщений - соблазнительный ответ, но при примерно 1 записи в секунду она только "
                  "добавляет части. Заметить это - признак зрелости: простота лучше хитрого дизайна."),
             ]),
        dict(title=("How do we enforce one review per user per business?",
                    "Как обеспечить один отзыв от пользователя на заведение?"),
             text=("Weak: check in the application. Read the existing reviews, and write only if the user is "
                   "not there. Two problems. First, other writers (another service, a data backfill) do not "
                   "know the rule. Second, a race: two requests from the same user at the same moment both "
                   "pass the check and both insert.\n\n"
                   "Right: a database constraint. `ALTER TABLE reviews ADD CONSTRAINT unique_user_business "
                   "UNIQUE (user_id, business_id)`. The database refuses a second row, always, whoever "
                   "writes. One of two simultaneous requests wins, the other gets an error that we turn "
                   "into a friendly message.\n\n"
                   "General rule: enforce data rules as close to the data as possible.",
                   "Слабо: проверка в приложении. Читаем существующие отзывы и пишем, только если "
                   "пользователя там нет. Две проблемы. Первая: другие писатели (другой сервис, "
                   "перезаливка данных) не знают правила. Вторая: гонка - два запроса одного пользователя в "
                   "один момент оба проходят проверку и оба вставляют.\n\n"
                   "Правильно: ограничение в базе. `ALTER TABLE reviews ADD CONSTRAINT unique_user_business "
                   "UNIQUE (user_id, business_id)`. База отвергает вторую строку всегда, кто бы ни писал. Из "
                   "двух одновременных запросов один выигрывает, другой получает ошибку, которую мы "
                   "превращаем в понятное сообщение.\n\n"
                   "Общее правило: проверяйте правила данных как можно ближе к данным."),
             points=[
                 ("Handle the duplicate-key error in the code and return a clear message to the client.",
                  "Обработайте ошибку дубликата ключа в коде и верните клиенту понятное сообщение."),
             ]),
        dict(title=("How do we make search fast for location, name and category?",
                    "Как сделать поиск быстрым по расположению, названию и категории?"),
             text=("A plain B-tree index sorts by one value, so a box on latitude and longitude is a "
                   "poor fit. Each filter needs its own kind of index:\n\n"
                   "- Location: a geo index. A geohash turns a point into a short string of a map tile, and "
                   "nearby places share a prefix. A quadtree splits the map into four squares and splits "
                   "crowded squares again, so a busy city has tiny cells and a desert has one big cell. An "
                   "R-tree groups nearby objects into rectangles.\n"
                   "- Name: an inverted index that maps each word to businesses that contain it.\n"
                   "- Category: a normal B-tree index.\n\n"
                   "Elasticsearch has all three. A single query says: name matches \"coffee\", distance under "
                   "10 km from this point, category is \"coffee shop\".\n\n"
                   "Geohash vs quadtree: geohash is a fixed grid, easy to store and shard; a quadtree adapts "
                   "to density but needs a tree structure that is harder to update. Be ready to compare "
                   "them. Keep the search index in sync with CDC.",
                   "Обычный индекс B-tree сортирует по одному значению, поэтому квадрат по широте и долготе "
                   "ему подходит плохо. Каждому фильтру нужен свой вид индекса:\n\n"
                   "- Расположение: гео-индекс. Geohash превращает точку в короткую строку - плитку карты, и "
                   "соседние места имеют общий префикс. Quadtree делит карту на четыре квадрата и делит "
                   "переполненные ещё раз: у оживлённого города крошечные ячейки, а у пустыни одна большая. "
                   "R-tree группирует близкие объекты в прямоугольники.\n"
                   "- Название: инвертированный индекс, который сопоставляет каждому слову заведения, где оно "
                   "встречается.\n"
                   "- Категория: обычный индекс B-tree.\n\n"
                   "В Elasticsearch есть все три. Один запрос говорит: название совпадает с \"coffee\", "
                   "расстояние от этой точки меньше 10 км, категория \"coffee shop\".\n\n"
                   "Geohash против quadtree: geohash - фиксированная сетка, её легко хранить и шардировать; "
                   "quadtree подстраивается под плотность, но ему нужна древовидная структура, которую "
                   "сложнее обновлять. Будьте готовы их сравнить. Индекс поиска синхронизируйте через CDC."),
             points=[
                 ("Named places like \"Brooklyn\": store each place as a polygon in a locations table. Look up "
                  "the polygon and search by it, or by its bounding box.",
                  "Именованные места вроде \"Бруклин\": храните каждое место как полигон в таблице локаций. "
                  "Находите полигон и ищите по нему или по его ограничивающему прямоугольнику."),
             ]),
    ],
    hints=[
        ("Compute reads and writes per second. Which of the two is the problem?",
         "Посчитайте чтения и записи в секунду. Что из этого проблема?"),
        ("Why is a B-tree on latitude and longitude weak for a map box? What index understands 2D?",
         "Почему B-tree по широте и долготе слаб для квадрата на карте? Какой индекс понимает 2D?"),
        ("Two users review one business at the same moment. Walk through the average update step by step.",
         "Два пользователя пишут отзыв на одно заведение в один момент. Пройдите обновление среднего по "
         "шагам."),
        ("Where is the safest place to enforce \"one review per user\"?",
         "Где безопаснее всего обеспечить правило \"один отзыв на пользователя\"?"),
    ],
    rubric=[
        ("Junior: three clear endpoints, tables for businesses and reviews, and a working SQL search.",
         "Начинающий: три понятных запроса, таблицы заведений и отзывов и рабочий SQL-поиск."),
        ("Mid-level: stores a precomputed rating, adds `UNIQUE (user_id, business_id)` and knows a plain index "
         "is weak for location.",
         "Middle: хранит заранее посчитанный рейтинг, добавляет `UNIQUE (user_id, business_id)` и знает, что "
         "обычный индекс слаб для геопоиска."),
        ("Senior: updates the rating with optimistic locking, uses a search engine with geo, text and "
         "category indexes, and syncs it by CDC.",
         "Senior: обновляет рейтинг с оптимистической блокировкой, использует поисковый движок с гео-, "
         "текстовым и категорийным индексами и синхронизирует его через CDC."),
        ("Staff: compares geohash, quadtree and R-tree, argues that a queue is overkill at 1 write per "
         "second, and sizes the data (1 TB) to skip sharding.",
         "Staff: сравнивает geohash, quadtree и R-tree, доказывает, что очередь избыточна при 1 записи в "
         "секунду, и прикидывает объём данных (1 ТБ), чтобы не шардировать."),
    ],
    pitfalls=[
        ("Computing `AVG(rating)` over a join on every search request.",
         "Считать `AVG(rating)` по join на каждый поисковый запрос."),
        ("Updating the average with read-modify-write and no locking: concurrent reviews overwrite each "
         "other.",
         "Обновлять среднее по схеме прочитал-изменил-записал без блокировки: параллельные отзывы затирают "
         "друг друга."),
        ("Checking the one-review rule only in application code.",
         "Проверять правило одного отзыва только в коде приложения."),
        ("Using Elasticsearch as the primary database.", "Использовать Elasticsearch как основную базу."),
    ],
    followups=[
        ("How would you add \"search on the map\" with the visible map area?",
         "Как бы вы добавили \"поиск по карте\" по видимой области?"),
        ("How would you detect fake or spam reviews?", "Как бы вы находили фейковые и спам-отзывы?"),
        ("How would you personalise results for each user?",
         "Как бы вы персонализировали результаты для каждого пользователя?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "g": (1, 0, "API\ngateway", "lb"),
                       "b": (2, 0, "Business\nservice", "worker"), "d": (3, 0, "Database", "db")},
                      [("c", "g"), ("g", "b"), ("b", "d", "", "both")], cw=140),
             caption=("The first design: a gateway, one service for search and view, one SQL database.",
                      "Первый дизайн: шлюз, один сервис для поиска и просмотра, одна SQL-база."),
             after=1),
        dict(svg=arch({"c": (0, 1, "Client", "client"), "g": (1, 1, "API\ngateway", "lb"),
                       "b": (2, 0, "Business\nservice", "worker"), "r": (2, 2, "Review\nservice", "worker"),
                       "es": (3, 0, "Elasticsearch", "cache"), "d": (3, 2, "SQL database", "db"),
                       "cdc": (3, 1, "CDC stream")},
                      [("c", "g"), ("g", "b"), ("g", "r"), ("b", "es", "search", "both"),
                       ("r", "d", "", "both"), ("d", "cdc", "", "dash"), ("cdc", "es", "", "dash")],
                      cw=150, rh=95),
             caption=("Search goes to Elasticsearch. Writes go to the SQL database, and changes flow to the "
                      "index through a CDC stream.",
                      "Поиск идёт в Elasticsearch. Записи идут в SQL-базу, а изменения текут в индекс через "
                      "поток CDC."),
             after=3),
        dict(svg=sequence(["User 1", "User 2", "Database"],
                          [(0, 2, "read: n=100, avg=4.0"), (1, 2, "read: n=100, avg=4.0"),
                           (0, 2, "write n=101, avg=4.01"), (1, 2, "write n=101, avg=3.99"),
                           (2, 1, "lost update: 5-star gone", "dash")]),
             caption=("The race without locking. With optimistic locking the second write has "
                      "\"WHERE num_reviews = 100\", matches no row, and must read and retry.",
                      "Гонка без блокировки. С оптимистической блокировкой у второй записи есть "
                      "\"WHERE num_reviews = 100\", она не находит строк, и ей приходится читать заново и "
                      "повторять."),
             after="d1"),
        dict(svg=quadtree_fig(),
             caption=("A quadtree: the map is split into four squares, and each crowded square is split again. "
                      "Dots are businesses. Dense areas get small cells, sparse areas keep big ones.",
                      "Quadtree: карта делится на четыре квадрата, и каждый переполненный квадрат делится "
                      "ещё раз. Точки - заведения. В плотных местах ячейки мелкие, в пустых остаются "
                      "крупные."),
             after="d3"),
    ],
)
