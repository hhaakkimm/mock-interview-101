"""Key technologies: Elasticsearch, framed as product search for an online shop."""
from figs import *
from sdfigs import *


def _inverted():
    """Three small documents on the left, the inverted index built from them on the right."""
    docs = [("1", "quick brown fox"), ("2", "lazy brown dog"), ("3", "lazy fox")]
    idx = [("brown", "1, 2"), ("dog", "2"), ("fox", "1, 3"), ("lazy", "2, 3"), ("quick", "1")]
    rh = 26
    out = [text(110, 10, "Documents", 11, bold=True), text(390, 10, "Inverted index", 11, bold=True)]
    for i, (n, t) in enumerate(docs):
        y = 24 + i * rh
        out += [rect(10, y, 40, rh, "g"), rect(50, y, 150, rh, "w"),
                text(30, y + rh / 2, "doc " + n, 11, bold=True), text(125, y + rh / 2, t, 12)]
    out.append(line(214, 24 + 1.5 * rh, 286, 24 + 1.5 * rh, arrow=True))
    out.append(text(250, 24 + 1.5 * rh - 12, "split into words", 10))
    for i, (w, ids) in enumerate(idx):
        y = 24 + i * rh
        out += [rect(300, y, 100, rh, "g"), rect(400, y, 110, rh, "w"),
                text(350, y + rh / 2, w, 12, bold=True), text(455, y + rh / 2, "docs " + ids, 12)]
    out.append(text(255, 24 + 5 * rh + 16, "Query \"lazy fox\": look up two words, intersect {2, 3} and {1, 3} = doc 3", 11,
                    italic=True))
    return svg(520, 24 + 5 * rh + 30, *out)


