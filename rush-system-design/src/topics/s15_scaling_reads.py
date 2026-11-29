"""Pattern rush: Scaling Reads (source: devplus 23-patterns/06-scaling-reads)."""
from figs import *
from sdfigs import *


def grid_table(rows, widths, ch=28, hl=()):
    """Plain table with per-column widths; rows[0] is the header; hl = row indexes to shade."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, cell in enumerate(row):
            out.append(rect(x, y, widths[c], ch, "g" if (r == 0 or r in hl) else "w"))
            out.append(text(x + widths[c] / 2, y + ch / 2, cell, 11, bold=(r == 0)))
            x += widths[c]
        y += ch
    return svg(sum(widths) + 4, len(rows) * ch + 4, *out)


TOPIC = dict(
    level="Medium",
    group="Patterns",
    topics=["Scaling reads", "Indexes", "Read replicas", "Caching", "CDN"],
    title=("Scaling Reads", "Масштабирование чтения"),
    statement=(
        "You run the product pages of a big online marketplace. 50 million people visit every day and each one "
        "opens about 30 product pages. A page shows the product, the seller and the rating summary. Sellers edit "
        "products only now and then.\n\n"
        "The single database is at 100% CPU and pages are slow. How do you serve the reads without melting the "
        "database, step by step, from the cheapest fix to the heaviest?",
        "Вы отвечаете за страницы товаров большого маркетплейса. Каждый день заходят 50 миллионов человек, и "
        "каждый открывает около 30 страниц товаров. На странице видны товар, продавец и сводка рейтинга. "
        "Продавцы редактируют товары лишь время от времени.\n\n"
        "Единственная база данных загружена на 100% процессора, страницы тормозят. Как обслужить чтение, не "
        "расплавив базу, шаг за шагом: от самого дешёвого решения до самого тяжёлого?",
    ),
    examples="""\
Scale / Масштаб:
  50M users x 30 pages = 1.5B page views per day / 1,5 млрд просмотров страниц в день
  100M products, about 2 KB each / 100 млн товаров, около 2 КБ каждый
  reads : writes = 100 : 1 / чтение : запись = 100 : 1
  page load < 200 ms / загрузка страницы < 200 мс""",
    clarify=[
        ("How fresh must a page be? A price change may take up to 1 minute to show. An out-of-stock flag must be "
         "visible within seconds.",
         "Насколько свежей должна быть страница? Изменение цены может появляться до 1 минуты. Признак "
         "\"нет в наличии\" должен быть виден за секунды."),
        ("Are pages the same for everyone? The product, seller and rating are. Only the \"my cart\" bar is "
         "personal, and it is loaded separately.",
         "Страницы одинаковые для всех? Товар, продавец и рейтинг - да. Персональна только панель корзины, и "
         "она загружается отдельно."),
        ("Is the traffic spread evenly over products? No. About 1% of products get 80% of the views, and sales "
         "make some products suddenly hot.",
         "Трафик распределён по товарам равномерно? Нет. Около 1% товаров получают 80% просмотров, а "
         "распродажи вдруг делают некоторые товары горячими."),
        ("Can we buy bigger machines? Yes as a first step, but we must show a plan for 10x growth.",
         "Можно ли купить машины побольше? Да, как первый шаг, но нужно показать план на рост в 10 раз."),
    ],
    requirements=dict(
        functional=[
            ("Show a product page: product, seller, rating summary.",
             "Показать страницу товара: товар, продавца, сводку рейтинга."),
            ("Sellers can edit a product, and customers see the change soon.",
             "Продавцы могут редактировать товар, и покупатели вскоре видят изменение."),
        ],
        nonfunctional=[
            ("Handle about 87,000 page views per second at peak.",
             "Выдерживать около 87 000 просмотров страниц в секунду в пике."),
            ("Page latency under 200 ms.", "Задержка страницы меньше 200 мс."),
            ("Bounded staleness: a normal page may be up to 1 minute old, stock status only a few seconds.",
             "Ограниченная устаревшесть: обычная страница может быть старше до 1 минуты, статус наличия - "
             "только на несколько секунд."),
        ],
        estimates=[
            ("Traffic: 50M x 30 = 1.5B page views per day, about 17,000 per second on average. Peaks are about "
             "5 times higher, so roughly 87,000 per second.",
             "Трафик: 50 млн x 30 = 1,5 млрд просмотров страниц в день, в среднем около 17 000 в секунду. "
             "Пики примерно в 5 раз выше, то есть около 87 000 в секунду."),
            ("Database load: one page needs 3 queries (product, seller, rating). That is about 260,000 queries "
             "per second at peak. One database handles very roughly 50,000-100,000 simple reads per second, so "
             "we are 3-5 times over.",
             "Нагрузка на базу: одной странице нужно 3 запроса (товар, продавец, рейтинг). Это около 260 000 "
             "запросов в секунду в пике. Одна база выдерживает очень грубо 50 000-100 000 простых чтений в "
             "секунду, так что мы превышаем это в 3-5 раз."),
            ("Data size: 100M products x 2 KB = 200 GB. That fits on one server, so the problem is the number of "
             "reads, not the size. The hot 1% (1M products) is only 2 GB and fits in memory easily.",
             "Объём данных: 100 млн товаров x 2 КБ = 200 ГБ. Это помещается на один сервер, так что проблема в "
             "количестве чтений, а не в размере. Горячий 1% (1 млн товаров) - это всего 2 ГБ, и он легко "
             "помещается в память."),
        ],
    ),
    api=dict(
        text=("The read API is one call. It returns the whole page, so a cache can store the complete answer "
              "under one key.",
              "Читающий API - один запрос. Он возвращает страницу целиком, поэтому кэш может хранить полный "
              "ответ под одним ключом."),
        code="""\
