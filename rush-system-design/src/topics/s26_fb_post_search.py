"""Facebook Post Search (source: 24-breakdowns/10-fb-post-search). Shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def _inverted():
    """Three posts on the left, the inverted index (keyword -> post ids) on the right."""
    out = [text(4, 8, "Posts (what we store)", 11, anchor="start", bold=True),
           text(300, 8, "Inverted index (word -> post ids)", 11, anchor="start", bold=True)]
    posts = [("1", "Taylor Swift concert"), ("2", "Swift bird"), ("3", "Taylor concert")]
    for i, (pid, body) in enumerate(posts):
        y = 22 + i * 34
        out += [rect(4, y, 220, 26, "w"), text(14, y + 13, pid, 12, anchor="start", bold=True),
                text(34, y + 13, body, 12, anchor="start")]
    idx = [("taylor", "1, 3"), ("swift", "1, 2"), ("concert", "1, 3"), ("bird", "2")]
    for i, (k, ids) in enumerate(idx):
        y = 22 + i * 26
        out += [rect(300, y, 90, 26, "g"), text(345, y + 13, k, 12, bold=True),
                rect(390, y, 90, 26, "w"), text(435, y + 13, ids, 12)]
    out.append(line(226, 60, 296, 60, arrow=True))
    out.append(text(261, 48, "tokenize", 10.5))
    return svg(490, 132, *out)


def _bigrams():
    """Words of one sentence and the bigram tokens (pairs of neighbouring words)."""
    words = ["I", "saw", "Taylor", "Swift", "at", "the", "concert"]
    cw, x0 = 74, 6
    out = []
    for i, w in enumerate(words):
        out += [rect(x0 + i * cw, 6, cw - 6, 28, "g" if w in ("Taylor", "Swift") else "w"), text(x0 + i * cw + (cw - 6) / 2, 20, w, 12.5)]
    for i in range(len(words) - 1):
        xa, xb = x0 + i * cw + (cw - 6) / 2, x0 + (i + 1) * cw + (cw - 6) / 2
        yb = 48 if i % 2 == 0 else 78
        out.append(path("M%s,36 V%s H%s V36" % (xa, yb, xb), sw=1.1))
        out.append(text((xa + xb) / 2, yb + 11, "%s %s" % (words[i], words[i + 1]), 10.5, bold=(i == 2)))
    return svg(x0 + len(words) * cw, 106, *out)


TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Inverted index", "Search", "Caching", "Write scaling", "Hot and cold data"],
    title=("Design Facebook Post Search", "Поиск по постам Facebook"),
    statement=(
        "Design the search over posts of a social network. A user types a keyword such as `taylor`, and the "
        "system returns matching posts. Results can be sorted by recency (newest first) or by number of likes.\n\n"
        "The interviewer says: you may not use a ready search engine such as Elasticsearch or a built-in "
        "full-text index. They want to see that you understand data layout and indexing.",
        "Спроектируйте поиск по постам социальной сети. Пользователь вводит слово, например `taylor`, и система "
        "возвращает подходящие посты. Результаты можно сортировать по свежести (сначала новые) или по числу "
        "лайков.\n\n"
        "Интервьюер говорит: готовые поисковые движки вроде Elasticsearch и встроенный полнотекстовый индекс "
        "использовать нельзя. Он хочет увидеть, что вы понимаете, как раскладывать данные и строить индексы.",
    ),
    examples="""\
