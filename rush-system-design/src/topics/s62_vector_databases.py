"""Key technologies: vector databases, framed as semantic product search for an online store."""
from figs import *
from sdfigs import *


def _scatter():
    """2-D picture of an embedding space: shoes cluster, tech cluster, a query point and its 3 nearest."""
    out = [rect(2, 2, 400, 200, "w")]
    pts = {"sneakers": (235, 62, -42, -2), "nurse clogs": (305, 108, 44, 0), "running shoes": (215, 105, -44, 0),
           "boots": (345, 45, 0, -13), "tablet": (60, 120, 0, 14), "laptop": (90, 150, 0, 14),
           "phone": (150, 165, 0, 14)}
    q = (262, 95)
    out.append(circle(q[0], q[1], 50, "none", dash=True))
    for name, (x, y, dx, dy) in pts.items():
        out.append(circle(x, y, 5, "g"))
        out.append(text(x + dx, y + dy, name, 11))
    out.append(poly([(q[0], q[1] - 8), (q[0] + 7, q[1] + 6), (q[0] - 7, q[1] + 6)], "#000"))
    out.append(text(q[0], q[1] + 20, "query", 11, bold=True))
    out.append(text(q[0], q[1] + 66, "3 nearest = the answer", 11, italic=True))
    out.append(text(202, 192, "(2 of 768 dimensions)", 10, fill="#555"))
    return svg(404, 204, *out)


