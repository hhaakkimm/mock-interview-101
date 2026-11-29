"""Online chess (Hard). Shape follows s18_bitly.py."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Online chess", "WebSockets", "Matchmaking", "Leaderboard"],
    title=("Design Online Chess", "Онлайн-шахматы"),
    statement=(
        "Design a site like Chess.com or Lichess. A player presses \"Find a game\" and is paired with an opponent "
        "of similar skill. They play a real-time game with a clock for each player. At the end, ratings change "
        "and a global leaderboard shows who is on top.\n\n"
        "We support one format: 3-minute blitz. Each player has 3 minutes in total, and a clock runs only on "
        "their own turn. The server checks every move and owns both clocks, so nobody can cheat by telling the "
        "server a fake move or a fake time.",
        "Спроектируйте сайт вроде Chess.com или Lichess. Игрок нажимает \"Найти игру\" и получает соперника "
        "примерно своего уровня. Они играют партию в реальном времени, у каждого свои часы. В конце меняются "
        "рейтинги, а глобальная таблица лидеров показывает, кто впереди.\n\n"
        "Поддерживаем один формат: блиц на 3 минуты. У каждого игрока 3 минуты на всю партию, часы идут только "
        "на его ходу. Сервер проверяет каждый ход и сам владеет обоими часами, поэтому обмануть его фальшивым "
        "ходом или фальшивым временем нельзя.",
    ),
    examples="""\
Scale / Масштаб:
  10M registered players / 10 млн зарегистрированных игроков
  500K concurrent games = 1M WebSocket connections / 500 тыс. одновременных партий = 1 млн соединений
  a move reaches the opponent < 200 ms / ход доходит до соперника < 200 мс
  game state: consistency over availability / состояние партии: консистентность важнее доступности""",
    clarify=[
        ("Which features are in scope? Matchmaking, playing a game, and a leaderboard. Spectators, chat, puzzles, "
         "tournaments and anti-cheat are out.",
         "Что входит в задачу? Подбор соперника, игра и таблица лидеров. Зрители, чат, задачи, турниры и "
         "античит - за рамками."),
        ("What if a game server is unreachable? Pause the game. A paused game can be recovered, a game where "
         "two clients see different boards cannot.",
         "Что, если сервер игры недоступен? Ставим партию на паузу. Приостановленную партию можно "
         "восстановить, а партию, где у двоих разные доски, - нет."),
        ("How fast must a move arrive? Under 200 ms end to end, because players may have only seconds left.",
         "Как быстро должен дойти ход? Меньше 200 мс от конца до конца, ведь у игроков могут оставаться секунды."),
        ("Should the leaderboard be instant? No. It must update shortly after a game ends, but each player "
         "also needs to see their own rank.",
         "Таблица лидеров должна обновляться мгновенно? Нет. Достаточно вскоре после конца партии, но каждому "
         "игроку нужно видеть и свой собственный ранг."),
    ],
    requirements=dict(
        functional=[
            ("Find an opponent through skill-based matchmaking and start a game.",
             "Найти соперника по рейтингу и начать партию."),
            ("Play the game in real time: moves, clocks, result.",
             "Играть в реальном времени: ходы, часы, результат."),
            ("See the global leaderboard and your own rank, updated shortly after games end.",
             "Видеть общую таблицу лидеров и свой ранг, обновляемые вскоре после конца партий."),
        ],
        nonfunctional=[
            ("Move latency under 200 ms.", "Задержка хода меньше 200 мс."),
            ("Consistency over availability for the game state.",
             "Для состояния партии консистентность важнее доступности."),
            ("Scale to 10M players and 500K concurrent games.",
             "Масштаб: 10 млн игроков и 500 тыс. одновременных партий."),
        ],
        estimates=[
            ("Connections: 500K games x 2 players = 1M WebSocket connections open at the same time. "
             "At 50K connections per server that is 1M / 50K = 20 game servers, plus spare capacity.",
             "Соединения: 500 тыс. партий x 2 игрока = 1 млн одновременно открытых WebSocket. При 50 тыс. "
             "соединений на сервер получается 1 млн / 50 тыс. = 20 серверов игры плюс запас."),
            ("Match requests: a game lasts about 2 minutes, so 500K / 120 s is about 4K games finishing per "
             "second. If both players play again right away, that is about 8K match requests per second.",
             "Запросы на подбор: партия длится около 2 минут, значит 500 тыс. / 120 с - около 4 тыс. партий "
             "заканчивается в секунду. Если оба игрока сразу играют снова, это около 8 тыс. запросов на подбор "
             "в секунду."),
            ("Leaderboard writes: 4K games per second x 2 rating updates is about 8K score updates per second. "
             "10M players fit in a few GB of memory.",
             "Запись в таблицу лидеров: 4 тыс. партий в секунду x 2 обновления рейтинга - около 8 тыс. "
             "обновлений в секунду. 10 млн игроков помещаются в несколько ГБ памяти."),
        ],
    ),
    api=dict(
        text=("Matchmaking and the leaderboard are plain request/response, so REST fits. A game is a constant "
              "two-way chat between a player and the server, so it uses a WebSocket: one long-lived connection "
              "where either side can send a message at any time. The player id is never in the body. It comes "
              "from the login session, otherwise a client could lie about its rating to get an easier opponent.",
              "Подбор и таблица лидеров - обычные запрос-ответ, поэтому подходит REST. Партия - это постоянный "
              "двусторонний разговор игрока с сервером, поэтому она идёт по WebSocket: одному долгому "
              "соединению, где любая сторона может отправить сообщение в любой момент. Id игрока никогда не "
              "передаётся в теле. Он берётся из сессии, иначе клиент мог бы соврать про свой рейтинг и получить "
              "более лёгкого соперника."),
        code="""\