Scale / Масштаб:
  1B users, ~1 post and ~10 likes and ~1 search per user per day / 1 млрд пользователей, ~1 пост, ~10 лайков и ~1 поиск в день на каждого
  10 years of history: 3.6 trillion posts / история за 10 лет: 3,6 трлн постов
  search < 500 ms, new post searchable in < 1 min / поиск < 500 мс, новый пост находится за < 1 мин""",
    clarify=[
        ("What can users do? Create posts, like posts, search by keyword, sort by recency or likes. Fuzzy matching "
         "(bird = ostrich), personalised results, privacy filters, media and live updates are out of scope.",
         "Что могут делать пользователи? Создавать и лайкать посты, искать по слову, сортировать по свежести или "
         "лайкам. Нечёткий поиск (bird = ostrich), персональная выдача, приватность, медиа и живые обновления "
         "вне рамок."),
        ("Is the result the same for everyone? Yes, no personalisation. This is good news: results can be cached "
         "and shared between users.",
         "Одинакова ли выдача для всех? Да, персонализации нет. Это хорошая новость: результаты можно кэшировать "
         "и делиться ими между пользователями."),
        ("How fast must a new post become searchable? Under 1 minute. Old and unpopular posts must still be "
         "findable, but may be slower.",
         "Как быстро новый пост должен стать доступен для поиска? За минуту. Старые и непопулярные посты тоже "
         "должны находиться, но могут отвечать медленнее."),
        ("Is this read-heavy or write-heavy? We must compute it, see the estimates below.",
         "Это система с упором на чтение или на запись? Это нужно посчитать, см. оценки ниже."),
    ],
    requirements=dict(
        functional=[
            ("Create and like posts.", "Создавать посты и ставить лайки."),
            ("Search posts by keyword.", "Искать посты по ключевому слову."),
            ("Sort results by recency or by like count.",
             "Сортировать результаты по свежести или по числу лайков."),
        ],
        nonfunctional=[
            ("Median search under 500 ms.", "Медианный поиск быстрее 500 мс."),
            ("A new post is searchable within 1 minute.",
             "Новый пост доступен для поиска в течение 1 минуты."),
            ("All posts are discoverable, even old and unpopular ones (these may be slower).",
             "Находятся все посты, в том числе старые и непопулярные (они могут отвечать медленнее)."),
            ("High availability and high request volume.",
             "Высокая доступность и большой поток запросов."),
        ],
        estimates=[
            ("Use 100K seconds per day to keep arithmetic easy. Posts: 1B per day / 100K = 10K posts per second.",
             "Берём 100 тыс. секунд в сутки, чтобы проще считать. Посты: 1 млрд в сутки / 100 тыс. = 10 тыс. "
             "постов в секунду."),
            ("Likes: 1B x 10 per day / 100K = 100K likes per second. Searches: 1B per day / 100K = 10K per second. "
             "So writes outnumber reads: this is a write-heavy system, not only a search problem.",
             "Лайки: 1 млрд x 10 в сутки / 100 тыс. = 100 тыс. лайков в секунду. Поиски: 1 млрд в сутки / 100 тыс. "
             "= 10 тыс. в секунду. Записей больше, чем чтений: это система с большой нагрузкой на запись, а не "
             "только задача про поиск."),
            ("Storage: 10 years x 365 x 1B = 3.6 trillion posts. At 1 KB each that is 3.6 PB. We cannot keep "
             "everything in fast memory.",
             "Хранилище: 10 лет x 365 x 1 млрд = 3,6 трлн постов. При 1 КБ на пост это 3,6 ПБ. Всё в быстрой "
             "памяти держать нельзя."),
            ("Index writes: a post has about 20 keywords, so 10K posts/s means about 200K index writes per second "
             "for each index.",
             "Записи в индекс: в посте около 20 ключевых слов, значит 10 тыс. постов/с - это около 200 тыс. "
             "записей в секунду на каждый индекс."),
        ],
    ),
    api=dict(
        text=("The read path is one search call. The write path takes new posts and likes. In a real system these "
              "writes arrive as events on a stream, but plain endpoints show the idea.",
              "Путь чтения - один запрос поиска. Путь записи принимает новые посты и лайки. В настоящей системе "
              "эти записи приходят событиями в потоке, но обычные эндпоинты хорошо показывают идею."),
        code="""\
GET /search?q=taylor&sort=recent|likes&cursor=...&pageSize=20
-> { "posts": [Post], "nextCursor": "..." }

