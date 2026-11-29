"""In the wild: how Shopify reserves inventory while a buyer pays (Redis counters -> MySQL pool of unit rows)."""
from figs import *
from sdfigs import *


def _pool_fig():
    """Left: one counter row, buyers queue on its lock. Right: a pool of unit rows, buyers take different rows."""
    o = [text(125, 12, "One counter row", 13, bold=True), text(425, 12, "Pool of unit rows", 13, bold=True)]
    for i in range(4):  # four buyers, only the first holds the lock
        x = 6 + i * 60
        o.append(rect(x, 34, 52, 24, "g" if i == 0 else "w", rx=3))
        o.append(text(x + 26, 46, "Buyer %d" % (i + 1), 11))
        o.append(line(x + 26, 59, 125 + (x + 26 - 125) * 0.25, 98, arrow=True))
    o.append(rect(65, 100, 120, 38, "g"))
    o.append(text(125, 119, "available = 3", 13))
    o.append(text(125, 156, "one lock: buyers 2-4 wait", 11, italic=True))
    o.append(line(262, 24, 262, 170, dash=True, color="#777", sw=1))
    cells = [("u1", "g"), ("u2", "g"), ("u3", "d"), ("u4", "k"), ("u5", "w"), ("u6", "w")]
    for i, (n, f) in enumerate(cells):
        x = 292 + i * 44
        o.append(rect(x, 100, 40, 38, f))
        o.append(text(x + 20, 119, n, 12, fill="#fff" if f == "k" else "#000"))
    for lab, cx in (("B1", 292 + 20), ("B2", 292 + 2 * 44 + 20), ("B3", 292 + 3 * 44 + 20)):
        o.append(rect(cx - 18, 34, 36, 24, "w", rx=3))
        o.append(text(cx, 46, lab, 11))
        o.append(line(cx, 59, cx, 98, arrow=True))
    o.append(text(425, 156, "SKIP LOCKED: free rows, no waiting", 11, italic=True))
    o.append(text(292 + 4 * 44 + 42, 82, "free", 11, italic=True))
    return svg(560, 176, *o)


