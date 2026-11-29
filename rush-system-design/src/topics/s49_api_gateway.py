"""Key technologies: API Gateway, framed as an online shop that has outgrown direct client-to-service calls."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Easy",
    group="Key technologies",
    topics=["API Gateway", "Microservices", "Routing", "Rate limiting"],
    title=("API Gateway", "API Gateway"),
    statement=(
        "You run an online shop built from microservices: `users`, `orders`, `payments` and `search`. Today the "
        "mobile app and the website call every service directly, each at its own address. Every service has its "
        "own copy of the login check and the rate limiting, and each time a service moves to a new address, the "
        "apps need a new release.\n\n"
        "Your CTO says: \"Put an API Gateway in front.\" Explain what a gateway is, what it should do, what it "
        "should not do, and how to keep it from becoming the weak spot of the whole system.",
        "Вы отвечаете за интернет-магазин, собранный из микросервисов: `users`, `orders`, `payments` и `search`. "
        "Сейчас мобильное приложение и сайт ходят в каждый сервис напрямую, у каждого свой адрес. В каждом "
        "сервисе своя копия проверки логина и ограничения частоты запросов, а когда сервис переезжает на другой "
        "адрес, приложениям нужен новый релиз.\n\n"
        "CTO говорит: \"Поставьте API Gateway\". Объясните, что такое gateway, что он должен делать, чего делать "
        "не должен и как сделать так, чтобы он не стал слабым местом всей системы.",
    ),
    examples="""\
Scale / Масштаб:
  4 services, 3 client types (iOS, Android, web) / 4 сервиса, 3 типа клиентов (iOS, Android, web)
  peak 20,000 requests per second / пик 20 000 запросов в секунду
  gateway adds < 5 ms, availability 99.99% / gateway добавляет < 5 мс, доступность 99.99%
  users in the US, Europe and Asia / пользователи в США, Европе и Азии""",
    clarify=[
        ("Which protocol do clients use? HTTP with JSON. Some internal services talk gRPC, a fast binary protocol.",
         "Какой протокол у клиентов? HTTP с JSON. Часть внутренних сервисов говорит по gRPC - это быстрый "
         "бинарный протокол."),
        ("Which checks must run on every request? Check the login token, limit requests per user, block bad IP "
         "addresses.",
         "Какие проверки нужны на каждом запросе? Проверить токен логина, ограничить число запросов на "
         "пользователя, заблокировать плохие IP-адреса."),
        ("Are responses the same for everyone? Product and search pages are. Orders and profiles are personal.",
         "Одинаковы ли ответы для всех? Страницы товаров и поиска - да. Заказы и профили - личные."),
        ("Where do users live? All over the world, so network distance matters.",
         "Где живут пользователи? По всему миру, поэтому расстояние до сервера важно."),
    ],
    requirements=dict(
        functional=[
            ("Send each request to the right service, based on its path and method.",
             "Отправить каждый запрос в нужный сервис по его пути и методу."),
            ("Run the common checks once, in one place: login token, rate limit, IP block list.",
             "Выполнять общие проверки один раз и в одном месте: токен логина, лимит запросов, список "
             "заблокированных IP."),
            ("Translate between formats when needed (for example, HTTP/JSON outside, gRPC inside).",
             "При необходимости переводить между форматами (например, HTTP/JSON снаружи и gRPC внутри)."),
            ("Optionally cache answers that are the same for all users.",
             "По желанию кэшировать ответы, одинаковые для всех пользователей."),
        ],
        nonfunctional=[
            ("The gateway adds less than 5 ms to a request.", "Gateway добавляет к запросу меньше 5 мс."),
            ("Availability is 99.99%, so the gateway must not be a single point of failure.",
             "Доступность 99.99%, поэтому gateway не должен быть единой точкой отказа."),
            ("It scales by adding instances, with no state stored inside an instance.",
             "Он масштабируется добавлением экземпляров, а состояние внутри экземпляра не хранится."),
            ("It stays thin: no business logic.", "Он остаётся тонким: никакой бизнес-логики."),
        ],
        estimates=[
            ("Traffic: 20,000 requests per second at peak. One gateway instance doing simple routing handles "
             "roughly 5,000 per second, so 4 instances is the minimum. Run 8 so that losing 2 is harmless.",
             "Трафик: 20 000 запросов в секунду в пике. Один экземпляр gateway с простой маршрутизацией тянет "
             "примерно 5 000 в секунду, значит минимум нужно 4. Запускаем 8, чтобы потеря двух ничего не ломала."),
            ("Latency: 2-5 ms for the gateway against about 50 ms of real work in a service. That is under 10% "
             "extra, a fair price for one entry point.",
             "Задержка: 2-5 мс на gateway против примерно 50 мс настоящей работы в сервисе. Это меньше 10% "
             "сверху, справедливая цена за единую точку входа."),
            ("Caching: if 30% of requests are shared reads and 80% of them hit the cache, the services see 24% "
             "less traffic (0.3 x 0.8).",
             "Кэш: если 30% запросов - общие чтения и 80% из них попадают в кэш, сервисы получают на 24% "
             "меньше трафика (0,3 x 0,8)."),
        ],
    ),
    data_model=dict(
        text=("A gateway has almost no data of its own. Its main asset is a routing table: a list that says "
              "\"requests with this path go to this service\". It is plain configuration, kept in a file or a "
              "config store, and every gateway instance loads the same copy.",
              "Собственных данных у gateway почти нет. Главное, что у него есть, - таблица маршрутов: список "
              "вида \"запросы с таким путём идут в такой сервис\". Это обычная конфигурация в файле или "
              "хранилище настроек, и каждый экземпляр gateway загружает одну и ту же копию."),
        code="""\
