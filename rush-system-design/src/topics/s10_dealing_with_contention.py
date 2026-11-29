"""System-design rush 10: Dealing with Contention (Patterns). Source: devplus 23-patterns/01-dealing-with-contention."""
from figs import *
from sdfigs import *


def gtable(rows, widths, size=11.5, header=True, first_bold=False, pad=9, left=()):
    """Text table. rows: list of lists of str ("\\n" = new line). First row grey/bold when header."""
    lh = size + 3
    hs = [max(len(str(c).split("\n")) for c in r) * lh + pad for r in rows]
    out, y = [], 2
    for ri, r in enumerate(rows):
        x = 2
        for ci, c in enumerate(r):
            h0 = header and ri == 0
            fill = "g" if h0 or (first_bold and ci == 0) else "w"
            out.append(rect(x, y, widths[ci], hs[ri], fill))
            ls = str(c).split("\n")
            y0 = y + hs[ri] / 2 - (len(ls) - 1) * lh / 2
            for k, s in enumerate(ls):
                if ci in left and not h0:
                    out.append(text(x + 8, y0 + k * lh, s, size, anchor="start"))
                else:
                    out.append(text(x + widths[ci] / 2, y0 + k * lh, s, size, bold=h0 or (first_bold and ci == 0)))
            x += widths[ci]
        y += hs[ri]
    return svg(sum(widths) + 4, y + 2, *out)