TOPIC = dict(
    level="Hard",
    group="In the wild",
    topics=["Contention", "Transactions", "Inventory", "MySQL", "Redis"],
    title=("How Shopify Reserves Inventory", "Как Shopify резервирует товары"),
    statement=(
        "You work at Shopify. Merchants sell millions of products, and during a flash sale thousands of shoppers "
        "press the pay button for the same product at the same moment. There is one hoodie left and two shoppers "
        "pay for it together. Only one of them may get it.\n\n"
        "The idea is a reservation. When a buyer starts to pay, the system holds the items for a few minutes so "
        "nobody else can take them. If the payment succeeds, the items are permanently taken out of the "
        "merchant's stock. If it fails, or time runs out, the hold is released.\n\n"
        "Shopify did this for years with Redis for the holds and MySQL for the stock, and it started to hurt. "
        "Design the reservation system. This is a real case, and the text marks what Shopify did.",
        "Вы работаете в Shopify. Мерчанты продают миллионы товаров, а во время flash sale тысячи покупателей "
        "одновременно нажимают кнопку оплаты на один и тот же товар. Осталась одна толстовка, и двое платят "
        "за неё в один момент. Получить её может только один.\n\n"
        "Решение - резервирование. Когда покупатель начинает платить, система удерживает товары на несколько "
        "минут, чтобы никто другой их не забрал. Если оплата прошла, товары навсегда списываются со склада "
        "мерчанта. Если не прошла или время вышло, удержание снимается.\n\n"
        "Shopify много лет делал это так: Redis для удержаний и MySQL для остатков, и со временем это "
        "начало болеть. Спроектируйте систему резервирования. Это реальный случай, и в тексте отмечено, что "
        "сделал Shopify."),
    examples="""\
Scale / Масштаб:
  Shopify handles over 14% of US e-commerce / Shopify обрабатывает более 14% e-commerce США
  Black Friday 2025 peak: $5.1M of sales per minute / пик Black Friday 2025: $5,1 млн продаж в минуту
  hold lasts about 10 minutes (typical) / удержание живёт около 10 минут (типично)
  Example / Пример: 500 identical hoodies, 2 buyers for the last one / 500 одинаковых толстовок, 2 покупателя на последнюю""",
    clarify=[
        ("Is each unit unique, like seat 12A? No. Hoodies of one size are identical, so availability is just a "
         "count: units in the ledger (the merchant's permanent record, already in MySQL) minus units held.",
         "Каждая единица уникальна, как место 12A? Нет. Толстовки одного размера одинаковы, поэтому остаток - "
         "это просто число: единицы в ledger (постоянная запись мерчанта, она уже в MySQL) минус удержанные."),
        ("Which mistake is worse, overselling or hiding stock? Both cost money. Overselling means a cancelled "
         "order. Hiding stock that exists means a lost sale. At Shopify scale, even rare mistakes happen all the "
         "time.",
         "Что хуже: продать лишнее или спрятать товар? Оба стоят денег. Перепродажа - это отменённый заказ, "
         "спрятанный товар - потерянная продажа. В масштабе Shopify даже редкие ошибки случаются постоянно."),
        ("What if the buyer just closes the laptop? Then no signal arrives. The hold must expire on its own after "
         "about 10 minutes.",
         "А если покупатель просто закрыл ноутбук? Тогда никакого сигнала нет. Удержание должно истечь само "
         "примерно через 10 минут."),
    ],
    requirements=dict(
        functional=[
            ("Reserve `n` units of an item for a buyer who starts to pay.",
             "Зарезервировать `n` единиц товара для покупателя, который начал оплату."),
            ("Claim the hold when the payment succeeds: deduct the units from the ledger for good.",
             "Забрать удержание, когда оплата прошла: навсегда списать единицы из ledger."),
            ("Release the hold when the payment fails, the buyer leaves, or the time runs out.",
             "Снять удержание, когда оплата не прошла, покупатель ушёл или время вышло."),
        ],
        nonfunctional=[
            ("Never sell more than exists, and never hide stock that is really available.",
             "Никогда не продавать больше, чем есть, и не прятать товар, который реально доступен."),
            ("Reserve and claim must stay consistent with the ledger even when a server crashes in the "
             "middle.",
             "Резерв и списание должны оставаться согласованными с ledger, даже если сервер упал посередине."),
            ("One hot item (a flash sale) must not slow down checkouts, and other items must not be affected.",
             "Один горячий товар (flash sale) не должен тормозить оформление заказов, а остальные товары не "
             "должны страдать."),
        ],
        estimates=[
            ("One row per unit does not scale for big stock: 500,000 units would be 500,000 idle rows per item, "
             "times millions of items. So the pool per item must be capped (Shopify: 1,000).",
             "Строка на единицу не масштабируется на большие запасы: 500 000 единиц - это 500 000 "
             "неподвижных строк на товар, умноженные на миллионы товаров. Поэтому пул на товар нужно "
             "ограничить (Shopify: 1 000)."),
        ],
    ),
    api=dict(
        text=("Three internal calls cover the whole life of a hold.",
              "Три внутренних вызова покрывают всю жизнь удержания."),
        code="""\
reserve(item_id, quantity, ttl=10min) -> hold_id   // or "not enough stock"
claim(hold_id)                                     // payment OK: deduct from the ledger
release(hold_id)                                   // payment failed / buyer left""",
    ),
    data_model=dict(
        text=("The final design keeps three tables in one MySQL database, so one transaction can touch all of "
              "them. `reservation_units` is the pool. Table names are Shopify's; `ledger` is simplified.",
              "Финальный дизайн держит три таблицы в одной базе MySQL, поэтому одна транзакция может менять "
              "их все. `reservation_units` - это пул. Названия таблиц взяты у Shopify, `ledger` упрощён."),
        code="""\
ledger                units the merchant really has
  inventory_item_id, quantity

reservation_units     the pool: 1 row = 1 reservable unit (max 1000 per item)
  PRIMARY KEY (shop_id, inventory_item_id, inventory_group_id, id)

reserved_quantities   one row per active hold
  hold_id, inventory_item_id, quantity, expires_at""",
    ),
    solutions=[
        dict(name=("Weak: one MySQL row with a counter (Shopify tried it, it failed)",
                   "Слабо: одна строка MySQL со счётчиком (Shopify пробовал, не вышло)"),
             text=("The obvious design: one row per item with `available`. To reserve, run "
                   "`UPDATE ... SET available = available - 1 WHERE inventory_item_id = 42 AND available >= 1`. "
                   "The condition in `WHERE` stops the number from going below zero, so there is no overselling.\n\n"
                   "It is correct, but every checkout for a popular item updates the same row. InnoDB (the "
                   "default MySQL storage engine) gives a row lock to one transaction at a time, so everyone "
                   "else waits.",
                   "Очевидный дизайн: одна строка на товар с полем `available`. Чтобы зарезервировать, "
                   "выполняем `UPDATE ... SET available = available - 1 WHERE inventory_item_id = 42 AND "
                   "available >= 1`. Условие в `WHERE` не даёт числу уйти ниже нуля, поэтому перепродажи нет.\n\n"
                   "Это правильно, но каждый заказ на популярный товар меняет одну и ту же строку. InnoDB "
                   "(стандартный движок MySQL) отдаёт блокировку строки одной транзакции за раз, остальные "
                   "ждут."),
             points=[
                 ("During a flash sale thousands of checkouts collapse onto one lock and run one by one. "
                  "Throughput falls to a crawl.",
                  "Во время flash sale тысячи заказов упираются в одну блокировку и идут по очереди. "
                  "Пропускная способность падает до минимума."),
                 ("This is called contention: many writers fight for one thing.",
                  "Это называется contention (конкуренция): много писателей борются за одну вещь."),
             ]),
        dict(name=("Good: Redis counter for holds, MySQL for the ledger (what Shopify ran for years)",
                   "Хорошо: счётчик в Redis для удержаний, MySQL для ledger (так Shopify жил годами)"),
             text=("Move the hot part out of MySQL. Redis keeps one counter per item with the units currently "
                   "held. Redis runs commands one at a time, so two buyers can never reserve the same last "
                   "unit. MySQL keeps the permanent ledger.\n\n"
                   "As a lock, Redis worked well. The trouble is the claim. When a payment succeeds we must do "
                   "two things: deduct units in MySQL, and clear the hold in Redis. These are two different "
                   "databases, so they cannot commit together.",
                   "Вынесем горячую часть из MySQL. Redis хранит один счётчик на товар: сколько единиц сейчас "
                   "удержано. Redis выполняет команды по одной, поэтому два покупателя не смогут зарезервировать "
                   "одну последнюю единицу. MySQL хранит постоянный ledger.\n\n"
                   "Как механизм блокировки Redis справлялся хорошо. Проблема в списании. Когда оплата "
                   "прошла, нужно сделать два дела: списать единицы в MySQL и снять удержание в Redis. Это две "
                   "разные базы, и закоммитить их вместе нельзя."),
             points=[
                 ("Crash after MySQL but before Redis: the item is sold, but Redis still thinks it is held. "
                  "Stock is hidden.",
                  "Сбой после MySQL, но до Redis: товар продан, а Redis всё ещё считает его удержанным. "
                  "Товар спрятан."),
                 ("Swap the order and the opposite happens: the hold is cleared, MySQL is not updated, and a "
                  "sold unit becomes available again. Overselling.",
                  "Поменяем порядок - случится обратное: удержание снято, MySQL не обновлён, и проданная "
                  "единица снова доступна. Перепродажа."),
                 ("Usual fixes fail. Two-phase commit needs both databases to speak the protocol, and Redis "
                  "does not. An outbox or a repair job fixes data later, but until then stock is wrong, and "
                  "in a flash sale that sells a unit twice.",
                  "Обычные приёмы не помогают. Двухфазному коммиту нужно, чтобы обе базы знали протокол, а "
                  "Redis его не знает. Outbox или задача-исправитель чинят данные позже, но до этого остаток "
                  "неверный, а в flash sale это продаёт единицу дважды."),
             ]),
        dict(name=("Strong: a pool of unit rows in MySQL with SKIP LOCKED (what Shopify built)",
                   "Сильно: пул строк-единиц в MySQL и SKIP LOCKED (то, что построил Shopify)"),
             text=("Put the holds into the same MySQL as the ledger, so reserve and claim are one transaction. "
                   "To avoid the hot row, keep no counter: keep one row per reservable unit, like one row per "
                   "seat in ticket booking.\n\n"
                   "To reserve 3 hoodies, a transaction selects and locks 3 free rows, deletes them from the "
                   "pool, and writes one hold row. MySQL 8 has `SELECT ... FOR UPDATE SKIP LOCKED`: if a row is "
                   "already locked by someone else, skip it and take the next one. So two buyers lock different "
                   "rows and commit at the same time, with no waiting.",
                   "Положим удержания в ту же MySQL, где лежит ledger, и тогда резерв и списание - одна "
                   "транзакция. Чтобы не было горячей строки, счётчик не держим: храним одну строку на каждую "
                   "резервируемую единицу, как строку на место в продаже билетов.\n\n"
                   "Чтобы зарезервировать 3 толстовки, транзакция выбирает и блокирует 3 свободные строки, "
                   "удаляет их из пула и пишет одну строку-удержание. В MySQL 8 есть `SELECT ... FOR UPDATE "
                   "SKIP LOCKED`: если строку уже заблокировал кто-то другой, её пропускают и берут "
                   "следующую. Поэтому два покупателя блокируют разные строки и коммитят одновременно, без "
                   "ожидания."),
             points=[
                 ("Reserve, claim and the ledger change commit together or not at all, so the crash window "
                  "from Solution 2 is gone.",
                  "Резерв, списание и изменение ledger коммитятся вместе или не коммитятся вообще, поэтому "
                  "щель из решения 2 исчезает."),
                 ("It worked on Black Friday 2025, at a record peak of $5.1M of sales per minute.",
                  "Это сработало на Black Friday 2025 при рекордном пике $5,1 млн продаж в минуту."),
                 ("It became possible only when MySQL 8 added SKIP LOCKED. Recheck old \"it cannot be done\" "
                  "decisions.",
                  "Это стало возможно, только когда в MySQL 8 появился SKIP LOCKED. Пересматривайте старые "
                  "выводы вида \"так нельзя\"."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why a bounded pool, and what if it runs dry?",
                    "Зачем ограниченный пул и что делать, если он опустел?"),
             text=("A pool with one row per unit has a problem of its own. An item with huge stock would "
                   "produce hundreds of thousands of idle rows, and scans would slow down as the table grows. "
                   "With millions of items, one row per unit is impossible.\n\n"
                   "What Shopify did: cap the pool at 1,000 rows per item. A background replenishment process "
                   "tops it up when it gets low. The target size is roughly the ledger quantity minus the "
                   "active holds.\n\n"
                   "A rush can drain the pool before replenishment catches up. Then the reserve request refills "
                   "the pool inline and tries again. A lock makes sure only one transaction refills, so the "
                   "same capacity is not added twice. That request is slower, but the buyer is not rejected "
                   "while the ledger still has stock.",
                   "У пула с одной строкой на единицу есть своя проблема. Товар с огромным запасом дал бы "
                   "сотни тысяч неподвижных строк, а сканирование замедлялось бы по мере роста таблицы. При "
                   "миллионах товаров строка на единицу невозможна.\n\n"
                   "Что сделал Shopify: ограничил пул 1 000 строк на товар. Фоновый процесс пополнения "
                   "добавляет строки, когда их остаётся мало. Целевой размер - примерно количество в ledger "
                   "минус активные удержания.\n\n"
                   "Наплыв покупателей может вычерпать пул быстрее, чем пополнение успеет. Тогда сам запрос "
                   "резервирования пополняет пул на месте и пробует снова. Блокировка гарантирует, что "
                   "пополняет только одна транзакция, и та же ёмкость не добавится дважды. Этот запрос "
                   "медленнее, но покупателю не отказывают, пока в ledger есть товар."),
             points=[
                 ("Cost: replenishment is a new process to run, monitor and page on. Its typical failure is an "
                  "empty pool in the middle of a flash sale. Shopify traded a Redis cluster for this.",
                  "Цена: пополнение - это новый процесс, который нужно запускать, мониторить и по которому "
                  "нужны алерты. Его типичный сбой - пустой пул посреди flash sale. Shopify обменял Redis-"
                  "кластер на это."),
             ]),
        dict(title=("How do we make the locks behave?", "Как заставить блокировки вести себя хорошо?"),
             text=("The basic idea removed the hot row. Shopify then fixed three lock problems. All three are "
                   "what the company really did.\n\n"
                   "1) Primary key. InnoDB stores the table in primary-key order. If you search through a "
                   "secondary index and lock, MySQL locks both the index entry and the table row: two locks "
                   "per unit. Shopify put the query columns into the primary key: `(shop_id, "
                   "inventory_item_id, inventory_group_id, id)`. Now one lock per unit, half the lock traffic "
                   "on the hottest path.\n\n"
                   "2) Isolation level. The default `REPEATABLE READ` also locks the gaps between rows, so "
                   "nobody can insert into the range. If the pool is empty, the reserve query locks the gap "
                   "at the end of the index, which is exactly where replenishment inserts new rows. They "
                   "block or deadlock each other. Shopify switched these transactions to `READ COMMITTED`, "
                   "which does not take gap locks. It was the first time they used a non-default isolation "
                   "level anywhere.\n\n"
                   "3) Lock order. Different code paths touched the tables in different orders, so two "
                   "transactions could wait for each other (a deadlock). Now every path does the same thing "
                   "in the same order: first delete from `reservation_units`, then insert into "
                   "`reserved_quantities`.",
                   "Основная идея убрала горячую строку. Потом Shopify починил три проблемы с блокировками. "
                   "Все три - то, что компания сделала на самом деле.\n\n"
                   "1) Первичный ключ. InnoDB хранит таблицу в порядке первичного ключа. Если искать через "
                   "вторичный индекс и блокировать, MySQL блокирует и запись индекса, и строку таблицы: две "
                   "блокировки на единицу. Shopify включил колонки запроса в первичный ключ: `(shop_id, "
                   "inventory_item_id, inventory_group_id, id)`. Теперь одна блокировка на единицу, в два "
                   "раза меньше блокировок на самом горячем пути.\n\n"
                   "2) Уровень изоляции. Стандартный `REPEATABLE READ` блокирует ещё и промежутки между "
                   "строками, чтобы никто не вставил строку в диапазон. Если пул пуст, запрос резерва "
                   "блокирует промежуток в конце индекса, а именно туда пополнение вставляет новые строки. "
                   "Они блокируют друг друга или попадают в deadlock. Shopify перевёл эти транзакции на `READ "
                   "COMMITTED`, который не берёт блокировки промежутков. Это был первый случай использования "
                   "нестандартного уровня изоляции во всём их коде.\n\n"
                   "3) Порядок блокировок. Разные участки кода трогали таблицы в разном порядке, и две "
                   "транзакции могли ждать друг друга (deadlock). Теперь каждый путь делает одно и то же в "
                   "одном порядке: сначала удаление из `reservation_units`, потом вставка в "
                   "`reserved_quantities`."),
             points=[
             ]),
        dict(title=("What if the payment never finishes?", "Что если оплата так и не завершилась?"),
             text=("There are three endings: payment succeeds (claim), payment fails (an explicit release), or "
                   "nothing happens because the buyer closed the laptop. The third needs a design. The "
                   "Shopify post covers only the first, so what follows is generic good practice, not a "
                   "claim about Shopify.\n\n"
                   "The deadline must live in the data, because both the browser and the server that took "
                   "the request may be gone. In the Redis world this is awkward. A Redis TTL on the counter "
                   "would delete the whole counter, not one hold, and an expired key triggers no code to "
                   "give the unit back. You would need a sorted set of holds scored by deadline, plus "
                   "workers that pop what is overdue.\n\n"
                   "In MySQL it is simple. Each hold row has an `expires_at`. Replenishment counts only "
                   "active holds: `SUM(quantity) WHERE expires_at > NOW()`. The moment the deadline passes, "
                   "the hold stops counting, and the next refill restores the capacity on its own. Nothing "
                   "needs to fire.",
                   "Есть три финала: оплата прошла (claim), оплата не прошла (явный release) или ничего не "
                   "происходит, потому что покупатель закрыл ноутбук. Третий нужно продумать. Пост Shopify "
                   "описывает только первый, поэтому дальше - общая хорошая практика, а не утверждение о "
                   "Shopify.\n\n"
                   "Срок должен жить в данных, потому что и браузер, и сервер, принявший запрос, могут уже "
                   "исчезнуть. В мире Redis это неудобно. TTL на счётчике удалил бы весь счётчик, а не одно "
                   "удержание, а истёкший ключ не запускает код, который вернул бы единицу. Понадобился бы "
                   "sorted set удержаний с оценкой-дедлайном и воркеры, которые забирают просроченные.\n\n"
                   "В MySQL всё просто. У строки удержания есть `expires_at`. Пополнение считает только "
                   "активные удержания: `SUM(quantity) WHERE expires_at > NOW()`. Как только срок прошёл, "
                   "удержание перестаёт учитываться, и следующее пополнение само вернёт ёмкость. Ничего не "
                   "нужно запускать."),
             points=[
                 ("Still run a cleanup job that deletes dead holds. It is garbage collection, not "
                  "correctness: if it runs late, nothing breaks.",
                  "Всё равно запускайте задачу, которая удаляет мёртвые удержания. Это сборка мусора, а не "
                  "корректность: если она опоздает, ничего не сломается."),
             ]),
    ],
    hints=[
        ("Two buyers want the last unit. What exactly must be true for only one to win?",
         "Два покупателя хотят последнюю единицу. Что именно должно выполняться, чтобы выиграл только один?"),
        ("Redis counts correctly. So why would Shopify still want to leave it?",
         "Redis считает правильно. Почему тогда Shopify всё равно захотел от него уйти?"),
        ("How can many buyers update the stock of one product without all waiting for one row?",
         "Как многим покупателям менять остаток одного товара, не ожидая одну и ту же строку?"),
        ("If every unit is a row, what stops the table from growing without limit?",
         "Если каждая единица - строка, что мешает таблице расти без предела?"),
    ],
    rubric=[
        ("Junior: explains reserve, claim and release, and uses a conditional `UPDATE` to avoid overselling.",
         "Начинающий: объясняет reserve, claim и release и использует условный `UPDATE`, чтобы не допустить "
         "перепродажи."),
        ("Mid-level: spots the hot row, proposes Redis for holds, and explains the crash window between two "
         "databases.",
         "Middle: замечает горячую строку, предлагает Redis для удержаний и объясняет щель при сбое между двумя "
         "базами."),
        ("Senior: proposes one row per unit with `SKIP LOCKED` in the ledger's own database, a bounded pool "
         "and expiry through `expires_at`.",
         "Senior: предлагает строку на единицу с `SKIP LOCKED` в той же базе, что и ledger, ограниченный пул "
         "и истечение через `expires_at`."),
        ("Staff: knows the lock details (primary key, `READ COMMITTED`, lock order), names the empty pool as "
         "the new failure mode, and separates facts from guesses.",
         "Staff: знает детали блокировок (первичный ключ, `READ COMMITTED`, порядок), называет пустой пул "
         "новым режимом сбоя и отделяет факты от догадок."),
    ],
    pitfalls=[
        ("Thinking Redis was wrong at counting. It counted fine. It was wrong because it could not join the "
         "ledger's transaction.",
         "Думать, что Redis плохо считал. Он считал хорошо. Он не подошёл, потому что не мог участвовать в "
         "транзакции ledger."),
        ("Believing that reordering the two writes fixes the crash window. It only changes which failure you "
         "get.",
         "Верить, что перестановка двух записей закрывает щель при сбое. Она лишь меняет, какой именно сбой "
         "получится."),
        ("Forgetting the expiry filter in queries, so an expired hold still looks reserved.",
         "Забыть фильтр по сроку в запросах, из-за чего истёкшее удержание выглядит как активное."),
    ],
    followups=[
        ("How would you reserve an order bigger than the 1,000-row pool?",
         "Как бы вы резервировали заказ больше, чем пул из 1 000 строк?"),
        ("How would you shard this across many MySQL servers, and what would you shard by?",
         "Как бы вы шардировали это на много серверов MySQL и по какому ключу?"),
    ],
    figures=[
        dict(svg=arch({"a": (0, 0.8, "Checkout\nservice"), "r": (1.8, 0, "Redis\n(holds)", "cache"),
                       "m": (1.8, 1.6, "MySQL\n(ledger)", "db"), "x": (3.6, 0.8, "Crash between\n1 and 2:\nthey disagree", "ext")},
                      [("a", "m", "1. deduct units"), ("a", "r", "2. clear hold")], bw=108, bh=52),
             caption=("Two writes in two databases cannot commit together. A crash between step 1 and step 2 "
                      "leaves them disagreeing.",
                      "Две записи в двух базах нельзя закоммитить вместе. Сбой между шагом 1 и шагом 2 "
                      "оставляет базы в разногласии."),
             after=2),
        dict(svg=_pool_fig(),
             caption=("Left: every buyer needs the same lock, so they queue. Right: each buyer locks different "
                      "unit rows and all run in parallel.",
                      "Слева: всем нужна одна и та же блокировка, поэтому они стоят в очереди. Справа: каждый "
                      "покупатель блокирует свои строки, и все работают параллельно."),
             after=3),
        dict(svg=sequence(["Buyer", "Checkout app", "MySQL"],
                          [(0, 1, "pay: reserve 3 hoodies"), (1, 2, "SELECT 3 rows SKIP LOCKED"),
                           (2, 1, "3 free rows, locked", "dash"), (1, 2, "delete rows, add hold, COMMIT"), (1, 0, "reserved for 10 min", "dash")], cw=170),
             caption=("One reserve is one short transaction. If the pool has fewer rows than asked, the app "
                      "refills it under a lock and retries.",
                      "Один резерв - это одна короткая транзакция. Если в пуле строк меньше, чем нужно, "
                      "приложение пополняет его под блокировкой и повторяет."),
             after="d1"),
        dict(svg=table([["hold", "qty", "expires_at", "counts?"], ["h1", "2", "10:12", "yes"],
                        ["h2", "1", "10:04", "no"], ["h3", "3", "10:15", "yes"]],
                       marks={(2, 0): "g", (2, 1): "g", (2, 2): "g", (2, 3): "g"}, cw=110, ch=30),
             caption=("Expiry by data. It is 10:07 now. h2 is past its deadline, so only h1 and h3 count: "
                      "5 units held. With 20 in the ledger, the pool should hold 15.",
                      "Истечение через данные. Сейчас 10:07. Срок h2 прошёл, поэтому считаются только h1 и "
                      "h3: удержано 5 единиц. При 20 в ledger в пуле должно быть 15."),
             after="d3"),
    ],
)
