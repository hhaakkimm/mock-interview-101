"""Strava (Medium). Shape follows s18_bitly.py."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Fitness tracking", "Offline-first client", "Write scaling", "Leaderboard"],
    title=("Design Strava", "Дизайн Strava"),
    statement=(
        "Design a fitness app like Strava. A user starts a run or a bike ride on their phone, can pause and "
        "resume it, and saves it at the end. While moving, the app shows the route, distance and time. Later the "
        "user can open their own finished activities and the activities of their friends.\n\n"
        "Many athletes train in places with no network, such as forests and mountains. The app must still work.",
        "Спроектируйте фитнес-приложение вроде Strava. Пользователь запускает на телефоне пробежку или "
        "велопрогулку, может ставить на паузу и продолжать, а в конце сохраняет. Во время движения приложение "
        "показывает маршрут, расстояние и время. Позже пользователь может открыть свои завершённые тренировки "
        "и тренировки друзей.\n\n"
        "Многие тренируются там, где нет сети: в лесу и в горах. Приложение всё равно должно работать.",
    ),
    examples="""\
Scale / Масштаб:
  10M concurrent activities / 10 млн одновременных тренировок
  ~100M activities per day / ~100 млн тренировок в день
  GPS point every ~3 seconds, ~30 min per activity / GPS-точка каждые ~3 с, ~30 мин на тренировку
  works with no network / работает без сети""",
    clarify=[
        ("Which activities? Only running and cycling. Friend management, login, comments and likes are out of "
         "scope.",
         "Какие тренировки? Только бег и велосипед. Управление друзьями, вход в аккаунт, комментарии и лайки - "
         "за рамками."),
        ("What matters more, availability or consistency? Availability. Losing a run is worse than showing a "
         "friend's run a few seconds late.",
         "Что важнее: доступность или согласованность? Доступность. Потерять тренировку хуже, чем показать "
         "тренировку друга на пару секунд позже."),
        ("Must the app work offline? Yes. Statistics on the phone must be accurate and up to date even with no "
         "connection.",
         "Должно ли приложение работать офлайн? Да. Статистика на телефоне должна быть точной и свежей даже "
         "без связи."),
        ("Do friends need to watch a run live? Not in the core version. We can add it as an extension.",
         "Нужно ли друзьям смотреть тренировку вживую? В основной версии нет. Это можно добавить как "
         "расширение."),
    ],
    requirements=dict(
        functional=[
            ("Start, pause, stop and save a run or a ride.",
             "Начать, поставить на паузу, остановить и сохранить пробежку или поездку."),
            ("While moving, see route, distance and time.",
             "Во время движения видеть маршрут, расстояние и время."),
            ("View details of my finished activities and my friends' activities.",
             "Смотреть подробности своих завершённых тренировок и тренировок друзей."),
        ],
        nonfunctional=[
            ("Highly available: availability matters more than consistency.",
             "Высокая доступность: она важнее согласованности."),
            ("Works in remote areas without network.",
             "Работает в удалённых местах без сети."),
            ("Accurate, up-to-date local statistics during the activity.",
             "Точная и актуальная локальная статистика во время тренировки."),
            ("Scale to 10 million concurrent activities.",
             "Масштаб: 10 млн одновременных тренировок."),
        ],
        estimates=[
            ("If every GPS point goes to the server: 10M concurrent activities / 3 seconds is about 3.3M "
             "requests per second. Far too many.",
             "Если каждая GPS-точка уходит на сервер: 10 млн одновременных тренировок / 3 секунды - около "
             "3,3 млн запросов в секунду. Слишком много."),
            ("If the phone uploads once at the end: about 100M activities per day, about 1,200 uploads per "
             "second on average. This is 100x or more below the naive design.",
             "Если телефон загружает один раз в конце: около 100 млн тренировок в день, около 1 200 загрузок "
             "в секунду в среднем. Это в 100 раз и больше меньше, чем в наивном варианте."),
            ("Storage per activity: metadata about 100 bytes. A route has 30 min x 60 / 3 s = 600 points, each "
             "latitude + longitude + timestamp = 3 x 8 = 24 bytes, so 600 x 24 B is about 15 KB.",
             "Хранилище на тренировку: метаданные около 100 байт. В маршруте 30 мин x 60 / 3 с = 600 точек, "
             "каждая широта + долгота + время = 3 x 8 = 24 байта, итого 600 x 24 Б - около 15 КБ."),
            ("Per year: 100M x 365 = 36.5B activities x 15 KB is about 550 TB. Big but manageable with sharding "
             "and tiering.",
             "В год: 100 млн x 365 = 36,5 млрд тренировок x 15 КБ - около 550 ТБ. Много, но управляемо с "
             "шардированием и многоуровневым хранением."),
        ],
    ),
    api=dict(
        text=("One endpoint creates an activity, one changes its state, one adds route points, and two read. "
              "`PATCH` changes only the fields we send (`PUT` would replace the whole object). Sharing with "
              "friends needs no endpoint of its own: when the state becomes `COMPLETE` the activity shows up "
              "in friends' lists.",
              "Один запрос создаёт тренировку, один меняет её состояние, один добавляет точки маршрута, и два "
              "читают. `PATCH` меняет только присланные поля (`PUT` заменил бы весь объект). Отдельный запрос "
              "для друзей не нужен: когда состояние становится `COMPLETE`, тренировка появляется в списках "
              "друзей."),
        code="""\
