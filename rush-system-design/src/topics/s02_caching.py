"""Fundamentals: caching, framed as a profile service whose database is too slow."""
from figs import *
from sdfigs import *


def _grid(rows, widths, rh=34, size=11):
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
    topics=["Caching", "Cache-aside", "Eviction", "Cache stampede"],
    title=("Caching", "Кэширование"),
    statement=(
        "You run the profile service of a social app. Every time someone opens a profile, the app reads one row "
        "from a PostgreSQL database. Traffic grew, and now each read takes about 50 ms and the database CPU sits at "
        "80% at peak. The product team wants profile pages to open in under 10 ms.\n\n"
        "Your manager says: \"Just add a cache.\" Explain what to cache, where to put it, how to read and write "
        "through it, and what new problems a cache brings.",
        "Вы отвечаете за сервис профилей в социальном приложении. Каждый раз, когда кто-то открывает профиль, "
        "приложение читает одну строку из базы PostgreSQL. Трафик вырос: теперь одно чтение занимает около 50 мс, а "
        "процессор базы в пике загружен на 80%. Продукт хочет, чтобы страница профиля открывалась быстрее 10 мс.\n\n"
        "Менеджер говорит: \"Просто добавьте кэш\". Объясните, что кэшировать, куда его поставить, как через него "
        "читать и писать и какие новые проблемы он приносит.",
    ),
    examples="""\
Scale / Масштаб:
  10M daily users, ~20 profile views each / 10 млн пользователей в день, ~20 просмотров профилей
  peak ~5,000 reads per second / пик ~5 000 чтений в секунду
  DB read 50 ms, cache read 1 ms / чтение из базы 50 мс, из кэша 1 мс
  profile ~1 KB, edited rarely / профиль ~1 КБ, меняется редко""",
    clarify=[
        ("How fresh must a profile be? A change may show up a little late, say within a minute. A user must see "
         "their own edit at once.",
         "Насколько свежим должен быть профиль? Изменение может появиться с небольшой задержкой, скажем в "
         "пределах минуты. Но свою правку пользователь должен увидеть сразу."),
        ("How often do profiles change? Rarely: about 1 write for every 1,000 reads.",
         "Как часто профили меняются? Редко: примерно 1 запись на 1 000 чтений."),
        ("What if the cache goes down? The product must keep working, just slower. The database must not die.",
         "Что если кэш упадёт? Продукт должен продолжать работать, пусть медленнее. База не должна умереть."),
        ("Are all profiles equally popular? No. A few celebrity profiles get far more traffic than the rest.",
         "Все ли профили одинаково популярны? Нет. Несколько профилей знаменитостей получают намного больше "
         "трафика, чем остальные."),
    ],
    requirements=dict(
        functional=[
            ("Read a profile by user id.", "Прочитать профиль по id пользователя."),
            ("Update a profile. The owner sees the new version at once; others within a minute.",
             "Обновить профиль. Владелец видит новую версию сразу, остальные - в пределах минуты."),
        ],
        nonfunctional=[
            ("Profile read in under 10 ms for most requests.", "Чтение профиля быстрее 10 мс для большинства запросов."),
            ("The database must see far fewer reads than today.", "База должна видеть заметно меньше чтений, чем сейчас."),
            ("A cache failure must not take the product or the database down.",
             "Отказ кэша не должен ронять ни продукт, ни базу."),
        ],
        estimates=[
            ("Traffic: 10M users x 20 views = 200M reads per day, about 2,300 per second on average and about "
             "5,000 at peak.",
             "Трафик: 10 млн x 20 просмотров = 200 млн чтений в день, в среднем около 2 300 в секунду, в пике около "
             "5 000."),
            ("Hit ratio: it is the share of reads answered by the cache. At 95%, the database sees only 5% of "
             "5,000, which is 250 reads per second. That is 20 times less.",
             "Hit ratio - доля чтений, на которые ответил кэш. При 95% база видит лишь 5% от 5 000, то есть 250 "
             "чтений в секунду. Это в 20 раз меньше."),
            ("Average latency at 95% hits: 0.95 x 1 ms + 0.05 x (1 + 50) ms is about 3.5 ms, against 50 ms today.",
             "Средняя задержка при 95% попаданий: 0,95 x 1 мс + 0,05 x (1 + 50) мс - около 3,5 мс против 50 мс "
             "сейчас."),
        ],
    ),
    data_model=dict(
        text=("A cache is a key-value store. The key says what the value is; the value is the data. We also "
              "set an expiry time on every key.",
              "Кэш - это хранилище ключ-значение. Ключ говорит, что лежит внутри, значение - сами данные. Ещё мы "
              "задаём время жизни каждого ключа."),
        code="""\
key:   profile:42                      -- "profile of user 42"
value: {"name": "Ann", "avatar": "...", "bio": "..."}   (JSON, ~1 KB)
TTL:   600 s (+ random 0-60 s)         -- expires by itself""",
    ),
    solutions=[
        dict(name=("Weak: make the database faster and bigger", "Слабо: сделать базу быстрее и больше"),
             text=("Check the indexes, buy a bigger machine, add read replicas. Every read still goes to a "
                   "database and still pays for disk access.\n\n"
                   "This helps for a while, but it is the expensive way to solve a problem that repeats the same "
                   "reads again and again.",
                   "Проверить индексы, купить машину побольше, добавить реплики для чтения. Но каждое чтение всё "
                   "равно идёт в базу и платит за доступ к диску.\n\n"
                   "Некоторое время это помогает, но это дорогой способ решить задачу, в которой одни и те же "
                   "чтения повторяются снова и снова."),
             points=[
                 ("Latency stays near 50 ms: a bigger machine does not remove the disk.",
                  "Задержка остаётся около 50 мс: более мощная машина не убирает диск."),
                 ("Cost grows with traffic, because each of the 5,000 reads per second hits the database.",
                  "Стоимость растёт вместе с трафиком, ведь каждое из 5 000 чтений в секунду доходит до базы."),
                 ("Fine as a first step (indexes are free), but not the answer to \"under 10 ms\".",
                  "Годится как первый шаг (индексы бесплатны), но не отвечает на требование \"быстрее 10 мс\"."),
             ]),
        dict(name=("Good: an external cache with cache-aside, TTL and LRU",
                   "Хорошо: внешний кэш с cache-aside, TTL и LRU"),
             text=("Put Redis (an in-memory key-value store) next to the app servers. All servers share it. Use the "
                   "cache-aside pattern, also called lazy loading:\n\n"
                   "- On a read, ask the cache first. If the value is there (a hit), return it.\n"
                   "- If not (a miss), read the database, store the value in the cache, and return it.\n"
                   "- On a write, update the database, then delete the cache key. The next read fills it again.\n\n"
                   "Memory is limited, so set a policy that decides what to throw out when it is full: LRU removes "
                   "the item not used for the longest time. Also give each key a TTL (time to live), so every value "
                   "disappears after, say, 10 minutes.",
                   "Ставим Redis (хранилище ключ-значение в памяти) рядом с серверами приложения. Кэш общий для всех "
                   "серверов. Используем шаблон cache-aside, он же ленивая загрузка:\n\n"
                   "- При чтении сначала спрашиваем кэш. Если значение там есть (попадание, hit), возвращаем его.\n"
                   "- Если нет (промах, miss), читаем базу, кладём значение в кэш и возвращаем.\n"
                   "- При записи обновляем базу, затем удаляем ключ из кэша. Следующее чтение заполнит его "
                   "заново.\n\n"
                   "Память ограничена, поэтому нужна политика, что выбрасывать при заполнении: LRU удаляет элемент, "
                   "которым дольше всего не пользовались. И ещё задаём каждому ключу TTL (время жизни), чтобы "
                   "любое значение исчезало, скажем, через 10 минут."),
             points=[
                 ("About 95% of reads now cost 1 ms, and the database sees about 250 reads per second.",
                  "Около 95% чтений теперь стоят 1 мс, а база видит порядка 250 чтений в секунду."),
                 ("Only data that is actually read gets cached, so memory is used well.",
                  "В кэш попадают только реально читаемые данные, поэтому память используется разумно."),
                 ("New problems: stale data, a mass miss when a hot key expires, one hot key overloading a node, "
                  "and the cache going down.",
                  "Новые проблемы: устаревшие данные, массовый промах, когда истекает популярный ключ, один "
                  "горячий ключ перегружает узел и отказ самого кэша."),
             ]),
        dict(name=("Strong: layers of cache plus protection for the database",
                   "Сильно: слои кэша и защита базы"),
             text=("Keep cache-aside with Redis as the core, then add what the problems above need.\n\n"
                   "A CDN serves avatars and other images close to the user. A tiny in-process cache (a few "
                   "seconds, a few hundred keys) inside each app server absorbs the hottest profiles. Request "
                   "coalescing lets only one request rebuild a missing key. TTLs get a random jitter so keys do not "
                   "all expire together. If Redis fails, a circuit breaker limits how much traffic falls through to "
                   "the database.",
                   "Ядро остаётся прежним: cache-aside с Redis. Дальше добавляем то, что нужно против проблем "
                   "выше.\n\n"
                   "CDN отдаёт аватарки и другие картинки рядом с пользователем. Крошечный кэш внутри процесса "
                   "(несколько секунд, пара сотен ключей) на каждом сервере принимает на себя самые горячие "
                   "профили. Склейка запросов (request coalescing) позволяет только одному запросу пересобрать "
                   "пропавший ключ. К TTL добавляем случайный разброс, чтобы ключи не истекали все вместе. Если "
                   "Redis упал, предохранитель (circuit breaker) ограничивает, сколько трафика провалится в базу."),
             points=[
                 ("Each layer fixes one concrete problem. Do not add a layer you cannot justify with a number.",
                  "Каждый слой решает одну конкретную проблему. Не добавляйте слой, который не можете "
                  "обосновать цифрой."),
             ]),
    ],
    deep_dives=[
        dict(title=("Which cache pattern should we use?", "Какой шаблон кэширования выбрать?"),
             text=("There are four classic patterns. They differ in who talks to the database and when a write "
                   "reaches it.\n\n"
                   "Cache-aside: the app talks to both. It reads the cache, and on a miss reads the database and "
                   "fills the cache. This is the default answer and fits our profiles.\n\n"
                   "Read-through: the app talks only to the cache. On a miss the cache loads from the database by "
                   "itself. A CDN works like this.\n\n"
                   "Write-through: a write goes to the cache, and the cache writes to the database before it "
                   "answers. Reads are always fresh, but writes are slower and the cache fills with data nobody "
                   "reads.\n\n"
                   "Write-behind: a write goes to the cache only, and the cache saves it to the database later in a "
                   "batch. Writes are very fast, but if the cache dies before saving, the data is lost. It suits "
                   "counters and metrics, never payments.",
                   "Есть четыре классических шаблона. Они различаются тем, кто общается с базой и когда запись до "
                   "неё доходит.\n\n"
                   "Cache-aside: приложение работает с обоими. Читает кэш, а при промахе читает базу и заполняет "
                   "кэш. Это ответ по умолчанию, и он подходит нашим профилям.\n\n"
                   "Read-through: приложение общается только с кэшем. При промахе кэш сам загружает данные из "
                   "базы. Так работает CDN.\n\n"
                   "Write-through: запись идёт в кэш, а кэш записывает в базу, прежде чем ответить. Чтение всегда "
                   "свежее, но запись медленнее, а кэш забивается данными, которые никто не читает.\n\n"
                   "Write-behind: запись идёт только в кэш, а в базу кэш сохраняет её позже, пачкой. Запись очень "
                   "быстрая, но если кэш умрёт до сохранения, данные потеряются. Подходит для счётчиков и метрик, "
                   "но не для платежей."),
             points=[
                 ("Rule of thumb: start with cache-aside. Pick another pattern only when you can name the "
                  "reason.",
                  "Правило: начинайте с cache-aside. Другой шаблон берите, только если можете назвать причину."),
                 ("Eviction: LRU drops what was used longest ago (a safe default). LFU drops what is used least often "
                  "(good for steady favourites). TTL is not an eviction policy, it is an expiry date.",
                  "Вытеснение: LRU удаляет то, чем давно не пользовались (надёжный вариант по умолчанию). LFU "
                  "удаляет то, чем пользуются реже всего (хорошо для постоянных фаворитов). TTL - не политика "
                  "вытеснения, а срок годности."),
             ]),
        dict(title=("How do we keep the cache and the database in sync?",
                    "Как держать кэш и базу согласованными?"),
             text=("The cache holds a copy, and a copy can go stale. There is no perfect fix, so choose by how "
                   "fresh the data must be.\n\n"
                   "Our rule: write to the database first, then delete the cache key (do not update it). Deleting is "
                   "safer, because the next read loads the true value. Add a TTL as a safety net.\n\n"
                   "A rare race exists. Reader A misses and reads the old row. Writer B updates the row and deletes "
                   "the key. Then reader A puts the old value into the cache. Now the cache is stale until the TTL "
                   "ends. That is why a TTL is always set. For our profiles, a stale value for up to 10 minutes is "
                   "too long, so use a shorter TTL (about 1 minute) or let the writer also set a fresh version.",
                   "В кэше лежит копия, а копия может устареть. Идеального решения нет, поэтому выбирайте по тому, "
                   "насколько свежими должны быть данные.\n\n"
                   "Наше правило: сначала пишем в базу, потом удаляем ключ из кэша (не обновляем его). Удалить "
                   "безопаснее, потому что следующее чтение загрузит истинное значение. Сверху ставим TTL как "
                   "страховку.\n\n"
                   "Есть редкая гонка. Читатель A получил промах и прочитал старую строку. Писатель B обновил строку "
                   "и удалил ключ. После этого читатель A кладёт в кэш старое значение. Теперь кэш устарел до "
                   "конца TTL. Поэтому TTL ставят всегда. Для наших профилей устаревание на 10 минут - это "
                   "слишком долго, поэтому берите TTL покороче (около минуты) или пусть писатель сам кладёт свежую "
                   "версию."),
             points=[
                 ("\"A user sees their own edit at once\": after saving, the app can read from the database for that "
                  "user, or return the new value directly.",
                  "\"Пользователь сразу видит свою правку\": после сохранения приложение может читать для этого "
                  "пользователя прямо из базы или вернуть новое значение напрямую."),
                 ("Feeds, counters and analytics can accept a few seconds of delay. Money and seats cannot.",
                  "Ленты, счётчики и аналитика терпят задержку в несколько секунд. Деньги и места - нет."),
             ]),
        dict(title=("What breaks at scale: stampede, hot keys, cache down",
                    "Что ломается на масштабе: stampede, горячие ключи, отказ кэша"),
             text=("Cache stampede (thundering herd). A popular key expires. In the 50 ms it takes to rebuild it, "
                   "every request misses and queries the database. For a key read 5,000 times per second that is "
                   "about 250 identical queries at once. Fixes: request coalescing (only the first request rebuilds, "
                   "the rest wait for its result), random jitter on TTL, and refreshing popular keys a little "
                   "before they expire.\n\n"
                   "Hot key. One celebrity profile gets so many reads that its single Redis node is overloaded, "
                   "even though the average load is fine. Fixes: keep a copy in the in-process cache for a few "
                   "seconds, or store the key on several nodes and spread the reads.\n\n"
                   "Cache down. If Redis fails, all 5,000 reads per second hit a database sized for 250. Fixes: "
                   "replicate Redis, add a circuit breaker or rate limit in front of the database, and serve a "
                   "default or stale value for non-critical data.",
                   "Cache stampede (давка за ключом). Популярный ключ истёк. Пока его пересобирают те самые 50 мс, "
                   "каждый запрос получает промах и идёт в базу. Для ключа, который читают 5 000 раз в секунду, это "
                   "около 250 одинаковых запросов одновременно. Решения: склейка запросов (пересобирает только "
                   "первый, остальные ждут его результат), случайный разброс TTL и обновление популярных ключей "
                   "чуть раньше, чем они истекут.\n\n"
                   "Горячий ключ. Профиль одной знаменитости читают так часто, что перегружается единственный узел "
                   "Redis, хотя средняя нагрузка в порядке. Решения: держать копию в кэше процесса на несколько "
                   "секунд или хранить ключ на нескольких узлах и распределять чтения.\n\n"
                   "Отказ кэша. Если Redis упал, все 5 000 чтений в секунду попадают в базу, рассчитанную на "
                   "250. Решения: реплицировать Redis, поставить перед базой предохранитель (circuit breaker) или "
                   "ограничение частоты и отдавать значение по умолчанию или устаревшее для некритичных данных."),
             points=[
             ]),
    ],
    hints=[
        ("How many reads reach the database per second today, and how many would reach it with a 95% hit ratio?",
         "Сколько чтений в секунду сейчас доходит до базы и сколько дойдёт при 95% попаданий?"),
        ("Walk through one read on a miss. Who fills the cache, and what happens to the value when the user edits "
         "the profile?",
         "Пройдите по одному чтению с промахом. Кто заполняет кэш и что происходит со значением, когда "
         "пользователь правит профиль?"),
        ("The cache is full. Which key do you throw out, and how do you decide?",
         "Кэш заполнен. Какой ключ вы выбросите и как это решите?"),
        ("A hot key expires and 5,000 requests per second arrive. What does the database see?",
         "Истёк горячий ключ, а в секунду приходит 5 000 запросов. Что увидит база?"),
    ],
    rubric=[
        ("Junior: names Redis in front of the database and describes the basic read path with a hit and a miss.",
         "Начинающий: называет Redis перед базой и описывает базовый путь чтения с попаданием и промахом."),
        ("Mid-level: uses cache-aside, TTL and LRU, quantifies the gain (hit ratio, latency) and invalidates on "
         "write.",
         "Middle: использует cache-aside, TTL и LRU, оценивает выигрыш цифрами (hit ratio, задержка) и сбрасывает "
         "ключ при записи."),
        ("Senior: handles stampede with coalescing and jitter, explains the stale-data race, and compares "
         "write-through and write-behind.",
         "Senior: справляется со stampede через склейку и разброс, объясняет гонку устаревших данных и "
         "сравнивает write-through и write-behind."),
        ("Staff: adds hot-key handling, layers (CDN, in-process), a plan for a cache outage, and decides what not "
         "to cache.",
         "Staff: добавляет работу с горячими ключами, слои (CDN, кэш в процессе), план на случай отказа кэша и "
         "решает, что кэшировать не надо."),
    ],
    pitfalls=[
        ("Adding a cache without saying which problem it solves or by how much (numbers!).",
         "Добавить кэш, не сказав, какую проблему он решает и насколько (нужны цифры!)."),
        ("Updating the cache on write instead of deleting the key, which invites races between writers.",
         "Обновлять кэш при записи вместо удаления ключа: это провоцирует гонки между писателями."),
        ("Forgetting the TTL, so a missed invalidation keeps wrong data forever.",
         "Забыть про TTL, из-за чего пропущенный сброс оставляет неверные данные навсегда."),
        ("Ignoring what happens when the cache is down or empty after a restart.",
         "Не думать о том, что будет, когда кэш недоступен или пуст после перезапуска."),
    ],
    followups=[
        ("How would you warm the cache after a deploy so the database is not hit by a wave of misses?",
         "Как прогреть кэш после деплоя, чтобы базу не накрыла волна промахов?"),
        ("What changes if the data is not a profile but a personalised feed that takes 200 ms to compute?",
         "Что изменится, если данные - не профиль, а персональная лента, которую считают 200 мс?"),
        ("How would you shard the cache across many nodes when one is not enough?",
         "Как разложить кэш по многим узлам, когда одного мало?"),
    ],
    figures=[
        dict(svg=sequence(["App server", "Redis cache", "Database"],
                          [(0, 1, "GET profile:42"), (1, 0, "miss", "dash"), (0, 2, "SELECT ... id=42"),
                           (2, 0, "row (50 ms)", "dash"), (0, 1, "SET profile:42 + TTL"),
                           (0, 0, "return profile")]),
             caption=("Cache-aside on a miss. On a hit, the server stops after the first answer (about 1 ms).",
                      "Cache-aside при промахе. При попадании сервер останавливается после первого ответа (около "
                      "1 мс)."),
             after=2),
        dict(svg=arch({"u": (0, 0.8, "Browser", "client"), "cdn": (1.2, 0, "CDN\n(images)", "cache"),
                       "a": (1.2, 1.6, "App server\n+ tiny local\ncache", "worker"),
                       "r": (2.6, 1.6, "Redis\n(shared cache)", "cache"), "d": (4.0, 1.6, "Database", "db")},
                      [("u", "cdn", "avatars"), ("u", "a", "profile"), ("a", "r", "1 ms", "both"),
                       ("r", "d", "on miss", "dash both")], bh=48),
             caption=("Layers: each one removes work from the next. Most requests never reach the database.",
                      "Слои: каждый снимает работу со следующего. Большинство запросов до базы не доходит."),
             after=3),
        dict(svg=_grid([["Pattern", "Who reads the DB", "Write goes to", "Risk"],
                        ["Cache-aside", "the app", "DB, then delete key", "stale for a short time"],
                        ["Read-through", "the cache", "-", "needs special library"],
                        ["Write-through", "the cache", "cache + DB together", "slower writes"],
                        ["Write-behind", "the cache", "cache, DB later", "data loss if cache dies"]],
                       [100, 110, 150, 170]),
             caption=("The four patterns side by side. Cache-aside is the default.",
                      "Четыре шаблона рядом. По умолчанию берём cache-aside."),
             after="d1"),
        dict(svg=sequence(["App server", "Database", "Redis cache"],
                          [(0, 1, "UPDATE profile"), (1, 0, "ok", "dash"), (0, 2, "DEL profile:42"),
                           (2, 0, "ok", "dash"), (0, 0, "next read = miss, reload")]),
             caption=("Write path: database first, then delete the cache key. The next read refills it.",
                      "Путь записи: сначала база, потом удаляем ключ в кэше. Следующее чтение заполнит его заново."),
             after="d2"),
        dict(svg=sequence(["Request 1", "Request 2", "Redis cache", "Database"],
                          [(0, 2, "get: miss"), (1, 2, "get: miss"), (0, 3, "rebuild: one SELECT"),
                           (1, 0, "waits for request 1", "dash"), (3, 0, "row", "dash"), (0, 2, "SET + TTL"),
                           (0, 1, "shares the result", "dash")]),
             caption=("Request coalescing: only the first request goes to the database, the others wait for it.",
                      "Склейка запросов: в базу идёт только первый запрос, остальные ждут его результат."),
             after="d3"),
    ],
)