POST /matchmaking                    -> { requestId }
GET  /matchmaking/{requestId}        -> { status: pending|matched, gameId? }

WS /games/{gameId}
  client -> server:  sendMove     { move, moveNumber }
  server -> client:  gameState    { board, moveNumber, whiteTimeMs, blackTimeMs }
                     moveAck      { moveNumber, accepted, reason? }
                     opponentMove { move, moveNumber, whiteTimeMs, blackTimeMs }
                     gameEnd      { result }

GET /leaderboard?cursor=&limit=      -> Player[]
GET /players/{playerId}/rank         -> { rank, rating }""",
    ),
    data_model=dict(
        text=("`moveNumber` is the number of the expected next move. If a retry arrives, the server sees the "
              "number is already used and does not apply the move twice. Moves are append-only: after a crash we "
              "replay them and rebuild the board.",
              "`moveNumber` - номер ожидаемого следующего хода. Если придёт повтор, сервер увидит, что номер уже "
              "занят, и не применит ход дважды. Ходы только добавляются: после сбоя мы проигрываем их заново и "
              "восстанавливаем доску."),
        code="""\
players        (id, rating, wins, losses)       -- index on rating
match_requests (id, player_id, rating, status, game_id, created_at)
games          (id, white_id, black_id, status, turn, white_ms, black_ms, result)
moves          (game_id, move_number, from_sq, to_sq, created_at)   -- PK (game_id, move_number)""",
    ),
    solutions=[
        dict(name=("Weak: HTTP polling and a client clock", "Слабо: опрос по HTTP и часы на клиенте"),
             text=("Each client sends a move with `POST /move` and asks `GET /state` every second to see the "
                   "opponent's move. To keep it simple, each client counts its own time and reports it.\n\n"
                   "It is easy to build, but it is neither fast nor fair.",
                   "Каждый клиент отправляет ход через `POST /move` и раз в секунду делает `GET /state`, чтобы "
                   "увидеть ход соперника. Для простоты каждый клиент сам считает своё время и сообщает его.\n\n"
                   "Построить легко, но это ни быстро, ни честно."),
             points=[
                 ("Polling every second adds up to 1 second of delay, far above the 200 ms goal.",
                  "Опрос раз в секунду добавляет до 1 секунды задержки, а цель - 200 мс."),
                 ("A modified client can simply say it never runs low on time. Clocks must never live on the "
                  "client.",
                  "Изменённый клиент может просто сообщить, что время у него не кончается. Часы никогда не "
                  "должны жить на клиенте."),
                 ("500K games x 2 players polling each second is 1M requests per second for nothing.",
                  "500 тыс. партий x 2 игрока с опросом раз в секунду - это 1 млн запросов в секунду впустую."),
             ]),
        dict(name=("Good: one game server, WebSocket, server-owned clock",
                   "Хорошо: один игровой сервер, WebSocket, часы у сервера"),
             text=("A `Matchmaking Service` pairs players using Postgres and creates a `Game`. Both players then "
                   "open a WebSocket to the `Game Service`. The server keeps the board and both clocks in "
                   "memory and handles moves one at a time.\n\n"
                   "For each move it checks the turn and that the move is legal, updates the clocks, saves the "
                   "move and the game in one transaction, and only then sends the move to both players. Saving "
                   "first means a crash can never erase a move the players already saw.",
                   "`Matchmaking Service` подбирает пары через Postgres и создаёт `Game`. Затем оба игрока "
                   "открывают WebSocket к `Game Service`. Сервер держит доску и оба таймера в памяти и "
                   "обрабатывает ходы по одному.\n\n"
                   "Для каждого хода он проверяет очередь и допустимость хода, обновляет часы, сохраняет ход и "
                   "партию в одной транзакции и только потом отправляет ход обоим игрокам. Сначала сохраняем - "
                   "тогда сбой никогда не сотрёт ход, который игроки уже увидели."),
             points=[
                 ("The server also watches the clocks, so a player who never moves still loses on time.",
                  "Сервер сам следит за часами, поэтому игрок, который не ходит, всё равно проигрывает по "
                  "времени."),
                 ("Open problems: one server cannot hold 1M connections, and matchmaking races (one player "
                  "matched twice).",
                  "Остаётся открытым: один сервер не вытянет 1 млн соединений, и гонки в подборе (один игрок "
                  "попал в две партии)."),
             ]),
        dict(name=("Strong: routed game-server fleet, fair clock, Redis leaderboard",
                   "Сильно: парк игровых серверов с маршрутизацией, честные часы, лидерборд в Redis"),
             text=("Run about 20 game servers. A router sends both players of a game to the same server using "
                   "consistent hashing of the `gameId`. The board stays in that server's memory, and every "
                   "move is still saved to Postgres first. If a server dies, another one rebuilds the game from "
                   "the saved moves.\n\n"
                   "Matchmaking uses row locks so nobody is matched twice. The clock gets credit for network "
                   "delay. Ratings live in a Redis sorted set for fast top-50 and fast own rank.",
                   "Запускаем около 20 игровых серверов. Роутер отправляет обоих игроков партии на один и тот "
                   "же сервер с помощью консистентного хеширования `gameId`. Доска лежит в памяти этого сервера, "
                   "а каждый ход по-прежнему сначала сохраняется в Postgres. Если сервер умрёт, другой "
                   "восстановит партию по сохранённым ходам.\n\n"
                   "Подбор использует блокировки строк, чтобы никого не взять дважды. Часы получают "
                   "компенсацию за сетевую задержку. Рейтинги лежат в сортированном множестве Redis, "
                   "для быстрого топ-50 и быстрого собственного ранга."),
             points=[
                 ("An alternative is stateless servers with the game state in a shared store. It works, but "
                  "every move then needs extra network calls and version checks.",
                  "Альтернатива - серверы без состояния с партией в общем хранилище. Это работает, но каждому "
                  "ходу нужны лишние сетевые вызовы и проверки версий."),
                 ("Trade-off: if a server dies, its games pause for a moment until another server takes over.",
                  "Компромисс: если сервер умирает, его партии на мгновение замирают, пока их не подхватит "
                  "другой."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we stop a player from being matched into two games?",
                    "Как не допустить, чтобы игрока взяли в две партии?"),
             text=("Alice is waiting. Bob and Charlie, both with a similar rating, press \"Find a game\" at the "
                   "same time. Both searches can find Alice's pending request before either marks it as "
                   "matched. Result: two games for Alice. This is a contention problem, the same family as two "
                   "people booking one seat.\n\n"
                   "Fix it with a Postgres transaction and row locks. A row lock stops other transactions from "
                   "changing that row until we finish. Steps: lock Bob's own request, then look for an "
                   "opponent with `SELECT ... FOR UPDATE SKIP LOCKED` (skip any row somebody else has locked), "
                   "insert the game, mark both requests matched, commit. While Bob holds Alice's lock, Charlie "
                   "skips her and looks for someone else. If the service crashes before commit, everything "
                   "rolls back and both players stay pending.",
                   "Алиса ждёт. Боб и Чарли с похожим рейтингом одновременно нажимают \"Найти игру\". Оба "
                   "поиска могут найти заявку Алисы раньше, чем кто-то отметит её как занятую. Итог: две партии "
                   "у Алисы. Это проблема конкуренции, из той же семьи, что двое покупают одно место.\n\n"
                   "Решение - транзакция Postgres и блокировки строк. Блокировка строки не даёт другим "
                   "транзакциям менять её, пока мы не закончим. Шаги: блокируем заявку самого Боба, ищем "
                   "соперника через `SELECT ... FOR UPDATE SKIP LOCKED` (пропускай строки, которые заблокировал "
                   "кто-то другой), создаём партию, помечаем обе заявки как занятые, фиксируем. Пока Боб держит "
                   "блокировку Алисы, Чарли её пропускает и ищет другого. Если сервис упадёт до фиксации, всё "
                   "откатится, и оба игрока останутся в ожидании."),
             points=[
                 ("If nobody is found in 30 seconds, widen the rating range (for example from plus or minus 200 "
                  "to more), and finally tell the player to try later.",
                  "Если за 30 секунд никого нет, расширяем диапазон рейтинга (например, шире, чем плюс-минус "
                  "200), а потом просим попробовать позже."),
                 ("8K requests per second is fine for an indexed Postgres. If it is not, move the waiting pool "
                  "to a Redis sorted set (score = rating) and do find-and-remove in one Lua script.",
                  "8 тыс. запросов в секунду нормально для Postgres с индексом. Если нет, переносим очередь "
                  "ожидания в сортированное множество Redis (score = рейтинг) и делаем поиск и удаление одним "
                  "скриптом Lua."),
             ]),
        dict(title=("How do we scale game servers to 500K games?",
                    "Как масштабировать игровые серверы до 500 тыс. партий?"),
             text=("The board lives in one server's memory, so both players must reach that same server. With "
                   "20 servers, a plain load balancer would send them to different ones.\n\n"
                   "Step 1: a router picks the server with `hash(gameId) % serverCount`. The problem: when we "
                   "add the 21st server, the count changes and most games would map to a new server.\n\n"
                   "Step 2: consistent hashing. Put servers on a ring, put each `gameId` on the same ring, "
                   "and walk clockwise to the first server. Adding a server moves only a small slice of games. "
                   "The routers share a server list from a registry such as ZooKeeper, where servers send "
                   "heartbeats (small \"I am alive\" signals).\n\n"
                   "If a server dies, its games move to the next server on the ring. That server loads the saved "
                   "moves and replays them to rebuild the board. Players reconnect and receive `gameState`.",
                   "Доска лежит в памяти одного сервера, поэтому оба игрока должны попасть именно на него. При "
                   "20 серверах обычный балансировщик отправит их на разные.\n\n"
                   "Шаг 1: роутер выбирает сервер как `hash(gameId) % serverCount`. Проблема: когда добавляем "
                   "21-й сервер, число меняется, и большинство партий переедет на новые серверы.\n\n"
                   "Шаг 2: консистентное хеширование. Ставим серверы на кольцо, кладём на то же кольцо каждый "
                   "`gameId` и идём по часовой стрелке до первого сервера. Добавление сервера сдвигает лишь "
                   "небольшой кусок партий. Роутеры берут общий список серверов из реестра вроде ZooKeeper, "
                   "куда серверы шлют heartbeat (маленькие сигналы \"я жив\").\n\n"
                   "Если сервер умирает, его партии переходят на следующий по кольцу. Он загружает сохранённые "
                   "ходы и проигрывает их, восстанавливая доску. Игроки переподключаются и получают "
                   "`gameState`."),
             points=[
                 ("Hard part for staff level: safely taking over a game means rejecting writes from the old "
                  "server, which may still be alive but cut off. A version check on `moveNumber` does that.",
                  "Сложная часть для staff-уровня: безопасно перехватить партию - значит отвергнуть записи "
                  "старого сервера, который мог остаться живым, но отрезанным. Это делает проверка версии по "
                  "`moveNumber`."),
                 ("Moves go over the open socket. We choose a server only when a player connects.",
                  "Ходы идут по открытому сокету. Сервер выбирается только при подключении игрока."),
             ]),
        dict(title=("How do we keep the clock fair with uneven latency?",
                    "Как сделать часы честными при разной задержке сети?"),
             text=("The server charges a player for thinking time and also for network time. Player A has a "
                   "30 ms round trip, Player B has 200 ms. Each move costs B about 170 ms more than A. Over 40 "
                   "moves, B loses 40 x 170 ms = 6.8 seconds, which is plenty to lose a blitz game.\n\n"
                   "A client-side clock is easy to fake, so the server must own the clock. Fix the delay with "
                   "compensation: the server sends WebSocket pings, measures the round-trip time (RTT) and "
                   "keeps the median of recent values (a median is not thrown off by one bad spike). It gives "
                   "that time back to the player, capped at 100 ms per move. A client could delay its replies "
                   "to inflate RTT, and the cap limits that cheating. With the cap, B's disadvantage is "
                   "(200 - 100) ms x 40 = 4 seconds instead of 6.8.\n\n"
                   "The other half of the answer: run game servers in the regions where players live.",
                   "Сервер списывает с игрока и время на размышление, и время в сети. У игрока A задержка "
                   "туда-обратно 30 мс, у игрока B - 200 мс. Каждый ход обходится B примерно на 170 мс дороже, чем "
                   "A. За 40 ходов B теряет 40 x 170 мс = 6,8 секунды, а в блице этого достаточно, чтобы "
                   "проиграть.\n\n"
                   "Часы на клиенте легко подделать, поэтому ими владеет сервер. Задержку лечим компенсацией: "
                   "сервер шлёт ping по WebSocket, измеряет время круговой задержки (RTT) и хранит медиану "
                   "последних значений (медиану не сбивает один случайный всплеск). Это время он возвращает "
                   "игроку, но не больше 100 мс за ход. Клиент мог бы задерживать ответы, чтобы раздуть RTT, а "
                   "лимит ограничивает такой обман. С лимитом проигрыш B - (200 - 100) мс x 40 = 4 секунды "
                   "вместо 6,8.\n\n"
                   "Вторая половина ответа: ставить игровые серверы в регионах, где живут игроки."),
             points=[
                 ("The cap trades some fairness for slow connections against how much a cheater can gain.",
                  "Лимит меняет часть справедливости для медленных соединений на ограничение выгоды "
                  "обманщика."),
                 ("Clients show a local timer for smooth display, but the server's numbers are official.",
                  "Клиенты показывают локальный таймер для плавности, но официальны только числа сервера."),
             ]),
        dict(title=("How do we make the rank fast for 10M players?", "Как быстро считать ранг среди 10 млн игроков?"),
             text=("The top 50 is cheap with an index on rating: `ORDER BY rating DESC LIMIT 50` reads 50 index "
                   "entries and stops. But \"what is my rank?\" means `COUNT(*) WHERE rating > mine`, which "
                   "counts millions of rows. A btree is sorted, but it does not know positions.\n\n"
                   "Cheap and approximate: keep a small table with a count of players per rating bucket "
                   "(1500-1509, 1510-1519, ...) and sum the buckets above you. A few hundred numbers instead of "
                   "millions, but the rank is only approximate.\n\n"
                   "Exact: a Redis sorted set, with `playerId` as the member and the rating as the score. "
                   "`ZREVRANK` returns a rank in O(log n), `ZRANGE 0 49 REV` returns the top 50, and `ZADD` "
                   "updates a score. At 8K updates per second one instance is enough.",
                   "Топ-50 дёшев с индексом по рейтингу: `ORDER BY rating DESC LIMIT 50` читает 50 записей "
                   "индекса и останавливается. Но \"какой у меня ранг?\" - это `COUNT(*) WHERE rating > мой`, "
                   "то есть подсчёт миллионов строк. Btree отсортирован, но позиций не знает.\n\n"
                   "Дёшево и приблизительно: маленькая таблица с числом игроков по корзинам рейтинга "
                   "(1500-1509, 1510-1519, ...), суммируем корзины выше вас. Несколько сотен чисел вместо "
                   "миллионов, но ранг приблизительный.\n\n"
                   "Точно: сортированное множество Redis, где участник - `playerId`, а score - рейтинг. "
                   "`ZREVRANK` возвращает ранг за O(log n), `ZRANGE 0 49 REV` - топ-50, `ZADD` обновляет score. "
                   "При 8 тыс. обновлений в секунду хватает одного экземпляра."),
             points=[
                 ("Postgres stays the source of truth. If the Redis update fails, retry or rebuild the set from "
                  "the `players` table. The board may lag briefly, but ratings are safe.",
                  "Postgres остаётся источником истины. Если обновление Redis не прошло, повторите или "
                  "пересоберите множество из таблицы `players`. Таблица может ненадолго отстать, но рейтинги "
                  "в безопасности."),
             ]),
    ],
    hints=[
        ("Who should own the clock, the client or the server? What can go wrong with each?",
         "Кто должен владеть часами: клиент или сервер? Что может пойти не так в каждом случае?"),
        ("Two players are searching for an opponent at the same moment. Can the same waiting player be taken "
         "by both? What stops that?",
         "Двое одновременно ищут соперника. Может ли один и тот же ждущий игрок достаться обоим? Что этому "
         "мешает?"),
        ("With 20 game servers, how do both players of one game end up on the same one, and what happens when "
         "a server is added?",
         "Как при 20 игровых серверах оба игрока одной партии попадают на один, и что происходит при "
         "добавлении сервера?"),
        ("A btree index returns the top 50 quickly. Why is \"what is my rank\" still slow?",
         "Индекс btree быстро отдаёт топ-50. Почему вопрос \"какой у меня ранг\" всё равно медленный?"),
    ],
    rubric=[
        ("Junior: WebSocket for moves, server validates moves, a Players table sorted by rating.",
         "Начинающий: WebSocket для ходов, сервер проверяет ходы, таблица игроков с сортировкой по рейтингу."),
        ("Mid-level: server-owned clock, save the move before notifying, 1M connections from 500K games, and "
         "a locking idea for matchmaking.",
         "Middle: часы у сервера, сохранение хода до уведомления, 1 млн соединений из 500 тыс. партий и идея "
         "блокировок для подбора."),
        ("Senior: row locks with SKIP LOCKED, consistent-hash routing with recovery by replay, RTT "
         "compensation with a cap, and Redis sorted set for exact rank.",
         "Senior: блокировки строк с SKIP LOCKED, маршрутизация консистентным хешем с восстановлением "
         "повтором ходов, компенсация RTT с лимитом и сортированное множество Redis для точного ранга."),
        ("Staff: separates rebuilding a board from safely taking over a game (fencing the old server), plans "
         "drains on deploy, and tunes matchmaking from wait-time data.",
         "Staff: отделяет восстановление доски от безопасного перехвата партии (отсечение старого сервера), "
         "планирует вывод партий при деплое и настраивает подбор по данным о времени ожидания."),
    ],
    pitfalls=[
        ("Trusting the client for the clock, the rating or the move legality.",
         "Доверять клиенту часы, рейтинг или допустимость хода."),
        ("Sending a move to the opponent before saving it, so a crash erases a move both players saw.",
         "Отправлять ход сопернику до сохранения: после сбоя пропадёт ход, который видели оба игрока."),
        ("Using `hash % N` for routing, so adding a server breaks most games.",
         "Маршрутизация по `hash % N`: добавление сервера ломает большинство партий."),
        ("Using `COUNT(*)` for the rank and wondering why it is slow for middle players.",
         "Считать ранг через `COUNT(*)` и удивляться, почему игроки из середины ждут долго."),
    ],
    followups=[
        ("How would you detect players who use a chess engine to cheat?",
         "Как выявлять игроков, которые играют с помощью шахматного движка?"),
        ("How would you let 50,000 people watch one top game?",
         "Как позволить 50 000 людей смотреть одну партию топ-игроков?"),
        ("How would you roll out a new version without breaking running games?",
         "Как выкатить новую версию, не сломав идущие партии?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.5, "Players", "client"), "g": (1.2, 0.5, "API gateway", "lb"),
                       "m": (2.5, 0, "Matchmaking\nservice", "worker"), "s": (2.5, 1, "Game service\n(WebSocket)", "worker"),
                       "d": (3.9, 0.5, "Postgres", "db")},
                      [("c", "g"), ("g", "m", "REST"), ("g", "s", "WS", "both"),
                       ("m", "d", "", "both"), ("s", "d", "save", "both")], cw=125),
             caption=("Good design: matchmaking pairs players and creates a game, then both connect to the game "
                      "server over WebSocket. Moves are saved to Postgres first.",
                      "Хорошее решение: подбор создаёт пару и партию, затем оба подключаются к игровому серверу "
                      "по WebSocket. Ходы сначала сохраняются в Postgres."),
             after=2),
        dict(svg=arch({"c": (0, 0.8, "Players", "client"), "r": (1.2, 0.8, "Router\n(consistent hash)", "lb"),
                       "g1": (2.6, 0, "Game server 1", "worker"), "g2": (2.6, 0.8, "Game server 2", "worker"),
                       "g3": (2.6, 1.6, "Game server 3", "worker"), "z": (1.2, 1.9, "Registry\n(ZooKeeper)", "ext"),
                       "d": (4.0, 0.2, "Postgres\n(moves, games)", "db"), "k": (4.0, 1.4, "Redis\nleaderboard", "cache")},
                      [("c", "r"), ("r", "g1"), ("r", "g2"), ("r", "g3"), ("g2", "d", "", "both"), ("g3", "k"),
                       ("z", "r", "server list", "dash")], cw=125),
             caption=("Strong design: a router sends both players of a game to the same server using consistent "
                      "hashing. A registry keeps the list of live servers.",
                      "Сильное решение: роутер отправляет обоих игроков партии на один сервер по консистентному "
                      "хешу. Реестр хранит список живых серверов."),
             after=3),
        dict(svg=sequence(["Bob", "Charlie", "Postgres"],
                          [(0, 2, "BEGIN; lock Bob request"), (0, 2, "lock Alice (SKIP LOCKED)"),
                           (1, 2, "find opponent"), (2, 1, "Alice locked: skip, ask next", "dash"),
                           (0, 2, "INSERT game; mark matched"), (0, 2, "COMMIT")], cw=190),
             caption=("While Bob holds Alice's row lock, Charlie skips her. Alice ends up in exactly one game.",
                      "Пока Боб держит блокировку строки Алисы, Чарли её пропускает. Алиса попадает ровно в одну "
                      "партию."),
             after="d1"),
        dict(svg=table([["", "RTT", "Credit (cap 100)", "Pays per move"],
                        ["A", "30 ms", "30 ms", "0 ms"],
                        ["B", "200 ms", "100 ms", "100 ms"]], cw=130, ch=30),
             caption=("Clock compensation with a 100 ms cap. Over 40 moves B pays 40 x 100 ms = 4 s, not 40 x 170 "
                      "ms = 6.8 s.",
                      "Компенсация часов с лимитом 100 мс. За 40 ходов B теряет 40 x 100 мс = 4 с, а не 40 x 170 "
                      "мс = 6,8 с."),
             after="d3"),
    ],
)