def _segments():
    """Immutable segments: an update marks the old copy deleted and writes a new one; a merge cleans up."""
    out = []

    def seg(x, y, title, cells, w=104):
        out.append(rect(x, y, w, 24 + len(cells) * 24, "w", rx=3))
        out.append(rect(x, y, w, 22, "g", rx=3))
        out.append(text(x + w / 2, y + 11, title, 11, bold=True))
        for i, (t, dead) in enumerate(cells):
            cy = y + 22 + i * 24
            out.append(rect(x + 8, cy + 3, w - 16, 20, "g" if dead else "w"))
            out.append(text(x + w / 2, cy + 13, t + (" (deleted)" if dead else ""), 10.5))

    seg(2, 20, "Segment 1", [("doc A", False), ("doc B", True), ("doc C", False)])
    seg(114, 20, "Segment 2", [("doc D", False), ("doc E", False)])
    seg(226, 20, "Segment 3", [("doc B v2", False)])
    out.append(text(172, 10, "Searchable, never changed after they are written", 10, italic=True))
    out.append(line(338, 66, 392, 66, arrow=True))
    out.append(text(365, 54, "merge", 10.5))
    seg(396, 20, "Segment 4", [("doc A", False), ("doc B v2", False), ("doc C", False), ("doc D", False),
                              ("doc E", False)], w=124)
    return svg(524, 168, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Elasticsearch", "Inverted index", "Shards and replicas", "Change data capture"],
    title=("Elasticsearch", "Elasticsearch"),
    statement=(
        "You run the product catalogue of an online shop called Shelf. It has 20 million products stored in "
        "PostgreSQL. The search box must find products by words in the title and description, forgive typos, filter "
        "by category and price, put the best match first, and answer in under 100 ms. At peak there are about 3,000 "
        "searches per second. When a product is edited, the change must show up in search within a few seconds.\n\n"
        "A teammate says: \"Use Elasticsearch.\" Explain why plain database search is not enough, how you would put "
        "Elasticsearch next to PostgreSQL, how it works inside, and what can go wrong.",
        "Вы отвечаете за каталог товаров интернет-магазина Shelf. В нём 20 миллионов товаров, они лежат в "
        "PostgreSQL. Поиск должен находить товары по словам из названия и описания, прощать опечатки, фильтровать "
        "по категории и цене, ставить самое подходящее первым и отвечать быстрее 100 мс. В пике около 3 000 "
        "поисков в секунду. Когда товар редактируют, изменение должно появиться в поиске за несколько секунд.\n\n"
        "Коллега говорит: \"Берите Elasticsearch\". Объясните, почему обычного поиска по базе недостаточно, как вы "
        "поставите Elasticsearch рядом с PostgreSQL, как он устроен внутри и что может пойти не так.",
    ),
    examples="""\
Scale / Масштаб:
  20M products, ~2 KB of searchable text each / 20 млн товаров, ~2 КБ текста для поиска у каждого
  50M searches/day, peak ~3,000/s / 50 млн поисков в день, пик ~3 000/с
  ~1M product edits/day (~12/s) / ~1 млн правок товаров в день (~12/с)
  search < 100 ms, edit visible in a few seconds / поиск < 100 мс, правка видна за несколько секунд""",
    clarify=[
        ("What do users type? A few words like \"wireless headfones\" (with typos). They expect the best match "
         "first, not just any match.",
         "Что вводят пользователи? Несколько слов вроде \"wireless headfones\" (с опечатками). Они ждут, что лучшее "
         "совпадение будет первым, а не просто любое."),
        ("Which filters are needed? Category, price range and brand, combined with the words.",
         "Какие фильтры нужны? Категория, диапазон цены и бренд вместе со словами запроса."),
        ("Where is the truth? PostgreSQL stays the main database for orders and prices. Search is a helper view of "
         "the same data.",
         "Где хранится истина? PostgreSQL остаётся главной базой для заказов и цен. Поиск - вспомогательное "
         "представление тех же данных."),
        ("How fresh must search be? An edit may take a few seconds to appear. A search that is a few seconds old is "
         "fine.",
         "Насколько свежим должен быть поиск? Правка может появляться несколько секунд. Поиск, отстающий на "
         "несколько секунд, нас устраивает."),
    ],
    requirements=dict(
        functional=[
            ("Search products by words in title and description, with typo tolerance.",
             "Искать товары по словам из названия и описания с учётом опечаток."),
            ("Filter by category, brand and price, and sort by relevance (or by price).",
             "Фильтровать по категории, бренду и цене, сортировать по релевантности (или по цене)."),
            ("Show an edited or new product in search within a few seconds.",
             "Показывать изменённый или новый товар в поиске за несколько секунд."),
        ],
        nonfunctional=[
            ("A search answers in under 100 ms at 3,000 searches per second.",
             "Поиск отвечает быстрее 100 мс при 3 000 поисков в секунду."),
            ("Search stays up if one server dies.", "Поиск продолжает работать, если упал один сервер."),
            ("The main database is never lost or corrupted by the search system.",
             "Поисковая система не может потерять или испортить данные главной базы."),
        ],
        estimates=[
            ("Size: 20M products x 2 KB = 40 GB of source text. With the search index on top, plan for about 100 GB.",
             "Размер: 20 млн товаров x 2 КБ = 40 ГБ исходного текста. С поисковым индексом сверху закладываем "
             "около 100 ГБ."),
            ("Load: 50M searches per day is about 580 per second on average. Peak is about 3,000 per second. Edits "
             "are only about 12 per second, so this is a read-heavy system.",
             "Нагрузка: 50 млн поисков в день - в среднем около 580 в секунду. Пик около 3 000 в секунду. Правок "
             "всего около 12 в секунду, так что система в основном читает."),
            ("Shards: a shard works best at 10-50 GB, so 100 GB means 5 primary shards of about 20 GB. With 2 "
             "replicas each there are 15 shard copies. A search reads one copy of every shard: 3,000 x 5 = 15,000 "
             "shard queries per second over 15 copies, about 1,000 per copy.",
             "Шарды: шард лучше всего работает при 10-50 ГБ, значит 100 ГБ - это 5 основных шардов по ~20 ГБ. "
             "С 2 репликами на каждый получается 15 копий шардов. Поиск читает одну копию каждого шарда: "
             "3 000 x 5 = 15 000 запросов к шардам в секунду на 15 копий, около 1 000 на копию."),
        ],
    ),
    api=dict(
        text=("Elasticsearch speaks JSON over HTTP. A product is a JSON document. Indexing stores it, `_search` "
              "finds it. Note how words go into `must` (they affect the score) and exact conditions go into "
              "`filter` (yes or no, no score, cached).",
              "Elasticsearch говорит на JSON поверх HTTP. Товар - это JSON-документ. Индексация сохраняет его, "
              "`_search` его находит. Обратите внимание: слова идут в `must` (они влияют на оценку), а точные условия "
              "в `filter` (да или нет, без оценки, с кэшем)."),
        code="""\
PUT /products/_doc/123
{ "title": "Wireless headphones X1", "description": "...", "category": "audio",
  "brand": "Acme", "price": 79.0, "popularity": 4120 }

GET /products/_search
{ "query": { "bool": {
    "must":   [ { "match": { "title": { "query": "wireles headfones", "fuzziness": "AUTO" } } } ],
    "filter": [ { "term":  { "category": "audio" } },
                { "range": { "price": { "lte": 100 } } } ] } },
  "size": 20 }""",
    ),
    data_model=dict(
        text=("The mapping is the schema of an index. A `text` field is split into words for search. A `keyword` "
              "field is kept as one whole value, for exact filters and sorting. Map only the fields you really "
              "search or filter on: every extra field costs memory.",
              "Mapping - это схема индекса. Поле `text` режется на слова для поиска. Поле `keyword` хранится как "
              "одно целое значение, для точных фильтров и сортировки. Описывайте только те поля, по которым "
              "правда ищете или фильтруете: каждое лишнее поле стоит памяти."),
        code="""\
products (index)                 -- one flat document per product, no joins
  title        text              -- searched word by word
  description  text
  category     keyword           -- exact filter
  brand        keyword
  price        float             -- range filter, sort
  popularity   integer           -- can boost the score
(the product id is the document id; PostgreSQL has the rest)""",
    ),
    solutions=[
        dict(name=("Weak: `LIKE '%word%'` in PostgreSQL", "Слабо: `LIKE '%слово%'` в PostgreSQL"),
             text=("The simplest idea: `SELECT * FROM products WHERE title LIKE '%headphones%'`. It returns correct "
                   "matches for small tables.\n\n"
                   "But a normal B-tree index sorts values from their first letter. A pattern that starts with `%` "
                   "gives the index nothing to start from, so the database reads all 20 million rows for every "
                   "search.",
                   "Простейшая идея: `SELECT * FROM products WHERE title LIKE '%headphones%'`. На маленьких таблицах "
                   "она возвращает верные совпадения.\n\n"
                   "Но обычный B-tree индекс сортирует значения по первой букве. Шаблон, который начинается с `%`, "
                   "не даёт индексу точки входа, поэтому на каждый поиск база читает все 20 миллионов строк."),
             points=[
                 ("About 3,000 full scans per second would melt the database that also serves orders.",
                  "Около 3 000 полных сканирований в секунду расплавят базу, которая ещё и обслуживает заказы."),
                 ("There is no ranking and no typo tolerance: \"headfones\" finds nothing, and all matches look "
                  "equally good.",
                  "Нет ни ранжирования, ни устойчивости к опечаткам: \"headfones\" ничего не найдёт, а все "
                  "совпадения выглядят одинаково хорошими."),
             ]),
        dict(name=("Good: PostgreSQL full-text search", "Хорошо: полнотекстовый поиск PostgreSQL"),
             text=("PostgreSQL can search text properly. Store a `tsvector` column (the title and description cut into "
                   "words) and add a GIN index on it, which maps words to rows. Then `@@` queries are fast and "
                   "`ts_rank` gives a relevance score.\n\n"
                   "This is a good answer for up to a few million rows, and you should always check it first: no new "
                   "system, no sync problems. At 20 million products with fuzzy matching, filters, sorting and "
                   "3,000 searches per second it gets hard.",
                   "PostgreSQL умеет нормально искать по тексту. Храним столбец `tsvector` (название и описание, "
                   "разрезанные на слова) и добавляем GIN-индекс, который сопоставляет слова со строками. Тогда "
                   "запросы с `@@` быстрые, а `ts_rank` даёт оценку релевантности.\n\n"
                   "Это хороший ответ для нескольких миллионов строк, и его всегда стоит проверить первым: нет "
                   "новой системы, нет проблем синхронизации. На 20 миллионах товаров с нечётким поиском, "
                   "фильтрами, сортировкой и 3 000 поисков в секунду становится трудно."),
             points=[
                 ("Search load competes with orders on the same database. You can add read replicas, but you cannot "
                  "split the index across servers without sharding by hand.",
                  "Нагрузка поиска конкурирует с заказами в одной базе. Можно добавить реплики для чтения, но "
                  "разделить индекс между серверами без ручного шардирования нельзя."),
                 ("Typo tolerance, boosting by popularity and tuning relevance are limited and awkward.",
                  "Устойчивость к опечаткам, повышение по популярности и настройка релевантности ограничены и "
                  "неудобны."),
             ]),
        dict(name=("Strong: PostgreSQL as truth, Elasticsearch as search copy",
                   "Сильно: PostgreSQL как источник истины, Elasticsearch как копия для поиска"),
             text=("Keep PostgreSQL as the source of truth. Add Elasticsearch as a derived copy built only for "
                   "search. Each change in PostgreSQL is sent to Elasticsearch through change data capture (CDC: a "
                   "tool reads the database log and publishes every change as an event) and a queue. A small indexer "
                   "service reads the events, builds one flat document per product and writes it to the index.\n\n"
                   "The search API talks only to Elasticsearch. It uses shards and replicas to scale, and returns "
                   "product ids and a few fields. Anything else is read from PostgreSQL by id.",
                   "PostgreSQL остаётся источником истины. Elasticsearch добавляем как производную копию, "
                   "сделанную только для поиска. Каждое изменение в PostgreSQL попадает в Elasticsearch через "
                   "change data capture (CDC: инструмент читает журнал базы и публикует каждое изменение как "
                   "событие) и очередь. Небольшой сервис-индексатор читает события, собирает по одному плоскому "
                   "документу на товар и пишет в индекс.\n\n"
                   "Поисковый API ходит только в Elasticsearch. Для масштаба используются шарды и реплики, "
                   "а в ответ уходят id товаров и несколько полей. Всё остальное читается из PostgreSQL по id."),
             points=[
                 ("Search scales on its own cluster and cannot hurt orders. If Elasticsearch is lost, we rebuild it "
                  "from PostgreSQL.",
                  "Поиск масштабируется на своём кластере и не может навредить заказам. Если Elasticsearch потерян, "
                  "мы пересоздаём его из PostgreSQL."),
                 ("Trade-off: the copy is eventually consistent. It lags by seconds, and a bug can make it drift "
                  "away from PostgreSQL.",
                  "Компромисс: копия согласована лишь в конечном счёте. Она отстаёт на секунды, а из-за ошибки может "
                  "разойтись с PostgreSQL."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why is search so fast? The inverted index",
                    "Почему поиск такой быстрый? Инвертированный индекс"),
             text=("A normal table answers \"what words does this product have?\". Search needs the opposite: \"which "
                   "products have this word?\". So Elasticsearch builds an inverted index, like the index at the end "
                   "of a book. For every word it stores the list of documents that contain it.\n\n"
                   "To find \"lazy fox\", it looks up two words in a sorted dictionary and intersects two short "
                   "lists. It never touches the other 20 million documents. Words are first normalised by an "
                   "analyzer (lowercase, cut into words, optionally stemming), so \"Headphones\" and \"headphone\" "
                   "can match.\n\n"
                   "Sorting by `price` needs the opposite shape again, so Elasticsearch also keeps doc values: one "
                   "column per field, so it reads only the price column.",
                   "Обычная таблица отвечает на вопрос \"какие слова есть у этого товара?\". Поиску нужен обратный: "
                   "\"в каких товарах есть это слово?\". Поэтому Elasticsearch строит инвертированный индекс, как "
                   "предметный указатель в конце книги. Для каждого слова хранится список документов, где оно "
                   "встречается.\n\n"
                   "Чтобы найти \"lazy fox\", он ищет два слова в отсортированном словаре и пересекает два коротких "
                   "списка. Остальные 20 миллионов документов он не трогает. Слова сначала нормализует анализатор "
                   "(нижний регистр, деление на слова, при желании стемминг), поэтому \"Headphones\" и \"headphone\" "
                   "могут совпасть.\n\n"
                   "Для сортировки по `price` снова нужна обратная форма, поэтому Elasticsearch хранит ещё и doc "
                   "values: по столбцу на поле, так что читается только столбец с ценой."),
             points=[
                 ("Relevance score (TF-IDF style): a rare word in a short title counts more than a common word in a "
                  "long text.",
                  "Оценка релевантности (в духе TF-IDF): редкое слово в коротком названии весит больше, чем "
                  "частое слово в длинном тексте."),
             ]),
        dict(title=("How does one search run across many servers?",
                    "Как один поиск выполняется на многих серверах?"),
             text=("An index is split into shards, and each shard is a full small search engine (a Lucene index) "
                   "on some data node. Each shard has replicas: exact copies that add safety and read capacity.\n\n"
                   "The client sends a search to any node, which becomes the coordinating node for this request. "
                   "Phase 1, query: it forwards the search to one copy of every shard. Each shard finds its own top "
                   "20 matches and returns only ids and scores. The coordinator merges them into the global top 20. "
                   "Phase 2, fetch: it asks the right shards for the full documents of just those 20 hits.\n\n"
                   "Which shard stores a document? `hash(document id) % number of shards`. This is why the shard "
                   "count of an index is fixed when you create it.",
                   "Индекс делится на шарды, и каждый шард - это полноценный маленький поисковый движок (индекс "
                   "Lucene) на каком-то узле с данными. У каждого шарда есть реплики: точные копии, которые дают "
                   "надёжность и ёмкость для чтения.\n\n"
                   "Клиент отправляет поиск на любой узел, и он становится координирующим для этого запроса. "
                   "Фаза 1, query: он пересылает поиск на одну копию каждого шарда. Каждый шард находит свои "
                   "лучшие 20 совпадений и возвращает только id и оценки. Координатор сливает их в общие лучшие 20. "
                   "Фаза 2, fetch: он просит нужные шарды отдать полные документы только для этих 20 результатов.\n\n"
                   "В каком шарде лежит документ? В `hash(id документа) % число шардов`. Поэтому число шардов "
                   "индекса фиксируется при его создании."),
             points=[
                 ("Deep pages are expensive: `from=100000` makes every shard collect and sort 100,020 hits. Use "
                  "`search_after` (continue after the last sort value) instead.",
                  "Глубокие страницы дороги: `from=100000` заставляет каждый шард собрать и отсортировать 100 020 "
                  "результатов. Вместо этого используйте `search_after` (продолжить после последнего значения "
                  "сортировки)."),
             ]),
        dict(title=("Why is it near real-time, and why do updates hurt?",
                    "Почему он почти реального времени и почему обновления дороги?"),
             text=("Inside a shard, data lives in segments. A segment is immutable: once written, it is never "
                   "changed. New documents first collect in memory. About once a second a refresh turns them into a "
                   "new small segment, and only then are they searchable. That is the \"about 1 second\" delay.\n\n"
                   "Because segments never change, an update means: mark the old copy as deleted and write a new "
                   "document into a new segment. Deleted copies are cleaned up later, when background merges combine "
                   "small segments into bigger ones. Immutability makes reads and caching simple and writes fast, "
                   "but updates cost more than inserts, so fields that change all the time (like a like counter) "
                   "do not belong here.\n\n"
                   "The bigger freshness risk is the pipeline itself. Make the indexer idempotent (writing the same "
                   "product twice is harmless: use the product id and a version) and run a periodic full reindex "
                   "to repair drift.",
                   "Внутри шарда данные лежат в сегментах. Сегмент неизменяем: однажды записанный, он больше не "
                   "меняется. Новые документы сначала копятся в памяти. Примерно раз в секунду refresh превращает "
                   "их в новый маленький сегмент, и только после этого они становятся доступны для поиска. Это и "
                   "есть задержка \"около секунды\".\n\n"
                   "Поскольку сегменты не меняются, обновление означает: пометить старую копию удалённой и записать "
                   "новый документ в новый сегмент. Удалённые копии убираются позже, когда фоновые слияния "
                   "объединяют маленькие сегменты в большие. Неизменяемость делает чтение и кэширование простыми, "
                   "а запись быстрой, но обновления стоят дороже вставок, поэтому поля, которые меняются постоянно "
                   "(например, счётчик лайков), здесь не место.\n\n"
                   "Больший риск для свежести - сам конвейер. Делайте индексатор идемпотентным (повторная запись "
                   "одного товара безвредна: используйте id товара и версию) и периодически запускайте полную "
                   "переиндексацию, чтобы чинить расхождения."),
             points=[
                 ("Never use Elasticsearch as the only database: it is eventually consistent and not built for "
                  "transactions.",
                  "Никогда не используйте Elasticsearch как единственную базу: он согласован лишь в конечном счёте "
                  "и не рассчитан на транзакции."),
                 ("Keep documents flat. There are no real joins, so copy the needed brand name into the product "
                  "document.",
                  "Держите документы плоскими. Настоящих джойнов нет, поэтому копируйте нужное (например, название "
                  "бренда) прямо в документ товара."),
             ]),
    ],
    hints=[
        ("Why can a B-tree index not speed up `LIKE '%word%'`?",
         "Почему B-tree индекс не ускоряет `LIKE '%слово%'`?"),
        ("How big is the data? Is a PostgreSQL full-text index really too small a tool here?",
         "Каков размер данных? Правда ли, что полнотекстового индекса PostgreSQL здесь мало?"),
        ("If a word could point straight to the products that contain it, how would you search two words?",
         "Если бы слово сразу указывало на товары, где оно есть, как бы вы искали два слова?"),
        ("A product is edited in PostgreSQL. List every step until it is searchable, and what can fail.",
         "Товар отредактировали в PostgreSQL. Перечислите все шаги, пока он не станет доступен в поиске, и что "
         "может сломаться."),
    ],
    rubric=[
        ("Junior: knows why `LIKE '%x%'` is slow and that Elasticsearch is a search engine, not the main database.",
         "Начинающий: знает, почему `LIKE '%x%'` медленный и что Elasticsearch - поисковик, а не главная база."),
        ("Mid-level: explains the inverted index, keeps PostgreSQL as truth and syncs through a queue, and "
         "separates `must` from `filter`.",
         "Middle: объясняет инвертированный индекс, оставляет PostgreSQL источником истины и синхронизирует через "
         "очередь, различает `must` и `filter`."),
        ("Senior: sizes shards and replicas from the numbers, explains scatter-gather, the 1 second refresh and "
         "immutable segments, and makes the indexer idempotent.",
         "Senior: считает шарды и реплики по цифрам, объясняет scatter-gather, refresh раз в секунду и "
         "неизменяемые сегменты, делает индексатор идемпотентным."),
        ("Staff: plans reindexing without downtime, drift repair, deep pagination with `search_after`, hot and cold "
         "data tiers and cost.",
         "Staff: планирует переиндексацию без простоя, починку расхождений, глубокую пагинацию через "
         "`search_after`, горячие и холодные уровни данных и стоимость."),
    ],
    pitfalls=[
        ("Using Elasticsearch as the primary database. It can lose or delay data, so keep a real source of truth.",
         "Использовать Elasticsearch как основную базу. Он может потерять или задержать данные, нужен настоящий "
         "источник истины."),
        ("Forgetting that the copy is stale and can drift. Always say how you sync and how you repair.",
         "Забыть, что копия устаревает и может разойтись. Всегда говорите, как вы синхронизируете и как чините."),
        ("Putting frequently changing fields (counters, stock) into the index, which causes constant "
         "delete-and-rewrite work.",
         "Класть в индекс часто меняющиеся поля (счётчики, остатки), что вызывает постоянную работу "
         "\"пометить удалённым и переписать\"."),
        ("When NOT to use it: small data (under about 100K documents) or simple lookups, where a database query "
         "or PostgreSQL full-text search is simpler and good enough.",
         "Когда НЕ брать: небольшие данные (меньше примерно 100 тыс. документов) или простые выборки, где запрос "
         "к базе или полнотекстовый поиск PostgreSQL проще и достаточно хорош."),
    ],
    followups=[
        ("How would you add \"did you mean\" and autocomplete as the user types?",
         "Как добавить \"возможно, вы имели в виду\" и автодополнение по мере набора?"),
        ("How would you change the mapping of a live index without downtime?",
         "Как изменить mapping работающего индекса без простоя?"),
        ("How would you rank results using both text match and popularity?",
         "Как ранжировать результаты, учитывая и совпадение текста, и популярность?"),
    ],
    figures=[
        dict(svg=arch({"p": (0, 0, "PostgreSQL\n(truth)", "db"), "cdc": (1.3, 0, "CDC +\nqueue"),
                       "i": (2.6, 0, "Indexer", "worker"), "e": (3.9, 0, "Elasticsearch\n(search copy)", "db"),
                       "c": (0, 1.5, "Client", "client"), "a": (1.95, 1.5, "Search API", "worker")},
                      [("p", "cdc", "changes"), ("cdc", "i"), ("i", "e", "index"),
                       ("c", "a"), ("a", "e", "search", "both"), ("a", "p", "details by id", "dash")],
                      cw=130, bw=104, bh=58, rh=88),
             caption=("PostgreSQL stays the truth. Every change flows through CDC and a queue into Elasticsearch. "
                      "The search API reads only from Elasticsearch.",
                      "PostgreSQL остаётся истиной. Каждое изменение идёт через CDC и очередь в Elasticsearch. "
                      "Поисковый API читает только из Elasticsearch."),
             after=3),
        dict(svg=_inverted(),
             caption=("The inverted index maps each word to the documents that contain it, so a search is a lookup "
                      "plus an intersection.",
                      "Инвертированный индекс сопоставляет каждому слову документы, где оно есть, поэтому поиск - это "
                      "обращение по ключу и пересечение."),
             after="d1"),
        dict(svg=sequence(["Client", "Coordinator", "Shard 1", "Shard 2", "Shard 3"],
                          [(0, 1, "search"), (1, 2, "query"), (1, 3, "query"), (1, 4, "query"),
                           (2, 1, "top 20 ids", "dash"), (3, 1, "top 20 ids", "dash"), (4, 1, "top 20 ids", "dash"),
                           (1, 3, "fetch hit docs"), (1, 0, "final 20 results", "dash")], cw=108, rowh=27),
             caption=("Scatter-gather: query every shard, merge the small top lists, then fetch only the winning "
                      "documents.",
                      "Scatter-gather: опросить каждый шард, слить короткие списки лучших, затем забрать только "
                      "документы-победители."),
             after="d2"),
        dict(svg=_segments(),
             caption=("Segments never change. An update marks the old copy deleted and writes a new one. A merge "
                      "builds a bigger segment without the deleted data.",
                      "Сегменты не меняются. Обновление помечает старую копию удалённой и пишет новую. Слияние "
                      "строит сегмент побольше без удалённых данных."),
             after="d3"),
    ],
)
