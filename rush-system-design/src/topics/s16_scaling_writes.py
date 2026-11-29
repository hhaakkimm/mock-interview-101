"""Pattern rush: Scaling Writes (source: devplus 23-patterns/07-scaling-writes)."""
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
    level="Hard",
    group="Patterns",
    topics=["Scaling writes", "Sharding", "Batching", "Load shedding", "Queues"],
    title=("Scaling Writes", "Масштабирование записи"),
    statement=(
        "You run the like button of a huge social app. 100 million people use it every day and each one likes "
        "about 10 posts. Every like is a write. A post shows how many likes it has.\n\n"
        "One database can take about 10,000 writes per second. At peak we need about 58,000. And when a "
        "celebrity posts during a live event, that single post can get 30,000 likes per second. How do you "
        "scale the writes?",
        "Вы отвечаете за кнопку лайка огромного социального приложения. Им пользуются 100 миллионов человек в "
        "день, и каждый ставит около 10 лайков. Каждый лайк - это запись. Под постом показано, сколько у него "
        "лайков.\n\n"
        "Одна база данных принимает около 10 000 записей в секунду. В пике нам нужно около 58 000. А когда "
        "знаменитость публикует пост во время прямого эфира, один этот пост может получать 30 000 лайков в "
        "секунду. Как масштабировать запись?",
    ),
    examples="""\
Scale / Масштаб:
  100M users x 10 likes = 1B writes per day / 1 млрд записей в день
  peak = 5x average, about 58K writes/s / пик = 5x от среднего, около 58 тыс. записей/с
  one DB: ~10K writes/s / одна база: ~10 тыс. записей/с
  one hot post: 30K likes/s / один горячий пост: 30 тыс. лайков/с""",
    clarify=[
        ("Must the like count be exact the moment you press the button? No. The user sees their own like at "
         "once. Other people may see a count that is a few seconds old.",
         "Должен ли счётчик лайков быть точным в момент нажатия? Нет. Пользователь сразу видит свой лайк. "
         "Остальные могут видеть счётчик, которому несколько секунд."),
        ("Can a user like the same post twice? No. One like per user per post, and they can undo it.",
         "Может ли пользователь лайкнуть один пост дважды? Нет. Один лайк на пользователя на пост, и его "
         "можно отменить."),
        ("Is it a disaster to lose a like? A lost like is bad but not terrible. Losing a payment would be. So "
         "we can trade a little precision for survival under load.",
         "Страшно ли потерять лайк? Потеря лайка плоха, но не ужасна. Потеря платежа была бы ужасной. Поэтому "
         "мы можем немного пожертвовать точностью ради выживания под нагрузкой."),
        ("How does traffic look over the day? Bursty: peaks about 5x the average, and live events are even "
         "sharper.",
         "Как выглядит трафик в течение дня? Всплесками: пики примерно в 5 раз выше среднего, а прямые "
         "эфиры ещё резче."),
    ],
    requirements=dict(
        functional=[
            ("Like and unlike a post (one like per user per post).",
             "Поставить и убрать лайк посту (один лайк на пользователя на пост)."),
            ("Show the like count of a post.", "Показывать число лайков поста."),
        ],
        nonfunctional=[
            ("Absorb about 58,000 writes per second, with bursts above that.",
             "Принимать около 58 000 записей в секунду, с всплесками выше."),
            ("Survive one very hot post (30,000 likes per second on one key).",
             "Выдерживать один очень горячий пост (30 000 лайков в секунду на один ключ)."),
            ("The count is eventually consistent: a few seconds of delay are fine.",
             "Счётчик консистентен в конечном счёте: несколько секунд задержки допустимы."),
        ],
        estimates=[
            ("Writes: 100M x 10 = 1B per day, about 11,600 per second on average. Peak at 5 times is about "
             "58,000 per second.",
             "Записи: 100 млн x 10 = 1 млрд в день, в среднем около 11 600 в секунду. Пик в 5 раз - около "
             "58 000 в секунду."),
            ("Capacity: at 10,000 writes per second per database we need at least 6 shards. We plan 10, so "
             "each one runs at about 6,000 and has headroom.",
             "Мощность: при 10 000 записей в секунду на базу нужно минимум 6 шардов. Закладываем 10, "
             "тогда каждый работает примерно на 6 000 и имеет запас."),
            ("Hot post: 30,000 likes per second is 3 times what one shard can take. Hashing by post id "
             "does not help, because all those likes go to the same key.",
             "Горячий пост: 30 000 лайков в секунду - это в 3 раза больше, чем принимает один шард. Хеширование "
             "по id поста не помогает, потому что все эти лайки идут на один ключ."),
        ],
    ),
    api=dict(
        text=("The API is tiny. The challenge is what happens behind it. A like is accepted fast, and the count "
              "catches up a little later.",
              "API крошечное. Сложность в том, что происходит за ним. Лайк принимается быстро, а счётчик "
              "догоняет чуть позже."),
        code="""\
PUT    /posts/{post_id}/like      -> 202 Accepted
DELETE /posts/{post_id}/like      -> 202 Accepted
GET    /posts/{post_id}           -> { "likes": 1284031, ... }   // may be a few seconds old""",
    ),
    data_model=dict(
        text=("Two small tables. `likes` holds who liked what and stops double likes. `post_counts` holds the "
              "number shown to everybody. Both are split across shards by `post_id`.",
              "Две небольшие таблицы. `likes` хранит, кто что лайкнул, и не даёт поставить лайк дважды. "
              "`post_counts` хранит число, которое видят все. Обе делятся по шардам по `post_id`."),
        code="""\
likes(post_id, user_id)  PRIMARY KEY (post_id, user_id)   -- no double like / без дублей
post_counts(post_id PK, likes)                             -- shown to everyone / число для всех
-- shard = hash(post_id) mod N""",
    ),
    solutions=[
        dict(name=("Weak: one database, one counter row", "Слабо: одна база, одна строка со счётчиком"),
             text=("Each like runs `UPDATE posts SET likes = likes + 1 WHERE id = ?` on a single database. Easy "
                   "to build and always exact.\n\n"
                   "At 58,000 writes per second this is 5-6 times over what the machine can do. Worse, a "
                   "celebrity post makes thousands of requests update the same row at once. The database "
                   "locks the row for every update, so they wait in line one by one (contention). Throughput "
                   "on that row drops far below the machine's limit.",
                   "Каждый лайк выполняет `UPDATE posts SET likes = likes + 1 WHERE id = ?` на единственной "
                   "базе. Просто сделать, и всегда точно.\n\n"
                   "При 58 000 записей в секунду это в 5-6 раз больше, чем машина может. Хуже того, пост "
                   "знаменитости заставляет тысячи запросов одновременно менять одну строку. База блокирует "
                   "строку на каждое обновление, и они стоят в очереди по одному (contention, борьба за "
                   "блокировку). Пропускная способность на этой строке падает намного ниже предела машины."),
             points=[
                 ("Disk, CPU or network of the one machine is the hard limit. A bigger machine buys only a "
                  "factor of a few.",
                  "Диск, процессор или сеть одной машины - жёсткий предел. Машина побольше даёт лишь "
                  "несколько раз."),
                 ("A hot row serialises all writers.", "Горячая строка выстраивает всех пишущих в очередь."),
                 ("A burst of traffic crashes the database, and likes are lost.",
                  "Всплеск трафика роняет базу, и лайки теряются."),
             ]),
        dict(name=("Good: tune the database and shard by post id", "Хорошо: настроить базу и шардировать по id поста"),
             text=("First squeeze one machine. Check the numbers: a modern server with SSDs and many cores can "
                   "take far more than a small cloud instance. Use a write-friendly store: Cassandra writes "
                   "everything to an append-only log (sequential writes are much faster than in-place "
                   "updates), at the cost of slower reads. Trim indexes and tune the write-ahead log (the "
                   "log a database writes first, before the data files). Fewer indexes mean faster writes.\n\n"
                   "Then go horizontal: sharding. Split the data over several databases (shards) and send "
                   "each write to one shard chosen by a partition key. We use `hash(post_id) mod 10`. Now "
                   "10 shards share 58,000 writes per second, about 6,000 each.",
                   "Сначала выжмите максимум из одной машины. Проверьте цифры: современный сервер с SSD и "
                   "множеством ядер принимает намного больше, чем маленький облачный инстанс. Берите хранилище, "
                   "дружелюбное к записи: Cassandra пишет всё в журнал только на добавление (последовательная "
                   "запись намного быстрее обновления на месте), ценой более медленного чтения. Уберите лишние "
                   "индексы и настройте журнал упреждающей записи (журнал, в который база пишет раньше, чем в "
                   "файлы данных). Меньше индексов - быстрее запись.\n\n"
                   "Затем идите вширь: шардирование. Делите данные между несколькими базами (шардами) и "
                   "отправляйте каждую запись в один шард, выбранный по ключу партиционирования. Берём "
                   "`hash(post_id) mod 10`. Теперь 10 шардов делят 58 000 записей в секунду, примерно по "
                   "6 000 на каждый."),
             points=[
                 ("The average load is solved. Peaks and the hot post are not.",
                  "Средняя нагрузка решена. Пики и горячий пост - нет."),
                 ("A post's data stays on one shard, so reading a post touches one machine.",
                  "Данные поста лежат на одном шарде, поэтому чтение поста обращается к одной машине."),
                 ("Price: shards are more machines to run, and moving data between shards later is painful. "
                  "Use consistent hashing so that adding a shard moves only a small part of the data.",
                  "Цена: шарды - это больше машин в эксплуатации, а перенос данных между ними потом "
                  "болезненный. Используйте консистентное хеширование, чтобы добавление шарда двигало лишь "
                  "небольшую часть данных."),
             ]),
        dict(name=("Strong: queue, batching and split counters", "Сильно: очередь, батчинг и разбитые счётчики"),
             text=("Change the shape of the writes so there are fewer of them.\n\n"
                   "1) Put a queue (Kafka) in front. The app writes the like event to the queue and answers "
                   "at once. The queue absorbs bursts, and the database is fed at a steady speed.\n\n"
                   "2) A batcher reads events for a short window (say 1 second), adds them up per post and "
                   "writes one update. A post that got 30,000 likes in a second needs 1 write, not 30,000.\n\n"
                   "3) For the hot post, split its counter into 10 sub-counters on different shards "
                   "(`post:123#0` ... `#9`). Each batcher adds to a random sub-counter, and a reader sums the 10. "
                   "No single key is hot anymore.\n\n"
                   "4) If everything is still overloaded, shed load: drop the least valuable writes.",
                   "Меняем форму записей, чтобы их было меньше.\n\n"
                   "1) Ставим впереди очередь (Kafka). Приложение пишет событие лайка в очередь и сразу "
                   "отвечает. Очередь поглощает всплески, а база получает данные с ровной скоростью.\n\n"
                   "2) Батчер читает события за короткое окно (скажем, 1 секунду), суммирует их по постам и "
                   "делает одно обновление. Посту, который получил 30 000 лайков за секунду, нужна 1 запись, "
                   "а не 30 000.\n\n"
                   "3) Для горячего поста разбиваем его счётчик на 10 подсчётчиков на разных шардах "
                   "(`post:123#0` ... `#9`). Каждый батчер добавляет в случайный подсчётчик, а читатель суммирует "
                   "10. Ни один ключ больше не горячий.\n\n"
                   "4) Если всё равно перегрузка, сбрасываем нагрузку: отбрасываем наименее ценные записи."),
             points=[
                 ("Writes drop by a large factor, and the count is a few seconds late. We agreed that is fine.",
                  "Записей становится намного меньше, а счётчик опаздывает на несколько секунд. Мы условились, "
                  "что это нормально."),
                 ("Price: more parts (queue, batcher), and a crash of the batcher can lose one window unless "
                  "events are replayed from the queue.",
                  "Цена: больше частей (очередь, батчер), а падение батчера может потерять одно окно, если "
                  "события не перечитать из очереди."),
                 ("The `likes` table (who liked) still gets one insert per like. It is spread evenly across the "
                  "10 shards by `post_id`, but for the hot post it should be spread by `user_id` instead.",
                  "Таблица `likes` (кто лайкнул) всё равно получает по одной вставке на лайк. Она равномерно "
                  "размазана по 10 шардам по `post_id`, но для горячего поста её лучше распределять по "
                  "`user_id`."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we choose the partition key?", "Как выбрать ключ партиционирования?"),
             text=("A good key spreads the writes evenly. The rule is \"flat is good\": if you draw writes per "
                   "shard as a bar chart, the bars should be about the same height.\n\n"
                   "Bad key: the user's country. Many writes go to a big country and few to a small one, so "
                   "one shard burns while another sleeps. Better key: a hash of an id such as `user_id` or "
                   "`post_id`. A hash makes the spread even.\n\n"
                   "Also think about reads. If one request needs data from all shards, every read makes 10 "
                   "network calls and one slow shard slows them all. So pick a key that keeps data read together "
                   "on one shard (all likes of a post on one shard).\n\n"
                   "A good key can still have a hot value. All likes of one celebrity post share one key. The "
                   "answer is to add a small random suffix: write to `post:123#0..9`, and read by summing the "
                   "pieces. We trade a slightly harder read for a much flatter write.\n\n"
                   "How does a client find the right shard? Hash the key to a slot number and look up which "
                   "node owns that slot (Redis Cluster does this) or use consistent hashing with virtual nodes.",
                   "Хороший ключ распределяет записи равномерно. Правило \"плоское - это хорошо\": если нарисовать "
                   "записи на шард столбиками, столбики должны быть примерно одной высоты.\n\n"
                   "Плохой ключ: страна пользователя. В большую страну идёт много записей, в маленькую мало, "
                   "и один шард горит, пока другой спит. Лучше ключ - хеш идентификатора, например `user_id` или "
                   "`post_id`. Хеш делает распределение равномерным.\n\n"
                   "Думайте и про чтение. Если одному запросу нужны данные со всех шардов, каждое чтение делает "
                   "10 сетевых вызовов, и один медленный шард тормозит всех. Выберите ключ, который держит "
                   "читаемые вместе данные на одном шарде (все лайки поста на одном шарде).\n\n"
                   "Даже у хорошего ключа бывает горячее значение. Все лайки поста знаменитости делят один ключ. "
                   "Ответ - добавить небольшой случайный суффикс: писать в `post:123#0..9`, а читать, "
                   "суммируя части. Мы платим чуть более сложным чтением за намного более плоскую запись.\n\n"
                   "Как клиент находит нужный шард? Хешируем ключ в номер слота и смотрим, какой узел владеет "
                   "этим слотом (так делает Redis Cluster), либо используем консистентное хеширование с "
                   "виртуальными узлами."),
             points=[
                 ("Horizontal sharding splits rows. Vertical partitioning splits columns: the post text, the "
                  "like count and the analytics live in different stores that fit their own access patterns.",
                  "Горизонтальное шардирование делит строки. Вертикальное партиционирование делит столбцы: "
                  "текст поста, счётчик лайков и аналитика живут в разных хранилищах, подходящих под их доступ."),
                 ("Ask yourself: how many shards does one typical request touch?",
                  "Спросите себя: сколько шардов затрагивает один типичный запрос?"),
             ]),
        dict(title=("Bursts: queue or load shedding?", "Всплески: очередь или сброс нагрузки?"),
             text=("Autoscaling is not the answer to bursts. Scaling takes minutes, and for databases it can "
                   "even mean downtime. If peaks are 4 times the average, you would use only 25% of capacity "
                   "most of the day. So we either buffer the writes or drop some of them.\n\n"
                   "A queue buffers. It decouples accepting a write from processing it, so the database works "
                   "at a steady speed. The client only learns that the write is in the queue, not yet in the "
                   "database. A queue is for short bursts only. Example: capacity is 100,000 per second, a "
                   "peak brings 120,000 for 10 minutes. The backlog grows by 20,000 per second, which is "
                   "12 million after 600 seconds. If the load then falls to 50,000, the backlog drains at "
                   "50,000 per second in 4 minutes. If the load never falls, the queue grows forever and "
                   "hides a real capacity problem.\n\n"
                   "Load shedding drops writes on purpose to keep the system alive. Drop what hurts the "
                   "least: a location update that comes seconds after the previous one (the next one is "
                   "coming), analytics impressions before payments, or the second like from a bot. Send a "
                   "\"busy\" answer quickly instead of timing out. A controlled loss is better than an "
                   "uncontrolled crash.",
                   "Автоскейлинг - не ответ на всплески. Масштабирование занимает минуты, а для баз данных "
                   "может означать даже простой. Если пики в 4 раза выше среднего, то большую часть дня вы "
                   "используете лишь 25% мощности. Поэтому мы либо буферизуем записи, либо часть отбрасываем.\n\n"
                   "Очередь буферизует. Она разделяет приём записи и её обработку, поэтому база работает с "
                   "ровной скоростью. Клиент узнаёт лишь то, что запись лежит в очереди, но ещё не в базе. "
                   "Очередь - только для коротких всплесков. Пример: мощность 100 000 в секунду, пик приносит "
                   "120 000 на 10 минут. Отставание растёт на 20 000 в секунду, то есть 12 миллионов через "
                   "600 секунд. Если нагрузка потом падает до 50 000, отставание рассасывается со скоростью "
                   "50 000 в секунду за 4 минуты. Если нагрузка не падает никогда, очередь растёт вечно и "
                   "скрывает настоящую проблему с мощностью.\n\n"
                   "Сброс нагрузки (load shedding) намеренно отбрасывает записи, чтобы система жила. Отбрасывайте "
                   "то, что вредит меньше всего: обновление геопозиции через секунды после предыдущего "
                   "(следующее уже в пути), показы для аналитики раньше платежей или второй лайк от бота. "
                   "Быстро отвечайте \"занято\", а не ждите таймаута. Управляемая потеря лучше "
                   "неуправляемого падения."),
             points=[
                 ("Rule: queues for short bursts, more capacity for steady load.",
                  "Правило: очереди для коротких всплесков, больше мощности для постоянной нагрузки."),
                 ("Decide in the requirements which writes may be delayed and which may be dropped.",
                  "На этапе требований решите, какие записи можно задержать, а какие отбросить."),
             ]),
        dict(title=("Batching and hierarchical aggregation", "Батчинг и иерархическая агрегация"),
             text=("Every write has fixed overhead: a network round trip, a transaction, index updates. "
                   "Doing 100 writes as one batch pays this overhead once. You can batch in three places: "
                   "in the application (collect writes, then send), in a middle process (the like batcher "
                   "from the strong solution), or in the database (it flushes to disk every 100 ms instead "
                   "of per write; a \"big hammer\" for extreme cases).\n\n"
                   "Batching must actually help. If most posts get 1 like per hour, a 1-minute window "
                   "merges nothing. It works for hot posts, which are exactly the problem. Also, if the app "
                   "is the only holder of the data, a crash loses the batch, so read from a queue you can "
                   "replay.\n\n"
                   "Hierarchical aggregation goes further when one machine cannot even receive all events. "
                   "Process in stages, shrinking the volume each time. Example: 600 app servers send likes to "
                   "6 aggregators chosen by `post_id`. Each aggregator adds up its posts for 1 second and "
                   "sends one number per post to the database. The load on the last step is the number of "
                   "posts, not the number of likes. The price is a little extra delay at every stage.",
                   "У каждой записи есть фиксированные накладные расходы: сетевой круг, транзакция, обновление "
                   "индексов. Если выполнить 100 записей одним пакетом, эти расходы оплачиваются один раз. "
                   "Батчить можно в трёх местах: в приложении (собрать записи, потом отправить), в "
                   "промежуточном процессе (батчер лайков из сильного решения) или в базе (она сбрасывает "
                   "данные на диск раз в 100 мс, а не на каждую запись; \"тяжёлая артиллерия\" для крайних "
                   "случаев).\n\n"
                   "Батчинг должен реально помогать. Если большинство постов получает по 1 лайку в час, "
                   "окно в 1 минуту ничего не объединит. Он работает для горячих постов, а они как раз и есть "
                   "проблема. Кроме того, если приложение - единственный держатель данных, падение теряет "
                   "пакет, поэтому читайте из очереди, которую можно перечитать.\n\n"
                   "Иерархическая агрегация идёт дальше, когда одна машина не может принять даже все события. "
                   "Обрабатываем по стадиям, каждый раз уменьшая объём. Пример: 600 серверов приложения "
                   "отправляют лайки на 6 агрегаторов, выбранных по `post_id`. Каждый агрегатор суммирует свои "
                   "посты за 1 секунду и отправляет в базу по одному числу на пост. Нагрузка на последнем шаге "
                   "- число постов, а не число лайков. Цена - небольшая дополнительная задержка на каждой "
                   "стадии."),
             points=[
                 ("Example gain: 30,000 likes per second on one post become 1 write per second per aggregator.",
                  "Пример выигрыша: 30 000 лайков в секунду на один пост превращаются в 1 запись в секунду на "
                  "агрегатор."),
                 ("Fits when all readers accept an eventually consistent view (counts, metrics, live comments).",
                  "Подходит, когда все читатели согласны на консистентность в конечном счёте (счётчики, "
                  "метрики, живые комментарии)."),
             ]),
    ],
    hints=[
        ("Compare 58,000 writes per second with what one database can do. How many machines is that?",
         "Сравните 58 000 записей в секунду с тем, что может одна база. Сколько это машин?"),
        ("If you split the data by country, which shard is busy and which one sleeps?",
         "Если разделить данные по странам, какой шард занят, а какой спит?"),
        ("One post gets 30,000 likes per second. Does sharding by post id help? Why not?",
         "Один пост получает 30 000 лайков в секунду. Помогает ли шардирование по id поста? Почему нет?"),
        ("100 likes for the same post arrive within a second. Do you need 100 database writes?",
         "100 лайков одному посту приходят за секунду. Нужны ли вам 100 записей в базу?"),
    ],
    rubric=[
        ("Junior: spots that one database cannot take the load and suggests shards or a queue.",
         "Начинающий: замечает, что одна база не выдержит нагрузку, и предлагает шарды или очередь."),
        ("Mid-level: computes the number of shards, shards by a hashed id, and explains why country is a bad "
         "key.",
         "Middle: считает число шардов, шардирует по хешу идентификатора и объясняет, почему страна - "
         "плохой ключ."),
        ("Senior: handles the hot key with split counters, uses a queue only for bursts, batches writes and "
         "knows that read patterns matter for the key.",
         "Senior: справляется с горячим ключом через разбитые счётчики, использует очередь только для "
         "всплесков, батчит записи и знает, что для выбора ключа важны паттерны чтения."),
        ("Staff: hierarchical aggregation, load shedding with business priorities, backlog math, "
         "write-friendly stores and a safe plan to reshard.",
         "Staff: иерархическая агрегация, сброс нагрузки по бизнес-приоритетам, расчёт отставания, "
         "хранилища для записи и безопасный план решардинга."),
    ],
    pitfalls=[
        ("Sharding before checking what one modern machine can do, or before looking at the hot key.",
         "Шардировать, не проверив, что может одна современная машина, или не посмотрев на горячий ключ."),
        ("Using a queue to hide a database that cannot take the steady load. The queue only grows.",
         "Использовать очередь, чтобы спрятать базу, которая не тянет постоянную нагрузку. Очередь просто растёт."),
        ("Picking a partition key by business meaning (country) instead of by even spread.",
         "Выбирать ключ партиционирования по бизнес-смыслу (страна), а не по равномерности распределения."),
        ("Promising exact, instant counts when the requirements allow eventual consistency, and paying for it.",
         "Обещать точные мгновенные счётчики, когда требования допускают консистентность в конечном счёте, и "
         "платить за это."),
    ],
    followups=[
        ("A like must be undone if the user unlikes within the same second. How do you handle it in a batch?",
         "Лайк нужно отменить, если пользователь снял его в ту же секунду. Как вы справитесь с этим в пакете?"),
        ("How would you add an 11th shard to a live system?",
         "Как бы вы добавили 11-й шард в работающую систему?"),
        ("How do you keep the count approximately right if a batcher crashes?",
         "Как сохранить счётчик примерно верным, если батчер упал?"),
    ],
    figures=[
        dict(svg=arch({"u": (0, 0, "30K likes/s\non one post", "client"), "a": (1.5, 0, "App servers", "worker"),
                       "d": (3.0, 0, "UPDATE\nlikes = likes + 1", "ext")},
                      [("u", "a"), ("a", "d", "all wait\nfor one row")], cw=150, bw=108),
             caption=("The weak design: every like updates the same row, so writers queue up on its lock.",
                      "Слабый вариант: каждый лайк обновляет одну и ту же строку, поэтому пишущие стоят в "
                      "очереди за её блокировкой."),
             after="question"),
        dict(svg=arch({"a": (0, 1, "App servers", "worker"), "r": (1.4, 1, "Router\nhash(post_id)\nmod 10", "lb"),
                       "s1": (2.9, 0, "Shard 0", "db"), "s2": (2.9, 1, "Shard 1", "db"), "s3": (2.9, 2, "... Shard 9", "db")},
                      [("a", "r", "write"), ("r", "s1", "~6K/s"), ("r", "s2", "~6K/s"), ("r", "s3", "~6K/s")],
                      cw=140, rh=62),
             caption=("Sharding: a hash of the post id picks one of 10 shards, so each takes about 6,000 writes "
                      "per second.",
                      "Шардирование: хеш id поста выбирает один из 10 шардов, и каждый принимает около 6 000 "
                      "записей в секунду."),
             after=2),
        dict(svg=arch({"a": (0, 0, "App servers", "worker"), "q": (1.3, 0, "Queue\n(Kafka)"), "b": (2.6, 0, "Batcher\n1 s window", "worker"),
                       "d": (3.9, 0, "Sharded\ndatabase", "ext")},
                      [("a", "q", "30K/s"), ("q", "b", "30K/s"), ("b", "d", "1/s")], cw=135, bw=94),
             caption=("The strong design for the hot post: the queue absorbs the burst, the batcher turns "
                      "30,000 events per second into 1 write per second.",
                      "Сильный вариант для горячего поста: очередь поглощает всплеск, батчер превращает 30 000 "
                      "событий в секунду в 1 запись в секунду."),
             after=3),
        dict(svg=grid_table([["Partition key", "Spread of writes", "Verdict"],
                             ["country", "China busy, NZ idle", "bad: uneven"],
                             ["hash(user_id)", "even", "good for user data"],
                             ["hash(post_id)", "even, except a hot post", "good + split hot posts"]],
                            [140, 170, 190], ch=30, hl=(1,)),
             caption=("Choosing a partition key: flat is good. The hot post needs sub-counters on top of a "
                      "good key.",
                      "Выбор ключа партиционирования: плоское - это хорошо. Горячему посту нужны подсчётчики "
                      "поверх хорошего ключа."),
             after="d1"),
        dict(svg=arch({"a1": (0, 0, "App servers\n1-200", "worker"), "a2": (0, 1, "App servers\n201-400", "worker"),
                       "a3": (0, 2, "App servers\n401-600", "worker"),
                       "g1": (1.5, 0.5, "Aggregator 1\n(posts A-M)"), "g2": (1.5, 1.5, "Aggregator 2\n(posts N-Z)"),
                       "d": (3.0, 1, "Database", "db")},
                      [("a1", "g1"), ("a1", "g2"), ("a2", "g1"), ("a2", "g2"), ("a3", "g1"), ("a3", "g2"),
                       ("g1", "d", "1 number\nper post"), ("g2", "d")], cw=150, rh=60, bw=108),
             caption=("Hierarchical aggregation (2 of the 6 aggregators drawn): app servers send events to the aggregator chosen by post id. "
                      "Each aggregator sums for a short window and sends one number per post to the database.",
                      "Иерархическая агрегация (нарисованы 2 из 6 агрегаторов): серверы приложения отправляют события агрегатору, выбранному "
                      "по id поста. Каждый агрегатор суммирует за короткое окно и отправляет в базу одно число "
                      "на пост."),
             after="d3"),
    ],
)
