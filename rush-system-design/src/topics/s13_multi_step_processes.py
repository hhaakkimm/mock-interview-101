"""Pattern rush: Multi-Step Processes (source: devplus 23-patterns/04-multi-step-processes)."""
from figs import *
from sdfigs import *


def flow(rows, w=84, h=38, gap=22, rowgap=70):
    """rows: list of rows; a row is a list of (label, fill, note). Boxes in a line joined by arrows."""
    out, W = [], 0
    for r, row in enumerate(rows):
        y = 8 + r * rowgap
        for i, (lab, fill, note) in enumerate(row):
            x = 4 + i * (w + gap)
            out.append(rect(x, y, w, h, fill, rx=4))
            ls = lab.split("\n")
            for k, s in enumerate(ls):
                out.append(text(x + w / 2, y + h / 2 + (k - (len(ls) - 1) / 2) * 13, s, 11, bold=False,
                                fill="#fff" if fill == "k" else "#000"))
            if note:
                for k, s in enumerate(note.split("\n")):
                    out.append(text(x + w / 2, y + h + 13 + k * 12, s, 10.5, italic=True, fill="#333"))
            if i:
                out.append(line(x - gap + 1, y + h / 2, x - 1, y + h / 2, arrow=True))
            W = max(W, x + w + 4)
    return svg(W, 8 + len(rows) * rowgap, *out)


def history(rows, widths, ch=26, hl=()):
    """Plain table with per-column widths. rows[0] is the header; hl = row indexes to shade."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, cell in enumerate(row):
            fill = "g" if r == 0 else ("g" if r in hl else "w")
            out.append(rect(x, y, widths[c], ch, fill))
            out.append(text(x + widths[c] / 2, y + ch / 2, cell, 11, bold=(r == 0)))
            x += widths[c]
        y += ch
    return svg(sum(widths) + 4, len(rows) * ch + 4, *out)


TOPIC = dict(
    level="Hard",
    group="Patterns",
    topics=["Multi-step processes", "Saga", "Workflow engine", "Idempotency"],
    title=("Multi-Step Processes", "Многошаговые процессы"),
    statement=(
        "You build the order flow of an online shop. After the customer pays, the system must: (1) charge the card, "
        "(2) reserve the item in stock, (3) create a shipping label, (4) wait until a warehouse worker picks the "
        "item (up to 2 days), (5) send a confirmation email.\n\n"
        "Every step calls another service, and any of them can fail or time out. The server that runs the flow "
        "may crash at any moment. How do you make sure the customer is never charged for an order that will "
        "never ship?",
        "Вы проектируете оформление заказов в интернет-магазине. После оплаты система должна: (1) списать деньги "
        "с карты, (2) зарезервировать товар на складе, (3) создать транспортную накладную, (4) дождаться, пока "
        "сотрудник склада соберёт товар (до 2 дней), (5) отправить письмо с подтверждением.\n\n"
        "Каждый шаг вызывает другой сервис, и любой из них может упасть или не ответить. Сервер, который ведёт "
        "этот процесс, может упасть в любой момент. Как сделать так, чтобы клиента никогда не списали за заказ, "
        "который не будет отправлен?",
    ),
    examples="""\