POST  /activities                       { "type": "RUN" | "RIDE" }  -> Activity
PATCH /activities/{id}                  { "state": "STARTED|PAUSED|COMPLETE" }
POST  /activities/{id}/routes           { "locations": [ {lat, lng, ts}, ... ] }

GET /activities?mode=USER|FRIENDS&page=&pageSize=   -> short Activity list
GET /activities/{id}                                -> full Activity with route""",
    ),
    data_model=dict(
        text=("Time is kept as a log of (state, timestamp) pairs, not as one start time. Pauses are then easy: "
              "for STARTED 0:00, PAUSED 0:10, RESUMED 0:15, STOPPED 0:20 the active time is "
              "10 + 5 = 15 minutes. The log also lets us show total time vs active time later.",
              "Время хранится как журнал пар (состояние, время), а не как одно время старта. Паузы тогда "
              "считаются просто: для STARTED 0:00, PAUSED 0:10, RESUMED 0:15, STOPPED 0:20 активное время "
              "10 + 5 = 15 минут. Журнал также позволит позже показать общее и активное время."),
        code="""\
activities   (id, user_id, type, state, distance_m, duration_s, completed_at)
state_log    (activity_id, state, timestamp)
route_points (activity_id, ts, lat, lng)          -- ~600 per activity
friends      (user_id, friend_id)                 -- PK (user_id, friend_id), both directions""",
    ),
    solutions=[
        dict(name=("Weak: the phone streams every GPS point to the server",
                   "Слабо: телефон шлёт каждую GPS-точку на сервер"),
             text=("The app reads GPS every 2-5 seconds and sends each point with `POST /routes`. The server "
                   "stores it, adds the distance to the previous point (using the Haversine formula, which "
                   "gives the distance between two latitude/longitude points on a sphere), and the app asks "
                   "the server for the stats to show.\n\n"
                   "It is simple, and it fails the offline and scale requirements.",
                   "Приложение читает GPS каждые 2-5 секунд и отправляет каждую точку через `POST /routes`. "
                   "Сервер сохраняет её, прибавляет расстояние до предыдущей точки (по формуле гаверсинуса, "
                   "которая даёт расстояние между двумя точками широта/долгота на сфере), а приложение "
                   "спрашивает у сервера статистику для показа.\n\n"
                   "Просто, но не проходит ни по офлайну, ни по масштабу."),
             points=[
                 ("No network, no tracking. A runner in a forest gets nothing.",
                  "Нет сети - нет трекинга. Бегун в лесу не получит ничего."),
                 ("About 3.3M requests per second for 10M concurrent activities.",
                  "Около 3,3 млн запросов в секунду на 10 млн одновременных тренировок."),
                 ("Stats on screen depend on network latency and jump around.",
                  "Статистика на экране зависит от задержки сети и скачет."),
             ]),
        dict(name=("Good: record on the phone, upload when done",
                   "Хорошо: записываем на телефоне, загружаем по окончании"),
             text=("Treat the phone as an active part of the system. It has GPS, memory and storage. The app "
                   "records GPS points in an in-memory buffer, computes distance and time locally, and shows "
                   "them instantly. Every ~10 seconds the buffer is saved to the phone's storage, so a dead "
                   "battery loses at most 10 seconds.\n\n"
                   "When the activity is saved and the phone is online, the app uploads everything in one "
                   "request. The backend becomes simple: an `Activity Service` and a database.",
                   "Считаем телефон активной частью системы. В нём есть GPS, память и хранилище. Приложение "
                   "записывает GPS-точки в буфер в памяти, считает расстояние и время локально и сразу "
                   "показывает. Раз в ~10 секунд буфер сохраняется в хранилище телефона, поэтому севшая батарея "
                   "теряет максимум 10 секунд.\n\n"
                   "Когда тренировка сохранена и телефон в сети, приложение загружает всё одним запросом. "
                   "Бэкенд получается простым: `Activity Service` и база данных."),
             points=[
                 ("Works offline, saves battery and bandwidth, and cuts server requests by 100x or more.",
                  "Работает офлайн, экономит батарею и трафик и сокращает число запросов к серверу в 100 раз и "
                  "больше."),
                 ("Still open: 550 TB per year of storage, and friends cannot watch live.",
                  "Остаётся открытым: 550 ТБ хранилища в год, а друзья не могут смотреть вживую."),
             ]),
        dict(name=("Strong: local-first, sharded and tiered storage, polling for live",
                   "Сильно: local-first, шарды и многоуровневое хранение, опрос для live"),
             text=("Keep the local-first client. Upload in chunks for long activities, and also in the "
                   "background when a connection appears, with an upload id so a repeated chunk is ignored.\n\n"
                   "On the server, shard the database by completion time (most queries want recent "
                   "activities) and move old data to cheaper storage: hot (recent), warm (3-12 months), cold "
                   "(over a year, an archive like S3). Add a cache only if read load shows the need. Live "
                   "sharing and the leaderboard are added as extensions, below.",
                   "Оставляем клиент local-first. Для длинных тренировок загружаем частями, а ещё в фоне, когда "
                   "появляется связь, с id загрузки, чтобы повторная часть игнорировалась.\n\n"
                   "На сервере шардируем базу по времени завершения (большинство запросов про свежие "
                   "тренировки) и переносим старые данные в более дешёвое хранилище: горячее (свежие), тёплое "
                   "(3-12 месяцев), холодное (старше года, архив вроде S3). Кэш добавляем, только если нагрузка "
                   "на чтение покажет необходимость. Live-показ и таблица лидеров добавляются как расширения, "
                   "ниже."),
             points=[
                 ("The database choice hardly matters here. Throughput is low and data is lightly relational, "
                  "so any mainstream database works.",
                  "Выбор базы здесь почти не важен. Нагрузка небольшая, данные слабо связаны, подойдёт любая "
                  "популярная база."),
                 ("Services stay a single monolith for now: scale it horizontally, split it only when needed.",
                  "Сервис пока остаётся одним монолитом: масштабируем горизонтально, делим только при "
                  "необходимости."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we track activities offline?", "Как вести тренировку без сети?"),
             text=("The key idea: if friends do not need to watch live, the phone does not need the server "
                   "during the activity at all.\n\n"
                   "Steps. 1) Read GPS at a fixed interval (about 2 s for a ride, 5 s for a run) using the "
                   "phone's location services. 2) Append each point to an in-memory buffer. 3) Every ~10 "
                   "seconds save the buffer to local storage (a local database), so shutdown or an empty "
                   "battery loses little. 4) When the app reopens, load saved data first and continue. 5) When "
                   "the activity is done and the phone is online, upload everything. 6) Delete the local copy "
                   "only after the server confirms it saved the data.\n\n"
                   "Why it helps: no dependence on network, the numbers on screen are instant and accurate "
                   "(they never wait for the network), and server traffic drops by 100x or more.",
                   "Ключевая идея: если друзьям не нужно смотреть вживую, телефону вообще не нужен сервер "
                   "во время тренировки.\n\n"
                   "Шаги. 1) Читаем GPS с фиксированным интервалом (около 2 с для велосипеда, 5 с для бега) "
                   "через службы геолокации телефона. 2) Добавляем каждую точку в буфер в памяти. 3) Раз в "
                   "~10 секунд сохраняем буфер в локальное хранилище (локальную базу), чтобы выключение или "
                   "севшая батарея стоили немногого. 4) При повторном открытии приложения сначала загружаем "
                   "сохранённое и продолжаем. 5) Когда тренировка завершена и телефон в сети, загружаем всё. "
                   "6) Локальную копию удаляем только после того, как сервер подтвердил сохранение.\n\n"
                   "Чем это помогает: нет зависимости от сети, цифры на экране мгновенные и точные (они не "
                   "ждут сеть), а трафик на сервер падает в 100 раз и больше."),
             points=[
                 ("Balance the GPS rate against battery life.",
                  "Баланс между частотой GPS и временем работы батареи."),
                 ("For very long activities, upload in chunks.",
                  "Для очень длинных тренировок загружайте частями."),
             ]),
        dict(title=("How do we scale to 10M concurrent activities and 550 TB a year?",
                    "Как масштабироваться до 10 млн одновременных тренировок и 550 ТБ в год?"),
             text=("First, local-first already cut the load: about 1,200 uploads per second instead of "
                   "millions of point updates. The backend now needs little.\n\n"
                   "Storage is the real number. 100M activities per day x 365 = 36.5B per year. Each is "
                   "about 15 KB (600 points x 24 bytes) + 100 bytes, so about 550 TB per year. Three tools:\n\n"
                   "- Shard by completion time, because users mostly look at recent activities.\n"
                   "- Tier the data: hot, warm, cold. Nobody opens a run from five years ago often.\n"
                   "- Cache popular activities if reads become slow (not a priority, read load is low).",
                   "Во-первых, local-first уже снизил нагрузку: около 1 200 загрузок в секунду вместо миллионов "
                   "обновлений точек. Бэкенду теперь нужно немного.\n\n"
                   "Реальная цифра - хранилище. 100 млн тренировок в день x 365 = 36,5 млрд в год. Каждая около "
                   "15 КБ (600 точек x 24 байта) + 100 байт, итого около 550 ТБ в год. Три инструмента:\n\n"
                   "- Шардирование по времени завершения, потому что в основном смотрят свежие тренировки.\n"
                   "- Многоуровневое хранение: горячее, тёплое, холодное. Тренировку пятилетней давности "
                   "открывают редко.\n"
                   "- Кэш популярных тренировок, если чтение станет медленным (не приоритет, нагрузка на "
                   "чтение низкая)."),
             points=[
                 ("Uploads are idempotent (safe to repeat): use the activity id and chunk number, so a retry "
                  "never duplicates points.",
                  "Загрузки идемпотентны (безопасны при повторе): используйте id тренировки и номер части, "
                  "тогда повтор не дублирует точки."),
             ]),
        dict(title=("How can friends follow a run live?", "Как друзьям следить за пробежкой вживую?"),
             text=("Now the phone must send an update every 2-5 seconds while the local logic stays the same. "
                   "The server stores each update. Friends need to see it quickly.\n\n"
                   "WebSocket or SSE with pub/sub works, but it is probably over-engineering. Two facts make "
                   "plain polling enough. First, updates are predictable: the next one comes in 2-5 seconds. "
                   "Second, nobody needs exact precision: a delay of a few seconds is fine. So the friend's app "
                   "asks for new points at the same interval.\n\n"
                   "A nice trick: show the athlete a few seconds in the past (one or two update intervals, "
                   "5-10 s). The extra buffer makes the dot move smoothly instead of jumping.",
                   "Теперь телефон должен отправлять обновление каждые 2-5 секунд, а локальная логика остаётся "
                   "прежней. Сервер сохраняет каждое обновление. Друзьям нужно видеть его быстро.\n\n"
                   "WebSocket или SSE с pub/sub подойдут, но это, скорее всего, излишество. Два факта делают "
                   "достаточным обычный опрос. Первый: обновления предсказуемы, следующее придёт через 2-5 "
                   "секунд. Второй: точность до секунды никому не нужна, задержка в несколько секунд допустима. "
                   "Поэтому приложение друга просто запрашивает новые точки с тем же интервалом.\n\n"
                   "Хороший приём: показывать спортсмена на несколько секунд в прошлом (один-два интервала, "
                   "5-10 с). Дополнительный буфер делает движение точки плавным, а не прыгающим."),
             points=[
                 ("Know when a heavy real-time pattern is not needed. It is a sign of seniority.",
                  "Умение понять, когда тяжёлый real-time паттерн не нужен, - признак опыта."),
             ]),
        dict(title=("How do we build a leaderboard of top athletes?",
                    "Как сделать таблицу лидеров лучших спортсменов?"),
             text=("Example: top runners by total distance, filtered by country.\n\n"
                   "Level 1: `SELECT user, SUM(distance) ... GROUP BY user ORDER BY total DESC` over all "
                   "activities. Correct, but it scans millions of rows on every request.\n\n"
                   "Level 2: a background job pre-computes totals into a `leaderboard` table, for example "
                   "daily. Reads are fast, but the board is stale and the right update frequency is hard to "
                   "pick.\n\n"
                   "Level 3: a Redis sorted set (a set where every member has a score, and Redis keeps it "
                   "sorted). Member = user id, score = total distance. When an activity is saved: "
                   "`ZINCRBY leaderboard:run:global distance user`. Filters become more sets, such as "
                   "`leaderboard:run:USA`, updated at the same time. For time windows, keep a set of "
                   "activities by timestamp plus a hash with their distance.",
                   "Пример: лучшие бегуны по суммарной дистанции с фильтром по стране.\n\n"
                   "Уровень 1: `SELECT user, SUM(distance) ... GROUP BY user ORDER BY total DESC` по всем "
                   "тренировкам. Верно, но при каждом запросе перебираются миллионы строк.\n\n"
                   "Уровень 2: фоновая задача заранее считает суммы в таблицу `leaderboard`, например раз в "
                   "сутки. Чтение быстрое, но таблица устаревшая, а подобрать частоту обновления сложно.\n\n"
                   "Уровень 3: сортированное множество Redis (множество, где у каждого элемента есть score, а "
                   "Redis хранит его отсортированным). Элемент - id пользователя, score - суммарная "
                   "дистанция. При сохранении тренировки: `ZINCRBY leaderboard:run:global distance user`. "
                   "Фильтры - это дополнительные множества, например `leaderboard:run:USA`, которые "
                   "обновляются одновременно. Для временных окон храним множество тренировок по времени плюс "
                   "хеш с их дистанцией."),
             points=[
                 ("Redis can be rebuilt from the database, so it does not need to be the source of truth.",
                  "Redis можно пересобрать из базы, поэтому он не обязан быть источником истины."),
             ]),
    ],
    hints=[
        ("Does the server really need to know the position of every runner every 3 seconds? Who else has a GPS "
         "and a clock?",
         "Правда ли серверу нужно знать позицию каждого бегуна каждые 3 секунды? У кого ещё есть GPS и часы?"),
        ("A runner pauses for 5 minutes. Why does a single start timestamp give the wrong time?",
         "Бегун встал на паузу на 5 минут. Почему одного времени старта недостаточно для правильного "
         "времени?"),
        ("The phone dies in a tunnel. What do you lose and how do you lose less?",
         "Телефон сел в туннеле. Что мы теряем и как потерять меньше?"),
        ("Friends watch a run live. Do you really need WebSocket? What do you know about when the next update "
         "arrives?",
         "Друзья смотрят пробежку вживую. Правда ли нужен WebSocket? Что вы знаете о том, когда придёт "
         "следующее обновление?"),
    ],
    rubric=[
        ("Junior: the endpoints, activity and route tables, and a simple server that stores each GPS point.",
         "Начинающий: запросы, таблицы тренировок и маршрутов и простой сервер, хранящий каждую GPS-точку."),
        ("Mid-level: a state log for pauses, Haversine distance, and the local-first idea once prompted.",
         "Middle: журнал состояний для пауз, расстояние по формуле гаверсинуса и идея local-first после "
         "подсказки."),
        ("Senior: leads with local-first, does the storage math (550 TB per year), shards by time and "
         "tiers data, and explains why polling beats WebSockets for live sharing.",
         "Senior: сам предлагает local-first, считает хранилище (550 ТБ в год), шардирует по времени, "
         "делает многоуровневое хранение и объясняет, почему опрос лучше WebSocket для live-показа."),
        ("Staff: idempotent chunked uploads, battery and GPS-rate trade-offs, Redis leaderboards with filters "
         "and time windows, and knowing what not to build.",
         "Staff: идемпотентные загрузки по частям, компромиссы батареи и частоты GPS, лидерборды в Redis с "
         "фильтрами и временными окнами и понимание, что строить не надо."),
    ],
    pitfalls=[
        ("Sending every GPS point to the server and ignoring the phone's power.",
         "Отправлять на сервер каждую GPS-точку и игнорировать возможности телефона."),
        ("Using one start timestamp, so paused time counts as active.",
         "Хранить одно время старта: время паузы засчитывается как активное."),
        ("Reaching for WebSockets and microservices where polling and one service are enough.",
         "Хвататься за WebSocket и микросервисы там, где хватит опроса и одного сервиса."),
        ("Deleting the local data before the server confirms the upload.",
         "Удалять локальные данные до подтверждения загрузки сервером."),
    ],
    followups=[
        ("How would you detect and fix GPS errors, such as jumps of 500 meters?",
         "Как находить и исправлять ошибки GPS, например скачки на 500 метров?"),
        ("How would you show a heat map of popular routes?",
         "Как показать тепловую карту популярных маршрутов?"),
        ("How would you recommend segments or compete on a stretch of road?",
         "Как бы вы сделали сегменты и соревнование на участке дороги?"),
    ],
    figures=[
        dict(svg=arch({"p": (0, 0, "Phone", "client"), "s": (1.4, 0, "Server"), "d": (2.8, 0, "Database", "db")},
                      [("p", "s", "every 3 s: POST point", "both"), ("s", "d", "insert", "both")], cw=185),
             caption=("The weak design: every GPS point crosses the network. 10M activities every 3 s is about "
                      "3.3M requests per second.",
                      "Слабый вариант: каждая GPS-точка идёт по сети. 10 млн тренировок раз в 3 с - около "
                      "3,3 млн запросов в секунду."),
             after=1),
        dict(svg=arch({"b": (0, 0, "Phone memory\n(buffer)", "client"), "l": (1.4, 0, "Phone storage\n(every 10 s)", "db"),
                       "s": (0, 1.3, "Activity\nservice", "worker"), "d": (1.4, 1.3, "Database", "db")},
                      [("b", "l", "save"), ("b", "s", "when done: 1 upload"), ("s", "d", "insert")], cw=185),
             caption=("Local-first: points stay on the phone, are saved every 10 s, and go to the server in one "
                      "upload when the activity is done.",
                      "Local-first: точки остаются на телефоне, сохраняются каждые 10 с и уходят на сервер "
                      "одной загрузкой, когда тренировка завершена."),
             after=2),
        dict(svg=sequence(["GPS", "Phone", "Server"],
                          [(0, 1, "point (every 2-5 s)"), (1, 1, "update distance, time"), (1, 1, "save every 10 s"),
                           (1, 1, "offline: keep recording"), (1, 2, "online + done: upload all"),
                           (2, 1, "saved OK", "dash"), (1, 1, "delete local copy")], cw=160),
             caption=("One activity on the phone. The server is involved only at the end.",
                      "Одна тренировка на телефоне. Сервер участвует только в конце."),
             after="d1"),
        dict(svg=arch({"c": (0, 0.7, "Phone\n(athlete)", "client"), "lb": (1.3, 0.7, "Load\nbalancer", "lb"),
                       "a": (2.6, 0.7, "Activity\nservice", "worker"),
                       "h": (3.9, 0, "Hot DB\n(recent shards)", "db"), "w": (3.9, 0.9, "Warm\nstorage", "db"),
                       "z": (3.9, 1.8, "Cold archive\n(S3)", "blob"), "r": (2.6, 1.8, "Redis\nleaderboard", "cache")},
                      [("c", "lb"), ("lb", "a"), ("a", "h"), ("a", "w", "", "dash"), ("a", "z", "age out", "dash"),
                       ("a", "r", "ZINCRBY")], cw=125),
             caption=("Strong design: a stateless service, a database sharded by completion time, tiered "
                      "storage for older data and a Redis leaderboard.",
                      "Сильное решение: сервис без состояния, база с шардами по времени завершения, "
                      "многоуровневое хранение старых данных и лидерборд в Redis."),
             after=3),
        dict(svg=sequence(["Athlete phone", "Server", "Friend phone"],
                          [(0, 1, "point t=10"), (2, 1, "poll since t=5"), (1, 2, "points up to t=10", "dash"),
                           (0, 1, "point t=15"), (2, 1, "poll since t=10"), (1, 2, "point t=15", "dash")], cw=160),
             caption=("Live sharing by polling: the friend asks for new points at the athlete's own update "
                      "interval and displays them with a small delay.",
                      "Live-показ через опрос: друг запрашивает новые точки с тем же интервалом, что и "
                      "спортсмен, и показывает их с небольшой задержкой."),
             after="d3"),
    ],
)