GET /products/{product_id}
-> 200 { "product": {...}, "seller": {...}, "rating": { "avg": 4.6, "count": 1280 } }
   Cache-Control: public, max-age=60

PUT /products/{product_id}      (seller edit, rare)""",
    ),
    data_model=dict(
        text=("Normalised tables need 3 queries (or joins) per page. For a read-heavy page we can also keep a "
              "ready-made row: a copy that already contains the seller name and the rating.",
              "Нормализованным таблицам на страницу нужно 3 запроса (или джойна). Для страницы с большим "
              "числом чтений можно держать готовую строку: копию, в которой уже есть имя продавца и рейтинг."),
        code="""\
products(product_id PK, seller_id, title, price, version, ...)
sellers(seller_id PK, name, ...)
reviews(review_id PK, product_id INDEX, stars, ...)

product_page   -- denormalised copy for reads / копия для чтения
  product_id PK, title, price, seller_name, rating_avg, rating_count""",
    ),
    solutions=[
        dict(name=("Weak: one database, no tuning", "Слабо: одна база, без настройки"),
             text=("Every page view runs 3 queries on the one database. Rating is computed with a `JOIN` and "
                   "`AVG` over the reviews table on every view. Nothing is indexed except the primary key.\n\n"
                   "It was fine with 10,000 users. At 260,000 queries per second the database spends its time "
                   "scanning tables. This is not a bug you can debug away: CPU, memory and disk have physical "
                   "limits.",
                   "Каждый просмотр страницы выполняет 3 запроса к единственной базе. Рейтинг считается через "
                   "`JOIN` и `AVG` по таблице отзывов при каждом просмотре. Индексов нет, кроме первичного "
                   "ключа.\n\n"
                   "При 10 000 пользователей этого хватало. При 260 000 запросов в секунду база тратит время на "
                   "сканирование таблиц. Это не баг, который можно отладить: у процессора, памяти и диска есть "
                   "физические пределы."),
             points=[
                 ("A query on a column without an index reads every row (full table scan).",
                  "Запрос по столбцу без индекса читает каждую строку (полное сканирование таблицы)."),
                 ("Rating is recomputed millions of times for data that changes rarely.",
                  "Рейтинг пересчитывается миллионы раз для данных, которые меняются редко."),
                 ("One machine, one failure: if it dies, the whole site is down.",
                  "Одна машина, одна поломка: если она упадёт, ляжет весь сайт."),
             ]),
        dict(name=("Good: tune the database and add read replicas",
                   "Хорошо: настроить базу и добавить реплики для чтения"),
             text=("Do the cheap things first.\n\n"
                   "Index every column you filter, join or sort on (for example `reviews.product_id`). An "
                   "index is a sorted lookup table, like the index at the back of a book. It turns reading "
                   "1 million rows into looking at about 20 index entries. Denormalise: store the seller name and "
                   "rating in a `product_page` row, so a page is one query without joins. Precompute the rating "
                   "in the background (a materialized view or a job) instead of on every view. If needed, buy "
                   "faster disks (SSD) and more RAM.\n\n"
                   "Then add read replicas: copies of the database. All writes go to one primary, and the primary "
                   "streams changes to several replicas. Reads are spread over the replicas, and a replica can "
                   "become the primary if it dies.",
                   "Сначала делаем дешёвое.\n\n"
                   "Индексируйте каждый столбец, по которому фильтруете, соединяете или сортируете (например, "
                   "`reviews.product_id`). Индекс - это отсортированная таблица поиска, как указатель в конце "
                   "книги. Он превращает чтение 1 миллиона строк в просмотр около 20 записей индекса. "
                   "Денормализуйте: храните имя продавца и рейтинг в строке `product_page`, чтобы страница была "
                   "одним запросом без джойнов. Считайте рейтинг заранее в фоне (материализованное "
                   "представление или задача), а не при каждом просмотре. При необходимости купите диски "
                   "быстрее (SSD) и больше памяти.\n\n"
                   "Потом добавьте реплики для чтения: копии базы. Все записи идут в одну главную базу, а она "
                   "передаёт изменения нескольким репликам. Чтения распределяются по репликам, а реплика может "
                   "стать главной, если главная упадёт."),
             points=[
                 ("Often a 10-100x gain for almost no new infrastructure. Always try this first.",
                  "Часто выигрыш в 10-100 раз почти без новой инфраструктуры. Всегда пробуйте это первым."),
                 ("Replication lag: a replica is a little behind the primary, so a read can be stale.",
                  "Лаг репликации: реплика немного отстаёт от главной базы, поэтому чтение может быть устаревшим."),
                 ("Replicas add capacity, but each still holds the full 200 GB and does the same work per "
                  "request. 260K queries per second still needs 4-5 busy replicas.",
                  "Реплики добавляют мощность, но каждая хранит все 200 ГБ и выполняет ту же работу на запрос. "
                  "260 тыс. запросов в секунду всё равно требуют 4-5 загруженных реплик."),
             ]),
        dict(name=("Strong: cache in front, CDN at the edge", "Сильно: кэш впереди и CDN на границе"),
             text=("Most views hit the same few products, and the data rarely changes. So answer them from "
                   "memory.\n\n"
                   "Layer one: a CDN (content delivery network), servers around the world that keep copies of "
                   "public pages near users. Layer two: an app cache such as Redis storing the whole page under "
                   "`product:123:v42`. Layer three: the replicas and the primary, only for cache misses. Each "
                   "layer removes most of the traffic of the one below.\n\n"
                   "Numbers: 87,000 per second reach the CDN. If it answers 70% (the pages are public), 26,000 "
                   "reach our servers. With a 95% Redis hit rate, only about 1,300 per second reach the "
                   "database. That is a 65-fold drop, and the primary is relaxed.",
                   "Большинство просмотров попадает на одни и те же немногие товары, а данные меняются редко. "
                   "Поэтому отвечаем на них из памяти.\n\n"
                   "Слой первый: CDN (сеть доставки контента), серверы по всему миру, которые держат копии "
                   "публичных страниц рядом с пользователями. Слой второй: кэш приложения вроде Redis, который "
                   "хранит страницу целиком под ключом `product:123:v42`. Слой третий: реплики и главная база, "
                   "только для промахов кэша. Каждый слой убирает большую часть трафика нижнего.\n\n"
                   "Цифры: на CDN приходит 87 000 в секунду. Если он отвечает на 70% (страницы публичные), до "
                   "наших серверов доходит 26 000. При 95% попаданий в Redis до базы доходит всего около 1 300 "
                   "в секунду. Нагрузка упала в 65 раз, и главная база отдыхает."),
             points=[
                 ("Do not cache personal data (the cart) at the CDN: only one user would ever ask for it.",
                  "Не кэшируйте персональные данные (корзину) на CDN: их запрашивал бы только один пользователь."),
                 ("Price: you must keep caches fresh (invalidation) and handle a few special cases (hot keys, "
                  "stampedes). Both are the deep dives.",
                  "Цена: кэши нужно поддерживать свежими (инвалидация) и справляться с особыми случаями (горячие "
                  "ключи, stampede). Оба - в deep dives."),
                 ("Do not cache what must be exact, such as the true stock count at checkout.",
                  "Не кэшируйте то, что должно быть точным, например реальный остаток на складе при оформлении."),
             ]),
    ],
    deep_dives=[
        dict(title=("Replicas and stale reads", "Реплики и устаревшие чтения"),
             text=("A replica copies the primary with a small delay, the replication lag. Replication can be "
                   "synchronous (the primary waits for the replica, so reads are fresh but writes are slower) or "
                   "asynchronous (the primary does not wait, so writes are fast but a replica can be a bit "
                   "behind). Reads usually use asynchronous replication.\n\n"
                   "The classic bug: a seller changes the price, the page reloads, and the old price is back "
                   "because the read went to a lagging replica. Fixes: (1) after a write, send that user's reads "
                   "to the primary for a few seconds (read your own writes); (2) route the seller's own pages to "
                   "the primary; (3) accept the lag for everyone else, since the requirement says a minute "
                   "is fine.\n\n"
                   "Do not mix this up with sharding. Replicas copy everything and scale reads. Sharding splits "
                   "the data and mostly scales writes and size (see the Scaling Writes rush). With 200 GB we do "
                   "not need it for reads.",
                   "Реплика копирует главную базу с небольшой задержкой - это лаг репликации. Репликация бывает "
                   "синхронной (главная ждёт реплику, поэтому чтения свежие, но записи медленнее) и "
                   "асинхронной (главная не ждёт, поэтому записи быстрые, но реплика может немного отставать). "
                   "Для чтения обычно берут асинхронную.\n\n"
                   "Классический баг: продавец поменял цену, страница перезагрузилась, а там старая цена, "
                   "потому что чтение попало на отстающую реплику. Решения: (1) после записи отправлять чтения "
                   "этого пользователя в главную базу на несколько секунд (read your own writes); (2) страницы "
                   "самого продавца направлять в главную базу; (3) для всех остальных принять лаг, ведь по "
                   "требованиям минута допустима.\n\n"
                   "Не путайте это с шардированием. Реплики копируют всё и масштабируют чтение. Шардирование "
                   "делит данные и в основном масштабирует запись и объём (см. rush \"Масштабирование записи\"). "
                   "При 200 ГБ для чтения оно нам не нужно."),
             points=[
                 ("Monitor the lag. If it grows to seconds, stop sending reads to that replica.",
                  "Следите за лагом. Если он вырос до секунд, перестаньте слать чтения на эту реплику."),
                 ("A replica is also a spare: it can be promoted if the primary fails.",
                  "Реплика ещё и запасная: её можно сделать главной, если главная упала."),
             ]),
        dict(title=("How do we keep the cache fresh?", "Как поддерживать кэш свежим?"),
             text=("The famous hard problem is cache invalidation: when the data changes, how do we stop the "
                   "cache from serving the old copy?\n\n"
                   "TTL (time to live): every entry expires after a fixed time, say 60 seconds. The simplest "
                   "option, and the TTL comes straight from the requirement (\"up to 1 minute stale\").\n\n"
                   "Delete on write: after the database write, delete the cache entry. Quick, but there are "
                   "traps: you may have several caches (Redis, CDN, browser), the delete can fail, and a "
                   "reader can put the old value back right after your delete (a race).\n\n"
                   "Versioned keys: every product has a `version` in the database, increased in the same "
                   "transaction as the edit. The cache key contains it: `product:123:v42`. After an edit, "
                   "readers ask for `v43`. Old entries are never deleted, they are simply never asked for and "
                   "expire by TTL. No race, no broadcast. The price is one extra lookup for the current version.\n\n"
                   "In practice combine them: a short TTL as a safety net plus active invalidation for data "
                   "that must be fresh (stock).",
                   "Известная сложная проблема - инвалидация кэша: когда данные изменились, как не дать кэшу "
                   "отдавать старую копию?\n\n"
                   "TTL (время жизни): каждая запись истекает через фиксированное время, например 60 секунд. "
                   "Самый простой вариант, а TTL берётся прямо из требования (\"устаревание до 1 минуты\").\n\n"
                   "Удаление при записи: после записи в базу удаляем запись кэша. Быстро, но есть ловушки: "
                   "кэшей может быть несколько (Redis, CDN, браузер), удаление может не удаться, а читатель "
                   "может вернуть старое значение сразу после вашего удаления (гонка).\n\n"
                   "Версионные ключи: у каждого товара в базе есть `version`, которая растёт в той же "
                   "транзакции, что и правка. Ключ кэша содержит её: `product:123:v42`. После правки читатели "
                   "просят `v43`. Старые записи не удаляются, их просто никто не просит, и они истекают по "
                   "TTL. Ни гонки, ни рассылки. Цена - один дополнительный запрос за текущей версией.\n\n"
                   "На практике комбинируют: короткий TTL как страховка плюс активная инвалидация для данных, "
                   "которые должны быть свежими (наличие)."),
             points=[
                 ("Choose the TTL from the staleness requirement, not from a guess.",
                  "Выбирайте TTL из требования к устареванию, а не наугад."),
                 ("Never cache per-user data at the CDN.",
                  "Никогда не кэшируйте данные отдельного пользователя на CDN."),
             ]),
        dict(title=("Hot keys and cache stampedes", "Горячие ключи и cache stampede"),
             text=("Two traps hit exactly when traffic is highest.\n\n"
                   "Hot key: a celebrity opens a flash sale and one key gets 500,000 requests per second, but "
                   "a single cache node can serve maybe 50,000. Fix 1: request coalescing. If 1,000 requests "
                   "on one app server ask for the same missing key, only the first goes to the backend and "
                   "the other 999 wait for its answer. The backend then sees at most one request per server. "
                   "Fix 2: key fan-out. Store the same page under 10 keys (`hot:123#0` ... `hot:123#9`) on "
                   "different nodes. Each client picks one at random, so each node gets 50,000 per second. "
                   "Price: more memory and 10 copies to invalidate. Also keep a tiny in-process cache on the "
                   "app server for the very hottest keys.\n\n"
                   "Stampede: a popular entry with 100,000 requests per second expires. At that instant all "
                   "100,000 requests miss and hit the database, which is built for 1,000 per second. Fixes: a "
                   "lock so only one request rebuilds the entry while the others wait or get the old value; "
                   "or early refresh, where a request near the end of the TTL has a small chance to refresh "
                   "it in the background; or add random jitter to TTLs so entries do not all expire together. "
                   "For the most critical keys, a background job refreshes them before they expire.",
                   "Две ловушки бьют именно тогда, когда трафик максимальный.\n\n"
                   "Горячий ключ: знаменитость запускает распродажу, и один ключ получает 500 000 запросов в "
                   "секунду, а один узел кэша выдерживает, скажем, 50 000. Решение 1: объединение запросов "
                   "(coalescing). Если 1 000 запросов на одном сервере приложения просят один и тот же "
                   "отсутствующий ключ, к бэкенду идёт только первый, а остальные 999 ждут его ответа. "
                   "Тогда бэкенд видит не больше одного запроса на сервер. Решение 2: размножение ключа. "
                   "Храните одну и ту же страницу под 10 ключами (`hot:123#0` ... `hot:123#9`) на разных "
                   "узлах. Каждый клиент выбирает случайный, и каждый узел получает по 50 000 в секунду. Цена: "
                   "больше памяти и 10 копий для инвалидации. Ещё держите крошечный кэш внутри процесса на "
                   "сервере приложения для самых горячих ключей.\n\n"
                   "Stampede (давка): популярная запись с 100 000 запросов в секунду истекает. В этот момент все "
                   "100 000 запросов промахиваются и бьют по базе, рассчитанной на 1 000 в секунду. Решения: "
                   "блокировка, чтобы запись пересобирал только один запрос, а остальные ждали или получали "
                   "старое значение; либо раннее обновление: запрос ближе к концу TTL с небольшой вероятностью "
                   "обновляет запись в фоне; либо случайный jitter в TTL, чтобы записи не истекали одновременно. "
                   "Для самых важных ключей фоновая задача обновляет их до истечения."),
             points=[
                 ("A normal cache design fails because it assumes load is spread over many keys.",
                  "Обычный дизайн кэша ломается, потому что предполагает, что нагрузка распределена по многим "
                  "ключам."),
                 ("Alert on the cache hit rate: a drop from 95% to 80% means 4 times more database load.",
                  "Ставьте алерт на hit rate кэша: падение с 95% до 80% означает в 4 раза больше нагрузки на базу."),
             ]),
    ],
    hints=[
        ("How many database queries per second is that at peak, and how many can one database do?",
         "Сколько запросов к базе в секунду это в пике и сколько может одна база?"),
        ("What is the cheapest thing you can do to the existing database before adding new machines?",
         "Что самое дешёвое можно сделать с существующей базой, прежде чем добавлять новые машины?"),
        ("Most views go to a tiny share of products. What does that suggest?",
         "Большинство просмотров приходится на крошечную долю товаров. О чём это говорит?"),
        ("A seller changes the price. How long may a customer see the old one, and how do you control it?",
         "Продавец поменял цену. Как долго покупатель может видеть старую, и как это контролировать?"),
    ],
    rubric=[
        ("Junior: knows that a cache and a replica reduce database load and mentions an index.",
         "Начинающий: знает, что кэш и реплика снижают нагрузку на базу, и упоминает индекс."),
        ("Mid-level: computes the load, applies the right order (index, denormalise, replicas, cache) and takes the "
         "TTL from the requirements.",
         "Middle: считает нагрузку, применяет правильный порядок (индекс, денормализация, реплики, кэш) и берёт TTL "
         "из требований."),
        ("Senior: explains replication lag and read-your-own-writes, versioned keys, cache hit math across "
         "CDN and Redis, and hot keys.",
         "Senior: объясняет лаг репликации и read-your-own-writes, версионные ключи, расчёт попаданий по "
         "CDN и Redis, а также горячие ключи."),
        ("Staff: handles stampedes (lock, early refresh, jitter), key fan-out, what must never be cached, hit-rate "
         "monitoring and a plan for 10x.",
         "Staff: справляется со stampede (блокировка, раннее обновление, jitter), размножением ключей, тем, "
         "что нельзя кэшировать, мониторингом hit rate и планом на рост в 10 раз."),
    ],
    pitfalls=[
        ("Jumping to a distributed cache or sharding before adding the missing index.",
         "Прыгать к распределённому кэшу или шардированию, не добавив недостающий индекс."),
        ("Caching everything with no thought for staleness, or caching personal data at the CDN.",
         "Кэшировать всё без мысли об устаревании или кэшировать персональные данные на CDN."),
        ("Ignoring replication lag, so users see their own edits disappear.",
         "Игнорировать лаг репликации, из-за чего пользователи видят, как их правки исчезают."),
        ("Forgetting stampedes and hot keys: the cache works all day and dies at the peak.",
         "Забыть про stampede и горячие ключи: кэш работает весь день и падает в пик."),
    ],
    followups=[
        ("The marketplace goes global. Where do you put replicas and caches?",
         "Маркетплейс стал глобальным. Где вы разместите реплики и кэши?"),
        ("How do you cache search results, which depend on many products at once?",
         "Как кэшировать результаты поиска, которые зависят сразу от многих товаров?"),
        ("What changes if the stock count must be exact?",
         "Что изменится, если остаток на складе должен быть точным?"),
    ],
    figures=[
        dict(svg=arch({"u": (0, 0, "Visitors\n87K pages/s", "client"), "a": (1.5, 0, "App servers", "worker"),
                       "d": (3.0, 0, "One database", "db")},
                      [("u", "a"), ("a", "d", "260K queries/s", "both")], cw=150),
             caption=("The starting point: about 260,000 queries per second land on one database that can do "
                      "50,000-100,000.",
                      "Исходная точка: около 260 000 запросов в секунду попадают на одну базу, которая "
                      "выдерживает 50 000-100 000."),
             after="question"),
        dict(svg=arch({"a": (0, 0.75, "App servers", "worker"), "p": (1.7, 0, "Primary DB", "db"),
                       "r1": (1.7, 1.2, "Replica 1", "db"), "r2": (1.7, 2.1, "Replica 2", "db"),
                       "s": (3.2, 0, "Seller edits", "client")},
                      [("s", "p", "writes"), ("a", "r1", "reads"), ("a", "r2", "reads"),
                       ("p", "r1", "copy", "dash"), ("p", "r2", "copy", "dash")], cw=150, rh=60),
             caption=("Read replicas: writes go to the primary, and reads are spread over the copies. Copies "
                      "are slightly behind (replication lag).",
                      "Реплики для чтения: записи идут в главную базу, а чтения распределяются по копиям. "
                      "Копии слегка отстают (лаг репликации)."),
             after=2),
        dict(svg=arch({"u": (0, 0, "87K req/s", "client"), "c": (1.2, 0, "CDN\n70% hit"), "a": (2.4, 0, "Redis\n95% hit", "cache"),
                       "d": (3.6, 0, "Database", "db")},
                      [("u", "c"), ("c", "a", "26K/s"), ("a", "d", "1.3K/s")], cw=140, bw=90),
             caption=("Each layer removes most of the traffic: 87,000 per second shrinks to about 1,300 per "
                      "second at the database (87K x 0.30 x 0.05).",
                      "Каждый слой убирает большую часть трафика: 87 000 в секунду сжимаются примерно до "
                      "1 300 в секунду на базе (87 тыс. x 0,30 x 0,05)."),
             after=3),
        dict(svg=sequence(["Seller", "Primary", "Replica", "Buyer"],
                          [(0, 1, "set price = 9"), (1, 0, "ok", "dash"), (3, 2, "GET page"),
                           (2, 3, "price = 10 (stale)", "dash"), (1, 2, "copy: price = 9", "dash"),
                           (3, 2, "GET page"), (2, 3, "price = 9", "dash")]),
             caption=("Replication lag in action: the buyer's first read hits the replica before the copy "
                      "arrives and sees the old price.",
                      "Лаг репликации в действии: первое чтение покупателя попадает на реплику до прихода "
                      "копии и видит старую цену."),
             after="d1"),
        dict(svg=grid_table([["Moment", "Version in DB", "Cache key asked", "Result"],
                             ["Before edit", "42", "product:123:v42", "hit"],
                             ["Seller edits", "43", "-", "version +1"],
                             ["After edit", "43", "product:123:v43", "miss, then fill"],
                             ["Old entry v42", "-", "never asked", "expires by TTL"]],
                            [110, 100, 130, 110], hl=(2,)),
             caption=("Versioned keys: an edit changes the key, so readers move to the new entry and nothing "
                      "has to be deleted.",
                      "Версионные ключи: правка меняет ключ, поэтому читатели переходят на новую запись и "
                      "ничего не нужно удалять."),
             after="d2"),
    ],
)
