"""System-design rush 09: Sharding (Fundamentals). Source: devplus 21-core-concepts/09-sharding."""
from figs import *
from sdfigs import *


def hotspot_fig():
    """Range sharding by month: all new writes land on the newest shard."""
    items = [("Shard 1: September", 1), ("Shard 2: October", 1), ("Shard 3: November", 2), ("Shard 4: December", 46)]
    x0, scale, rh = 150, 6.0, 34
    out = []
    for i, (lab, k) in enumerate(items):
        y = 8 + i * rh
        out.append(text(x0 - 8, y + 12, lab, 12, anchor="end"))
        out.append(rect(x0, y, max(3, k * scale), 24, "d" if k > 15 else "g"))
        out.append(text(x0 + k * scale + 6, y + 12, "%dk writes/s" % k, 12, anchor="start", bold=k > 15))
    lx = x0 + 15 * scale
    out.append(line(lx, 2, lx, 8 + 4 * rh, dash=True, sw=1.2))
    out.append(text(lx + 4, 8 + 4 * rh + 8, "limit of one primary: ~15k writes/s", 11, anchor="start", italic=True))
    return svg(560, 8 + 4 * rh + 20, *out)


def modulo_fig():
    """ids 0..19 with id % 4 and id % 5. Moved ids are shaded."""
    lw, cw, ch = 96, 22, 26
    rows = [("id", [str(i) for i in range(20)]), ("4 shards: id % 4", [str(i % 4) for i in range(20)]),
            ("5 shards: id % 5", [str(i % 5) for i in range(20)])]
    out = []
    for r, (lab, vals) in enumerate(rows):
        y = 2 + r * ch
        out.append(rect(2, y, lw, ch, "g"))
        out.append(text(2 + lw / 2, y + ch / 2, lab, 11, bold=True))
        for c, v in enumerate(vals):
            moved = c % 4 != c % 5
            fill = "g" if r == 0 else ("d" if (r == 2 and moved) else "w")
            out.append(rect(2 + lw + c * cw, y, cw, ch, fill))
            out.append(text(2 + lw + c * cw + cw / 2, y + ch / 2, v, 11, fill="#fff" if fill == "d" else "#000"))
    out.append(text(2 + lw, 3 * ch + 18, "dark = the id moved to another shard: 16 of 20 (80%)", 11, anchor="start", italic=True))
    return svg(2 + lw + 20 * cw + 2, 3 * ch + 30, *out)