POST /posts   { "content": "..." }          // write path
POST /posts/{id}/like                        // write path""",
    ),
    data_model=dict(
        text=("Besides the post store (owned by the Post service) we keep search indexes: one list of post ids "
              "per keyword and per sort order.",
              "Кроме хранилища постов (им владеет сервис постов) у нас есть поисковые индексы: по списку id постов "
              "на каждое слово и каждый порядок сортировки."),
        code="""\
posts (existing)      post_id | author_id | content | created_at | like_count
index_recent          keyword -> list of post_ids, newest at the end
index_likes           keyword -> sorted set of post_ids, score = like_count""",
    ),
    solutions=[
        dict(name=("Weak: scan the posts table with LIKE", "Слабо: перебор таблицы постов через LIKE"),
             text=("Keep all posts in a relational database. A search runs "
                   "`SELECT * FROM posts WHERE content LIKE '%taylor%'`. It returns the right answer.\n\n"
                   "But the database has no index for \"contains\", so it must read every post at query time.",
                   "Храним все посты в реляционной базе. Поиск - это "
                   "`SELECT * FROM posts WHERE content LIKE '%taylor%'`. Ответ правильный.\n\n"
                   "Но у базы нет индекса для \"содержит\", поэтому при каждом запросе ей приходится читать все "
                   "посты."),
             points=[
                 ("Reading 3.6 PB for each search is hopeless. Sharding only divides the work by the number of "
                  "machines, still far too slow.",
                  "Читать 3,6 ПБ на каждый поиск безнадёжно. Шардирование лишь делит работу на число машин, всё "
                  "равно слишком медленно."),
             ]),
        dict(name=("Good: inverted index in memory", "Хорошо: обратный индекс в памяти"),
             text=("An inverted index is the table at the back of a book: for each word it lists the pages where the "
                   "word appears. Here it maps each keyword to the ids of posts that contain it.\n\n"
                   "When a post is created, an ingestion service splits the text into words (this is "
                   "tokenization) and appends the post id to the list of every word. A search reads one list and "
                   "returns the posts. We keep the lists in Redis, an in-memory store, so reads are very fast.\n\n"
                   "Sorting is done at request time: fetch all ids of the word, look up each post's time or "
                   "likes, sort.",
                   "Обратный индекс - это указатель в конце книги: для каждого слова список страниц, где оно "
                   "встречается. У нас он сопоставляет каждое слово с id постов, где оно есть.\n\n"
                   "Когда создаётся пост, сервис приёма разбивает текст на слова (это токенизация) и добавляет id "
                   "поста в список каждого слова. Поиск читает один список и возвращает посты. Списки лежат в "
                   "Redis, хранилище в памяти, поэтому чтение очень быстрое.\n\n"
                   "Сортировка идёт во время запроса: берём все id слова, смотрим время или лайки каждого поста, "
                   "сортируем."),
             points=[
                 ("Fast lookup, but lists for common words have tens of millions of ids: hundreds of MB per "
                  "answer and as many lookups.",
                  "Поиск быстрый, но у частых слов списки содержат десятки миллионов id: сотни МБ на ответ и "
                  "столько же обращений за данными."),
                 ("Every post writes to about 20 keys, so writes are heavy.",
                  "Каждый пост пишет примерно в 20 ключей, поэтому запись тяжёлая."),
             ]),
        dict(name=("Strong: two ready-sorted indexes, caching, buffered ingestion",
                   "Сильно: два готово отсортированных индекса, кэш, буферизованный приём"),
             text=("Keep the results already sorted, so a search only takes the first page. For every keyword we "
                   "keep two structures. A plain list, newest at the end, for the recency order. A sorted set "
                   "(Redis keeps items ordered by a score) with the like count as score, for the likes order.\n\n"
                   "Writes go through a log such as Kafka: a durable stream that buffers bursts and lets many "
                   "ingestion workers read in parallel. Reads go through a CDN and a result cache. The next deep "
                   "dives remove the three remaining problems: read volume, like volume and storage.",
                   "Держим результаты уже отсортированными, чтобы поиск брал только первую страницу. Для каждого "
                   "слова храним две структуры. Простой список, новые в конце, для порядка по свежести. И "
                   "sorted set (Redis держит элементы упорядоченными по оценке), где оценка - число лайков, для "
                   "порядка по лайкам.\n\n"
                   "Запись идёт через лог вроде Kafka: надёжный поток, который сглаживает всплески и позволяет "
                   "многим воркерам приёма читать параллельно. Чтение идёт через CDN и кэш результатов. Следующие "
                   "разборы снимают три оставшиеся проблемы: объём чтения, объём лайков и хранилище."),
             points=[
                 ("Cost: two indexes means double the storage and more writes. We pay it for fast queries.",
                  "Цена: два индекса - это двойное хранилище и больше записей. Платим ею за быстрые запросы."),
                 ("Likes change often, and each like must update the score in every keyword the post is in.",
                  "Лайки меняются часто, и каждый лайк должен обновить оценку в каждом слове, где есть пост."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we handle 10K searches per second?",
                    "Как выдержать 10 тыс. поисков в секунду?"),
             text=("Two facts help us. There is no personalisation, so everybody who searches `taylor` sorted by "
                   "likes gets the same answer. And a post may appear up to a minute late, so slightly old answers "
                   "are fine. That is a perfect case for caching.\n\n"
                   "Result cache: store the answer to each (query, sort, page) in a distributed cache with a TTL "
                   "(expiry time) below one minute. We never serve an answer older than the freshness limit.\n\n"
                   "CDN: add `Cache-Control` headers to `/search` responses. A CDN is a set of HTTP caches around "
                   "the world, so a popular query is answered in tens of milliseconds from a nearby server and "
                   "never reaches us.",
                   "Нам помогают два факта. Персонализации нет, поэтому все, кто ищет `taylor` с сортировкой по "
                   "лайкам, получают один и тот же ответ. И пост может появиться с задержкой до минуты, значит "
                   "слегка устаревший ответ допустим. Это идеальный случай для кэша.\n\n"
                   "Кэш результатов: храним ответ на каждую тройку (запрос, сортировка, страница) в "
                   "распределённом кэше с TTL (время жизни) меньше минуты. Мы никогда не отдаём ответ старше "
                   "допустимой свежести.\n\n"
                   "CDN: добавляем заголовки `Cache-Control` к ответам `/search`. CDN - это набор HTTP-кэшей по "
                   "всему миру, поэтому популярный запрос отвечается за десятки миллисекунд с ближайшего "
                   "сервера и до нас не доходит."),
             points=[
             ]),
        dict(title=("How do we search for several words, like \"Taylor Swift\"?",
                    "Как искать по нескольким словам, например \"Taylor Swift\"?"),
             text=("Intersection: fetch the lists of `taylor` and `swift`, keep ids present in both, then read each "
                   "post to check the words are really next to each other (a post \"my friend Taylor made a swift "
                   "exit\" matches both words but is not the phrase). With millions of ids per word this is "
                   "slow and moves a lot of data.\n\n"
                   "Bigrams (also called shingles): while indexing, also index every pair of neighbouring words. "
                   "From \"I saw Taylor Swift at the concert\" we make \"I saw\", \"saw Taylor\", \"Taylor Swift\" "
                   "and so on. The query \"Taylor Swift\" now reads one list directly.\n\n"
                   "The price: far more keys. Pairs are much more unique than single words, so instead of 10M "
                   "keys we may need 100M+. Reduce it by indexing only pairs people are likely to search, and "
                   "fall back to intersection for all others.",
                   "Пересечение: берём списки `taylor` и `swift`, оставляем id, которые есть в обоих, затем "
                   "читаем каждый пост, чтобы проверить, что слова стоят рядом (пост \"my friend Taylor made a "
                   "swift exit\" подходит по обоим словам, но это не фраза). При миллионах id на слово это "
                   "медленно и гоняет много данных.\n\n"
                   "Биграммы (их ещё называют shingles): при индексации добавляем в индекс и каждую пару "
                   "соседних слов. Из \"I saw Taylor Swift at the concert\" получаем \"I saw\", \"saw Taylor\", "
                   "\"Taylor Swift\" и так далее. Запрос \"Taylor Swift\" читает один список напрямую.\n\n"
                   "Цена: намного больше ключей. Пары гораздо уникальнее одиночных слов, поэтому вместо 10 млн "
                   "ключей может понадобиться 100 млн и больше. Снижаем объём так: индексируем только пары, "
                   "которые вероятно будут искать, а для остальных откатываемся к пересечению."),
             points=[
                 ("Intersection is the cheap default. Bigrams are an optimisation for popular phrases.",
                  "Пересечение - дешёвый вариант по умолчанию. Биграммы - оптимизация для популярных фраз."),
             ]),
        dict(title=("How do we survive 100K likes per second?",
                    "Как пережить 100 тыс. лайков в секунду?"),
             text=("A like must update the like score of the post in the index of every keyword it contains, about "
                   "20 keys. At 100K likes/s that is about 2M updates per second. We must write less.\n\n"
                   "Batching: a small service collects the likes of each post for 30 seconds and writes once "
                   "\"+500\" instead of 500 writes. It helps viral posts only. A normal post with 1 like per "
                   "minute gains nothing.\n\n"
                   "Milestones: update the index only when the like count reaches 1, 2, 4, 8, 16... A post with "
                   "1,000 likes then causes 10 writes instead of 1,000. The index is stale but the order is "
                   "approximately right: a post with 10K likes still beats a post with 1.\n\n"
                   "Two-stage search: to return N posts, take the top 2N from the approximate index, ask the Like "
                   "service for the exact counts of those 2N posts, re-sort and return N. The index is "
                   "approximate, but the answer is exact.",
                   "Лайк должен обновить оценку поста в индексе каждого слова, которое в нём есть, то есть "
                   "примерно в 20 ключах. При 100 тыс. лайков/с это около 2 млн обновлений в секунду. Нужно "
                   "писать меньше.\n\n"
                   "Пакетирование: небольшой сервис собирает лайки каждого поста 30 секунд и пишет один раз "
                   "\"+500\" вместо 500 записей. Это помогает только вирусным постам. Обычный пост с одним лайком "
                   "в минуту ничего не выигрывает.\n\n"
                   "Вехи: обновляем индекс, только когда число лайков достигает 1, 2, 4, 8, 16... Пост с 1000 "
                   "лайков тогда даёт 10 записей вместо 1000. Индекс устарел, но порядок примерно верен: пост с "
                   "10 тыс. лайков всё равно впереди поста с одним.\n\n"
                   "Двухэтапный поиск: чтобы вернуть N постов, берём из приблизительного индекса топ 2N, "
                   "спрашиваем у сервиса лайков точные числа для этих 2N постов, пересортировываем и возвращаем "
                   "N. Индекс приблизителен, а ответ точен."),
             points=[
                 ("Name the field honestly, for example `approx_likes`, so nobody trusts it as exact.",
                  "Называйте поле честно, например `approx_likes`, чтобы никто не считал его точным."),
             ]),
        dict(title=("How do we shrink the storage?", "Как уменьшить объём хранилища?"),
             text=("Users care about a tiny part of the data. Two steps.\n\n"
                   "Cap every list: nobody needs all 10M posts that contain `mark`. Keep 1K-10K ids per "
                   "keyword. At 10K ids x 8 bytes = 80 KB per keyword, 10M keywords need about 800 GB, which "
                   "fits in a Redis cluster. Without the cap one index alone would be hundreds of terabytes.\n\n"
                   "Cold keywords: most keywords are rarely or never searched. A nightly job finds the ones not "
                   "searched for a month and moves their lists to cheap blob storage such as S3. A query tries "
                   "Redis first; on a miss it reads the blob, a bit slower. This matches the requirement that old "
                   "and unpopular posts may be slower.",
                   "Пользователям нужна крошечная часть данных. Два шага.\n\n"
                   "Ограничиваем каждый список: никому не нужны все 10 млн постов со словом `mark`. Храним "
                   "1-10 тыс. id на слово. При 10 тыс. id x 8 байт = 80 КБ на слово 10 млн слов занимают около "
                   "800 ГБ, это помещается в кластер Redis. Без ограничения один индекс весил бы сотни "
                   "терабайт.\n\n"
                   "Холодные слова: большинство слов ищут редко или никогда. Ночная задача находит слова, "
                   "которые не искали месяц, и переносит их списки в дешёвое blob-хранилище вроде S3. Запрос "
                   "сначала идёт в Redis, при промахе читает blob, чуть медленнее. Это соответствует требованию, "
                   "что старые и непопулярные посты могут отвечать медленнее."),
             points=[
                 ("Hot data lives in memory and cold data on cheap disk or blob: the classic way to cut cost.",
                  "Горячие данные лежат в памяти, холодные на дешёвом диске или в blob: классический способ "
                  "снизить стоимость."),
             ]),
    ],
    hints=[
        ("Compute posts, likes and searches per second. Which is the biggest, and what does it say about the "
         "system?",
         "Посчитайте посты, лайки и поиски в секунду. Что больше всего и что это говорит о системе?"),
        ("How does the index at the back of a book find a word without reading every page?",
         "Как указатель в конце книги находит слово, не читая все страницы?"),
        ("If two users search the same word and sort order, do they need different answers? What does that allow?",
         "Если двое ищут одно слово с одной сортировкой, нужны ли им разные ответы? Что это позволяет?"),
        ("A post with 1,000 likes: do all 1,000 like events need to reach the index?",
         "Пост с 1000 лайков: нужно ли, чтобы все 1000 событий лайков дошли до индекса?"),
    ],
    rubric=[
        ("Junior: separate write and search paths, and a clear explanation of why scanning all posts is too "
         "slow.",
         "Начинающий: разделяет путь записи и путь поиска, ясно объясняет, почему перебор всех постов слишком "
         "медленный."),
        ("Mid-level: builds an inverted index, tokenizes posts on write, and adds sorted indexes for recency and "
         "likes.",
         "Middle: строит обратный индекс, токенизирует посты при записи и добавляет отсортированные индексы по "
         "свежести и лайкам."),
        ("Senior: uses estimates to see that writes dominate, adds result cache and CDN with a TTL tied to the "
         "freshness limit, and handles the like write storm.",
         "Senior: по оценкам видит, что доминирует запись, добавляет кэш результатов и CDN с TTL по допустимой "
         "свежести и справляется с лавиной лайков."),
        ("Staff: explains milestones with two-stage re-ranking, bigram trade-offs, and tiered hot/cold storage "
         "with caps.",
         "Staff: объясняет вехи с двухэтапным пересортированием, компромиссы биграмм и многоуровневое "
         "горячее/холодное хранилище с ограничениями."),
    ],
    pitfalls=[
        ("Assuming search is read-heavy without computing: likes make this a write-heavy system.",
         "Считать, что поиск - это в основном чтение, не посчитав: лайки делают нагрузку записывающей."),
        ("Sorting millions of ids at request time instead of keeping them ordered in the index.",
         "Сортировать миллионы id во время запроса вместо того, чтобы хранить их упорядоченными в индексе."),
        ("Forgetting to cap the lists and keeping every post for every common word.",
         "Забыть ограничить списки и хранить каждый пост для каждого частого слова."),
        ("Writing every like to every keyword index instead of batching or using milestones.",
         "Писать каждый лайк в индекс каждого слова вместо пакетирования или вех."),
    ],
    followups=[
        ("How would you add privacy rules, for example posts visible only to friends?",
         "Как добавить правила приватности, например посты только для друзей?"),
        ("How would the design change if results were personalised for each user?",
         "Как изменится дизайн, если выдача персонализирована под каждого пользователя?"),
        ("How would you support typos, such as `Tylor Swift`?",
         "Как поддержать опечатки, например `Tylor Swift`?"),
    ],
    figures=[
        dict(svg=_inverted(),
             caption=("An inverted index: for each word, the ids of posts that contain it. A search for `swift` "
                      "reads one row: posts 1 and 2.",
                      "Обратный индекс: для каждого слова id постов, где оно есть. Поиск `swift` читает одну "
                      "строку: посты 1 и 2."),
             after=2),
        dict(svg=arch({"c": (0, 0.5, "Users", "client"), "cdn": (1, 0.5, "CDN", "lb"),
                       "s": (2, 0.5, "Search\nservice"), "r": (3, 0, "Result cache", "cache"),
                       "i": (3, 1.1, "Indexes\n(Redis)", "cache"), "k": (2, 2.4, "Kafka log"),
                       "w": (3, 2.4, "Ingestion\nworkers", "worker"), "p": (0, 2.4, "Post and\nlike events", "ext")},
                      [("c", "cdn", "", "both"), ("cdn", "s", "miss"), ("s", "r", "", "both"), ("s", "i", "", "both"),
                       ("p", "k", "write"), ("k", "w"), ("w", "i", "tokens,\nlike updates")],
                      cw=135, rh=90, bw=96),
             caption=("Strong design: reads pass the CDN and the result cache; writes go through Kafka to ingestion "
                      "workers that update the two indexes.",
                      "Сильный вариант: чтение идёт через CDN и кэш результатов; запись идёт через Kafka к "
                      "воркерам приёма, которые обновляют два индекса."),
             after=3),
        dict(svg=sequence(["Browser", "CDN", "Search svc", "Result cache", "Index"],
                          [(0, 1, "GET /search?q=taylor"), (1, 0, "hit: 10s of ms", "dash"), (1, 2, "miss"),
                           (2, 3, "get (taylor, likes, p1)"), (3, 2, "miss", "dash"), (2, 4, "top 20 ids"),
                           (4, 2, "ids", "dash"), (2, 3, "set, TTL < 1 min"), (2, 0, "posts", "dash")],
                          cw=112),
             caption=("One search: first the CDN, then the result cache, and only then the index. Each layer "
                      "keeps answers for less than 1 minute.",
                      "Один поиск: сначала CDN, потом кэш результатов и лишь затем индекс. Каждый слой хранит "
                      "ответы меньше минуты."),
             after="d1"),
        dict(svg=_bigrams(),
             caption=("Bigrams of one sentence. The query \"Taylor Swift\" reads the single key `Taylor Swift` "
                      "instead of intersecting two big lists.",
                      "Биграммы одного предложения. Запрос \"Taylor Swift\" читает один ключ `Taylor Swift` "
                      "вместо пересечения двух больших списков."),
             after="d2"),
        dict(svg=array(list(range(1, 17)), marks={0: "g", 1: "g", 3: "g", 7: "g", 15: "g"}, cell=32,
                       below={0: "W", 1: "W", 3: "W", 7: "W", 15: "W"}),
             caption=("Milestones: the index is written only at 1, 2, 4, 8, 16 likes (marked W): 5 writes for 16 "
                      "likes, and 10 writes for 1,000 likes.",
                      "Вехи: индекс обновляется только при 1, 2, 4, 8, 16 лайках (отмечены W): 5 записей на 16 "
                      "лайков и 10 записей на 1000 лайков."),
             after="d3"),
    ],
)
