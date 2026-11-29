"""Key technologies: Temporal (durable workflows), framed as a multi-day order process that must survive crashes."""
from figs import *
from sdfigs import *


def _timeline():
    """One order over time: a worker is busy only at the start and at the end."""
    out = [rect(2, 30, 100, 54, "g"), rect(102, 30, 290, 54, "w", dash=True), rect(392, 30, 100, 54, "g")]
    out += [text(52, 57, "worker runs", 11), text(52, 71, "charge, reserve, ship", 10)]
    out += [text(247, 50, "waiting up to 14 days", 12, bold=True),
            text(247, 68, "only a timer row in the database, no worker", 11)]
    out += [text(442, 57, "worker runs", 11), text(442, 71, "review email", 10)]
    out += [line(392, 112, 392, 88, arrow=True), text(392, 124, "Signal: package delivered", 11),
            text(2, 14, "Day 0", 11, anchor="start"), text(492, 14, "Day 5 or later", 11, anchor="end")]
    return svg(500, 138, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Temporal", "Durable execution", "Workflows", "Retries", "Sagas"],
    title=("Temporal (Durable Workflows)", "Temporal (надёжные workflow)"),
    statement=(
        "You build the backend of an online shop. When a customer places an order you must: 1) charge the card, "
        "2) reserve the item in the warehouse, 3) ask a carrier to ship it, 4) wait until the package is delivered "
        "(2 to 14 days), 5) send a review email.\n\n"
        "Servers crash, deploys restart processes, and the payment API times out. The process must never charge "
        "twice, never forget an order, and may wait for days. Design it. When do you reach for Temporal, and when "
        "is a plain queue enough?",
        "Вы делаете бэкенд интернет-магазина. Когда клиент оформляет заказ, нужно: 1) списать деньги с карты, "
        "2) зарезервировать товар на складе, 3) попросить перевозчика доставить, 4) дождаться доставки посылки "
        "(от 2 до 14 дней), 5) отправить письмо с просьбой об отзыве.\n\n"
        "Серверы падают, деплои перезапускают процессы, а платёжный API отвечает по таймауту. Процесс не должен "
        "списать деньги дважды, не должен потерять заказ и может ждать днями. Спроектируйте его. Когда вы берёте "
        "Temporal, а когда хватит обычной очереди?",
    ),
    examples="""\
Scale / Масштаб:
  100K orders per day, ~1M orders open at any moment / 100 тыс. заказов в день, ~1 млн открытых заказов
  5 steps per order, wait 2-14 days for delivery / 5 шагов на заказ, ожидание доставки 2-14 дней
  payment API: sometimes slow or down / платёжный API: иногда медленный или недоступен""",
    clarify=[
        ("What can fail? Our servers (crash, deploy), the payment API (timeout) and the carrier (down for an "
         "hour). Each failure must be retried safely.",
         "Что может ломаться? Наши серверы (сбой, деплой), платёжный API (таймаут) и перевозчик (недоступен "
         "час). Каждый сбой нужно безопасно повторять."),
        ("How does the system learn about delivery? The carrier sends us a webhook (an HTTP call) when the "
         "package arrives. It can be 2 days or 14.",
         "Как система узнаёт о доставке? Перевозчик присылает webhook (HTTP-вызов), когда посылка приехала. Это "
         "может быть через 2 дня или через 14."),
        ("Can the customer cancel? Yes, until shipping. Then we must refund the card and release the item.",
         "Может ли клиент отменить заказ? Да, до отправки. Тогда нужно вернуть деньги и освободить товар."),
    ],
    requirements=dict(
        functional=[
            ("Run the steps in order: charge, reserve, ship, wait for delivery, send the email.",
             "Выполнять шаги по порядку: списать, зарезервировать, отправить, ждать доставки, послать письмо."),
            ("Wait for days without losing the order.", "Ждать днями, не теряя заказ."),
            ("Cancel an order before shipping, with a refund.",
             "Отменить заказ до отправки с возвратом денег."),
        ],
        nonfunctional=[
            ("A customer is never charged twice, even if a server dies right after the charge.",
             "Клиента никогда не списывают дважды, даже если сервер умер сразу после списания."),
            ("A crash, a deploy or a 2-hour outage of a partner does not lose any order. Failed steps retry with "
             "growing pauses.",
             "Сбой, деплой или двухчасовая недоступность партнёра не теряют ни одного заказа. Упавшие шаги "
             "повторяются с растущими паузами."),
            ("We can see at which step every order is.", "Можно увидеть, на каком шаге находится каждый заказ."),
        ],
        estimates=[
            ("Open orders: 100K per day x about 7 days of waiting is roughly 700K to 1M orders open at once.",
             "Открытые заказы: 100 тыс. в день x около 7 дней ожидания - примерно 700 тыс.-1 млн открытых "
             "заказов одновременно."),
            ("Events: about 15 recorded events per order x 100K is 1.5M events per day, about 17 per second. "
             "That is a small load for the engine.",
             "События: около 15 записанных событий на заказ x 100 тыс. - 1,5 млн событий в день, около 17 в "
             "секунду. Для движка это небольшая нагрузка."),
        ],
    ),
    api=dict(
        text=("With Temporal the process is written as ordinary sequential code. This is the whole workflow, in "
              "pseudo-code.",
              "С Temporal процесс пишется как обычный последовательный код. Вот весь workflow в псевдокоде."),
        code="""\
workflow processOrder(order):
    activity chargeCustomer(order)       # retried by the engine
    activity reserveInventory(order)
    activity requestShipment(order)
    wait for signal PackageDelivered     # may take days
    activity sendReviewEmail(order)

signal cancelOrder -> refund + release item, stop""",
    ),
    data_model=dict(
        text=("The engine stores one append-only list of events for every order. This list (the event history) "
              "is the only thing that must survive a crash.",
              "Движок хранит для каждого заказа один список событий, в который только дописывают. Этот список "
              "(история событий) - единственное, что должно пережить сбой."),
        code="""\
order #4711 - event history
  1  WorkflowStarted
  2  ChargeCustomer      completed -> pay_123
  3  ReserveInventory    completed -> res_456
  4  RequestShipment     completed -> ship_789
  5  PackageDelivered    (signal from the carrier webhook)
  6  SendReviewEmail     completed""",
    ),
    solutions=[
        dict(name=("Weak: one function in the app server", "Слабо: одна функция на сервере приложения"),
             text=("Write a function `processOrder` that calls the steps one after another, with a loop that "
                   "sleeps until the package arrives. It is simple and easy to read.\n\n"
                   "But the state lives in the memory of one process. If the server crashes after Stripe charged "
                   "the card, the new process does not know it. Running the function again charges the "
                   "customer twice. Also, nobody keeps a process sleeping for 14 days for 1 million orders.",
                   "Пишем функцию `processOrder`, которая вызывает шаги один за другим, а ожидание посылки - "
                   "цикл со сном. Просто и легко читать.\n\n"
                   "Но состояние живёт в памяти одного процесса. Если сервер упал после того, как Stripe "
                   "списал деньги, новый процесс об этом не знает. Повторный запуск функции спишет деньги "
                   "дважды. И никто не держит процесс спящим 14 дней для миллиона заказов."),
             points=[
                 ("A deploy restarts all processes, so every order in flight breaks.",
                  "Деплой перезапускает все процессы, и каждый заказ в процессе ломается."),
             ]),
        dict(name=("Good: a hand-made state machine with a queue and timers",
                   "Хорошо: самодельный автомат состояний с очередью и таймерами"),
             text=("Store each order's current step in a database table. After each step, update the row and put "
                   "the next job on a queue. Workers take jobs, do one step, save the result. A scheduler wakes "
                   "orders that wait for a timer. The carrier webhook updates the row and enqueues a job.\n\n"
                   "This works and is reliable if you build it carefully. Each step must be idempotent (safe to "
                   "run twice, for example by sending an idempotency key to Stripe, so the second identical "
                   "charge is ignored).",
                   "Храним текущий шаг каждого заказа в таблице базы. После каждого шага обновляем строку и "
                   "кладём следующую задачу в очередь. Воркеры берут задачи, делают один шаг, сохраняют "
                   "результат. Планировщик будит заказы, ожидающие таймер. Webhook перевозчика обновляет строку "
                   "и ставит задачу в очередь.\n\n"
                   "Это работает и надёжно, если сделать аккуратно. Каждый шаг должен быть идемпотентным "
                   "(безопасным при повторе, например отправляем Stripe ключ идемпотентности, и второе "
                   "одинаковое списание игнорируется)."),
             points=[
                 ("You are building a workflow engine yourself: retries, timers, recovery, visibility. This is "
                  "the warning sign for Temporal.",
                  "Вы сами строите движок workflow: повторы, таймеры, восстановление, наблюдаемость. Это "
                  "сигнал, что нужен Temporal."),
             ]),
        dict(name=("Strong: Temporal, with idempotent activities", "Сильно: Temporal и идемпотентные activity"),
             text=("Temporal is a workflow engine built around durable execution: your code survives crashes. "
                   "You write the order process as one function (a Workflow). Each call to the outside world "
                   "(Stripe, warehouse, carrier) is an Activity. The engine saves the result of every Activity "
                   "in the event history. If a worker dies, another worker runs the function again from the "
                   "start, and the saved results are returned instead of calling Stripe again.\n\n"
                   "`sleep(5 days)` becomes a stored timer, and the carrier webhook becomes a Signal that wakes "
                   "the workflow. Retries with backoff are a setting, not code. Activities should still be "
                   "idempotent, because an Activity can run twice if the crash happens right before its result "
                   "is saved.",
                   "Temporal - это движок workflow на основе надёжного исполнения (durable execution): ваш код "
                   "переживает сбои. Процесс заказа пишем одной функцией (Workflow). Каждый вызов внешнего мира "
                   "(Stripe, склад, перевозчик) - это Activity. Движок сохраняет результат каждой Activity в "
                   "истории событий. Если воркер умер, другой воркер запускает функцию заново с начала, и вместо "
                   "повторного вызова Stripe возвращаются сохранённые результаты.\n\n"
                   "`sleep(5 days)` превращается в сохранённый таймер, а webhook перевозчика - в Signal, "
                   "который будит workflow. Повторы с нарастающей паузой - настройка, а не код. Activity всё "
                   "равно должны быть идемпотентными, потому что Activity может выполниться дважды, если сбой "
                   "случится прямо перед сохранением её результата."),
             points=[
                 ("The code reads like the simple function we wanted at the start.",
                  "Код читается как та простая функция, которую мы хотели в самом начале."),
                 ("Trade-off: one more system to run (or pay for), and the Workflow code has rules (it must be "
                  "deterministic, see below).",
                  "Компромисс: ещё одна система, которую надо эксплуатировать (или оплачивать), и у кода "
                  "Workflow есть правила (он должен быть детерминированным, см. ниже)."),
             ]),
    ],
    deep_dives=[
        dict(title=("How does replay bring a workflow back after a crash?",
                    "Как replay возвращает workflow к жизни после сбоя?"),
             text=("Build it from scratch in your head. Every call to the outside world goes through the "
                   "engine. When it finishes, the engine records the call and its result: "
                   "`ChargeCustomer -> pay_123`. These records are the history.\n\n"
                   "Now the worker crashes before shipping. A new worker loads the history and runs "
                   "`processOrder` from the first line. At `chargeCustomer` the engine sees a saved result and "
                   "returns `pay_123` without calling Stripe. Same for `reserveInventory`. At "
                   "`requestShipment` there is no record, so it really runs. This is replay: the old process is "
                   "gone, but the function rebuilds its state from the history.\n\n"
                   "One gap remains. If Stripe charged and the worker died before the result was saved, the "
                   "engine retries. That is why the call needs an idempotency key (for example the order id).",
                   "Построим это с нуля в уме. Каждый вызов внешнего мира идёт через движок. Когда он "
                   "завершается, движок записывает вызов и его результат: `ChargeCustomer -> pay_123`. Эти "
                   "записи и есть история.\n\n"
                   "Теперь воркер падает перед отправкой. Новый воркер загружает историю и запускает "
                   "`processOrder` с первой строки. На `chargeCustomer` движок видит сохранённый результат и "
                   "возвращает `pay_123`, не обращаясь к Stripe. То же для `reserveInventory`. На "
                   "`requestShipment` записи нет, поэтому он действительно выполняется. Это и есть replay: "
                   "старого процесса нет, но функция восстанавливает состояние из истории.\n\n"
                   "Остаётся одна щель. Если Stripe списал деньги, а воркер умер до сохранения результата, "
                   "движок повторит вызов. Поэтому вызову нужен ключ идемпотентности (например, id заказа)."),
             points=[
                 ("Correctness comes from the durable history. Caches and sticky routing to the same worker "
                  "only make it faster.",
                  "Корректность даёт надёжная история. Кэши и привязка к тому же воркеру только ускоряют."),
             ]),
        dict(title=("Why must workflow code be deterministic, and how do timers and signals work?",
                    "Почему код workflow должен быть детерминированным и как работают таймеры и сигналы?"),
             text=("Replay only works if the function makes the same decisions each time. Example: \"if the "
                   "current time is before 5 PM, ship same-day\". The first run at 4:59 PM took the same-day "
                   "branch. Replay at 5:03 PM would take the other branch and disagree with the history. So "
                   "Workflow code must not read the clock, random numbers, files or the network directly. It "
                   "asks the SDK for a safe version (workflow time), and all real work goes into Activities.\n\n"
                   "Durable timer: `sleep(5 days)` stores a timer with a deadline. The worker is released and "
                   "no process waits. A background timer processor serves many workflows at once and wakes this "
                   "one on time. A crash only delays a timer, it does not erase it.\n\n"
                   "Signal: the carrier webhook calls Temporal, which appends `PackageDelivered` to the history "
                   "and wakes the workflow. A workflow can wait 2 days or 14 with no worker running.",
                   "Replay работает, только если функция каждый раз принимает одинаковые решения. Пример: «если "
                   "сейчас до 17:00, отправить в тот же день». Первый запуск в 16:59 выбрал ветку «в тот же "
                   "день». Replay в 17:03 пошёл бы по другой ветке и разошёлся бы с историей. Поэтому код "
                   "Workflow не должен напрямую читать часы, случайные числа, файлы или сеть. Он просит у SDK "
                   "безопасную версию (время workflow), а вся настоящая работа уходит в Activity.\n\n"
                   "Надёжный таймер: `sleep(5 days)` сохраняет таймер со сроком. Воркер освобождается, и ни "
                   "один процесс не ждёт. Фоновый обработчик таймеров обслуживает много workflow сразу и "
                   "вовремя будит этот. Сбой лишь задерживает таймер, но не стирает его.\n\n"
                   "Signal: webhook перевозчика обращается к Temporal, тот дописывает `PackageDelivered` в "
                   "историю и будит workflow. Workflow может ждать 2 дня или 14, и ни один воркер при этом не "
                   "работает."),
             points=[
                 ("Database queries and API calls are never made in Workflow code. They are Activities.",
                  "Запросы к базе и вызовы API никогда не делаются в коде Workflow. Это Activity."),
             ]),
        dict(title=("What is inside Temporal, and how does it scale?",
                    "Что внутри Temporal и как он масштабируется?"),
             text=("Four parts. The Frontend is the stateless entry point for clients and workers. The History "
                   "service owns the state of workflows. They are split into a fixed number of shards, and each "
                   "History instance owns some shards. The Matching service manages Task Queues, the named "
                   "lines (like `payments`) from which Workers pick work. Workers are your own processes: "
                   "they poll for tasks and run your Workflow and Activity code. Temporal does not run your "
                   "code itself.\n\n"
                   "State is saved to a database (Postgres, MySQL or Cassandra). When an Activity finishes, "
                   "History writes the new event, the updated state and a task for the next step in one "
                   "transaction, so a crash cannot lose the next step.\n\n"
                   "Scaling: workers depend on the work ready now, not on the 1M open orders. If email "
                   "Activities pile up, add email Workers. If History becomes the bottleneck, add History "
                   "capacity and database capacity.",
                   "Четыре части. Frontend - точка входа без состояния для клиентов и воркеров. Сервис "
                   "History хранит состояние workflow. Они делятся на фиксированное число шардов, и каждый "
                   "экземпляр History владеет несколькими шардами. Сервис Matching управляет Task Queue - "
                   "именованными очередями (например, `payments`), из которых Worker берёт работу. Worker - "
                   "ваши собственные процессы: они опрашивают задачи и выполняют код Workflow и Activity. Сам "
                   "Temporal ваш код не запускает.\n\n"
                   "Состояние сохраняется в базу (Postgres, MySQL или Cassandra). Когда Activity завершается, "
                   "History одной транзакцией пишет новое событие, обновлённое состояние и задачу на следующий "
                   "шаг, поэтому сбой не может потерять следующий шаг.\n\n"
                   "Масштабирование: воркеры зависят от работы, готовой сейчас, а не от 1 млн открытых заказов. "
                   "Если копятся Activity с письмами, добавьте воркеров для писем. Если узким местом стал "
                   "History, добавьте мощности History и базы."),
             points=[
                 ("Adding application workers does not help if the engine and its database are the "
                  "bottleneck.",
                  "Добавление воркеров приложения не поможет, если узкое место - сам движок и его база."),
             ]),
    ],
    hints=[
        ("The server crashes right after the card was charged. How does the next server know?",
         "Сервер упал сразу после списания денег. Как следующий сервер об этом узнает?"),
        ("What do you store so that a process can be rebuilt after any crash?",
         "Что нужно хранить, чтобы процесс можно было восстановить после любого сбоя?"),
        ("How can an order wait 14 days if no process may stay running that long?",
         "Как заказу ждать 14 дней, если процесс не может столько работать?"),
        ("If the code is replayed, what must it not read directly (think of the clock)?",
         "Если код проигрывается заново, что ему нельзя читать напрямую (подумайте про часы)?"),
    ],
    rubric=[
        ("Junior: sees that steps can fail halfway and that state must be saved outside the process.",
         "Начинающий: видит, что шаги могут упасть посередине и что состояние нужно хранить вне процесса."),
        ("Mid-level: builds a state machine with a database, a queue and idempotent steps, and handles "
         "retries and timers.",
         "Middle: строит автомат состояний на базе, очереди и идемпотентных шагах, решает повторы и таймеры."),
        ("Senior: explains replay, activities, signals and durable timers, and the determinism rule, and uses "
         "idempotency keys on activities.",
         "Senior: объясняет replay, activity, сигналы и надёжные таймеры, правило детерминизма и применяет "
         "ключи идемпотентности в activity."),
        ("Staff: knows what is inside (History shards, Matching, task queues), what scales what, and draws a "
         "clear line between Temporal, a queue and Kafka.",
         "Staff: знает устройство внутри (шарды History, Matching, очереди задач), что чем масштабируется, и "
         "проводит чёткую границу между Temporal, очередью и Kafka."),
    ],
    pitfalls=[
        ("Calling the clock, random, the database or an API inside Workflow code. Replay will then take "
         "different paths.",
         "Вызывать часы, random, базу или API внутри кода Workflow. Тогда replay пойдёт другими путями."),
        ("Believing that Temporal makes side effects exactly-once. Activities may run twice, so make them "
         "idempotent.",
         "Считать, что Temporal делает побочные эффекты строго однократными. Activity могут выполниться "
         "дважды, поэтому делайте их идемпотентными."),
        ("Using it as an event stream processor: Temporal is not Kafka and is not made for a huge stream of "
         "small events.",
         "Использовать его как обработчик потока событий: Temporal - не Kafka и не создан для огромного потока "
         "мелких событий."),
        ("When NOT to use it: one independent background job (a queue such as SQS is enough), or when the "
         "retry and delivery machinery is exactly what the interviewer wants you to design.",
         "Когда НЕ брать: одна независимая фоновая задача (хватит очереди вроде SQS) или когда механика "
         "повторов и доставки - именно то, что интервьюер просит вас спроектировать."),
    ],
    followups=[
        ("The customer cancels after shipping started. How do you undo the earlier steps (a saga)?",
         "Клиент отменил заказ после начала отправки. Как откатить предыдущие шаги (сага)?"),
        ("You must deploy a new version of the workflow while 1M orders are in flight. What can go wrong?",
         "Нужно выкатить новую версию workflow, пока открыто 1 млн заказов. Что может пойти не так?"),
        ("How would you build the same thing without Temporal, with only Postgres and a queue?",
         "Как построить то же самое без Temporal, только на Postgres и очереди?"),
    ],
    figures=[
        dict(svg=arch({"w": (0, 0.8, "Carrier\nwebhook", "ext"), "a": (1.35, 0.8, "Order service", "box"),
                       "d": (2.7, 0, "Orders table\n(current step)", "db"), "q": (2.7, 1.6, "Job queue", "box"),
                       "k": (4.0, 0.8, "Workers", "worker"), "t": (2.7, 2.6, "Scheduler\n(timers)", "box")},
                      [("w", "a"), ("a", "d", "", "both"), ("a", "q"), ("q", "k"), ("k", "d", "", "both"),
                       ("t", "q", "wake up")], cw=125, rh=88, bw=96, bh=54),
             caption=("The hand-made version: a table, a queue, workers, a scheduler and a webhook handler, all "
                      "kept in step by you.",
                      "Самодельная версия: таблица, очередь, воркеры, планировщик и обработчик webhook, и всё это "
                      "вы синхронизируете сами."),
             after=2),
        dict(svg=sequence(["Worker 1", "Worker 2", "Temporal history"],
                          [(0, 2, "charge done: pay_123"), (0, 2, "reserve done: res_456"), (0, 0, "crashes"),
                           (1, 2, "load history"), (2, 1, "2 saved results", "dash"),
                           (1, 1, "replay: skip both"), (1, 2, "requestShipment")], cw=180),
             caption=("Replay: worker 2 runs the function again, takes the saved results for finished steps and "
                      "continues with the first unfinished one.",
                      "Replay: воркер 2 заново запускает функцию, берёт сохранённые результаты завершённых "
                      "шагов и продолжает с первого незавершённого."),
             after="d1"),
        dict(svg=_timeline(),
             caption=("A worker is busy only at the start and at the end. In between, the order is a timer and "
                      "the history in the database.",
                      "Воркер занят только в начале и в конце. Между ними заказ - это таймер и история в базе."),
             after="d2"),
        dict(svg=arch({"c": (0, 0.8, "Clients,\nwebhooks", "client"), "f": (1.2, 0.8, "Frontend", "box"),
                       "h": (2.4, 0, "History\n(state, timers)", "box"), "m": (2.4, 1.6, "Matching\n(task queues)", "box"),
                       "d": (3.6, 0, "Database", "db"), "w": (3.6, 1.6, "Workers\n(your code)", "worker")},
                      [("c", "f"), ("f", "h"), ("h", "d", "", "both"), ("h", "m", "task"), ("m", "w", "poll", "both")],
                      cw=118, bw=96, bh=54),
             caption=("Inside Temporal: History keeps the state and timers, Matching hands tasks to the Workers "
                      "that poll its queues.",
                      "Внутри Temporal: History хранит состояние и таймеры, Matching раздаёт задачи Worker-ам, "
                      "которые опрашивают его очереди."),
             after="d3"),
    ],
)