def _hnsw():
    """HNSW layers with one greedy search path."""
    x = lambda i: 96 + 36 * i
    layers = [("Layer 2", 28, [0, 4, 8]), ("Layer 1", 72, [0, 2, 4, 6, 8, 10]), ("Layer 0\n(all)", 116, list(range(12)))]
    path_nodes = {0: [0, 4, 8], 1: [8, 10], 2: [10, 9]}
    qi = 9.3
    out = []
    for li, (lab, y, idx) in enumerate(layers):
        for k, s in enumerate(lab.split("\n")):
            out.append(text(40, y + (k - (len(lab.split("\n")) - 1) / 2) * 13, s, 11, bold=True))
        for a, b in zip(idx, idx[1:]):
            out.append(line(x(a), y, x(b), y, sw=1))
        pn = path_nodes[li]
        for a, b in zip(pn, pn[1:]):
            d = 1 if x(b) > x(a) else -1
            out.append(line(x(a) + d * 8, y, x(b) - d * 10, y, arrow=True, sw=2.6))
        for i in idx:
            out.append(circle(x(i), y, 7, "#bdbdbd" if i in pn else "w"))
    for li, (cur, nxt) in enumerate([(8, 8), (10, 10)]):
        out.append(line(x(cur), layers[li][1] + 8, x(nxt), layers[li + 1][1] - 10, arrow=True, dash=True, sw=1.6))
    out.append(text(x(0), 10, "entry point", 10, italic=True))
    out.append(line(x(qi), 156, x(qi), 126, arrow=True, sw=1.6))
    out.append(text(x(qi), 166, "query vector", 11, bold=True))
    return svg(540, 178, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Vector databases", "Embeddings", "ANN search", "HNSW"],
    title=("Vector Databases", "Векторные базы данных"),
    statement=(
        "You run an online store with 10 million products. Search is keyword-based, so a customer who types "
        "\"comfortable shoes for standing all day\" finds nothing: no title contains those words, while a product "
        "called \"Cushioned nurse sneakers\" is exactly right. Marketing also wants \"find similar products\" and "
        "\"search by photo\".\n\n"
        "Search must answer in under 50 ms at 500 queries per second, and new products must show up within minutes. "
        "Your tech lead says: \"We need a vector database.\" Explain what that means, how similarity search works "
        "inside, and whether you need a special database at all.",
        "Вы отвечаете за интернет-магазин с 10 млн товаров. Поиск сейчас по ключевым словам, поэтому клиент, "
        "который пишет \"удобная обувь, чтобы стоять весь день\", ничего не находит: ни в одном названии нет этих "
        "слов, хотя товар \"Кроссовки для медсестёр с амортизацией\" подходит идеально. Маркетинг также хочет "
        "\"похожие товары\" и \"поиск по фото\".\n\n"
        "Поиск должен отвечать быстрее 50 мс при 500 запросах в секунду, а новые товары должны появляться в поиске "
        "в течение минут. Техлид говорит: \"Нам нужна векторная база\". Объясните, что это значит, как внутри "
        "работает поиск по сходству и нужна ли вообще специальная база.",
    ),
    examples="""\
Scale / Масштаб:
  10M products, one 768-number vector each / 10 млн товаров, у каждого вектор из 768 чисел
  500 searches per second, answer < 50 ms / 500 поисков в секунду, ответ < 50 мс
  ~100K new or changed products per day / ~100 тыс. новых или изменённых товаров в день
  recall >= 95% (we may miss 1 in 20 true neighbours) / recall >= 95%""",
    clarify=[
        ("What does \"similar\" mean? Similar in meaning for text, and similar look for photos. We use ready-made "
         "embedding models, one for text and one for images.",
         "Что значит \"похожий\"? Близкий по смыслу для текста и по внешнему виду для фото. Мы берём готовые "
         "модели эмбеддингов: одну для текста, одну для картинок."),
        ("Must results be exact? No. Ten very good results are enough. Missing 1 true neighbour in 20 is fine "
         "(recall 95%).",
         "Результаты должны быть точными? Нет. Десять очень хороших результатов достаточно. Пропустить 1 "
         "настоящего соседа из 20 нормально (recall 95%)."),
        ("Do we need filters? Yes: \"in stock\", price range, category, combined with similarity.",
         "Нужны ли фильтры? Да: \"в наличии\", диапазон цены, категория, вместе с поиском по сходству."),
        ("How fresh must the index be? A new product may take a few minutes to become searchable. It does not have "
         "to be instant.",
         "Насколько свежим должен быть индекс? Новому товару можно несколько минут появляться в поиске. Мгновенно "
         "не обязательно."),
    ],
    requirements=dict(
        functional=[
            ("Search products by a text query or a photo and get the 10 most similar ones.",
             "Искать товары по тексту или фото и получать 10 самых похожих."),
            ("Show similar products for a given product.", "Показывать похожие товары для заданного товара."),
            ("Combine similarity with filters (in stock, price, category).",
             "Совмещать сходство с фильтрами (в наличии, цена, категория)."),
        ],
        nonfunctional=[
            ("Answer in under 50 ms at 500 queries per second.",
             "Отвечать быстрее 50 мс при 500 запросах в секунду."),
            ("Recall of at least 95%.", "Recall не ниже 95%."),
            ("New or changed products are searchable within about 5 minutes (eventual consistency).",
             "Новые и изменённые товары доступны в поиске примерно за 5 минут (согласованность в конечном счёте)."),
            ("The vector index is derived data. The main database stays the source of truth, and the index can be "
             "rebuilt from it.",
             "Векторный индекс - производные данные. Источник правды - основная база, индекс можно "
             "пересобрать из неё."),
        ],
        estimates=[
            ("One vector: 768 numbers x 4 bytes = about 3 KB. 10M products = about 30 GB of raw vectors. An HNSW "
             "index roughly doubles it, so about 60 GB.",
             "Один вектор: 768 чисел x 4 байта = около 3 КБ. 10 млн товаров - около 30 ГБ сырых векторов. Индекс "
             "HNSW примерно удваивает объём, то есть около 60 ГБ."),
            ("Exact search: one query compares with 10M vectors x 768 numbers = about 8 billion multiply-adds. At "
             "500 queries per second that is 4 trillion per second, far too much for one machine.",
             "Точный поиск: один запрос сравнивается с 10 млн векторов x 768 чисел = около 8 млрд умножений-сложений. "
             "При 500 запросах в секунду это 4 трлн в секунду, для одной машины слишком много."),
            ("Approximate search looks at only a few thousand vectors per query. That is about 3,000 times less "
             "work, and a tuned index answers in 1-10 ms. But turning the query text into a vector is a model call of "
             "roughly 10-20 ms, so a good part of the 50 ms goes there.",
             "Приближённый поиск смотрит лишь несколько тысяч векторов на запрос. Это примерно в 3 000 раз меньше "
             "работы, и настроенный индекс отвечает за 1-10 мс. Но превратить текст запроса в вектор - это вызов "
             "модели, примерно 10-20 мс, так что заметная часть из 50 мс уходит туда."),
        ],
    ),
    data_model=dict(
        text=("The source of truth is the products table. The vector index keeps only the id, the vector and a few "
              "fields for filters. Store the model version, because vectors from different models cannot be "
              "compared.",
              "Источник правды - таблица товаров. Векторный индекс хранит только id, вектор и несколько полей для "
              "фильтров. Храните версию модели, потому что векторы от разных моделей нельзя сравнивать."),
        code="""\
products (main DB)            vector index
  id, title, description        product_id
  price, in_stock, ...          vector (768 numbers)
                                model_version
                                in_stock, price, category   -- for filters""",
    ),
    solutions=[
        dict(name=("Weak: exact search, compare the query with every vector",
                   "Слабо: точный поиск, сравниваем запрос со всеми векторами"),
             text=("First the idea. An embedding (vector) is a list of numbers that describes a thing, made by a "
                   "machine-learning model. Similar things get close numbers: \"sneakers\" and \"running shoes\" "
                   "land near each other, \"laptop\" lands far away. \"Similar\" then means \"close\", usually "
                   "measured with cosine similarity (the angle between two vectors).\n\n"
                   "The simplest search: embed all 10M products, embed the query, compare it with every product "
                   "and keep the best 10. This is exact KNN (k nearest neighbours).",
                   "Сначала идея. Эмбеддинг (вектор) - это список чисел, который описывает объект и создаётся "
                   "моделью машинного обучения. Похожие объекты получают близкие числа: \"кроссовки\" и \"беговая "
                   "обувь\" оказываются рядом, а \"ноутбук\" - далеко. \"Похожий\" значит \"близкий\", обычно это "
                   "меряют косинусным сходством (угол между двумя векторами).\n\n"
                   "Самый простой поиск: превратить в векторы все 10 млн товаров, превратить запрос, сравнить его "
                   "с каждым товаром и оставить 10 лучших. Это точный KNN (k ближайших соседей)."),
             points=[
                 ("It is 100% correct, and it is fine for up to about 100,000 vectors.",
                  "Он на 100% точный и вполне годится примерно до 100 000 векторов."),
                 ("For 10M vectors one query needs about 8 billion operations. At 500 queries per second no single "
                  "machine keeps up, and one query is far from 50 ms.",
                  "Для 10 млн векторов один запрос - около 8 млрд операций. При 500 запросах в секунду ни одна "
                  "машина не справится, и один запрос далёк от 50 мс."),
             ]),
        dict(name=("Good: add an ANN index to the database you already have",
                   "Хорошо: добавить ANN-индекс в уже существующую базу"),
             text=("Add a `vector(768)` column to the products table in Postgres and build an HNSW index on it "
                   "(the `pgvector` extension). ANN means approximate nearest neighbours: we accept a small chance "
                   "of missing a true neighbour in exchange for a huge speed-up. A search is plain SQL:\n\n"
                   "`SELECT id FROM products WHERE in_stock ORDER BY embedding <=> :q LIMIT 10`\n\n"
                   "Elasticsearch kNN and Redis vector search follow the same idea. Start here: it is one system, "
                   "and at a few million vectors it works well.",
                   "Добавляем в таблицу товаров в Postgres колонку `vector(768)` и строим по ней индекс HNSW "
                   "(расширение `pgvector`). ANN - это approximate nearest neighbours, приближённые ближайшие "
                   "соседи: мы соглашаемся на небольшой шанс пропустить настоящего соседа ради огромного ускорения. "
                   "Поиск - обычный SQL:\n\n"
                   "`SELECT id FROM products WHERE in_stock ORDER BY embedding <=> :q LIMIT 10`\n\n"
                   "Elasticsearch kNN и векторный поиск Redis работают по той же идее. Начните отсюда: это одна "
                   "система, и на нескольких миллионах векторов она работает хорошо."),
             points=[
                 ("You get transactions, joins and filters in one query, and no new system to run.",
                  "Вы получаете транзакции, соединения и фильтры в одном запросе и не поднимаете новую систему."),
                 ("The HNSW index (about 60 GB) must live in RAM and takes hours to build. It shares the machine "
                  "with order traffic. One node limits scale (look at a dedicated system above about 100M vectors).",
                  "Индекс HNSW (около 60 ГБ) должен жить в памяти и строится часами. Он делит машину с трафиком "
                  "заказов. Один узел ограничивает рост (выделенную систему стоит рассматривать от 100 млн "
                  "векторов)."),
             ]),
        dict(name=("Strong: a separate vector service that is only an index",
                   "Сильно: отдельный векторный сервис, который является только индексом"),
             text=("Keep Postgres as the source of truth. A separate vector service (Qdrant, Milvus, Pinecone, or an "
                   "Elasticsearch cluster) holds only ids, vectors and a few filter fields. A search goes: text, "
                   "embedding model, vector service returns about 200 ids, the app loads the products from "
                   "Postgres, and an optional re-ranker orders them. A re-ranker is a slower, smarter model that "
                   "sorts a short list.\n\n"
                   "Product changes flow through a queue to an index worker that embeds them and writes them into "
                   "the vector service. At 10M you may stay with the previous solution. This one is where you grow "
                   "when memory or load demand it.",
                   "Postgres остаётся источником правды. Отдельный векторный сервис (Qdrant, Milvus, Pinecone или "
                   "кластер Elasticsearch) хранит только id, векторы и несколько полей для фильтров. Поиск идёт так: "
                   "текст, модель эмбеддингов, векторный сервис возвращает около 200 id, приложение грузит товары из "
                   "Postgres, а необязательный re-ranker упорядочивает их. Re-ranker - это более медленная и умная "
                   "модель, которая сортирует короткий список.\n\n"
                   "Изменения товаров идут через очередь к воркеру индекса, который считает эмбеддинги и пишет их в "
                   "векторный сервис. На 10 млн можно остаться и на прошлом решении. Это решение - то, к чему "
                   "приходят, когда не хватает памяти или нагрузки."),
             points=[
                 ("Scale and tune the index on its own: shards for memory, replicas for load and availability.",
                  "Индекс масштабируется и настраивается отдельно: шарды для памяти, реплики для нагрузки и "
                  "доступности."),
                 ("The index is disposable: if it is lost, rebuild it from Postgres. Never make it the only copy.",
                  "Индекс одноразовый: если он потерян, его пересобирают из Postgres. Никогда не делайте его "
                  "единственной копией."),
                 ("Cost: one more system to operate, and search becomes eventually consistent (seconds to minutes "
                  "behind).",
                  "Цена: ещё одна система в эксплуатации, а поиск становится согласованным в конечном счёте (отстаёт "
                  "на секунды-минуты)."),
             ]),
    ],
    deep_dives=[
        dict(title=("How does approximate search skip most comparisons? HNSW and IVF",
                    "Как приближённый поиск пропускает большинство сравнений? HNSW и IVF"),
             text=("The quality measure is recall: of the true top 10, how many did we return? Recall 0.95 means 9.5 "
                   "out of 10 on average.\n\n"
                   "HNSW (hierarchical navigable small world) is the most popular index. Think of a skip list with "
                   "express lanes, but built on a graph. Every vector is a node linked to its nearest neighbours. "
                   "Layer 0 holds all vectors. Higher layers hold a random few, and they act as long jumps. Search "
                   "starts at the top. At each layer it walks to the neighbour closest to the query until nobody "
                   "is closer, then drops one layer down. At layer 0 it does a small local search for the best "
                   "10. It looks at a few thousand nodes instead of 10 million.\n\n"
                   "IVF (inverted file) is the other idea: k-means splits the vectors into clusters, and a query "
                   "scans only the `nprobe` closest ones. More clusters scanned means better recall but slower.",
                   "Мера качества - recall: сколько из настоящих топ-10 мы вернули? Recall 0,95 означает в среднем "
                   "9,5 из 10.\n\n"
                   "HNSW (hierarchical navigable small world) - самый популярный индекс. Представьте skip list с "
                   "\"скоростными полосами\", только на графе. Каждый вектор - вершина, связанная со своими "
                   "ближайшими соседями. Уровень 0 содержит все векторы. Верхние уровни содержат случайную малую "
                   "часть и работают как длинные прыжки. Поиск начинается сверху. На каждом уровне он идёт к "
                   "соседу, ближайшему к запросу, пока никто не окажется ближе, и спускается на уровень ниже. На "
                   "уровне 0 делается небольшой локальный поиск лучших 10. Он просматривает несколько тысяч вершин "
                   "вместо 10 миллионов.\n\n"
                   "IVF (inverted file) - другая идея: k-means делит векторы на кластеры, а запрос просматривает "
                   "только `nprobe` ближайших. Чем больше кластеров просмотрено, тем выше recall, но медленнее."),
             points=[
                 ("Everything is a three-way trade-off between recall, latency and memory. HNSW gives the best "
                  "recall at low latency but costs about 2x the raw vectors in RAM and is slow to build. IVF is "
                  "smaller and builds faster but has lower recall at the same speed.",
                  "Всё - это компромисс между recall, задержкой и памятью. HNSW даёт лучший recall при малой "
                  "задержке, но стоит около 2x от сырых векторов в памяти и медленно строится. IVF меньше и "
                  "строится быстрее, но при той же скорости recall ниже."),
             ]),
        dict(title=("Filters, inserts and updates", "Фильтры, вставки и обновления"),
             text=("Filters. \"Top 10 similar AND in stock\" is harder than it sounds. Post-filtering takes the top "
                   "100 similar items and removes out-of-stock ones, but a strict filter may leave fewer than 10. "
                   "Pre-filtering filters first and then searches the survivors, but the index was built for the "
                   "whole set. Which one wins depends on the data. If the filter keeps a tiny set (one seller with "
                   "500 products), pre-filter and compare them all exactly. Many databases filter while walking "
                   "the graph.\n\n"
                   "Inserts. Adding a vector to HNSW is costly, and the graph gets worse after many inserts. The "
                   "usual fix is a small hot index for new items (even an unindexed list that we scan fully) next "
                   "to the big cold index. Queries search both and merge. Now and then the hot part is merged into "
                   "the cold one with a rebuild. An update is a delete plus an insert, and a delete only marks the "
                   "vector until the next rebuild.",
                   "Фильтры. \"Топ-10 похожих И в наличии\" сложнее, чем кажется. Пост-фильтрация берёт 100 "
                   "похожих и убирает товары не в наличии, но строгий фильтр может оставить меньше 10. "
                   "Пре-фильтрация сначала фильтрует, а потом ищет среди оставшихся, но индекс построен на весь "
                   "набор. Что лучше, зависит от данных. Если фильтр оставляет крошечный набор (один продавец с 500 "
                   "товарами), делайте пре-фильтр и сравнивайте все точно. Многие базы фильтруют прямо во время "
                   "обхода графа.\n\n"
                   "Вставки. Добавление вектора в HNSW дорогое, а после множества вставок граф ухудшается. "
                   "Обычное решение - маленький горячий индекс для новых товаров (даже неиндексированный список, "
                   "который просматривается целиком) рядом с большим холодным. Запрос ищет в обоих и сливает "
                   "результат. Время от времени горячую часть вливают в холодную с перестройкой. Обновление - это "
                   "удаление плюс вставка, а удаление лишь помечает вектор до следующей перестройки."),
             points=[
                 ("Rebuilding HNSW over millions of vectors can take hours. Build a new index next to the old one, "
                  "then swap.",
                  "Перестройка HNSW на миллионах векторов может занять часы. Стройте новый индекс рядом со старым, "
                  "потом переключайтесь."),
                 ("New embedding model means all old vectors are incompatible. Store `model_version`, re-embed in "
                  "the background, run two indexes, then switch.",
                  "Новая модель эмбеддингов означает, что все старые векторы несовместимы. Храните "
                  "`model_version`, пересчитывайте в фоне, держите два индекса, потом переключайтесь."),
             ]),
        dict(title=("Sizing and scaling", "Размер и масштабирование"),
             text=("Memory first. A float is 4 bytes, so 768 numbers are 3 KB. 10M vectors are 30 GB, and HNSW "
                   "doubles it to about 60 GB of RAM. Quantization (1 byte per number instead of 4) cuts memory "
                   "about 4 times for a small loss of recall.\n\n"
                   "To scale, shard by product id: every shard has its own index. A query goes to all shards, each "
                   "returns its own top 10, and the service merges them into one top 10. Replicas add availability "
                   "and throughput. One in-memory node does thousands of queries per second, so here we scale for "
                   "memory and availability, not speed: for example 3 shards of about 20 GB, 2 replicas.",
                   "Сначала память. Число float занимает 4 байта, поэтому 768 чисел - это 3 КБ. 10 млн векторов - "
                   "30 ГБ, а HNSW удваивает это до примерно 60 ГБ памяти. Квантизация (1 байт на число вместо 4) "
                   "уменьшает память примерно в 4 раза за небольшую потерю recall.\n\n"
                   "Для масштабирования шардируем по id товара: у каждого шарда свой индекс. Запрос идёт на все "
                   "шарды, каждый возвращает свои топ-10, а сервис сливает их в один топ-10. Реплики дают "
                   "доступность и пропускную способность. Один узел с индексом в памяти отдаёт тысячи запросов в "
                   "секунду, поэтому здесь мы масштабируемся ради памяти и доступности, а не скорости: например, "
                   "3 шарда по примерно 20 ГБ и 2 реплики."),
             points=[
                 ("When NOT to use it: lookups by id or SKU, small data (under about 100,000 vectors, compare them "
                  "all), or as the only copy of data. Vector search finds similar things, not identical ones.",
                  "Когда НЕ брать: поиск по id или артикулу, мало данных (до примерно 100 000 векторов - сравните "
                  "все), единственная копия данных. Векторный поиск находит похожее, а не идентичное."),
             ]),
    ],
    hints=[
        ("Why does keyword search miss \"cosy sneakers\" for \"comfortable shoes\"? What would let a computer see "
         "the meaning?",
         "Почему поиск по словам не находит \"cosy sneakers\" по запросу \"удобная обувь\"? Что позволило бы "
         "компьютеру увидеть смысл?"),
        ("How much memory is one 768-number vector? How many operations does one exact search over 10M need?",
         "Сколько памяти занимает один вектор из 768 чисел? Сколько операций нужно одному точному поиску по 10 "
         "млн?"),
        ("Could you skip most comparisons if you accept the right answer 95 times out of 100?",
         "Можно ли пропустить большинство сравнений, если согласиться на правильный ответ 95 раз из 100?"),
        ("A product goes out of stock. Where do you filter, and what if the filter removes most of the top 100?",
         "Товар закончился. Где вы фильтруете и что, если фильтр убирает большую часть из топ-100?"),
    ],
    rubric=[
        ("Junior: explains an embedding as a list of numbers where similar things are close, and knows that "
         "comparing with everything is too slow.",
         "Начинающий: объясняет эмбеддинг как список чисел, где похожее лежит близко, и знает, что сравнение со "
         "всем слишком медленное."),
        ("Mid-level: explains approximate search (HNSW or IVF), the recall-latency-memory trade-off, starts with "
         "pgvector, keeps the main database as the source of truth.",
         "Middle: объясняет приближённый поиск (HNSW или IVF), компромисс recall-задержка-память, начинает с "
         "pgvector, оставляет основную базу источником правды."),
        ("Senior: handles filters (pre vs post), a hot plus cold index for inserts, sizing (3 KB, about 60 GB), "
         "sharding with a merge of top-K, and `model_version`.",
         "Senior: разбирается с фильтрами (пре и пост), горячим и холодным индексом для вставок, расчётом (3 КБ, "
         "около 60 ГБ), шардированием со слиянием топ-K и `model_version`."),
        ("Staff: decides when a dedicated database pays off (100M+), adds a re-ranker, plans the move to a new "
         "model, measures quality on a test set.",
         "Staff: решает, когда окупается выделенная база (100 млн+), добавляет re-ranker, планирует переход на "
         "новую модель, измеряет качество на тестовом наборе."),
    ],
    pitfalls=[
        ("Using a vector database as the source of truth or for exact lookups by id.",
         "Использовать векторную базу как источник правды или для точного поиска по id."),
        ("Taking a dedicated vector database at a few million vectors. Try pgvector first.",
         "Брать выделенную векторную базу на нескольких миллионах векторов. Сначала попробуйте pgvector."),
        ("Ignoring strict filters: post-filtering can return fewer than 10 results.",
         "Игнорировать строгие фильтры: пост-фильтрация может вернуть меньше 10 результатов."),
    ],
    followups=[
        ("How would you support \"red running shoes\" so that colour matches exactly and meaning matches softly "
         "(hybrid search)?",
         "Как поддержать запрос \"красные беговые кроссовки\", чтобы цвет совпадал точно, а смысл - мягко "
         "(гибридный поиск)?"),
        ("How would you add a re-ranker to improve quality, and what does it do to latency?",
         "Как добавить re-ranker для качества и что он делает с задержкой?"),
    ],
    figures=[
        dict(svg=_scatter(),
             caption=("A 2-D picture of embedding space: similar things sit close together, and \"similar\" means "
                      "\"near the query\".",
                      "Двумерная картинка пространства эмбеддингов: похожее лежит рядом, а \"похожий\" значит "
                      "\"рядом с запросом\"."),
             after=1),
        dict(svg=_hnsw(),
             caption=("HNSW search: start at the sparse top layer, walk to the neighbour closest to the query, drop "
                      "one layer, repeat. Layer 0 finishes the job.",
                      "Поиск в HNSW: начинаем на разреженном верхнем уровне, идём к ближайшему к запросу соседу, "
                      "спускаемся на уровень ниже, повторяем. Уровень 0 завершает работу."),
             after="d1"),
        dict(svg=arch({"c": (0, 1, "Client", "client"), "a": (1, 1, "Search\nservice"),
                       "e": (2, 0, "Embedding\nmodel", "worker"), "v": (2, 1, "Vector DB", "db"),
                       "p": (2, 2, "Postgres", "db"), "w": (3, 1, "Index\nworker", "worker"),
                       "q": (3, 2, "Change\nqueue")},
                      [("c", "a"), ("a", "e", "1 embed"), ("a", "v", "2 ids"), ("a", "p", "3 details"),
                       ("p", "q", "changes"), ("q", "w"), ("w", "v", "upsert"), ("w", "e", "embed", "dash")],
                      cw=135, bw=92),
             caption=("The strong design: Postgres stays the source of truth, the vector service is only an index, "
                      "and changes reach it through a queue.",
                      "Сильный вариант: Postgres остаётся источником правды, векторный сервис - только индекс, а "
                      "изменения попадают в него через очередь."),
             after=3),
        dict(svg=arch({"r": (0, 1, "Search\nservice"), "s1": (1.4, 0, "Shard 1", "db"),
                       "s2": (1.4, 1, "Shard 2", "db"), "s3": (1.4, 2, "Shard 3", "db")},
                      [("r", "s1", "top 10", "both"), ("r", "s2", "top 10", "both"), ("r", "s3", "top 10", "both")]),
             caption=("Fan-out search: every shard returns its own top 10, and the service merges them into the "
                      "final top 10.",
                      "Поиск по всем шардам: каждый шард возвращает свои топ-10, а сервис сливает их в итоговые "
                      "топ-10."),
             after="d3"),
    ],
)