Scale / Масштаб:
  20K orders per day / 20 тыс. заказов в день
  5 steps per order, 2% fail after the payment / 5 шагов на заказ, 2% падают после оплаты
  the warehouse step takes up to 2 days / складской шаг идёт до 2 дней
  servers get deployed and crash / серверы обновляют, и они падают""",
    clarify=[
        ("Can we use one big database transaction for all five steps? No. The payment gateway and the warehouse "
         "are other companies' systems. We cannot lock them.",
         "Можно ли обернуть все пять шагов в одну большую транзакцию базы? Нет. Платёжный шлюз и склад - чужие "
         "системы. Мы не можем их заблокировать."),
        ("What should happen if the stock step fails after we charged the card? Refund the money "
         "automatically. A person should not clean this up by hand.",
         "Что делать, если шаг склада упал после списания денег? Автоматически вернуть деньги. Человек не должен "
         "разбирать это руками."),
        ("Does the payment gateway answer at once? No. It answers later with a callback (a webhook: the gateway "
         "sends an HTTP request to our endpoint). The callback may reach any of our servers.",
         "Платёжный шлюз отвечает сразу? Нет. Он отвечает позже обратным вызовом (webhook: шлюз сам отправляет "
         "HTTP-запрос на наш адрес). Этот вызов может попасть на любой наш сервер."),
        ("Is it allowed to be briefly inconsistent? Yes. The order may sit in `pending` for a while, but it must "
         "end as either shipped or fully refunded.",
         "Можно ли ненадолго быть несогласованными? Да. Заказ может какое-то время быть в `pending`, но в конце "
         "он должен либо уехать, либо быть полностью возвращён."),
    ],
    requirements=dict(
        functional=[
            ("Run the five steps in order for every order.",
             "Выполнить пять шагов по порядку для каждого заказа."),
            ("If a step fails for good, undo the steps that already happened (refund, release stock).",
             "Если шаг окончательно упал, отменить уже выполненные шаги (вернуть деньги, снять резерв)."),
            ("Wait for outside events (the payment callback, the warehouse picker) without wasting resources.",
             "Ждать внешние события (callback оплаты, сборщика на складе), не тратя ресурсы."),
        ],
        nonfunctional=[
            ("Progress survives a crash or a deploy: the flow continues from where it stopped.",
             "Прогресс переживает падение или деплой: процесс продолжается с того места, где остановился."),
            ("Every step is safe to repeat: one order is charged once, whatever the retries.",
             "Каждый шаг безопасно повторять: один заказ списывается один раз, сколько бы ни было повторов."),
            ("We can see the state of any order and why it is stuck.",
             "Мы видим состояние любого заказа и причину, по которой он завис."),
        ],
        estimates=[
            ("Traffic: 20,000 orders per day is only 0.23 per second. Each order has 5 steps, so about 100,000 "
             "step calls per day. The load is small. The difficulty is correctness, not speed.",
             "Трафик: 20 000 заказов в день - это всего 0,23 в секунду. В каждом заказе 5 шагов, то есть около "
             "100 000 вызовов шагов в день. Нагрузка маленькая. Сложность в правильности, а не в скорости."),
            ("Failures: 2% of orders fail after payment, which is 400 orders per day that need a refund. "
             "Doing 400 refunds by hand every day is not an option, so compensation must be automatic.",
             "Сбои: 2% заказов падают после оплаты, это 400 заказов в день, которым нужен возврат денег. "
             "400 ручных возвратов в день - не вариант, поэтому компенсация должна быть автоматической."),
            ("Waiting: with a 2-day picking step, about 20,000 x 2 = 40,000 orders are waiting at any moment. "
             "We cannot keep a thread or a process alive for each of them.",
             "Ожидание: при двухдневном шаге сборки в любой момент ждут около 20 000 x 2 = 40 000 заказов. "
             "Держать поток или процесс на каждый из них нельзя."),
        ],
    ),
    api=dict(
        text=("The client only starts the flow and reads its state. The steps themselves are internal.",
              "Клиент только запускает процесс и читает его состояние. Сами шаги - внутренние."),
        code="""\
POST /orders                  { "cart_id": "c9", "idempotency_key": "ord-77" }
-> 202 Accepted { "order_id": "o_42" }

GET /orders/{order_id}
-> { "status": "pending | paid | reserved | shipped | refunded | failed",
     "step": "wait_for_picker" }""",
    ),
    data_model=dict(
        text=("The order row stores the current step. A real workflow engine keeps this for us (see the strong "
              "solution), but you should be able to say what must be stored.",
              "В строке заказа хранится текущий шаг. Настоящий движок процессов хранит это за нас (см. сильное "
              "решение), но вы должны уметь сказать, что именно нужно хранить."),
        code="""\
orders
  order_id      PRIMARY KEY
  status        pending | paid | reserved | shipped | refunded | failed
  step          current step / текущий шаг
  attempts      retries of the current step / повторы текущего шага