TOPIC = dict(
    level="Medium",
    group="Patterns",
    topics=["Race conditions", "Locks", "Optimistic concurrency", "Isolation levels", "Distributed locks"],
    title=("Dealing with Contention", "Борьба за общий ресурс (конкуренция)"),
    statement=(
        "Tickets for a big concert go on sale at 10:00. There are 50,000 numbered seats. In the first minute about "
        "100,000 buy requests arrive, and thousands of people go for the same popular seats at the same moment. "
        "A seat may be sold to one person only.\n\n"
        "Also, after a buyer picks a seat, they need up to 10 minutes to type their card details, and the seat must "
        "not disappear in the meantime.\n\n"
        "Design how the system makes sure that two buyers never get the same seat. Start from the simplest correct "
        "approach and add more only when it is needed.",
        "Билеты на большой концерт поступают в продажу в 10:00. Всего 50 000 нумерованных мест. В первую минуту "
        "приходит около 100 000 запросов на покупку, и тысячи людей одновременно рвутся к одним и тем же "
        "популярным местам. Место можно продать только одному человеку.\n\n"
        "Кроме того, после выбора места покупателю нужно до 10 минут, чтобы ввести данные карты, и всё это время "
        "место не должно исчезнуть.\n\n"
        "Спроектируйте, как система гарантирует, что два покупателя никогда не получат одно место. Начните с "
        "самого простого корректного подхода и добавляйте новое, только когда это нужно.",
    ),
    examples="""\
Scale / Масштаб:
  50,000 seats / 50 000 мест
  100,000 buy requests in the first minute (~1,700/s) / 100 000 запросов за первую минуту (~1 700/с)
  hold a chosen seat for up to 10 minutes / держать выбранное место до 10 минут
  one seat -> one buyer, never twice / одно место -> один покупатель, никогда дважды""",
    clarify=[
        ("Are seats numbered? Yes. A buyer can also pick a group of up to 4 seats side by side.",
         "Места нумерованные? Да. Покупатель может выбрать и группу до 4 мест подряд."),
        ("How strict must we be? Totally strict: a double sale is not acceptable, a refund after the fact is not "
         "a solution.",
         "Насколько строго? Абсолютно строго: двойная продажа недопустима, возврат денег постфактум - не "
         "решение."),
        ("One database or many? One main SQL database (PostgreSQL) owns the seats. 50,000 rows fit in it easily.",
         "Одна база или много? Места хранит одна основная SQL-база (PostgreSQL). 50 000 строк в неё "
         "легко помещаются."),
        ("What if the buyer does not pay? After 10 minutes the seat goes back on sale.",
         "Что если покупатель не заплатил? Через 10 минут место снова поступает в продажу."),
    ],
    requirements=dict(
        functional=[
            ("Pick one or several seats and hold them for 10 minutes.",
             "Выбрать одно или несколько мест и удержать их на 10 минут."),
            ("Pay for the held seats and get the tickets.",
             "Оплатить удержанные места и получить билеты."),
            ("Release the seats if the buyer leaves or the time runs out.",
             "Освободить места, если покупатель ушёл или время вышло."),
        ],
        nonfunctional=[
            ("A seat is never sold twice.", "Место никогда не продаётся дважды."),
            ("A hold expires by itself after 10 minutes, even if a server crashes.",
             "Удержание само истекает через 10 минут, даже если сервер упал."),
            ("About 1,700 buy attempts per second at the start of the sale.",
             "Около 1 700 попыток покупки в секунду в начале продажи."),
            ("No deadlocks and no lost updates.", "Нет взаимных блокировок и потерянных обновлений."),
        ],
        estimates=[
            ("Size: 50,000 rows x about 100 bytes = 5 MB. It is tiny, so the problem is not data volume. The "
             "problem is that many people write to the same rows at once.",
             "Размер: 50 000 строк x около 100 байт = 5 МБ. Это крошечный объём, значит, проблема не в объёме "
             "данных. Проблема в том, что многие пишут в одни и те же строки одновременно."),
            ("Rate: 100,000 requests in 60 seconds is about 1,700 per second. One database primary takes 10-20k "
             "writes per second, so one database is enough.",
             "Нагрузка: 100 000 запросов за 60 секунд - около 1 700 в секунду. Один основной сервер базы "
             "принимает 10-20 тыс. записей в секунду, так что одной базы достаточно."),
            ("Holds: at most 50,000 seats can be held at once, which is another 5 MB. Small enough for the "
             "database or for Redis.",
             "Удержания: одновременно можно удерживать не больше 50 000 мест, это ещё 5 МБ. Достаточно мало и для "
             "базы, и для Redis."),
        ],
    ),
    api=dict(
        text=("Three calls. Holding and buying can answer 409 Conflict: someone else was faster.",
              "Три запроса. Удержание и покупка могут ответить 409 Conflict: кто-то оказался быстрее."),
        code="""\
POST   /seats/{seat_id}/hold   -> 200 { "hold_until": "10:10:00" } | 409 Conflict
DELETE /seats/{seat_id}/hold   -> 204 (buyer gives up)
POST   /orders
       Idempotency-Key: 5b1e-77d0
       { "seat_ids": ["A15"], "payment_token": "tok_123" }
                               -> 201 Created | 409 (hold expired or seat taken)""",
    ),
    data_model=dict(
        text=("One row per seat. The columns `status`, `reserved_by`, `reserved_until` and `version` are all the "
              "coordination we need. Every change is a conditional UPDATE: it only applies if the row is still in "
              "the state we expect.",
              "Одна строка на место. Колонок `status`, `reserved_by`, `reserved_until` и `version` достаточно для "
              "всей координации. Каждое изменение - условный UPDATE: он применяется, только если строка всё ещё "
              "в ожидаемом состоянии."),
        code="""\
seats
  seat_id          PRIMARY KEY      -- 'weeknd:A15'
  status           'available' | 'sold'
  user_id          -- buyer, once sold
  reserved_by      -- who holds the seat now
  reserved_until   -- the hold ends at this time
  version          -- +1 on every update

-- hold (1 row changed = we got it, 0 rows = someone else has it)
UPDATE seats SET reserved_by = :me, reserved_until = now() + interval '10 min'
 WHERE seat_id = :id AND status = 'available'
   AND (reserved_until IS NULL OR reserved_until < now());

-- buy (only if the hold is still ours)
UPDATE seats SET status = 'sold', user_id = :me
 WHERE seat_id = :id AND reserved_by = :me AND reserved_until > now();""",
    ),
    solutions=[
        dict(name=("Weak: read, check in the app, then write", "Слабо: прочитать, проверить в коде, потом записать"),
             text=("The obvious code: `SELECT` the seat, check in the app that `status = 'available'`, then "
                   "`UPDATE` it to sold. For one buyer, it is correct.\n\n"
                   "For two buyers it is not. Alice and Bob read the seat in the same instant, and both see "
                   "\"available\". Both pass the check, both write \"sold\", and the second write silently "
                   "overwrites the first. This is a lost update: a read-modify-write cycle that is not atomic. "
                   "Between the read and the write the world can change.",
                   "Очевидный код: сделать `SELECT` места, проверить в приложении, что `status = 'available'`, и "
                   "потом `UPDATE` на sold. Для одного покупателя это верно.\n\n"
                   "Для двух - нет. Алиса и Боб читают место в один и тот же момент, и оба видят \"свободно\". "
                   "Оба проходят проверку, оба пишут \"продано\", и вторая запись молча затирает первую. Это "
                   "потерянное обновление: цикл чтение-изменение-запись неатомарен. Между чтением и записью мир "
                   "может измениться."),
             points=[
                 ("Both buyers get a confirmation for A15, both cards are charged. One of them is turned away at "
                  "the door.",
                  "Оба покупателя получают подтверждение на A15, обе карты списаны. Одного не пустят на входе."),
                 ("The window is tiny, but with 1,700 attempts per second on a few hot seats, it is hit all the "
                  "time.",
                  "Окно крошечное, но при 1 700 попытках в секунду на несколько горячих мест в него попадают "
                  "постоянно."),
             ]),
        dict(name=("Good: one atomic conditional write per seat", "Хорошо: одна атомарная условная запись на место"),
             text=("Move the check into the write: `UPDATE seats SET status = 'sold', user_id = :me WHERE "
                   "seat_id = 'A15' AND status = 'available'`. The database lets only one update change a row at a "
                   "time. The second one waits, re-checks the condition, sees \"sold\" and changes 0 rows.\n\n"
                   "The application reads the number of changed rows: 1 means we won, 0 means someone else did. "
                   "Wrap the update and the `INSERT` of the ticket in one transaction, and insert only if the "
                   "update changed a row.",
                   "Перенесём проверку в запись: `UPDATE seats SET status = 'sold', user_id = :me WHERE "
                   "seat_id = 'A15' AND status = 'available'`. База позволяет менять строку только одному "
                   "обновлению за раз. Второе ждёт, заново проверяет условие, видит \"продано\" и меняет 0 строк.\n\n"
                   "Приложение смотрит число изменённых строк: 1 - мы выиграли, 0 - кто-то опередил. Оберните "
                   "обновление и `INSERT` билета в одну транзакцию и вставляйте, только если обновление изменило "
                   "строку."),
             points=[
                 ("Careful: an UPDATE that matches 0 rows is not an error. If you run the INSERT anyway, you get "
                  "a ticket for a seat nobody owns.",
                  "Осторожно: UPDATE, не нашедший строк, - не ошибка. Если всё равно выполнить INSERT, получится "
                  "билет на место, которым никто не владеет."),
                 ("Guard the thing people fight over. A counter `available_seats > 0` protects the count, not "
                  "seat A15. Give every seat its own row and put the guard on that row.",
                  "Защищайте то, за что идёт борьба. Счётчик `available_seats > 0` защищает число, а не место "
                  "A15. Дайте каждому месту свою строку и ставьте условие на неё."),
                 ("Still open: a group of 4 seats (the choice is made in app code), and the 10-minute hold.",
                  "Остаётся открытым: группа из 4 мест (выбор делается в коде приложения) и удержание на "
                  "10 минут."),
             ]),
        dict(name=("Strong: a hold with an expiry, then a conditional buy",
                   "Сильно: удержание со сроком, потом условная покупка"),
             text=("Split the purchase into two conditional writes. Step 1, hold: set `reserved_by = me` and "
                   "`reserved_until = now + 10 min`, but only if the seat is available and has no live hold. Step 2, "
                   "buy: after payment, set `status = 'sold'`, but only if `reserved_by = me` and the hold has not "
                   "expired.\n\n"
                   "Because the expiry time is part of the WHERE clause, a lapsed hold counts as free right away. No "
                   "cleanup job is needed for correctness, and a crashed server cannot lock a seat forever. The hold "
                   "also helps the buyer: nobody types a card number only to be told the seat is gone.\n\n"
                   "For a group of seats, lock the candidates with `SELECT ... FOR UPDATE` in sorted order, "
                   "choose a block in the app, and then hold them all in one transaction.",
                   "Разбиваем покупку на две условные записи. Шаг 1, удержание: ставим `reserved_by = я` и "
                   "`reserved_until = сейчас + 10 мин`, но только если место свободно и живого удержания нет. "
                   "Шаг 2, покупка: после оплаты ставим `status = 'sold'`, но только если `reserved_by = я` и "
                   "удержание не истекло.\n\n"
                   "Поскольку время окончания входит в WHERE, просроченное удержание сразу считается свободным. "
                   "Для корректности не нужна фоновая чистка, а упавший сервер не может заблокировать место "
                   "навсегда. Удержание ещё и помогает покупателю: никто не вводит номер карты, чтобы узнать, "
                   "что место уже ушло.\n\n"
                   "Для группы мест блокируйте кандидатов через `SELECT ... FOR UPDATE` в отсортированном порядке, "
                   "выберите блок в приложении и удержите все в одной транзакции."),
             points=[
                 ("Everything stays in one database: one source of truth, no new component, and the same "
                  "consistency as the rest of the data.",
                  "Всё остаётся в одной базе: один источник правды, нет нового компонента и та же согласованность, "
                  "что у остальных данных."),
                 ("If hold traffic grows too big for the database, move only the hold into Redis and keep the "
                  "final `sold` write in the database.",
                  "Если трафик удержаний станет слишком большим для базы, вынесите в Redis только удержание, а "
                  "финальную запись `sold` оставьте в базе."),
             ]),
    ],
    deep_dives=[
        dict(title=("Pessimistic or optimistic locking?", "Пессимистичная или оптимистичная блокировка?"),
             text=("Some decisions cannot fit in one WHERE clause. To find 4 seats side by side, the app reads "
                   "the seat map, decides, and only then writes. Another transaction can change those seats between "
                   "the read and the write. There are two ways to close the gap.\n\n"
                   "Pessimistic locking assumes conflicts will happen and blocks them in advance. "
                   "`SELECT ... FOR UPDATE` locks the rows it returns, so a second buyer waits until you commit. "
                   "It is simple and predictable under high contention. Costs: every transaction pays for the lock "
                   "even without conflict; locking too many rows or holding them too long makes everyone queue; "
                   "and two transactions that lock the same rows in opposite orders deadlock, each waiting for "
                   "the other. Fix: always lock in one fixed order (sorted by seat id), and be ready to catch the "
                   "database's deadlock error and retry.\n\n"
                   "Optimistic concurrency assumes conflicts are rare and detects them at write time. Read the row "
                   "with its `version`, and write with `WHERE version = 42` and `version = version + 1`. If "
                   "someone changed it first, 0 rows match, and you re-read and retry. No locks, so it is fast "
                   "when collisions are rare. When many buyers fight over the same seat, retries pile up and "
                   "pessimistic locking is better.\n\n"
                   "Use a dedicated version column. If you reuse a business value (like a count), it can go "
                   "100 -> 99 -> 100, the check passes, and an update is silently lost. This is the ABA problem.",
                   "Некоторые решения не умещаются в одно условие WHERE. Чтобы найти 4 места подряд, приложение "
                   "читает карту мест, решает и только потом пишет. Другая транзакция может изменить эти места "
                   "между чтением и записью. Закрыть этот промежуток можно двумя способами.\n\n"
                   "Пессимистичная блокировка исходит из того, что конфликты будут, и блокирует их заранее. "
                   "`SELECT ... FOR UPDATE` блокирует возвращённые строки, поэтому второй покупатель ждёт, пока вы "
                   "не завершите транзакцию. Это просто и предсказуемо при высокой конкуренции. Цена: каждая "
                   "транзакция платит за блокировку даже без конфликта; блокировка слишком многих строк или "
                   "слишком надолго выстраивает всех в очередь; а две транзакции, блокирующие одни и те же "
                   "строки в разном порядке, попадают в deadlock и ждут друг друга. Решение: всегда блокировать в "
                   "одном порядке (по возрастанию id места) и быть готовым поймать ошибку deadlock от базы и "
                   "повторить.\n\n"
                   "Оптимистичный контроль исходит из того, что конфликты редки, и обнаруживает их при записи. "
                   "Прочитайте строку вместе с `version`, а пишите с `WHERE version = 42` и `version = version + 1`. "
                   "Если кто-то изменил её раньше, не найдётся ни одной строки, и вы перечитываете и повторяете. "
                   "Блокировок нет, поэтому это быстро, пока столкновения редки. Когда многие дерутся за одно "
                   "место, повторы копятся, и пессимистичная блокировка лучше.\n\n"
                   "Берите отдельную колонку версии. Если использовать бизнес-значение (например, счётчик), он "
                   "может пройти 100 -> 99 -> 100, проверка пройдёт, и обновление молча потеряется. Это проблема "
                   "ABA."),
             points=[
                 ("Before locking, ask: can a conditional UPDATE do it? It needs no lock and is the simplest "
                  "tool.",
                  "Прежде чем блокировать, спросите: справится ли условный UPDATE? Ему не нужна блокировка, и "
                  "это самый простой инструмент."),
                 ("If everyone wants the one same row, sharding and replicas do not help. Serialize through a "
                  "queue, or change the problem (for example 10 identical items, 10 separate rows).",
                  "Если все хотят одну и ту же строку, не помогут ни шардирование, ни реплики. Выстройте очередь "
                  "или измените задачу (например, 10 одинаковых лотов - 10 отдельных строк)."),
             ]),
        dict(title=("Write skew and isolation levels", "Write skew и уровни изоляции"),
             text=("Add a rule: one customer may hold at most 4 seats. Alice opens two browser tabs. She holds 3 "
                   "seats. Tab 1 checks \"I hold 3, limit is 4, fine\" and holds seat X. At the same moment tab 2 "
                   "checks the same count, also sees 3, and holds seat Y. Now she holds 5.\n\n"
                   "Notice what is special. The two transactions wrote different rows (X and Y). There is no "
                   "shared row to lock, to version or to guard with a WHERE. The conflict is in what they read to "
                   "decide. This is write skew.\n\n"
                   "Isolation levels control how much one transaction sees of another. The standard ones are READ "
                   "UNCOMMITTED, READ COMMITTED (the PostgreSQL default), REPEATABLE READ (the MySQL default) and "
                   "SERIALIZABLE. Only SERIALIZABLE catches write skew: the database tracks the reads and "
                   "stops one of the two transactions with an error, and the app retries. It is the most expensive "
                   "level (tracking plus aborted work), so do not use it on the hot path.\n\n"
                   "A cheaper way: make the conflict visible on one row. Keep `seats_held` on the customer row and "
                   "update it conditionally (`WHERE seats_held < 4`), or lock that customer row before checking. "
                   "The rule that crossed many rows now lives on one row.",
                   "Добавим правило: один покупатель может удерживать не больше 4 мест. Алиса открывает две "
                   "вкладки браузера. У неё удержано 3 места. Вкладка 1 проверяет \"у меня 3, лимит 4, можно\" и "
                   "удерживает место X. В тот же момент вкладка 2 проверяет тот же счётчик, тоже видит 3 и "
                   "удерживает место Y. Теперь у неё 5.\n\n"
                   "Обратите внимание на особенность. Две транзакции писали разные строки (X и Y). Нет общей "
                   "строки, которую можно заблокировать, снабдить версией или защитить условием WHERE. Конфликт "
                   "в том, что они прочитали для решения. Это write skew.\n\n"
                   "Уровни изоляции определяют, сколько одна транзакция видит от другой. Стандартные: READ "
                   "UNCOMMITTED, READ COMMITTED (по умолчанию в PostgreSQL), REPEATABLE READ (по умолчанию в "
                   "MySQL) и SERIALIZABLE. Только SERIALIZABLE ловит write skew: база отслеживает чтения и "
                   "останавливает одну из двух транзакций с ошибкой, а приложение повторяет. Это самый дорогой "
                   "уровень (отслеживание плюс отменённая работа), поэтому на горячем пути его не берут.\n\n"
                   "Дешёвый способ: сделать конфликт видимым на одной строке. Храните `seats_held` в строке "
                   "покупателя и обновляйте его условно (`WHERE seats_held < 4`) или блокируйте эту строку перед "
                   "проверкой. Правило, которое касалось многих строк, теперь живёт на одной."),
             points=[
                 ("The weaker levels (including REPEATABLE READ) do not stop write skew.",
                  "Слабые уровни (включая REPEATABLE READ) write skew не останавливают."),
             ]),
        dict(title=("Holds that outlive a transaction: leases and distributed locks",
                    "Удержания дольше транзакции: аренда и распределённые блокировки"),
             text=("A database lock lives only inside a transaction. A `FOR UPDATE` lock held for 10 minutes would "
                   "pin a connection and stall everyone who needs the row. So the 10-minute hold must be a lease: "
                   "a claim with an expiry time. That is what a distributed lock is. There are three places to "
                   "keep it.\n\n"
                   "Database columns (`reserved_by`, `reserved_until`): no new infrastructure, the same "
                   "consistency as your data, and expiry sits inside the WHERE clause. Redis with a TTL: `SET "
                   "seat:A15 me NX EX 600` creates the key only if it does not exist (`NX`) and deletes it after "
                   "600 seconds by itself. It is fast. Keep the `NX`, otherwise a second buyer overwrites the "
                   "first. ZooKeeper or etcd: purpose-built, they stay correct during network splits and leader "
                   "failures, but you must run a separate cluster.\n\n"
                   "One trap: a lease can expire while the work is still going (a slow payment). Then someone "
                   "else holds the seat. So the final `sold` write is always a conditional write in the "
                   "database that checks the hold is still ours. The lock improves the experience, the database "
                   "write guarantees correctness.",
                   "Блокировка базы живёт только внутри транзакции. Блокировка `FOR UPDATE`, удерживаемая 10 минут, "
                   "заняла бы соединение и застопорила всех, кому нужна эта строка. Поэтому 10-минутное удержание "
                   "должно быть арендой: заявкой со сроком действия. Это и есть распределённая блокировка. "
                   "Хранить её можно в трёх местах.\n\n"
                   "Колонки в базе (`reserved_by`, `reserved_until`): нет новой инфраструктуры, та же "
                   "согласованность, что у данных, а срок действия лежит в условии WHERE. Redis с TTL: `SET "
                   "seat:A15 me NX EX 600` создаёт ключ, только если его нет (`NX`), и сам удаляет его через 600 "
                   "секунд. Это быстро. Оставляйте `NX`, иначе второй покупатель перезапишет первого. ZooKeeper "
                   "или etcd: специализированные системы остаются корректными при разрывах сети и отказах "
                   "лидера, но нужно держать отдельный кластер.\n\n"
                   "Одна ловушка: аренда может истечь, пока работа ещё идёт (медленный платёж). Тогда место "
                   "держит уже кто-то другой. Поэтому финальная запись `sold` - всегда условная запись в базе, "
                   "которая проверяет, что удержание всё ещё наше. Блокировка улучшает опыт пользователя, а "
                   "запись в базе гарантирует корректность."),
             points=[
                 ("Do not add Redis or ZooKeeper if two columns in your database do the job. Each new component "
                  "adds new ways to fail.",
                  "Не добавляйте Redis или ZooKeeper, если задачу решают две колонки в вашей базе. Каждый новый "
                  "компонент добавляет способы сломаться."),
             ]),
    ],
    hints=[
        ("Alice and Bob both press \"Buy\" on the last seat at the same instant. Walk through the SELECT and the "
         "UPDATE for each of them. What does each one see?",
         "Алиса и Боб одновременно жмут \"Купить\" на последнее место. Пройдите по SELECT и UPDATE для каждого. "
         "Что видит каждый?"),
        ("Can you fold the check into the UPDATE itself? What tells you who won?",
         "Можно ли свернуть проверку в сам UPDATE? Что подскажет, кто выиграл?"),
        ("A buyer needs 10 minutes to pay. Why not hold a database lock for that time?",
         "Покупателю нужно 10 минут на оплату. Почему бы не держать блокировку базы всё это время?"),
        ("Two tabs each add one seat, and the limit is 4 seats. Which tool catches this when no single row "
         "collides?",
         "Две вкладки добавляют по одному месту, а лимит - 4 места. Какой инструмент поймает это, когда ни одна "
         "строка не конфликтует?"),
    ],
    rubric=[
        ("Junior: spots the race condition and says that two buyers can both read \"available\".",
         "Начинающий: замечает гонку и говорит, что два покупателя могут оба прочитать \"свободно\"."),
        ("Mid-level: uses a conditional UPDATE and checks the changed-row count, puts it in a transaction, guards "
         "the seat row and not a counter.",
         "Middle: применяет условный UPDATE и проверяет число изменённых строк, использует транзакцию, защищает "
         "строку места, а не счётчик."),
        ("Senior: compares pessimistic and optimistic locking with contention levels, orders locks to avoid "
         "deadlocks, designs the hold with an expiry in the WHERE clause.",
         "Senior: сравнивает пессимистичную и оптимистичную блокировку по уровню конкуренции, упорядочивает "
         "блокировки против deadlock, проектирует удержание со сроком в условии WHERE."),
        ("Staff: explains write skew and isolation levels, knows when a Redis or ZooKeeper lease is justified, "
         "and always keeps the final check in the source of truth.",
         "Staff: объясняет write skew и уровни изоляции, знает, когда оправдана аренда в Redis или ZooKeeper, и "
         "всегда оставляет финальную проверку в источнике правды."),
    ],
    pitfalls=[
        ("Check-then-write in application code, with no atomic condition.",
         "Проверка, а потом запись в коде приложения, без атомарного условия."),
        ("Ignoring a 0-rows result and inserting the ticket anyway.",
         "Игнорировать результат \"0 строк\" и всё равно вставлять билет."),
        ("Guarding a counter instead of the seat, so two buyers get different seats from the same count.",
         "Защищать счётчик вместо места, из-за чего два покупателя получают разные места по одному счётчику."),
        ("Jumping to Redis or ZooKeeper locks when a transaction or a version column would do.",
         "Бросаться на блокировки в Redis или ZooKeeper, когда хватило бы транзакции или колонки версии."),
    ],
    followups=[
        ("Everyone wants the very same seat (one hot row). What can you do besides adding hardware?",
         "Все хотят ровно одно и то же место (одна горячая строка). Что можно сделать, кроме добавления железа?"),
        ("How would a virtual waiting room smooth the first minute of the sale?",
         "Как виртуальная очередь ожидания сгладит первую минуту продажи?"),
        ("The payment service is a separate system. How do you keep the seat and the payment consistent?",
         "Платёжный сервис - отдельная система. Как сохранить согласованность места и платежа?"),
    ],
    figures=[
        dict(svg=sequence(["Alice", "Database", "Bob"],
                          [(0, 1, "1. read seat A15"), (1, 0, "available", "dash"), (2, 1, "2. read seat A15"),
                           (1, 2, "available", "dash"), (0, 1, "3. write: sold to Alice"),
                           (2, 1, "4. write: sold to Bob"), (1, 1, "A15 sold twice!")], cw=180, rowh=28),
             caption=("The lost update. Both buyers read before either writes, so both pass the check and the "
                      "second write overwrites the first.",
                      "Потерянное обновление. Оба покупателя читают раньше, чем кто-то пишет, поэтому оба проходят "
                      "проверку, и вторая запись затирает первую."),
             after=1),
        dict(svg=gtable([["Seat", "Before", "Alice's UPDATE", "Bob's UPDATE"],
                         ["A14", "sold", "-", "-"],
                         ["A15", "available", "1 row changed: she wins", "0 rows: he loses"],
                         ["A16", "available", "-", "-"]],
                        [70, 110, 190, 180], first_bold=True,
                        ),
             caption=("With `WHERE status = 'available'` the database makes the updates take turns. Alice's update "
                      "changes the row, Bob's finds it already sold and changes 0 rows.",
                      "С `WHERE status = 'available'` база заставляет обновления идти по очереди. Обновление Алисы "
                      "меняет строку, а Боб находит её уже проданной и меняет 0 строк."),
             after=2),
        dict(svg=gtable([["Situation", "Tool"],
                         ["The check is a condition on the row you write\n(a counter, a status)", "conditional UPDATE (WHERE ...)"],
                         ["Read, decide in app code, then write", "pessimistic lock\n(SELECT ... FOR UPDATE)"],
                         ["The same, but collisions are rare", "optimistic check\n(WHERE version = 42)"],
                         ["A rule spans rows that never collide\n(write skew)", "SERIALIZABLE, or move the rule\nonto one row"],
                         ["Exclusive access must outlive a transaction", "a hold with expiry\n(DB columns, Redis, ZooKeeper)"]],
                        [320, 230], left=(0,)),
             caption=("Which tool for which situation. Go down the list and take the first one that fits.",
                      "Какой инструмент для какой ситуации. Идите по списку и берите первый подходящий."),
             after="d1"),
        dict(svg=sequence(["Tab 1", "Database", "Tab 2"],
                          [(0, 1, "count my seats"), (1, 0, "3", "dash"), (2, 1, "count my seats"),
                           (1, 2, "3", "dash"), (0, 1, "3 < 4: hold seat X"), (2, 1, "3 < 4: hold seat Y"),
                           (1, 1, "5 seats held, limit 4")], cw=180, rowh=28),
             caption=("Write skew. The tabs write different rows (X and Y), so no row-level guard fires, but the "
                      "rule \"at most 4\" is broken.",
                      "Write skew. Вкладки пишут разные строки (X и Y), поэтому ни одна защита на уровне строки не "
                      "срабатывает, но правило \"не больше 4\" нарушено."),
             after="d2"),
        dict(svg=sequence(["Buyer", "API", "Redis", "Database"],
                          [(0, 1, "pick A15"), (1, 2, "SET seat:A15 NX EX 600"), (2, 1, "OK (hold for 10 min)", "dash"),
                           (1, 0, "go and pay", "dash"), (0, 1, "pay"),
                           (1, 3, "UPDATE ... sold WHERE hold is mine"), (3, 1, "1 row changed", "dash"),
                           (1, 2, "DEL seat:A15"), (1, 0, "ticket", "dash")], cw=140, rowh=28),
             caption=("A seat hold with a TTL in Redis. The final write goes to the database and checks again that "
                      "the hold is ours, in case the TTL ran out during payment.",
                      "Удержание места с TTL в Redis. Финальная запись идёт в базу и ещё раз проверяет, что "
                      "удержание наше, на случай если TTL истёк во время оплаты."),
             after="d3"),
    ],
)