TOPIC = dict(
    level="Medium",
    group="Fundamentals",
    topics=["Sharding", "Shard key", "Consistent hashing", "Hot spots", "Cross-shard queries"],
    title=("Sharding", "Шардирование"),
    statement=(
        "A social app keeps users, posts and likes in one PostgreSQL database. It has grown to 40 TB and gains "
        "10 TB per year. At peak the app does 50,000 writes per second (posts, likes, follows). The primary server "
        "is at 100% CPU and the nightly backup takes more than 12 hours. This is already the biggest machine we "
        "can rent.\n\n"
        "Split the data across several machines. Which key do you split by, and how do you spread rows over the "
        "machines? What gets harder after the split, and how do you deal with it?",
        "Соцсеть хранит пользователей, посты и лайки в одной базе PostgreSQL. База выросла до 40 ТБ и "
        "прибавляет по 10 ТБ в год. В пике приложение делает 50 000 записей в секунду (посты, лайки, "
        "подписки). Основной сервер загружен на 100% по CPU, а ночной бэкап идёт больше 12 часов. Это уже "
        "самая большая машина, которую можно арендовать.\n\n"
        "Разделите данные между несколькими машинами. По какому ключу вы будете делить и как раскладывать "
        "строки по машинам? Что станет сложнее после разделения и как с этим справиться?",
    ),
    examples="""\
Scale / Масштаб:
  500M users, 40 TB of data, +10 TB per year / 500 млн пользователей, 40 ТБ данных, +10 ТБ в год
  50,000 writes/s at peak (one primary handles ~10-20k) / 50 000 записей/с в пике (один сервер тянет ~10-20 тыс.)
  most queries concern one user's own data / большинство запросов касается данных одного пользователя""",
    clarify=[
        ("Why not a bigger machine or more replicas? We already use the biggest machine, and 40 TB is close to its "
         "limit of about 64 TiB. Replicas copy every write, so they help reads only.",
         "Почему не взять машину побольше или больше реплик? Мы уже на самой большой машине, а 40 ТБ близко к "
         "её пределу в около 64 ТиБ. Реплики копируют каждую запись, поэтому помогают только чтению."),
        ("What do queries look like? About 90% are about one user: a profile, the user's posts, who they follow. A "
         "few are global: trending posts and admin totals.",
         "Как выглядят запросы? Около 90% - про одного пользователя: профиль, его посты, на кого он подписан. "
         "Немногие глобальные: популярные посты и итоги для админов."),
        ("Do we need transactions across users? Rarely. One feature, sending a gift, moves points from one user "
         "to another.",
         "Нужны ли транзакции между пользователями? Редко. Одна функция, отправка подарка, переводит баллы "
         "от одного пользователя другому."),
        ("How fast does it grow? Data +10 TB per year, writes about 2 times in two years, and we cannot take "
         "downtime to add capacity.",
         "Как быстро растёт нагрузка? Данные +10 ТБ в год, записи примерно вдвое за два года, а останавливать "
         "сервис для добавления мощности нельзя."),
    ],
    requirements=dict(
        nonfunctional=[
            ("Handle 50,000 writes per second now and twice that in two years.",
             "Выдерживать 50 000 записей в секунду сейчас и вдвое больше через два года."),
            ("Store 40 TB now, growing by 10 TB per year.",
             "Хранить 40 ТБ сейчас, с ростом на 10 ТБ в год."),
            ("Queries about one user stay under 20 ms.",
             "Запросы про одного пользователя укладываются в 20 мс."),
            ("Add capacity without downtime.", "Добавлять мощность без простоя."),
        ],
        estimates=[
            ("Writes: one primary takes about 15k writes per second. 50,000 / 15,000 means at least 4 shards "
             "now, 8 after doubling. We choose 16 for headroom: about 3,100 writes per second per shard at peak.",
             "Записи: один основной сервер принимает около 15 тыс. записей в секунду. 50 000 / 15 000 - это минимум "
             "4 шарда сейчас, 8 после удвоения. Берём 16 с запасом: около 3 100 записей в секунду на шард в пике."),
            ("Storage: 40 TB / 16 = 2.5 TB per shard now. In 5 years: 90 TB / 16 = about 5.6 TB per shard, far "
             "from any limit.",
             "Хранилище: 40 ТБ / 16 = 2,5 ТБ на шард сейчас. Через 5 лет: 90 ТБ / 16 = около 5,6 ТБ на шард, "
             "далеко от любого предела."),
            ("Backups: each shard is 16 times smaller and they run in parallel, so 12 hours becomes under 1 hour.",
             "Бэкапы: каждый шард в 16 раз меньше, и они идут параллельно, так что 12 часов превращаются в "
             "меньше часа."),
            ("Growth: going from N to N+1 shards with `hash % N` moves about N/(N+1) of all rows (80% for 4 to "
             "5). Consistent hashing moves only about 1/(N+1).",
             "Рост: переход с N на N+1 шардов при `hash % N` переносит около N/(N+1) всех строк (80% для 4 -> 5). "
             "Консистентное хеширование переносит только около 1/(N+1)."),
        ],
    ),
    solutions=[
        dict(name=("Weak: scale up and add read replicas", "Слабо: вертикальный рост и реплики для чтения"),
             text=("Keep one primary. Buy the biggest machine and add read replicas to take the read traffic "
                   "away from it.\n\n"
                   "This is the right first move for a young product. But here we have already used it up. A "
                   "replica gets a copy of every write, so it adds no write capacity and no extra room for data.",
                   "Оставляем один основной сервер. Покупаем самую большую машину и добавляем реплики для чтения, "
                   "чтобы снять с него читающий трафик.\n\n"
                   "Для молодого продукта это правильный первый шаг. Но здесь он уже исчерпан. Реплика получает "
                   "копию каждой записи, поэтому не добавляет ни мощности на запись, ни места для данных."),
             points=[
                 ("50,000 writes per second still land on one machine that handles 10-20k.",
                  "50 000 записей в секунду по-прежнему падают на одну машину, которая тянет 10-20 тыс."),
                 ("The 40 TB dataset keeps growing toward the single-machine cap, and a backup of it takes "
                  "half a day.",
                  "Набор в 40 ТБ растёт к пределу одной машины, а его бэкап занимает полдня."),
                 ("Cheap partitioning inside the same database (for example one partition per month) helps "
                  "queries and maintenance, but the data stays on one machine.",
                  "Простое партиционирование внутри той же базы (например, раздел на каждый месяц) помогает "
                  "запросам и обслуживанию, но данные остаются на одной машине."),
             ]),
        dict(name=("Good: range sharding", "Хорошо: шардирование по диапазонам"),
             text=("Sharding means horizontal partitioning across machines: every shard is a separate database "
                   "that holds a subset of the rows, and together the shards hold everything.\n\n"
                   "Range sharding is the simplest form. Pick a key and give each shard a continuous range: "
                   "users 1 to 1M on shard 1, 1M to 2M on shard 2, and so on. Or by time: one shard per month. "
                   "Finding a shard is easy, and a range scan (all users from 500K to 600K) hits one shard.",
                   "Шардирование - это горизонтальное партиционирование по машинам: каждый шард - отдельная "
                   "база с частью строк, а вместе шарды хранят всё.\n\n"
                   "Самая простая форма - шардирование по диапазонам. Выбираем ключ и отдаём каждому шарду "
                   "непрерывный диапазон: пользователи от 1 до 1 млн на шарде 1, от 1 до 2 млн на шарде 2 и так "
                   "далее. Или по времени: по шарду на месяц. Найти шард легко, а перебор диапазона (все "
                   "пользователи от 500 тыс. до 600 тыс.) обращается к одному шарду."),
             points=[
                 ("Real traffic is not spread evenly over ranges. With ranges by time, all new writes hit the "
                  "newest shard (about 46k of the 50k writes per second), while old shards sit idle.",
                  "Реальный трафик не распределяется по диапазонам равномерно. При диапазонах по времени все "
                  "новые записи бьют в самый новый шард (около 46 тыс. из 50 тыс. записей в секунду), а старые "
                  "шарды простаивают."),
                 ("With ranges of increasing user ids, new signups pile up on the last shard.",
                  "При диапазонах по растущему id пользователя новые регистрации скапливаются на последнем шарде."),
                 ("Range sharding fits cases where users naturally use different ranges, for example a SaaS where "
                  "each customer owns a range of ids.",
                  "Шардирование по диапазонам подходит, когда пользователи естественно обращаются к разным "
                  "диапазонам, например в SaaS, где у каждого клиента свой диапазон id."),
             ]),
        dict(name=("Strong: hash sharding on user_id, one user on one shard",
                   "Сильно: хеш-шардирование по user_id, один пользователь на одном шарде"),
             text=("Shard key: `user_id`. It has 500M different values, spreads evenly, and matches the queries: "
                   "profile, posts and follows are all about one user. Rule: `hash(user_id)` picks the shard.\n\n"
                   "Keep everything of one user (profile, posts, likes, follows) on the same shard. Then 90% of "
                   "queries and nearly all transactions touch one shard.\n\n"
                   "To make growth painless, hash into many small logical shards (say 1,024) and keep a small map "
                   "\"logical shard -> machine\". Adding a machine moves a few logical shards instead of "
                   "re-hashing everyone. This is the idea behind consistent hashing. We start with 16 machines.",
                   "Ключ шардирования: `user_id`. У него 500 млн разных значений, он распределяется равномерно и "
                   "совпадает с запросами: профиль, посты и подписки - всё про одного пользователя. Правило: "
                   "`hash(user_id)` выбирает шард.\n\n"
                   "Всё, что относится к одному пользователю (профиль, посты, лайки, подписки), лежит на одном "
                   "шарде. Тогда 90% запросов и почти все транзакции касаются одного шарда.\n\n"
                   "Чтобы рост был безболезненным, хешируем в много мелких логических шардов (скажем, 1 024) и "
                   "держим небольшую карту \"логический шард -> машина\". Добавление машины переносит несколько "
                   "логических шардов вместо пересчёта для всех. В этом идея консистентного хеширования. "
                   "Стартуем с 16 машин."),
             points=[
                 ("Even spread: about 3,100 writes per second and 2.5 TB per shard.",
                  "Равномерная нагрузка: около 3 100 записей в секунду и 2,5 ТБ на шард."),
                 ("Trade-offs: global queries (top posts) must ask all shards, and a celebrity can overload one "
                  "shard. Both are covered in the deep dives.",
                  "Компромиссы: глобальные запросы (топ постов) приходится слать на все шарды, а знаменитость "
                  "может перегрузить один шард. Оба случая разобраны в углублении."),
                 ("You rarely build this yourself. DynamoDB, Cassandra and MongoDB shard by a partition key for "
                  "you, and Vitess or Citus do it for PostgreSQL and MySQL.",
                  "Чаще всего вы не пишете это сами. DynamoDB, Cassandra и MongoDB шардируют по ключу партиции за "
                  "вас, а Vitess и Citus делают это для PostgreSQL и MySQL."),
             ]),
    ],
    deep_dives=[
        dict(title=("Choosing the shard key and the strategy", "Выбор ключа шардирования и стратегии"),
             text=("A good shard key has three properties. High cardinality: many distinct values. A boolean "
                   "`is_premium` gives only 2 shards. Even distribution: if 90% of users are in one country, "
                   "sharding by country gives one huge shard. Alignment with queries: the common queries should "
                   "touch one shard. Good keys: `user_id` for a user-centric app, `order_id` for orders. Bad keys: "
                   "`is_premium`, `country`, and `created_at` (all writes go to the newest shard).\n\n"
                   "Three ways to assign keys to shards. Range: simple, but can be uneven. Hash: `shard = "
                   "hash(user_id) % N` spreads evenly and is the default; its weak point is changing N. Going from "
                   "4 to 5 shards changes `% 4` to `% 5`, and almost every row maps to a different shard (80% in "
                   "our example). Consistent hashing fixes this: when a shard is added, only the keys it takes "
                   "over move, about 1/(N+1). Directory: a lookup table says where each user lives. It is the most "
                   "flexible (you can move one big user to its own shard), but every request first asks the "
                   "directory, which adds latency and becomes a critical dependency.",
                   "У хорошего ключа три свойства. Высокая кардинальность: много разных значений. Булево "
                   "`is_premium` даёт только 2 шарда. Равномерное распределение: если 90% пользователей в одной "
                   "стране, шардирование по стране даёт один огромный шард. Согласованность с запросами: частые "
                   "запросы должны обращаться к одному шарду. Хорошие ключи: `user_id` для приложения вокруг "
                   "пользователя, `order_id` для заказов. Плохие: `is_premium`, `country` и `created_at` (все "
                   "записи идут в самый новый шард).\n\n"
                   "Три способа раздать ключи шардам. Диапазоны: просто, но может быть неравномерно. Хеш: `shard = "
                   "hash(user_id) % N` распределяет равномерно и является выбором по умолчанию; его слабое место "
                   "- смена N. При переходе с 4 на 5 шардов `% 4` превращается в `% 5`, и почти каждая строка "
                   "попадает на другой шард (80% в нашем примере). Консистентное хеширование это исправляет: при "
                   "добавлении шарда переезжают только ключи, которые он забирает, около 1/(N+1). Справочник: "
                   "таблица говорит, где живёт каждый пользователь. Это самый гибкий вариант (одного большого "
                   "пользователя можно вынести на свой шард), но каждый запрос сначала идёт в справочник, что "
                   "добавляет задержку и делает его критической зависимостью."),
             points=[
                 ("Hash sharding is what an interviewer assumes unless you say otherwise.",
                  "Хеш-шардирование - то, что подразумевает интервьюер, если вы не сказали иного."),
                 ("A directory is rarely the right answer in an interview. It adds a single point of failure and "
                  "invites many follow-up questions.",
                  "Справочник редко бывает правильным ответом на интервью. Он добавляет единую точку отказа и "
                  "порождает много уточняющих вопросов."),
             ]),
        dict(title=("Cross-shard queries and transactions", "Запросы и транзакции между шардами"),
             text=("A query about one user goes to one shard. A query that does not match the key, such as \"top "
                   "10 posts across everyone\", must go to all 16 shards: send, wait for all answers, merge. That "
                   "is slow and fragile, and it loads every shard. Ways to avoid it:\n\n"
                   "Cache the result. \"Top 10 posts\" can be a few minutes old, so compute it once and serve "
                   "the next thousand requests from the cache. Precompute it with a background job. Denormalize: "
                   "store a copy of the data you need next to the user, so one shard can answer. It duplicates "
                   "data, but a single-shard read is worth it. Accept it for rare queries, like an admin total "
                   "that is opened a few times a day.\n\n"
                   "Transactions are the second problem. A database transaction works only inside one database. "
                   "Two-phase commit across shards exists, but it is slow and can get stuck if a node fails. "
                   "Better: design it away by keeping all data of a user together. When two users on different "
                   "shards must change together (the gift), use a saga: a chain of local steps with an undo for "
                   "each. Take points from A (shard 1), give points to B (shard 2), and if that fails, refund A. "
                   "For counters such as follower counts, eventual consistency is fine.",
                   "Запрос про одного пользователя идёт на один шард. Запрос, не совпадающий с ключом, например "
                   "\"топ-10 постов среди всех\", должен идти на все 16 шардов: отправить, дождаться всех "
                   "ответов, слить. Это медленно, хрупко и нагружает каждый шард. Способы этого избежать:\n\n"
                   "Кэшируйте результат. \"Топ-10 постов\" может быть устаревшим на несколько минут, поэтому "
                   "считаем один раз и следующую тысячу запросов отдаём из кэша. Считайте заранее фоновой "
                   "задачей. Денормализуйте: храните копию нужных данных рядом с пользователем, чтобы ответил "
                   "один шард. Данные дублируются, но чтение с одного шарда того стоит. Примите это для редких "
                   "запросов, например итога для админа, который открывают несколько раз в день.\n\n"
                   "Транзакции - вторая проблема. Транзакция базы данных работает только внутри одной базы. "
                   "Двухфазный коммит между шардами существует, но он медленный и может зависнуть при отказе узла. "
                   "Лучше убрать проблему дизайном: держать все данные пользователя вместе. Когда два "
                   "пользователя на разных шардах должны измениться вместе (подарок), используйте сагу: цепочку "
                   "локальных шагов с отменой для каждого. Списать баллы у A (шард 1), начислить B (шард 2), а если "
                   "не вышло - вернуть A. Для счётчиков вроде числа подписчиков хватает согласованности в конечном "
                   "счёте."),
             points=[
                 ("In an interview, \"we query all shards\" for a common query is a warning sign. Pause and ask: "
                  "can I cache it, precompute it or denormalize?",
                  "Если на интервью вы говорите \"спросим все шарды\" для частого запроса, это тревожный знак. "
                  "Остановитесь и спросите себя: можно ли это закэшировать, посчитать заранее или "
                  "денормализовать?"),
                 ("If you constantly need distributed transactions, the shard key or shard boundaries are wrong.",
                  "Если вам постоянно нужны распределённые транзакции, значит, ключ или границы шардов выбраны "
                  "неверно."),
             ]),
        dict(title=("Hot spots, growth and what to say", "Горячие точки, рост и что говорить на интервью"),
             text=("Even a good key can give a hot spot: one shard that gets far more traffic than the others. The "
                   "classic case is the celebrity: one account has 1000 times the traffic of a normal one, and "
                   "hashing does not help because the problem is the key, not the spread. Watch per-shard latency, "
                   "CPU and request rate to find it.\n\n"
                   "Cures: move the hot key to a dedicated shard; use a compound key such as `hash(user_id + day)` "
                   "so one user's data spreads over several shards; let the database split a shard "
                   "automatically (MongoDB's balancer) or by operator command (Vitess online resharding).\n\n"
                   "Growth: with logical shards, adding the 17th machine means copying a few logical shards in "
                   "the background and then switching the map entry. Old and new copies are kept in sync "
                   "during the move.\n\n"
                   "What to say: first prove that one database is not enough (storage, write or read throughput), "
                   "then name the shard key and why, the strategy, the trade-offs (global queries) and the growth "
                   "plan. \"DynamoDB with `user_id` as the partition key\" is a fine answer.",
                   "Даже хороший ключ может дать горячую точку: один шард получает намного больше трафика, чем "
                   "остальные. Классика - знаменитость: у одного аккаунта трафик в 1000 раз больше обычного, и "
                   "хеширование не помогает, потому что проблема в ключе, а не в распределении. Чтобы заметить "
                   "её, следите за задержкой, CPU и числом запросов по каждому шарду.\n\n"
                   "Лекарства: вынести горячий ключ на отдельный шард; взять составной ключ вроде "
                   "`hash(user_id + day)`, чтобы данные одного пользователя разошлись по нескольким шардам; "
                   "позволить базе делить шард автоматически (балансировщик MongoDB) или по команде оператора "
                   "(онлайн-решардинг в Vitess).\n\n"
                   "Рост: с логическими шардами добавление 17-й машины - это копирование нескольких логических "
                   "шардов в фоне и затем переключение записи в карте. Во время переноса старая и новая копии "
                   "синхронизируются.\n\n"
                   "Что говорить: сначала докажите, что одной базы не хватает (объём, запись или чтение), затем "
                   "назовите ключ и почему он, стратегию, компромиссы (глобальные запросы) и план роста. "
                   "\"DynamoDB с `user_id` как ключом партиции\" - хороший ответ."),
             points=[
                 ("The number one mistake is sharding before proving it is needed. Do the math with the "
                  "numbers first.",
                  "Ошибка номер один - шардировать, не доказав необходимость. Сначала посчитайте цифры."),
                 ("Replicate each shard (a primary and replicas) so a machine failure does not lose a slice of "
                  "users.",
                  "Реплицируйте каждый шард (основной и реплики), чтобы отказ машины не лишал часть пользователей "
                  "доступа."),
             ]),
    ],
    hints=[
        ("Which limit does one database hit here: storage, writes or reads? By how much?",
         "В какой предел упирается одна база: объём, запись или чтение? Во сколько раз?"),
        ("Which key makes most queries touch only one shard? What goes wrong with `created_at` or `country`?",
         "Какой ключ делает так, что большинство запросов обращаются к одному шарду? Что не так с `created_at` "
         "или `country`?"),
        ("With `hash(user_id) % 4` going to 5 shards, how many users change shard? How could fewer move?",
         "Если при `hash(user_id) % 4` перейти на 5 шардов, сколько пользователей сменит шард? Как сделать, чтобы "
         "переезжало меньше?"),
        ("How would you serve \"top 10 posts overall\" without asking every shard every time?",
         "Как отвечать на \"топ-10 постов среди всех\", не спрашивая каждый раз все шарды?"),
    ],
    rubric=[
        ("Junior: knows that sharding splits data across machines and proposes a key such as `user_id`.",
         "Начинающий: знает, что шардирование делит данные по машинам, и предлагает ключ вроде `user_id`."),
        ("Mid-level: proves the need with numbers, explains hash against range sharding and warns about "
         "cross-shard queries.",
         "Middle: доказывает необходимость цифрами, объясняет хеш против диапазонов и предупреждает о запросах "
         "между шардами."),
        ("Senior: explains why `% N` breaks on growth and fixes it with consistent hashing or logical shards, "
         "co-locates data by user and avoids distributed transactions with sagas.",
         "Senior: объясняет, почему `% N` ломается при росте, и чинит это консистентным хешированием или "
         "логическими шардами, держит данные пользователя вместе и обходит распределённые транзакции сагами."),
        ("Staff: handles hot keys, online resharding and replication per shard, and knows when to use a managed "
         "system instead of building it.",
         "Staff: справляется с горячими ключами, онлайн-решардингом и репликацией по шардам и знает, когда взять "
         "готовую систему вместо собственной."),
    ],
    pitfalls=[
        ("Sharding before checking that one database cannot cope.",
         "Шардировать, не проверив, что одна база не справляется."),
        ("A shard key with low cardinality or skew (a boolean, a country) or a growing one (`created_at`).",
         "Ключ с малой кардинальностью или перекосом (булево, страна) или растущий ключ (`created_at`)."),
        ("Using `hash % N` and forgetting what happens when N changes.",
         "Использовать `hash % N` и забыть, что будет при смене N."),
        ("Ignoring global queries and cross-shard transactions until the interviewer asks.",
         "Не думать о глобальных запросах и транзакциях между шардами, пока не спросит интервьюер."),
    ],
    followups=[
        ("One celebrity account gets 1000 times the normal traffic. What do you do?",
         "Один аккаунт знаменитости получает в 1000 раз больше обычного трафика. Что вы сделаете?"),
        ("How do you add the 17th machine without downtime?",
         "Как добавить 17-ю машину без простоя?"),
        ("How would you shard a messages table: by sender, by recipient or by conversation?",
         "Как бы вы шардировали таблицу сообщений: по отправителю, по получателю или по диалогу?"),
    ],
    figures=[
        dict(svg=hotspot_fig(),
             caption=("Range sharding by month. All new writes go to the newest shard, 46k per second, three times "
                      "above what one primary handles. The other shards are almost idle.",
                      "Шардирование по диапазонам месяцев. Все новые записи идут в самый новый шард, 46 тыс. в "
                      "секунду, в три раза выше возможностей одного сервера. Остальные шарды почти простаивают."),
             after=2),
        dict(svg=arch({"a": (0, 1, "App servers", "worker"), "r": (1, 1, "Router\n(shard map)"),
                       "s1": (2.2, 0, "Shard 1\n(+ replica)", "db"), "s2": (2.2, 1, "Shard 2\n(+ replica)", "db"),
                       "s3": (2.2, 2, "Shard 16\n(+ replica)", "db")},
                      [("a", "r"), ("r", "s1"), ("r", "s2", "hash(42)"), ("r", "s3")],
                      cw=135, rh=70, bw=96, bh=52),
             caption=("The strong design: the router hashes `user_id` to a logical shard and uses the map to find "
                      "the machine. Each of the 16 shards has its own replica. Only 3 are drawn.",
                      "Сильный дизайн: роутер хеширует `user_id` в логический шард и по карте находит машину. У "
                      "каждого из 16 шардов своя реплика. Нарисованы только 3."),
             after=3),
        dict(svg=modulo_fig(),
             caption=("Going from 4 to 5 shards with `id % N`. 16 of 20 ids change shard, so 80% of data would "
                      "have to move. With consistent hashing only the keys taken by the new shard move, about "
                      "1 in 5.",
                      "Переход с 4 на 5 шардов при `id % N`. 16 из 20 id меняют шард, то есть пришлось бы "
                      "переносить 80% данных. При консистентном хешировании переезжают только ключи, которые "
                      "забирает новый шард, около 1 из 5."),
             after="d1"),
        dict(svg=arch({"a": (0, 1.5, "App server", "worker"), "r": (1, 1.5, "Router"),
                       "s1": (2.2, 0, "Shard 1", "db"), "s2": (2.2, 1, "Shard 2", "db"),
                       "s3": (2.2, 2, "Shard 3", "db"), "s4": (2.2, 3, "Shard 4", "db")},
                      [("a", "r"), ("r", "s1", "", "dash"), ("r", "s2", "get user 42"), ("r", "s3", "", "dash"),
                       ("r", "s4", "top posts:\nask all", "dash")],
                      cw=135, rh=64, bw=96, bh=46),
             caption=("A query about one user (solid) touches one shard. A global query (dashed) has to ask all "
                      "shards and merge the answers.",
                      "Запрос про одного пользователя (сплошная линия) касается одного шарда. Глобальный запрос "
                      "(пунктир) приходится слать на все шарды и сливать ответы."),
             after="d2"),
    ],
)