step_log                      -- history of what really happened
  order_id, step, result, idempotency_key, at""",
    ),
    solutions=[
        dict(name=("Weak: one server runs all the steps", "Слабо: один сервер выполняет все шаги"),
             text=("The API server takes the order and runs the steps one by one in code: charge, reserve, label, "
                   "email. Then it answers. This is the first thing everybody writes.\n\n"
                   "It breaks in two ways. First, a crash. If the server dies after the charge and before the "
                   "reservation, the money is taken, nothing is reserved, and after the restart nobody even "
                   "remembers the order. Second, callbacks. The gateway answers minutes later, and with many "
                   "servers behind a load balancer the answer can arrive at a server that knows nothing about "
                   "this order.",
                   "API-сервер принимает заказ и выполняет шаги по очереди прямо в коде: списать, "
                   "зарезервировать, накладная, письмо. Затем отвечает. Это первое, что пишут все.\n\n"
                   "Ломается это двумя способами. Первый - падение. Если сервер умрёт после списания и до "
                   "резервирования, деньги взяты, ничего не зарезервировано, а после перезапуска никто даже не "
                   "помнит про заказ. Второй - обратные вызовы. Шлюз отвечает через несколько минут, и при "
                   "нескольких серверах за балансировщиком ответ может прийти на сервер, который ничего не знает "
                   "про этот заказ."),
             points=[
                 ("A crash between two steps leaves the order half done, and nothing notices it.",
                  "Падение между двумя шагами оставляет заказ наполовину выполненным, и никто этого не замечает."),
                 ("Undoing earlier steps is hand-written, scattered code.",
                  "Откат прошлых шагов - это написанный вручную и разбросанный по коду код."),
                 ("A 2-day wait cannot live inside a request.",
                  "Двухдневное ожидание не может жить внутри запроса."),
             ]),
        dict(name=("Good: event log and a saga with choreography", "Хорошо: журнал событий и сага с хореографией"),
             text=("Stop keeping the progress in memory. Write every fact as an event to a durable log, for "
                   "example Kafka. Each step has its own worker that listens for the events it cares about, does "
                   "its job and writes the next event.\n\n"
                   "Payment worker sees `OrderPlaced`, charges the card and writes `PaymentCharged`. Stock worker "
                   "sees `PaymentCharged` and writes `InventoryReserved` or `InventoryFailed`. Undoing works the "
                   "same way, backwards: the payment worker also listens for `InventoryFailed` and writes "
                   "`PaymentRefunded`.\n\n"
                   "This is a saga: a chain of local steps where every step has a compensating action (an undo). "
                   "There is no central boss. This style is called choreography: every dancer knows only their "
                   "own moves.",
                   "Хватит хранить прогресс в памяти. Каждый факт записываем событием в надёжный журнал, "
                   "например Kafka. У каждого шага свой воркер: он слушает нужные ему события, делает свою "
                   "работу и пишет следующее событие.\n\n"
                   "Воркер оплаты видит `OrderPlaced`, списывает деньги и пишет `PaymentCharged`. Воркер склада "
                   "видит `PaymentCharged` и пишет `InventoryReserved` или `InventoryFailed`. Откат работает так "
                   "же, только назад: воркер оплаты ещё слушает `InventoryFailed` и пишет `PaymentRefunded`.\n\n"
                   "Это сага: цепочка локальных шагов, где у каждого шага есть компенсирующее действие (отмена). "
                   "Центрального начальника нет. Такой стиль называется хореографией: каждый танцор знает только "
                   "свои движения."),
             points=[
                 ("Crash-safe: a worker commits its position in the log only after it finished the event. A "
                  "replacement worker continues from there.",
                  "Устойчиво к падениям: воркер фиксирует позицию в журнале только после обработки события. "
                  "Замена продолжит с этого места."),
                 ("An event may be delivered twice, so every worker must be idempotent.",
                  "Событие может прийти дважды, поэтому каждый воркер должен быть идемпотентным."),
                 ("The log is a full audit trail, but nobody sees the whole flow in one place. Changing the middle "
                  "of the chain means changing event contracts in many workers.",
                  "Журнал - полный аудит, но целиком процесс нигде не виден. Изменение середины цепочки "
                  "означает изменение контрактов событий у многих воркеров."),
                 ("You build and run a lot yourself: log, workers, timers, tools to find stuck orders.",
                  "Многое приходится строить и эксплуатировать самим: журнал, воркеры, таймеры, инструменты "
                  "поиска зависших заказов."),
             ]),
        dict(name=("Strong: a workflow engine (orchestration)", "Сильно: движок процессов (оркестрация)"),
             text=("Describe the whole flow in one place and let a workflow engine run it. The engine remembers "
                   "every finished step, retries the failed ones, sets timers and resumes the flow on another "
                   "machine after a crash. This is called durable execution. Examples: Temporal (you write the "
                   "flow as code), AWS Step Functions (you write it as a JSON state machine).\n\n"
                   "The flow reads like normal code: charge; if it fails, stop; reserve; if it fails, refund; "
                   "label; wait for the picker; email. A step that talks to the outside world is called an "
                   "activity. The engine calls activities through ordinary worker processes.\n\n"
                   "This is orchestration: one coordinator owns the flow and tells workers what to do. It "
                   "fits long and complicated flows, because the whole sequence is visible in one file.",
                   "Опишите весь процесс в одном месте и отдайте его движку процессов. Движок помнит каждый "
                   "завершённый шаг, повторяет упавшие, ставит таймеры и возобновляет процесс на другой машине "
                   "после падения. Это называется durable execution (надёжное исполнение). Примеры: Temporal (процесс "
                   "пишется кодом), AWS Step Functions (процесс описывается JSON-автоматом).\n\n"
                   "Процесс читается как обычный код: списать; если не вышло - стоп; зарезервировать; если не "
                   "вышло - вернуть деньги; накладная; ждать сборщика; письмо. Шаг, который обращается во внешний "
                   "мир, называется activity. Движок вызывает activity через обычные процессы-воркеры.\n\n"
                   "Это оркестрация: один координатор владеет процессом и говорит воркерам, что делать. Она "
                   "подходит для длинных и сложных процессов, потому что вся последовательность видна в одном "
                   "файле."),
             points=[
                 ("Crash-safe, retries, timers, and waiting for days come built in. The history shows exactly "
                  "where an order is stuck.",
                  "Устойчивость к падениям, повторы, таймеры и ожидание днями уже встроены. История показывает, "
                  "где именно завис заказ."),
                 ("Price: one more distributed system to run (or buy as a cloud service) and a learning curve.",
                  "Цена: ещё одна распределённая система для эксплуатации (или покупки как облачного сервиса) и "
                  "время на изучение."),
                 ("Do not use it for a single step such as \"resize an image\". A plain queue is enough there.",
                  "Не используйте его для одного шага вроде \"уменьшить картинку\". Там достаточно обычной очереди."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why a saga and not one big transaction? How does the undo work?",
                    "Почему сага, а не одна большая транзакция? Как работает откат?"),
             text=("A distributed transaction (two-phase commit) asks every participant to prepare and then "
                   "commit together. All of them hold locks while the slowest one decides, and a stuck "
                   "coordinator freezes everybody. Besides, the payment gateway does not speak our transaction "
                   "protocol at all. So we give up \"all or nothing at the same instant\".\n\n"
                   "A saga promises something weaker but enough: every step commits on its own, and if a later "
                   "step fails, we run the compensations of the finished steps in reverse order. Shipping label "
                   "failed? Release the stock, then refund the card.\n\n"
                   "Price: a short window of inconsistency (the customer has paid, the order is still "
                   "`pending`). Compensations need the same care as normal steps: a refund can fail too, so it "
                   "needs its own retries and must be idempotent.",
                   "Распределённая транзакция (двухфазный коммит) просит всех участников подготовиться, а потом "
                   "одновременно зафиксировать. Все держат блокировки, пока самый медленный принимает решение, а "
                   "зависший координатор замораживает всех. К тому же платёжный шлюз вообще не знает нашего "
                   "протокола транзакций. Поэтому мы отказываемся от \"всё или ничего в один момент\".\n\n"
                   "Сага обещает меньше, но этого достаточно: каждый шаг фиксируется сам по себе, а если "
                   "следующий шаг упал, мы выполняем компенсации завершённых шагов в обратном порядке. Накладная "
                   "не создалась? Снять резерв, потом вернуть деньги.\n\n"
                   "Цена: короткое окно несогласованности (клиент заплатил, заказ ещё `pending`). К компенсациям "
                   "нужно такое же внимание, как к обычным шагам: возврат тоже может упасть, поэтому ему нужны "
                   "свои повторы, и он должен быть идемпотентным."),
             points=[
                 ("Rule of thumb: put the step that is hardest to undo (sending an email) as late as possible.",
                  "Правило: ставьте шаг, который труднее всего отменить (письмо), как можно позже."),
                 ("Show \"pending\" to the customer until the last step, not \"paid\".",
                  "Показывайте клиенту \"в обработке\" до последнего шага, а не \"оплачено\"."),
             ]),
        dict(title=("How does the engine survive a crash, and what does \"exactly once\" mean?",
                    "Как движок переживает падение и что значит \"ровно один раз\"?"),
             text=("An engine like Temporal records the result of every activity in a history. If the server "
                   "that runs the flow dies, another server runs the flow function again from the top. Each time "
                   "the code reaches an activity that is already in the history, the engine returns the saved "
                   "result and does not call the service again. This is called replay. The flow ends up exactly "
                   "where it stopped, and the customer is charged once.\n\n"
                   "Replay has two rules. The flow code must be deterministic: the same history always gives "
                   "the same decisions, so no random numbers or network calls in it (those go into activities). "
                   "And activities must be idempotent.\n\n"
                   "Why idempotent? An activity may succeed, and the report about it may get lost. The engine "
                   "then retries it. So attempts happen at least once, and we make the effect happen once: "
                   "before charging, check a key such as `ord-77` in a table. Mark it `IN_PROGRESS` before the "
                   "call and `DONE` after. A retry that sees `DONE` skips the call.",
                   "Движок вроде Temporal записывает результат каждой activity в историю. Если сервер, который "
                   "ведёт процесс, умер, другой сервер запускает функцию процесса заново с самого начала. Когда "
                   "код доходит до activity, которая уже есть в истории, движок отдаёт сохранённый результат и "
                   "не вызывает сервис повторно. Это называется replay (воспроизведение). Процесс приходит "
                   "ровно туда, где остановился, а клиента списывают один раз.\n\n"
                   "У replay два правила. Код процесса должен быть детерминированным: одна и та же история "
                   "всегда даёт одни и те же решения, поэтому в нём нет случайных чисел и сетевых вызовов (они "
                   "уходят в activity). И activity должны быть идемпотентными.\n\n"
                   "Почему идемпотентными? Activity может выполниться успешно, а сообщение об этом потеряться. "
                   "Тогда движок повторит её. Значит, попытки случаются минимум один раз, а эффект мы делаем "
                   "ровно один раз: перед списанием проверяем ключ вроде `ord-77` в таблице. Ставим "
                   "`IN_PROGRESS` до вызова и `DONE` после. Повтор, увидев `DONE`, пропускает вызов."),
             points=[
                 ("Real exactly-once delivery over a network is impossible. At-least-once plus idempotency gives "
                  "an exactly-once effect.",
                  "Настоящая доставка ровно один раз по сети невозможна. Минимум один раз плюс идемпотентность "
                  "дают эффект ровно один раз."),
                 ("A tiny gap stays (the process dies after the call and before `DONE`). Many gateways accept "
                  "your key too, so a repeat is rejected on their side.",
                  "Крошечное окно остаётся (процесс умирает после вызова и до `DONE`). Многие шлюзы принимают и "
                  "ваш ключ, поэтому повтор отклоняется уже на их стороне."),
             ]),
        dict(title=("How do we wait for days, and how do we change a running flow?",
                    "Как ждать днями и как менять процесс, который уже идёт?"),
             text=("Waiting is cheap in an engine. The flow says \"wait for the signal `picked`, at most 3 "
                   "days\". A signal is a message sent to a running flow from outside (the warehouse app or a "
                   "payment webhook calls the engine API with the order id). While it waits, the flow holds no "
                   "thread and no memory. The engine only stores its state and a timer. So 40,000 waiting "
                   "orders cost almost nothing. If the timer fires first, the flow can send a reminder or cancel "
                   "the order and refund.\n\n"
                   "Changing a running flow is the harder question. Say 10,000 orders are in the middle of the "
                   "flow and you add a fraud check. Two ways. Versioning: deploy the new flow as version 2. New "
                   "orders use it, old ones finish on version 1. Simple, but you wait for the old ones. "
                   "Migration: patch the running flows with a version check in the code, so a flow that already "
                   "passed that point keeps the old behavior and a new one takes the new path.",
                   "Ожидание в движке почти бесплатное. Процесс говорит: \"жди сигнал `picked`, максимум 3 "
                   "дня\". Сигнал - это сообщение работающему процессу снаружи (приложение склада или webhook "
                   "оплаты вызывает API движка с id заказа). Пока процесс ждёт, он не держит ни поток, ни "
                   "память. Движок хранит только его состояние и таймер. Поэтому 40 000 ждущих заказов стоят "
                   "почти ничего. Если сработает таймер раньше, процесс может отправить напоминание или "
                   "отменить заказ и вернуть деньги.\n\n"
                   "Изменение уже идущего процесса - вопрос потруднее. Допустим, 10 000 заказов находятся "
                   "посреди процесса, а вы добавляете антифрод-проверку. Два пути. Версионирование: выкатываем "
                   "новый процесс как версию 2. Новые заказы идут по ней, старые доживают на версии 1. Просто, "
                   "но приходится ждать старые. Миграция: патчим идущие процессы проверкой версии в коде, чтобы "
                   "процесс, уже прошедший это место, остался на старом поведении, а новый пошёл по новому пути."),
             points=[
                 ("Keep the history small: pass ids, not big payloads. For very long flows, restart the flow with "
                  "its current state (Temporal calls it Continue-as-New).",
                  "Держите историю небольшой: передавайте id, а не большие данные. Для очень длинных процессов "
                  "перезапускайте процесс с его текущим состоянием (в Temporal это Continue-as-New)."),
                 ("Choreography vs orchestration: events for simple independent teams, an engine for long, "
                  "branching flows.",
                  "Хореография или оркестрация: события для простых и независимых команд, движок для длинных "
                  "процессов с ветвлением."),
             ]),
    ],
    hints=[
        ("The server dies right after the card was charged. What do you know after the restart?",
         "Сервер умирает сразу после списания денег. Что вы знаете после перезапуска?"),
        ("Where could the progress of one order be saved so any server can continue it?",
         "Где можно сохранить прогресс одного заказа, чтобы любой сервер мог его продолжить?"),
        ("The stock step fails. Which earlier steps must be undone, and in which order?",
         "Шаг склада не удался. Какие прошлые шаги нужно отменить и в каком порядке?"),
        ("The same step runs twice because a success message was lost. How is the customer not charged twice?",
         "Один шаг выполнился дважды, потому что сообщение об успехе потерялось. Как не списать клиента дважды?"),
    ],
    rubric=[
        ("Junior: lists the steps and sees that a crash in the middle leaves a half-done order. Suggests saving "
         "the state in a database.",
         "Начинающий: перечисляет шаги и видит, что падение посередине оставляет заказ недоделанным. "
         "Предлагает хранить состояние в базе."),
        ("Mid-level: explains the saga with compensations, why one transaction does not work, and names a "
         "workflow engine or an event log.",
         "Middle: объясняет сагу с компенсациями, почему одна транзакция не подходит, и называет движок "
         "процессов или журнал событий."),
        ("Senior: chooses between choreography and orchestration with reasons. Explains replay, idempotent "
         "activities and at-least-once plus idempotency.",
         "Senior: аргументированно выбирает между хореографией и оркестрацией. Объясняет replay, идемпотентные "
         "activity и \"минимум один раз плюс идемпотентность\"."),
        ("Staff: waiting by signals and timers, workflow versioning, history size, observability of stuck flows "
         "and the cost of adding an engine for small problems.",
         "Staff: ожидание через сигналы и таймеры, версионирование процессов, размер истории, наблюдаемость "
         "зависших процессов и цена добавления движка для маленьких задач."),
    ],
    pitfalls=[
        ("Wrapping calls to outside systems in one database transaction and believing it covers them.",
         "Оборачивать вызовы внешних систем в одну транзакцию базы и верить, что она их покрывает."),
        ("Forgetting compensations, or giving a refund no retries and no idempotency.",
         "Забыть про компенсации или не дать возврату ни повторов, ни идемпотентности."),
        ("Putting random numbers, the current time or network calls inside deterministic flow code.",
         "Класть случайные числа, текущее время или сетевые вызовы в детерминированный код процесса."),
        ("Using a heavy workflow engine for a one-step job that a queue would handle.",
         "Брать тяжёлый движок процессов для задачи из одного шага, с которой справилась бы очередь."),
    ],
    followups=[
        ("How would you see and fix 50 orders that are stuck in `reserved`?",
         "Как бы вы увидели и починили 50 заказов, зависших в `reserved`?"),
        ("The refund itself keeps failing. What happens next?",
         "Сам возврат всё время падает. Что дальше?"),
        ("When is the Step Functions JSON style a better fit than Temporal-style code?",
         "Когда JSON-стиль Step Functions подходит лучше, чем код в стиле Temporal?"),
    ],
    figures=[
        dict(svg=flow([[("Charge\ncard", "w", ""), ("Reserve\nstock", "w", "server dies\nhere?"),
                        ("Shipping\nlabel", "w", ""), ("Wait for\npicker", "w", "up to\n2 days"),
                        ("Send\nemail", "w", "")]]),
             caption=("The five steps of one order. A crash between any two of them leaves the order half done.",
                      "Пять шагов одного заказа. Падение между любыми двумя оставляет заказ недоделанным."),
             after="question"),
        dict(svg=arch({"a": (0, 0, "API"), "l": (1.4, 0, "Event log\n(Kafka)"),
                       "p": (0, 1.4, "Payment\nworker", "worker"), "s": (1.4, 1.4, "Stock\nworker", "worker"),
                       "h": (2.8, 1.4, "Shipping\nworker", "worker")},
                      [("a", "l", "OrderPlaced"), ("p", "l", "PaymentCharged", "both"),
                       ("s", "l", "InventoryReserved", "both"), ("h", "l", "LabelCreated", "both")], cw=165),
             caption=("Choreography: no boss. Every worker reads events from the log and writes the next one.",
                      "Хореография: начальника нет. Каждый воркер читает события из журнала и пишет следующее."),
             after=2),
        dict(svg=arch({"a": (0, 0.6, "API"), "e": (1.4, 0.6, "Workflow\nengine"), "h": (1.4, 1.8, "History DB", "db"),
                       "w": (2.8, 0.6, "Activity\nworkers", "worker"), "x": (2.8, 1.8, "Payment, stock,\nshipping services", "ext")},
                      [("a", "e", "start flow"), ("e", "h", "save every\nresult", "both"), ("e", "w", "run step", "both"),
                       ("w", "x", "call")], cw=140),
             caption=("Orchestration: the engine owns the flow and its history. Workers only execute single steps.",
                      "Оркестрация: движок владеет процессом и его историей. Воркеры лишь выполняют отдельные шаги."),
             after=3),
        dict(svg=flow([[("Charge\ncard", "g", "done"), ("Reserve\nstock", "g", "done"), ("Shipping\nlabel", "k", "FAILED")],
                       [("Release\nstock", "w", "undo step 2"), ("Refund\ncard", "w", "undo step 1"),
                        ("Mark\nfailed", "w", "")]], w=96),
             caption=("Saga: when the label step fails for good, compensations run in reverse order: release "
                      "the stock first, then refund the card.",
                      "Сага: когда шаг накладной окончательно падает, компенсации идут в обратном порядке: "
                      "сначала снять резерв, потом вернуть деньги."),
             after="d1"),
        dict(svg=history([["Step", "In history?", "After crash (replay)"],
                          ["charge card", "yes: ok", "reuse result, no call"],
                          ["reserve stock", "yes: ok", "reuse result, no call"],
                          ["shipping label", "no", "run it now (live)"]],
                         [120, 110, 200], hl=(3,)),
             caption=("Replay after a crash: finished activities come from the history. Only the first step "
                      "missing from it runs for real.",
                      "Replay после падения: завершённые activity берутся из истории. По-настоящему "
                      "выполняется только первый шаг, которого в ней нет."),
             after="d2"),
    ],
)