routes:
  - path: /users/*      service: user-service      port: 8080
  - path: /orders/*     service: order-service     port: 8081
  - path: /payments/*   service: payment-service   port: 8082
  - path: /search/*     service: search-service    port: 8083
        # a rule may also match on HTTP method, query params and headers
        # правило может учитывать и метод HTTP, параметры запроса и заголовки""",
    ),
    solutions=[
        dict(name=("Weak: clients call every service directly", "Слабо: клиенты ходят в каждый сервис напрямую"),
             text=("Each service has a public address and clients call it themselves. The mobile app knows the "
                   "address of `users`, of `orders`, of `payments` and of `search`.\n\n"
                   "It is simple on day one. It does not hold up as the number of services grows.",
                   "У каждого сервиса свой публичный адрес, и клиенты вызывают его сами. Мобильное приложение "
                   "знает адрес `users`, `orders`, `payments` и `search`.\n\n"
                   "В первый день это просто. Но с ростом числа сервисов такая схема не выдерживает."),
             points=[
                 ("Clients are tied to the inner structure. Move or split a service and every app must be "
                  "updated.",
                  "Клиенты привязаны к внутреннему устройству. Перенесли или разделили сервис - обновляйте все "
                  "приложения."),
                 ("Login check and rate limiting are copied into every service, and sooner or later the copies "
                  "differ.",
                  "Проверка логина и лимиты копируются в каждый сервис, и рано или поздно копии начинают "
                  "отличаться."),
                 ("Every service is exposed to the internet, so the attack surface is large.",
                  "Каждый сервис открыт в интернет, поэтому поверхность для атаки большая."),
             ]),
        dict(name=("Good: one API Gateway in front of the services",
                   "Хорошо: один API Gateway перед сервисами"),
             text=("Clients know one address only. The API Gateway is a single entry point: it receives every "
                   "request and forwards it to the right service. Think of the front desk of a hotel. Guests do "
                   "not need to know where housekeeping or maintenance sits.\n\n"
                   "The gateway first does the common work once (check the token, apply the rate limit), then "
                   "looks up the route and calls the service. Services stay hidden inside the private network.\n\n"
                   "Gateway instances keep no state, so we run several behind a load balancer.",
                   "Клиенты знают только один адрес. API Gateway - единая точка входа: он принимает каждый запрос "
                   "и пересылает его в нужный сервис. Представьте стойку регистрации в отеле: гостю не нужно "
                   "знать, где сидят уборка и техслужба.\n\n"
                   "Сначала gateway один раз делает общую работу (проверяет токен, применяет лимит), потом "
                   "ищет маршрут и вызывает сервис. Сами сервисы спрятаны внутри закрытой сети.\n\n"
                   "Экземпляры gateway не хранят состояние, поэтому мы запускаем несколько штук за балансировщиком "
                   "нагрузки."),
             points=[
                 ("Clients and services can change independently: only the routing table changes.",
                  "Клиенты и сервисы меняются независимо: правится только таблица маршрутов."),
                 ("New problem: the gateway sees all traffic. If it is slow, everything is slow.",
                  "Новая проблема: gateway видит весь трафик. Если он тормозит, тормозит всё."),
             ]),
        dict(name=("Strong: a thin, replicated, regional gateway",
                   "Сильно: тонкий, реплицированный, региональный gateway"),
             text=("Keep the gateway small. It does routing and a few cross-cutting checks: login token, rate "
                   "limit, IP block list, request size, timeouts, logging. Anything about orders, prices or "
                   "discounts stays in the services.\n\n"
                   "Run at least 8 instances. Put shared state (rate-limit counters, cached responses) in Redis, "
                   "not inside an instance. Deploy a gateway in each region and let GeoDNS send a user to the "
                   "nearest one. Give every call to a service a timeout, so one slow service cannot eat all the "
                   "gateway's connections.",
                   "Держите gateway маленьким. Он занимается маршрутизацией и несколькими общими проверками: "
                   "токен логина, лимит запросов, список заблокированных IP, размер запроса, таймауты, "
                   "логирование. Всё про заказы, цены и скидки остаётся в сервисах.\n\n"
                   "Запускайте минимум 8 экземпляров. Общее состояние (счётчики лимитов, кэш ответов) храните в "
                   "Redis, а не внутри экземпляра. Поставьте gateway в каждом регионе, а GeoDNS пусть "
                   "направляет пользователя к ближайшему. На каждый вызов сервиса ставьте таймаут, чтобы один "
                   "медленный сервис не съел все соединения gateway."),
             points=[
                 ("Same routing table in every region, delivered from one config store.",
                  "Одна и та же таблица маршрутов во всех регионах, раздаётся из одного хранилища настроек."),
                 ("Trade-off: one more network hop and one more thing to operate. It is worth it with many "
                  "services, and not worth it for one app with one backend.",
                  "Компромисс: ещё один сетевой переход и ещё один компонент в эксплуатации. С многими сервисами "
                  "это окупается, с одним приложением и одним бэкендом - нет."),
             ]),
    ],
    deep_dives=[
        dict(title=("What happens to one request?", "Что происходит с одним запросом?"),
             text=("Six steps, in this order.\n\n"
                   "1. Validate: is the URL valid, are the required headers there, is the body well formed? "
                   "Reject junk right here.\n"
                   "2. Middleware: the common checks. Is the login token valid (a JWT is checked locally by "
                   "its signature, no network call)? Has this user sent too many requests? Is the IP blocked?\n"
                   "3. Route: look up the path in the routing table and pick a service.\n"
                   "4. Call the service, translating the protocol if needed (HTTP in, gRPC out).\n"
                   "5. Transform the answer back into what the client expects, for example gRPC into JSON.\n"
                   "6. Cache: if the answer is the same for everyone, keep it for a while.\n\n"
                   "The core job is routing. The checks are a bonus, so name routing first.",
                   "Шесть шагов, именно в таком порядке.\n\n"
                   "1. Валидация: корректен ли адрес, есть ли нужные заголовки, нормально ли устроено тело? "
                   "Мусор отбрасываем сразу.\n"
                   "2. Middleware, то есть общие проверки: действителен ли токен (JWT проверяется локально по "
                   "подписи, без обращения в сеть), не слишком ли много запросов у этого пользователя, не "
                   "заблокирован ли IP.\n"
                   "3. Маршрут: находим путь в таблице маршрутов и выбираем сервис.\n"
                   "4. Вызываем сервис, при необходимости переводя протокол (на входе HTTP, на выходе gRPC).\n"
                   "5. Преобразуем ответ обратно в то, что ждёт клиент, например gRPC в JSON.\n"
                   "6. Кэш: если ответ одинаков для всех, сохраняем его на время.\n\n"
                   "Главная задача - маршрутизация. Проверки - приятное дополнение, поэтому называйте "
                   "маршрутизацию первой."),
             points=[
                 ("Cache only what is not user specific. A cached `/orders` page would show one user's data to "
                  "another.",
                  "Кэшируйте только то, что не зависит от пользователя. Закэшированная страница `/orders` "
                  "показала бы данные одного пользователя другому."),
                 ("Cache with a TTL (a lifetime, say 60 seconds) or invalidate it when the data changes.",
                  "Кэшу нужен TTL (время жизни, скажем 60 секунд) или сброс при изменении данных."),
             ]),
        dict(title=("What belongs in a gateway, and what does not?",
                    "Что должно быть в gateway, а что нет?"),
             text=("Rule of thumb: the gateway handles things that are the same for every request, whatever the "
                   "business. Authentication (who are you?), rate limiting, SSL termination (decrypting HTTPS "
                   "once, at the edge), logging, CORS headers, IP lists.\n\n"
                   "It does not hold business rules. \"Is this user allowed to refund this order?\" is a question "
                   "for the `orders` service, because only that service knows the order. If the gateway starts "
                   "to know about orders, every release of the shop needs a gateway release, and you have built "
                   "a hidden monolith.\n\n"
                   "In an interview, say \"I add an API Gateway for routing and basic middleware\" and move on. "
                   "The gateway is not the interesting part of the design, and spending ten minutes on it is a "
                   "bigger mistake than leaving it out of a deep dive.",
                   "Правило: gateway занимается тем, что одинаково для любого запроса, чем бы ни занимался бизнес. "
                   "Аутентификация (кто вы?), лимиты запросов, SSL termination (расшифровать HTTPS один раз на "
                   "границе), логирование, заголовки CORS, списки IP.\n\n"
                   "Бизнес-правил в нём нет. Вопрос \"может ли этот пользователь вернуть деньги за этот заказ?\" "
                   "относится к сервису `orders`, потому что только он знает заказ. Если gateway начинает "
                   "разбираться в заказах, то каждый релиз магазина требует релиза gateway, и вы построили "
                   "скрытый монолит.\n\n"
                   "На интервью скажите \"добавляю API Gateway для маршрутизации и базовых проверок\" и идите "
                   "дальше. Gateway - не самая интересная часть дизайна, и потратить на него десять минут "
                   "хуже, чем не разбирать его в deep dive."),
             points=[
                 ("Authentication at the gateway, authorization (what may this user do?) inside the services.",
                  "Аутентификация в gateway, авторизация (что этому пользователю можно?) внутри сервисов."),
                 ("Do not confuse the two load balancers: one in front of the gateways, one inside the gateway "
                  "in front of service instances. One box in the drawing is enough.",
                  "Не путайте два балансировщика: один перед gateway, другой внутри gateway перед экземплярами "
                  "сервиса. На схеме достаточно одного блока."),
             ]),
        dict(title=("How do we scale it and keep it available?",
                    "Как масштабировать и не потерять доступность?"),
             text=("Horizontal scaling is easy because gateways are stateless: add instances behind a load "
                   "balancer (for example NGINX or a cloud load balancer). Health checks remove a dead instance "
                   "from rotation.\n\n"
                   "For users around the world, copy the CDN idea. Deploy gateways in several regions, use "
                   "GeoDNS so that a user in Europe lands on the European gateway, and keep the routing rules "
                   "identical everywhere.\n\n"
                   "Rate limiting needs one shared counter per user, otherwise a user could send 100 requests "
                   "to each of 8 instances. Keep the counters in Redis, or accept a small error and split the "
                   "limit across instances.\n\n"
                   "You do not have to build it. Managed gateways exist (AWS API Gateway, Azure API Management, "
                   "Google Cloud Endpoints) and so do open-source ones (Kong, Tyk). Managed is the easiest and "
                   "the most expensive.",
                   "Горизонтально масштабировать просто, потому что gateway не хранят состояние: добавляем "
                   "экземпляры за балансировщиком (например NGINX или облачный балансировщик). Проверки "
                   "здоровья (health checks) убирают упавший экземпляр из ротации.\n\n"
                   "Для пользователей по всему миру повторите идею CDN. Ставим gateway в нескольких регионах, "
                   "GeoDNS отправляет пользователя из Европы на европейский gateway, а правила маршрутизации "
                   "везде одинаковые.\n\n"
                   "Для лимитов нужен один общий счётчик на пользователя, иначе пользователь сможет отправить "
                   "по 100 запросов на каждый из 8 экземпляров. Храните счётчики в Redis или примите небольшую "
                   "погрешность и поделите лимит между экземплярами.\n\n"
                   "Писать его самим не обязательно. Есть управляемые gateway (AWS API Gateway, Azure API "
                   "Management, Google Cloud Endpoints) и открытые (Kong, Tyk). Управляемый - проще всего и "
                   "дороже всего."),
             points=[
                 ("Failure: a broken routing change can take the whole shop down. Roll out config changes "
                  "gradually and keep the previous version to roll back.",
                  "Сбой: ошибочное изменение маршрутов может положить весь магазин. Выкатывайте конфигурацию "
                  "постепенно и храните прошлую версию для отката."),
                 ("Timeouts and limits on calls to services protect the gateway from one slow service.",
                  "Таймауты и лимиты на вызовы сервисов защищают gateway от одного медленного сервиса."),
             ]),
    ],
    hints=[
        ("What does the mobile app need to know today to reach all four services, and what changes when "
         "`orders` moves?",
         "Что сегодня должно знать мобильное приложение, чтобы дойти до всех четырёх сервисов, и что меняется, "
         "когда переезжает `orders`?"),
        ("Which checks are the same for every request and could live in one place?",
         "Какие проверки одинаковы для каждого запроса и могли бы жить в одном месте?"),
        ("If the gateway is one process, what happens when it dies? How would you make it survive that?",
         "Если gateway - один процесс, что будет, когда он упадёт? Как сделать так, чтобы он это пережил?"),
        ("Should the gateway decide whether a user may refund an order? Why or why not?",
         "Должен ли gateway решать, может ли пользователь вернуть деньги за заказ? Почему да или нет?"),
    ],
    rubric=[
        ("Junior: explains the gateway as a single entry point that routes requests to services.",
         "Начинающий: объясняет gateway как единую точку входа, которая маршрутизирует запросы к сервисам."),
        ("Mid-level: names routing first, then auth and rate limiting. Knows that the gateway is stateless and "
         "runs as many instances behind a load balancer.",
         "Middle: называет сначала маршрутизацию, потом аутентификацию и лимиты. Знает, что gateway без "
         "состояния и работает несколькими экземплярами за балансировщиком."),
        ("Senior: keeps business logic out, caches only shared data, shares rate counters in Redis, sets "
         "timeouts, and says when a gateway is not needed.",
         "Senior: не пускает бизнес-логику внутрь, кэширует только общие данные, делит счётчики лимитов в "
         "Redis, ставит таймауты и говорит, когда gateway не нужен."),
        ("Staff: regional gateways with GeoDNS, safe config rollout, build-versus-buy reasoning, and not "
         "spending the interview on the gateway.",
         "Staff: региональные gateway с GeoDNS, безопасная выкатка конфигурации, рассуждение \"писать или "
         "купить\" и умение не тратить интервью на gateway."),
    ],
    pitfalls=[
        ("Describing only the middleware (auth, limits) and forgetting that the core job is request routing.",
         "Рассказывать только про middleware (авторизация, лимиты) и забыть, что главная задача - "
         "маршрутизация запросов."),
        ("When NOT to use it: one app with one backend, or a simple monolith. A gateway there is an extra hop "
         "and extra work for no gain.",
         "Когда НЕ нужен: одно приложение с одним бэкендом или простой монолит. Там gateway - лишний переход и "
         "лишняя работа без пользы."),
        ("Putting business logic into the gateway until it becomes a monolith that every team must change.",
         "Класть бизнес-логику в gateway, пока он не превратится в монолит, который должны менять все команды."),
        ("Caching personal responses, so one user sees another user's data.",
         "Кэшировать личные ответы, из-за чего один пользователь видит данные другого."),
    ],
    followups=[
        ("How would you roll out a new version of the routing table without taking the shop down?",
         "Как выкатить новую версию таблицы маршрутов, не уронив магазин?"),
        ("What is the difference between an API Gateway, a load balancer and a reverse proxy?",
         "Чем отличаются API Gateway, балансировщик нагрузки и reverse proxy?"),
        ("Mobile and web need different response shapes. Where would you solve that?",
         "Мобильному приложению и сайту нужны разные формы ответа. Где вы бы это решали?"),
    ],
    figures=[
        dict(svg=arch({"m": (0, 0.5, "Mobile app", "client"), "w": (0, 2.5, "Website", "client"),
                       "u": (2, 0, "users"), "o": (2, 1, "orders"), "p": (2, 2, "payments"),
                       "s": (2, 3, "search")},
                      [("m", "u"), ("m", "o"), ("m", "p"), ("m", "s"), ("w", "u"), ("w", "o"), ("w", "p"),
                       ("w", "s")], rh=64),
             caption=("Direct calls: every client knows every service. 2 clients x 4 services = 8 links to keep "
                      "in sync.",
                      "Прямые вызовы: каждый клиент знает каждый сервис. 2 клиента x 4 сервиса = 8 связей, "
                      "которые нужно держать в порядке."),
             after=1),
        dict(svg=arch({"m": (0, 0.5, "Mobile app", "client"), "w": (0, 2.5, "Website", "client"),
                       "lb": (1, 1.5, "Load\nbalancer", "lb"), "g": (2, 1.5, "API Gateway\n(8 instances)", "worker"),
                       "r": (2, 3, "Redis: cache\n+ rate counters", "cache"),
                       "u": (3, 0, "users"), "o": (3, 1, "orders"), "p": (3, 2, "payments"),
                       "s": (3, 3, "search")},
                      [("m", "lb"), ("w", "lb"), ("lb", "g"), ("g", "u"), ("g", "o"), ("g", "p"), ("g", "s"),
                       ("g", "r", "", "both")], rh=64),
             caption=("With a gateway: clients see one entry point, services stay private, shared state lives "
                      "in Redis.",
                      "С gateway: клиенты видят одну точку входа, сервисы остаются закрытыми, общее состояние "
                      "лежит в Redis."),
             after=2),
        dict(svg=sequence(["Client", "Gateway", "Cache", "Product service"],
                          [(0, 1, "GET /products/7"), (1, 1, "token + limit ok"), (1, 2, "get products/7"),
                           (2, 1, "miss", "dash"), (1, 3, "getProduct(7) gRPC"), (3, 1, "product", "dash"),
                           (1, 2, "set (TTL 60 s)"), (1, 0, "200 JSON", "dash")]),
             caption=("One request through the gateway on a cache miss. On a hit it answers right after the cache, "
                      "and the service is not called.",
                      "Один запрос через gateway при промахе кэша. При попадании он отвечает сразу после кэша, а "
                      "сервис не вызывается."),
             after="d1"),
        dict(svg=arch({"u1": (0, 0, "Users in\nthe US", "client"), "u2": (0, 2, "Users in\nEurope", "client"),
                       "g1": (1.4, 0, "Gateway\nUS", "worker"), "g2": (1.4, 2, "Gateway\nEurope", "worker"),
                       "c": (1.4, 1, "Config store", "db"),
                       "s1": (2.8, 0, "Services\nUS"), "s2": (2.8, 2, "Services\nEurope")},
                      [("u1", "g1", "GeoDNS:\nnearest"), ("u2", "g2", "GeoDNS:\nnearest"), ("g1", "s1"),
                       ("g2", "s2"), ("c", "g1", "same routes", "dash"), ("c", "g2", "same routes", "dash")],
                      rh=70),
             caption=("One gateway per region. GeoDNS picks the nearest one and every gateway loads the same "
                      "routing table.",
                      "Свой gateway в каждом регионе. GeoDNS выбирает ближайший, и каждый gateway загружает одну "
                      "и ту же таблицу маршрутов."),
             after="d3"),
    ],
)
