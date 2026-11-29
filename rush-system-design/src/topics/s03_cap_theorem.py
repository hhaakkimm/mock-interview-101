"""Fundamentals: CAP theorem, framed as a two-region app that loses the link between its data centers."""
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
    topics=["CAP theorem", "Consistency vs availability", "Replication", "Quorum"],
    title=("CAP Theorem", "CAP-теорема"),
    statement=(
        "Your ticket app runs in two data centers: New York and Frankfurt. Each one holds a copy of the data, and "
        "they keep the copies equal by sending changes to each other over a long-distance link.\n\n"
        "At 14:00 the link breaks for 5 minutes. This is called a network partition. Both data centers are alive "
        "and users in both regions keep using the app. During those 5 minutes:\n\n"
        "- Ann in New York books seat 6A. Bob in Frankfurt opens the same seat and tries to book it.\n"
        "- Carol in New York changes her display name. Dave in Frankfurt opens her profile.\n\n"
        "What should the system do in each case? Explain your choice with the CAP theorem.",
        "Ваше приложение по продаже билетов работает в двух дата-центрах: Нью-Йорк и Франкфурт. В каждом лежит "
        "копия данных, а копии поддерживаются одинаковыми тем, что дата-центры пересылают друг другу изменения по "
        "междугородной линии.\n\n"
        "В 14:00 эта линия обрывается на 5 минут. Такой сбой называется разрывом сети (network partition). Оба "
        "дата-центра живы, и пользователи в обоих регионах продолжают пользоваться приложением. За эти 5 "
        "минут:\n\n"
        "- Аня в Нью-Йорке бронирует место 6A. Боб во Франкфурте открывает то же место и пытается его "
        "забронировать.\n"
        "- Карина в Нью-Йорке меняет отображаемое имя. Дима во Франкфурте открывает её профиль.\n\n"
        "Что должна делать система в каждом из случаев? Объясните выбор с помощью CAP-теоремы.",
    ),
    examples="""\
Scale / Масштаб:
  2 regions, ~80 ms round trip between them / 2 региона, ~80 мс туда и обратно
  ~1,000 requests per second in each region / ~1 000 запросов в секунду в каждом регионе
  partition lasts 5 minutes (300 s) / разрыв длится 5 минут (300 с)
  ~1% of requests are bookings / ~1% запросов - бронирования""",
    clarify=[
        ("How bad is it if two people hold the same seat? Very bad: one of them is refused at the door, we pay a "
         "refund and lose trust.",
         "Насколько плохо, если одно место получат двое? Очень: одному откажут на входе, мы вернём деньги и "
         "потеряем доверие."),
        ("How bad is a stale profile name? Not bad at all. A few minutes of the old name is fine.",
         "Насколько плохо устаревшее имя в профиле? Совсем не плохо. Пара минут со старым именем - нормально."),
        ("How often do partitions happen? Rarely and for short times. But they will happen, so we must decide "
         "what to do in advance.",
         "Как часто бывают разрывы? Редко и ненадолго. Но они будут, поэтому надо заранее решить, что делать."),
        ("Is it fine to answer \"try again later\" to a booking? Yes, for a few minutes. It is not fine to show "
         "an error on a profile page.",
         "Можно ли ответить на бронирование \"попробуйте позже\"? Да, на несколько минут. А вот ошибка на странице "
         "профиля недопустима."),
    ],
    requirements=dict(
        nonfunctional=[
            ("A seat is never sold twice, even during a partition.",
             "Место никогда не продаётся дважды, даже во время разрыва."),
            ("Browsing events and profiles keeps working in both regions during a partition.",
             "Просмотр событий и профилей работает в обоих регионах во время разрыва."),
            ("When the link comes back, the copies become equal again without manual work.",
             "Когда линия восстановилась, копии снова становятся одинаковыми без ручной работы."),
        ],
        estimates=[
            ("In 5 minutes each region gets about 1,000 x 300 = 300,000 requests. About 1% of them, around "
             "3,000, are bookings. We need a rule for every one of them.",
             "За 5 минут каждый регион получает около 1 000 x 300 = 300 000 запросов. Около 1% из них, порядка "
             "3 000, - бронирования. На каждое из них нужно правило."),
            ("A write that waits for the other region pays about 80 ms extra (one round trip). Normal local "
             "writes take a few ms.",
             "Запись, которая ждёт другой регион, платит около 80 мс сверху (один круг туда и обратно). Обычная "
             "локальная запись занимает несколько мс."),
        ],
    ),
    solutions=[
        dict(name=("Weak: one rule for the whole system", "Слабо: одно правило на всю систему"),
             text=("Pick one behaviour and apply it everywhere. There are two ways to do this, and both hurt.\n\n"
                   "Always available: each region accepts every write and syncs later. Ann gets seat 6A in New "
                   "York. Bob also gets 6A in Frankfurt, because he cannot see Ann's booking. When the link is back, "
                   "the system finds two owners for one seat.\n\n"
                   "Always consistent: each region refuses everything it cannot confirm with the other one. Nobody "
                   "double-books, but nobody can even open an event page for 5 minutes.",
                   "Выбрать одно поведение и применить везде. Есть два способа, и оба болезненны.\n\n"
                   "Всегда доступно: каждый регион принимает любые записи и синхронизируется позже. Аня получает "
                   "место 6A в Нью-Йорке. Боб тоже получает 6A во Франкфурте, потому что не видит бронь Ани. Когда "
                   "связь вернулась, система находит двух владельцев одного места.\n\n"
                   "Всегда согласованно: каждый регион отказывает во всём, что не может подтвердить вместе с "
                   "другим. Двойных броней нет, но целых 5 минут никто не может даже открыть страницу события."),
             points=[
                 ("The first option breaks the most important rule of a ticket shop.",
                  "Первый вариант нарушает главное правило магазина билетов."),
                 ("The second option turns a small network problem into a full outage of the product.",
                  "Второй вариант превращает небольшую сетевую проблему в полную остановку продукта."),
                 ("The real lesson: the right answer depends on the feature, not on the system.",
                  "Главный вывод: верный ответ зависит от функции, а не от системы в целом."),
             ]),
        dict(name=("Good: decide per feature", "Хорошо: решаем отдельно для каждой функции"),
             text=("Ask for every feature: \"Would it be a disaster if users briefly saw different data?\"\n\n"
                   "Booking a seat: yes, a disaster. So choose consistency. Every write for one event goes through "
                   "one leader (one authoritative copy). A region that cannot reach the leader answers \"try again "
                   "in a minute\" instead of guessing. Bob gets an error, but no seat is sold twice.\n\n"
                   "Showing a profile: no, harmless. So choose availability. Each region answers from its own "
                   "copy, and changes travel between regions in the background (asynchronous replication). Dave "
                   "sees the old name for a few minutes, then the new one.",
                   "Для каждой функции спрашиваем: \"Будет ли катастрофой, если пользователи ненадолго увидят "
                   "разные данные?\"\n\n"
                   "Бронирование места: да, катастрофа. Значит, выбираем согласованность. Все записи по одному "
                   "событию идут через одного лидера (одну главную копию). Регион, который не достаёт до лидера, "
                   "отвечает \"попробуйте через минуту\", а не гадает. Боб получит ошибку, но ни одно место не "
                   "продастся дважды.\n\n"
                   "Показ профиля: нет, это безвредно. Значит, выбираем доступность. Каждый регион отвечает из "
                   "своей копии, а изменения ходят между регионами в фоне (асинхронная репликация). Дима увидит "
                   "старое имя несколько минут, потом новое."),
             points=[
                 ("This is the answer interviewers want to hear: \"consistency for booking, availability for "
                  "browsing\".",
                  "Именно такой ответ хочет услышать интервьюер: \"согласованность для бронирования, доступность "
                  "для просмотра\"."),
                 ("It still has gaps: who is the leader if its region fails, and what happens to conflicting "
                  "profile edits?",
                  "Остаются пробелы: кто лидер, если упал его регион, и что делать с конфликтующими правками "
                  "профиля?"),
             ]),
        dict(name=("Strong: quorum for bookings, clear rules for profiles",
                   "Сильно: кворум для бронирований, чёткие правила для профилей"),
             text=("Remove the weak spot of a single leader with a quorum. Keep 3 copies of the booking data: "
                   "New York, Frankfurt and a third site. A write counts only when a majority (2 of 3) confirms it. "
                   "A read also asks 2 of 3. Because 2 + 2 is more than 3, every read touches at least one copy "
                   "that saw the last write.\n\n"
                   "In our partition, New York and the third site still talk (2 of 3), so New York keeps booking. "
                   "Frankfurt sees only itself (1 of 3), so it refuses. No seat is sold twice, and nobody needs a "
                   "special leader.\n\n"
                   "For profiles, keep async replication and add two rules. Read-your-own-writes: after Carol "
                   "edits her name, her own reads come from her region, so she sees her change at once. Conflicts: "
                   "if the same field is edited in both regions, the later timestamp wins (last write wins).",
                   "Убираем слабое место в виде единственного лидера с помощью кворума. Храним 3 копии данных "
                   "бронирований: Нью-Йорк, Франкфурт и третья площадка. Запись считается выполненной, только "
                   "когда её подтвердило большинство (2 из 3). Чтение тоже опрашивает 2 из 3. Поскольку 2 + 2 "
                   "больше 3, любое чтение заденет хотя бы одну копию, видевшую последнюю запись.\n\n"
                   "В нашем разрыве Нью-Йорк и третья площадка по-прежнему общаются (2 из 3), поэтому Нью-Йорк "
                   "продолжает бронировать. Франкфурт видит только себя (1 из 3) и отказывает. Ни одно место не "
                   "продаётся дважды, и особый лидер не нужен.\n\n"
                   "Для профилей оставляем асинхронную репликацию и добавляем два правила. Read-your-own-writes: "
                   "после правки имени Карина читает из своего региона и видит изменение сразу. Конфликты: если "
                   "одно поле поправили в обоих регионах, побеждает более поздняя метка времени (last write wins)."),
             points=[
                 ("Cost: every booking write waits for a second copy, so it takes about 80 ms instead of a few ms.",
                  "Цена: каждая запись брони ждёт вторую копию, поэтому занимает около 80 мс вместо нескольких."),
                 ("Last write wins can silently drop an edit. That is fine for a name, not for money.",
                  "Last write wins может молча потерять правку. Для имени это нормально, для денег - нет."),
             ]),
    ],
    deep_dives=[
        dict(title=("What do C, A and P really mean?", "Что на самом деле значат C, A и P?"),
             text=("The theorem has three letters.\n\n"
                   "Consistency (C): every read returns the most recent write, or an error. After Ann books 6A, no "
                   "one is told that 6A is free. (This is not the same word as the C in ACID databases.)\n\n"
                   "Availability (A): every request to a working node gets a real answer, not an error, even if the "
                   "answer may be a little old.\n\n"
                   "Partition tolerance (P): the system keeps working when messages between nodes are lost.\n\n"
                   "The claim: when a partition happens, you cannot have both C and A. You must refuse some "
                   "requests (keep C) or answer with possibly stale data (keep A). And P is not optional, "
                   "because networks do fail. So the real question is always: \"during a partition, do I prefer "
                   "C or A?\"",
                   "В теореме три буквы.\n\n"
                   "Consistency (C), согласованность: любое чтение возвращает самую свежую запись или ошибку. После "
                   "того как Аня забронировала 6A, никому не скажут, что 6A свободно. (Это не то же самое, что "
                   "буква C в ACID-базах.)\n\n"
                   "Availability (A), доступность: каждый запрос к рабочему узлу получает настоящий ответ, а не "
                   "ошибку, пусть даже ответ немного устарел.\n\n"
                   "Partition tolerance (P), устойчивость к разрыву: система продолжает работать, когда сообщения "
                   "между узлами теряются.\n\n"
                   "Утверждение: когда случился разрыв, нельзя иметь и C, и A одновременно. Нужно либо отказать "
                   "части запросов (сохранить C), либо ответить, возможно, устаревшими данными (сохранить A). А "
                   "P не обсуждается, потому что сети ломаются. Поэтому настоящий вопрос всегда такой: \"во время "
                   "разрыва я предпочитаю C или A?\""),
             points=[
                 ("Without a partition you can have both C and A. The choice appears only when the network "
                  "breaks.",
                  "Без разрыва можно иметь и C, и A. Выбор появляется, только когда ломается сеть."),
                 ("A single-node database has no partition, so it is \"consistent\", but one failure stops it. "
                  "That is the same trade-off in another form.",
                  "У базы на одном узле нет разрыва, поэтому она \"согласованная\", но любой отказ её "
                  "останавливает. Это тот же компромисс в другом виде."),
             ]),
        dict(title=("Consistency is a scale, not a switch", "Согласованность - это шкала, а не переключатель"),
             text=("\"Consistent\" usually means strong consistency, the most expensive level. There are cheaper "
                   "levels, and picking the right one is a senior skill.\n\n"
                   "Strong: every read sees the latest write. Needed for balances and seats.\n\n"
                   "Read-your-own-writes: you always see your own edit at once, others may lag. Good for "
                   "profile pages.\n\n"
                   "Causal: if B is a reply to A, everyone sees A before B. Good for comments.\n\n"
                   "Eventual: if no one writes for a while, all copies become equal. The default of most "
                   "distributed databases, and what you choose when you choose availability.",
                   "\"Согласованность\" обычно означает сильную согласованность, самый дорогой уровень. Есть и "
                   "более дешёвые, и умение выбрать нужный - навык уровня senior.\n\n"
                   "Сильная: любое чтение видит последнюю запись. Нужна для балансов и мест.\n\n"
                   "Read-your-own-writes: свою правку вы видите сразу, остальные могут отставать. Хорошо для "
                   "страниц профиля.\n\n"
                   "Причинная (causal): если B - ответ на A, все видят A раньше B. Хорошо для комментариев.\n\n"
                   "Итоговая (eventual): если какое-то время никто не пишет, все копии становятся равными. "
                   "Значение по умолчанию у большинства распределённых баз, и именно это вы выбираете, выбирая "
                   "доступность."),
             points=[
                 ("Interview move: say which level each feature needs and why. \"Seats: strong. Profile: "
                  "read-your-own-writes. Like counters: eventual.\"",
                  "Приём на интервью: скажите, какой уровень нужен каждой функции и почему. \"Места: сильная. "
                  "Профиль: read-your-own-writes. Счётчики лайков: итоговая.\""),
             ]),
        dict(title=("How do we build the consistent path and the available path?",
                    "Как построить согласованный и доступный пути?"),
             text=("Consistent path (CP). Options: one primary database and no distributed copies for this data; a "
                   "leader with followers that must confirm; a quorum (majority) as in our design; or a "
                   "distributed transaction (two-phase commit) across several stores. All of them make the system "
                   "refuse requests it cannot confirm, and all add latency. Typical technology: PostgreSQL, "
                   "Google Spanner, DynamoDB in strong-consistency mode.\n\n"
                   "Available path (AP). Options: many replicas with asynchronous replication, so any replica can "
                   "answer; change data capture (CDC) that streams changes from the main database to caches and "
                   "other copies; a rule for conflicts, such as last write wins. Typical technology: Cassandra, "
                   "DynamoDB across several zones, Redis clusters.\n\n"
                   "Most real databases let you pick per query. So you can choose per feature, as we did.",
                   "Согласованный путь (CP). Варианты: одна главная база без распределённых копий для этих "
                   "данных; лидер с последователями, которые должны подтвердить запись; кворум (большинство), как в "
                   "нашем дизайне; или распределённая транзакция (двухфазный коммит) на нескольких хранилищах. "
                   "Все они заставляют систему отказывать в том, что нельзя подтвердить, и все добавляют "
                   "задержку. Типичные технологии: PostgreSQL, Google Spanner, DynamoDB в режиме сильной "
                   "согласованности.\n\n"
                   "Доступный путь (AP). Варианты: много реплик с асинхронной репликацией, чтобы отвечала любая; "
                   "change data capture (CDC), который стримит изменения из основной базы в кэши и другие копии; "
                   "правило для конфликтов, например last write wins. Типичные технологии: Cassandra, DynamoDB в "
                   "нескольких зонах, кластеры Redis.\n\n"
                   "Большинство реальных баз позволяют выбирать режим на каждый запрос. Поэтому выбирать можно "
                   "по функциям, как мы и сделали."),
             points=[
                 ("Two-phase commit is the heavy tool: if the coordinator dies mid-way, other nodes wait. Use it "
                  "only when you must.",
                  "Двухфазный коммит - тяжёлый инструмент: если координатор умер на середине, остальные ждут. "
                  "Применяйте, только когда без него нельзя."),
                 ("After the partition heals, replicas exchange missing changes and apply the conflict rule.",
                  "После восстановления связи реплики обмениваются недостающими изменениями и применяют правило "
                  "для конфликтов."),
             ]),
    ],
    hints=[
        ("In the booking case, what happens if both regions accept the write? What if neither does?",
         "Что будет с бронированием, если оба региона примут запись? А если ни один не примет?"),
        ("Which of the two examples would be a disaster if users saw different data, and which would not?",
         "Какой из двух примеров станет катастрофой, если пользователи увидят разные данные, а какой нет?"),
        ("How can three copies decide who may continue during a partition, without a special leader?",
         "Как три копии могут решить, кто продолжает работать при разрыве, без особого лидера?"),
        ("After the link returns, two profile edits conflict. What rule do you choose, and what does it lose?",
         "Связь вернулась, и две правки профиля конфликтуют. Какое правило вы выберете и что оно теряет?"),
    ],
    rubric=[
        ("Junior: explains C, A and P in simple words and sees that stale data and an error are the two choices.",
         "Начинающий: простыми словами объясняет C, A и P и видит, что выбор - это устаревшие данные или ошибка."),
        ("Mid-level: says P is not optional, then picks consistency for bookings and availability for profiles, "
         "with reasons.",
         "Middle: говорит, что P не обсуждается, и выбирает согласованность для бронирований и доступность для "
         "профилей с обоснованием."),
        ("Senior: designs a quorum (2 of 3), explains why 2 + 2 > 3, and names the consistency levels "
         "(read-your-own-writes, causal, eventual).",
         "Senior: проектирует кворум (2 из 3), объясняет, почему 2 + 2 > 3, и называет уровни согласованности "
         "(read-your-own-writes, causal, eventual)."),
        ("Staff: discusses latency cost, conflict rules and recovery after a partition, and chooses technologies "
         "per feature.",
         "Staff: обсуждает цену по задержке, правила конфликтов и восстановление после разрыва и выбирает "
         "технологии под каждую функцию."),
    ],
    pitfalls=[
        ("Saying \"we pick 2 of 3\" and choosing C and A without P. Partitions are not optional.",
         "Говорить \"выбираем 2 из 3\" и брать C и A без P. Разрыв сети нельзя исключить."),
        ("Mixing up CAP consistency with ACID consistency. They are different ideas.",
         "Путать согласованность из CAP с согласованностью из ACID. Это разные идеи."),
        ("Choosing one answer for the whole product instead of feature by feature.",
         "Выбирать один ответ для всего продукта вместо выбора по функциям."),
        ("Forgetting the cost of consistency: more latency, and errors for some users during a partition.",
         "Забыть про цену согласованности: больше задержка и ошибки для части пользователей при разрыве."),
    ],
    followups=[
        ("How would your design change if there were five regions instead of two?",
         "Как изменится дизайн, если регионов не два, а пять?"),
        ("How do you detect that a partition has happened, and how do you avoid two leaders (split brain)?",
         "Как обнаружить, что случился разрыв, и как избежать двух лидеров (split brain)?"),
        ("Which consistency level would you pick for a like counter, and why?",
         "Какой уровень согласованности вы выберете для счётчика лайков и почему?"),
    ],
    figures=[
        dict(svg=arch({"a": (0, 0, "Ann", "client"), "ny": (0, 1.1, "New York\ncopy", "db"),
                       "f": (2, 1.1, "Frankfurt\ncopy", "db"), "b": (2, 0, "Bob", "client")},
                      [("a", "ny", "book 6A"), ("b", "f", "book 6A?"), ("ny", "f", "link down", "dash both")],
                      cw=190, rh=96, bh=54),
             caption=("Two copies and a broken link. Both sides are alive, but they cannot talk to each other.",
                      "Две копии и оборванная линия. Обе стороны живы, но связаться друг с другом не могут."),
             after="question"),
        dict(svg=sequence(["Ann (NY)", "New York", "Frankfurt", "Bob (FRA)"],
                          [(0, 1, "book 6A"), (1, 0, "ok", "dash"), (1, 2, "replicate (lost)", "dash"),
                           (3, 2, "book 6A"), (2, 3, "ok!?", "dash")]),
             caption=("\"Always available\": both regions say yes, so seat 6A has two owners.",
                      "\"Всегда доступно\": оба региона говорят да, и у места 6A два владельца."),
             after=1),
        dict(svg=arch({"ny": (0, 1, "New York\n(copy 1)", "db"), "t": (1, 0, "Third site\n(copy 3)", "db"),
                       "f": (2, 1, "Frankfurt\n(copy 2)", "db")},
                      [("ny", "t", "vote", "both"), ("ny", "f", "link down", "dash"), ("t", "f", "link down", "dash")],
                      [(0, 0, 2, 2, "majority: 2 of 3 -> books")], cw=200, rh=96, bh=54),
             caption=("Quorum: New York and the third site still form a majority (2 of 3). Frankfurt is alone (1 of "
                      "3) and refuses to book.",
                      "Кворум: Нью-Йорк и третья площадка по-прежнему большинство (2 из 3). Франкфурт один (1 из 3) "
                      "и отказывает в бронировании."),
             after=3),
        dict(svg=_grid([["Level", "What you see", "Use it for"],
                        ["Strong", "always the latest write", "seats, balances"],
                        ["Read-your-own-writes", "your own edit at once", "profile page"],
                        ["Causal", "a reply after its post", "comments"],
                        ["Eventual", "same data after a while", "likes, views, feeds"]],
                       [150, 190, 170]),
             caption=("Consistency levels from strongest (and slowest) to weakest (and fastest).",
                      "Уровни согласованности от самого сильного (и медленного) до самого слабого (и быстрого)."),
             after="d2"),
        dict(svg=sequence(["Bob (FRA)", "Frankfurt", "NY + 3rd site"],
                          [(0, 1, "book 6A"), (1, 2, "2nd vote? no link"), (1, 0, "503: try again soon", "dash"),
                           (0, 1, "open Carol's profile"), (1, 0, "old name (own copy)", "dash")]),
             caption=("During the partition Frankfurt refuses the booking (consistency) but still shows the "
                      "profile (availability).",
                      "Во время разрыва Франкфурт отказывает в бронировании (согласованность), но профиль всё же "
                      "показывает (доступность)."),
             after="d3"),
    ],
)
