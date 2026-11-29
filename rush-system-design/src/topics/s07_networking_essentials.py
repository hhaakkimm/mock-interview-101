"""System-design rush 07: Networking Essentials (Fundamentals). Source: devplus 21-core-concepts/07-networking-essentials."""
from figs import *
from sdfigs import *


def gtable(rows, widths, size=11.5, header=True, first_bold=False, pad=9):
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
                out.append(text(x + widths[ci] / 2, y0 + k * lh, s, size, bold=h0 or (first_bold and ci == 0)))
            x += widths[ci]
        y += hs[ri]
    return svg(sum(widths) + 4, y + 2, *out)


TOPIC = dict(
    level="Medium",
    group="Fundamentals",
    topics=["TCP vs UDP", "HTTP, REST, gRPC", "SSE and WebSocket", "Load balancing", "Retries and timeouts"],
    title=("Networking Essentials", "Основы сетей"),
    statement=(
        "You are building a live auction app. Bidders on web and mobile, in Europe and in Australia, watch the price "
        "of an item change in real time and place bids. Up to 50,000 people watch the hottest auction at the same "
        "time, and up to 200 bids per second arrive in its last minute. Inside the company, several services (items, "
        "bids, payments) call each other.\n\n"
        "Walk through the network side of this design. What happens when a client opens the page? Which protocol do "
        "you use to place a bid, to push the new price, and for service-to-service calls? Where do load balancers "
        "go? What happens when a network call fails?",
        "Вы делаете приложение для живых аукционов. Участники в вебе и на мобильных, в Европе и в Австралии, "
        "видят цену лота в реальном времени и делают ставки. За самым популярным аукционом одновременно следят до "
        "50 000 человек, а в последнюю минуту приходит до 200 ставок в секунду. Внутри компании несколько "
        "сервисов (лоты, ставки, платежи) вызывают друг друга.\n\n"
        "Пройдите по сетевой части этого дизайна. Что происходит, когда клиент открывает страницу? Какой "
        "протокол взять для ставки, для отправки новой цены и для вызовов между сервисами? Куда поставить "
        "балансировщики нагрузки? Что делать, когда сетевой вызов не удался?",
    ),
    examples="""\
Scale / Масштаб:
  50,000 viewers of one auction / 50 000 зрителей одного аукциона
  200 bids per second at peak / 200 ставок в секунду в пике
  users in Europe and Australia (~16,000 km apart) / пользователи в Европе и Австралии (~16 000 км)
  new price visible in < 1 second / новая цена видна за < 1 секунды""",
    clarify=[
        ("Do viewers send data on the live channel? No. They only watch. A bid is a normal request that happens "
         "now and then.",
         "Отправляют ли зрители что-то по живому каналу? Нет, они только смотрят. Ставка - обычный запрос, "
         "который случается время от времени."),
        ("Which clients? Web browsers and mobile apps. There is no public API for third parties.",
         "Какие клиенты? Браузеры и мобильные приложения. Публичного API для сторонних разработчиков нет."),
        ("What may be lost? A viewer may miss one price update, but must see the latest price after a reconnect. A "
         "bid must never be lost or charged twice.",
         "Что можно потерять? Зритель может пропустить одно обновление цены, но после переподключения должен "
         "увидеть актуальную. Ставка не должна ни потеряться, ни списаться дважды."),
        ("Where are the servers? In one main region in Europe. Australia is the far user.",
         "Где серверы? В одном главном регионе в Европе. Австралия - далёкий пользователь."),
    ],
    requirements=dict(
        functional=[
            ("Open an item page.", "Открыть страницу лота."),
            ("Watch the live price of an item.", "Следить за ценой лота вживую."),
            ("Place a bid.", "Сделать ставку."),
        ],
        nonfunctional=[
            ("A new price reaches viewers in under 1 second.",
             "Новая цена доходит до зрителей меньше чем за 1 секунду."),
            ("A bid is never lost and never charged twice, even if the client retries.",
             "Ставка не теряется и не списывается дважды, даже если клиент повторяет запрос."),
            ("No single point of failure, including the load balancer.",
             "Нет единой точки отказа, включая балансировщик."),
            ("Everything works in browsers, through proxies and firewalls.",
             "Всё работает в браузерах, через прокси и файрволы."),
        ],
        estimates=[
            ("Polling baseline: 50,000 viewers asking once per second is 50,000 requests per second. Almost all "
             "answers say \"nothing changed\".",
             "Опрос для сравнения: 50 000 зрителей, спрашивающих раз в секунду, - это 50 000 запросов в секунду. "
             "Почти все ответы: \"ничего не изменилось\"."),
            ("Fan-out: if we push every bid to every viewer, that is 200 bids x 50,000 viewers = 10 million "
             "messages per second. Too much. If we push only the latest price at most once per second, it is "
             "50,000 messages per second x 100 bytes = 5 MB/s, about 40 Mbps. Easy.",
             "Рассылка: если отправлять каждую ставку каждому зрителю, это 200 ставок x 50 000 зрителей = 10 млн "
             "сообщений в секунду. Слишком много. Если слать только последнюю цену не чаще раза в секунду, это "
             "50 000 сообщений в секунду x 100 байт = 5 МБ/с, около 40 Мбит/с. Легко."),
            ("Connections: 50,000 open streams. One modern server holds 100k+ connections, but we run at least "
             "3 servers to survive a failure, so about 17,000 connections each.",
             "Соединения: 50 000 открытых потоков. Один современный сервер держит 100 тыс. и больше соединений, "
             "но мы запускаем минимум 3 сервера на случай отказа, то есть около 17 000 соединений на каждый."),
            ("Distance: Europe to Australia is about 16,000 km. Light in fiber travels about 200,000 km/s, so the "
             "round trip is at least 160 ms. A new connection needs TCP (1 round trip) plus TLS (1 more), so "
             "at least 320 ms before the first byte. Reuse connections.",
             "Расстояние: от Европы до Австралии около 16 000 км. Свет в оптоволокне идёт около 200 000 км/с, "
             "значит, круговая задержка не меньше 160 мс. Новое соединение требует TCP (1 круг) плюс TLS (ещё 1), "
             "то есть не меньше 320 мс до первого байта. Переиспользуйте соединения."),
        ],
    ),
    api=dict(
        text=("Three endpoints. The bid carries an idempotency key, a unique id made by the client, so a retry "
              "cannot create a second bid.",
              "Три запроса. Ставка несёт ключ идемпотентности - уникальный id, который создаёт клиент, чтобы "
              "повтор не создал вторую ставку."),
        code="""\
GET  /items/{id}            -> item page data (REST, HTTPS)
POST /items/{id}/bids       -> 201 Created
     Idempotency-Key: 7f3a-91c2
     { "amount": 120 }
GET  /items/{id}/stream     -> text/event-stream (SSE)
     data: {"price": 120}
     data: {"price": 125}""",
    ),
    solutions=[
        dict(name=("Weak: poll over REST through one server", "Слабо: опрос по REST через один сервер"),
             text=("Every client asks `GET /items/42` once per second and shows whatever comes back. One server "
                   "answers everyone.\n\n"
                   "It is simple and it works for a handful of users. But HTTP is request-response: the server "
                   "cannot speak first, so the client has to keep asking.",
                   "Каждый клиент раз в секунду делает `GET /items/42` и показывает то, что пришло. Отвечает всем "
                   "один сервер.\n\n"
                   "Просто, и для горстки пользователей работает. Но HTTP устроен как запрос-ответ: сервер не "
                   "может заговорить первым, поэтому клиент вынужден спрашивать снова и снова."),
             points=[
                 ("50,000 requests per second, almost all of them empty. Without keep-alive, each one even opens a "
                  "new TCP connection first.",
                  "50 000 запросов в секунду, почти все пустые. Без keep-alive каждый ещё и открывает новое "
                  "TCP-соединение."),
                 ("A price change can wait up to a full second before the viewer sees it, so the < 1 s goal is "
                  "missed.",
                  "Смена цены может ждать целую секунду, пока зритель её увидит, так что цель < 1 с не "
                  "выполняется."),
                 ("One server is a single point of failure.",
                  "Один сервер - единая точка отказа."),
             ]),
        dict(name=("Good: push with SSE behind a load balancer", "Хорошо: push через SSE за балансировщиком"),
             text=("Replace polling with push. With Server-Sent Events (SSE) the client opens one HTTP request and "
                   "the server keeps the response open and writes a new line each time the price changes. We run "
                   "several push servers behind a load balancer, so one failure does not stop everything.\n\n"
                   "The price now arrives at once, and traffic is only the real changes. The client must "
                   "reconnect when the connection drops, and SSE does that automatically.",
                   "Заменяем опрос на push. В Server-Sent Events (SSE) клиент открывает один HTTP-запрос, а сервер "
                   "держит ответ открытым и дописывает новую строку при каждой смене цены. Несколько push-серверов "
                   "стоят за балансировщиком нагрузки, поэтому один отказ не останавливает всё.\n\n"
                   "Цена приходит сразу, а трафик - только реальные изменения. При обрыве клиент должен "
                   "переподключиться, и SSE делает это сам."),
             points=[
                 ("WebSocket would also work, but it is two-way and needs support from every proxy and load "
                  "balancer. Viewers never send on the stream, so SSE is enough.",
                  "WebSocket тоже подошёл бы, но он двусторонний и требует поддержки от каждого прокси и "
                  "балансировщика. Зрители по потоку ничего не отправляют, так что SSE хватает."),
                 ("Open streams are long-lived state: a plain round-robin balancer can pile connections on one "
                  "server. Prefer least connections.",
                  "Открытые потоки - это долгоживущее состояние: простой round robin может свалить соединения на "
                  "один сервер. Лучше least connections."),
                 ("Still open: the 10M messages per second fan-out, bids that retry, and failing dependencies.",
                  "Остаётся открытым: рассылка в 10 млн сообщений в секунду, повторы ставок и сбои зависимостей."),
             ]),
        dict(name=("Strong: the right protocol per job, plus failure handling",
                   "Сильно: свой протокол под каждую задачу и защита от сбоев"),
             text=("Use each tool where it fits. The page and bids go over REST on HTTPS through a Layer 7 load "
                   "balancer. The live price goes over SSE through a Layer 4 balancer, which just forwards the "
                   "connection and does not inspect it. Static files and images come from a CDN, a network of "
                   "servers near users. Inside the company, services talk gRPC with client-side balancing.\n\n"
                   "Push the latest price at most once per second per viewer, so the fan-out is 50,000 messages "
                   "per second, not 10 million. Finally, protect every call: timeouts, retries with exponential "
                   "backoff and jitter, an idempotency key for bids, and a circuit breaker around the payment "
                   "service.",
                   "Берём каждый инструмент там, где он подходит. Страница и ставки идут по REST через HTTPS и "
                   "балансировщик уровня 7. Живая цена идёт по SSE через балансировщик уровня 4, который просто "
                   "перенаправляет соединение и не смотрит внутрь. Статика и картинки отдаются из CDN - сети "
                   "серверов рядом с пользователями. Внутри компании сервисы общаются по gRPC с балансировкой на "
                   "стороне клиента.\n\n"
                   "Последнюю цену шлём не чаще раза в секунду на зрителя, так что рассылка - 50 000 сообщений в "
                   "секунду, а не 10 миллионов. И наконец, защищаем каждый вызов: таймауты, повторы с "
                   "экспоненциальной паузой и jitter, ключ идемпотентности для ставок и circuit breaker вокруг "
                   "сервиса платежей."),
             points=[
                 ("Never trust the request body: HTTPS only hides the content, it does not prove who sent it. "
                  "Take the user from the login token, not from a `user_id` field.",
                  "Не доверяйте телу запроса: HTTPS только скрывает содержимое, но не доказывает, кто его "
                  "отправил. Берите пользователя из токена входа, а не из поля `user_id`."),
                 ("Australian users still pay 160+ ms per round trip. Keep connections open, serve statics from "
                  "the CDN, and accept that physics cannot be removed.",
                  "Пользователи из Австралии всё равно платят 160+ мс за круг. Держите соединения открытыми, "
                  "отдавайте статику из CDN и примите, что физику не отменить."),
             ]),
    ],
    deep_dives=[
        dict(title=("Which protocol for which job?", "Какой протокол для какой задачи?"),
             text=("Start from the bottom. IP moves packets between machines on a best-effort basis: a packet may "
                   "be lost, duplicated or arrive late. On top of IP we choose a transport protocol.\n\n"
                   "TCP gives a reliable, ordered stream. Before sending data it makes a connection with three "
                   "messages (SYN, SYN-ACK, ACK) and then re-sends lost packets. That is the default for almost "
                   "everything. UDP has no connection and no guarantees. It is fast and fits live video, games and "
                   "DNS, where a lost packet is cheaper than waiting. Browsers cannot use raw UDP (only WebRTC "
                   "does), so for a web client use TCP.\n\n"
                   "On top comes HTTP: a stateless request-response protocol (the server remembers nothing between "
                   "requests, which makes scaling easy). REST is a style of HTTP API built around resources: "
                   "`GET /items/42`, `POST /items/42/bids`. It is the default for public APIs. gRPC uses compact "
                   "binary messages (Protocol Buffers) over HTTP/2. It is faster and strictly typed, so it is great "
                   "between services but poor for public APIs.\n\n"
                   "For pushing data: polling asks again and again; SSE keeps one HTTP response open and the "
                   "server writes many messages into it (one-way, reconnects by itself); WebSocket upgrades the "
                   "connection to a two-way channel. WebRTC connects two browsers directly and is for video calls.",
                   "Начнём с низа. IP передаёт пакеты между машинами по принципу best effort: пакет может "
                   "потеряться, продублироваться или прийти поздно. Поверх IP мы выбираем транспортный протокол.\n\n"
                   "TCP даёт надёжный упорядоченный поток. Перед отправкой данных он устанавливает соединение тремя "
                   "сообщениями (SYN, SYN-ACK, ACK), а потом пересылает потерянные пакеты. Это выбор по умолчанию "
                   "почти для всего. У UDP нет соединения и нет гарантий. Он быстрый и подходит для живого видео, "
                   "игр и DNS, где потерянный пакет дешевле ожидания. Браузеры не умеют чистый UDP (только "
                   "WebRTC), поэтому для веб-клиента берите TCP.\n\n"
                   "Дальше идёт HTTP: протокол запрос-ответ без состояния (сервер ничего не помнит между "
                   "запросами, что упрощает масштабирование). REST - стиль HTTP API вокруг ресурсов: "
                   "`GET /items/42`, `POST /items/42/bids`. Это выбор по умолчанию для публичных API. gRPC использует компактные бинарные сообщения (Protocol Buffers) поверх HTTP/2. Он "
                   "быстрее и строго типизирован, поэтому отлично подходит между сервисами, но плох для "
                   "публичных API.\n\n"
                   "Для отправки данных клиенту: polling спрашивает снова и снова; SSE держит один HTTP-ответ "
                   "открытым, и сервер пишет в него много сообщений (в одну сторону, переподключается сам); "
                   "WebSocket превращает соединение в двусторонний канал. WebRTC соединяет два браузера напрямую и "
                   "нужен для видеозвонков."),
             points=[
                 ("Do not start with WebSocket. It needs support from every proxy and balancer, and its servers "
                  "are costly to run. Use it when the client also sends often: chat, games.",
                  "Не начинайте с WebSocket. Он требует поддержки от каждого прокси и балансировщика, а его "
                  "серверы дороги. Берите его, когда клиент тоже часто шлёт данные: чат, игры."),
                 ("Safe defaults for an interview: TCP, REST over HTTPS for clients, gRPC between services.",
                  "Безопасные значения по умолчанию для интервью: TCP, REST по HTTPS для клиентов, gRPC между "
                  "сервисами."),
             ]),
        dict(title=("Load balancing: where and how", "Балансировка нагрузки: где и как"),
             text=("When we add servers, someone must tell each client which one to use. There are two ways.\n\n"
                   "Client-side balancing: the client holds the list of servers (from a registry) and picks one "
                   "itself. There is no extra hop, so it is fast. It works for a few clients you control (a Redis "
                   "Cluster client, gRPC between services) or when slow updates are fine (DNS returns a rotated "
                   "list of IPs, and each answer lives for its TTL).\n\n"
                   "A dedicated load balancer sits between clients and servers. A Layer 4 balancer works with TCP "
                   "or UDP and sees only IP addresses and ports. It is very fast and keeps one client connection "
                   "tied to one server, which suits long-lived SSE and WebSocket connections. A Layer 7 balancer "
                   "understands HTTP. It ends the client connection, reads the URL, headers and cookies, and can "
                   "send `/api/*` to one group of servers and pages to another. It costs more CPU but is much more "
                   "flexible.\n\n"
                   "Algorithms: round robin or random is fine for stateless requests. Least connections is better "
                   "for long-lived streams. IP hash gives a client the same server each time. The balancer also "
                   "runs health checks (a TCP check, or an HTTP call to `/health`) and stops sending traffic to "
                   "dead servers.",
                   "Когда мы добавляем серверы, кто-то должен сказать клиенту, каким пользоваться. Есть два пути.\n\n"
                   "Балансировка на стороне клиента: клиент хранит список серверов (из реестра) и выбирает сам. "
                   "Лишнего перехода нет, поэтому быстро. Подходит для небольшого числа клиентов, которых вы "
                   "контролируете (клиент Redis Cluster, gRPC между сервисами), или когда медленные обновления "
                   "допустимы (DNS возвращает перемешанный список IP, а каждый ответ живёт до конца своего TTL).\n\n"
                   "Выделенный балансировщик стоит между клиентами и серверами. Балансировщик уровня 4 работает с "
                   "TCP или UDP и видит только IP-адреса и порты. Он очень быстрый и привязывает одно соединение "
                   "клиента к одному серверу, что подходит для долгих SSE и WebSocket. Балансировщик уровня 7 "
                   "понимает HTTP. Он завершает соединение клиента, читает URL, заголовки и cookie и может "
                   "отправлять `/api/*` на одну группу серверов, а страницы на другую. Он съедает больше CPU, но "
                   "намного гибче.\n\n"
                   "Алгоритмы: round robin или случайный подходят для запросов без состояния. Least connections "
                   "лучше для долгих потоков. IP hash даёт клиенту один и тот же сервер. Ещё балансировщик "
                   "проверяет здоровье серверов (проверка TCP или HTTP-запрос на `/health`) и перестаёт слать "
                   "трафик на упавшие."),
             points=[
                 ("The balancer itself must not be a single point of failure: run two (in different data centers) "
                  "and let DNS rotate between them.",
                  "Сам балансировщик не должен быть единой точкой отказа: держите два (в разных дата-центрах) и "
                  "пусть DNS чередует их."),
                 ("With WebSocket or SSE, prefer an L4 balancer or an L7 one that explicitly supports long "
                  "connections.",
                  "Для WebSocket или SSE берите балансировщик L4 или L7, который явно поддерживает долгие "
                  "соединения."),
             ]),
        dict(title=("What if the network fails?", "Что делать, когда сеть подводит?"),
             text=("Assume that any network call can fail, be slow or return garbage.\n\n"
                   "Timeout: never wait forever. Pick a limit (say 2 seconds) and give up after it.\n\n"
                   "Retry with exponential backoff and jitter: after a failure, wait 1 s, then 2 s, then 4 s. Add "
                   "a random bit (jitter) to each wait, so thousands of clients do not all retry at the same "
                   "moment and crush a recovering server.\n\n"
                   "Idempotency: a retry is only safe if repeating it gives the same result. Reading is naturally "
                   "safe. Writing is not: retry a payment of $10 three times and you charge $30. So the client "
                   "attaches an idempotency key to the bid. The server stores the key with the result. When the "
                   "same key comes again, it returns the stored result and does nothing new.\n\n"
                   "Circuit breaker: when a dependency keeps failing, stop calling it. The breaker is closed "
                   "(normal) until failures cross a threshold. Then it opens: calls fail at once, and the sick "
                   "service gets room to recover. After a pause it goes half-open and lets one test call through. "
                   "If the test works, it closes. If not, it opens again.",
                   "Исходите из того, что любой сетевой вызов может упасть, затормозить или вернуть мусор.\n\n"
                   "Таймаут: никогда не ждите вечно. Выберите предел (скажем, 2 секунды) и сдавайтесь по его "
                   "истечении.\n\n"
                   "Повтор с экспоненциальной паузой и jitter: после сбоя ждём 1 с, потом 2 с, потом 4 с. К каждой "
                   "паузе добавляем случайную добавку (jitter), чтобы тысячи клиентов не повторяли запрос в один "
                   "и тот же момент и не добили восстанавливающийся сервер.\n\n"
                   "Идемпотентность: повтор безопасен, только если повторение даёт тот же результат. Чтение "
                   "безопасно само по себе. Запись - нет: повторите платёж в $10 три раза и спишете $30. Поэтому "
                   "клиент прикладывает к ставке ключ идемпотентности. Сервер сохраняет ключ вместе с результатом. "
                   "Когда приходит тот же ключ, он возвращает сохранённый результат и ничего нового не делает.\n\n"
                   "Circuit breaker: когда зависимость всё время падает, перестаньте её вызывать. Пока сбоев мало, "
                   "выключатель закрыт (норма). Когда сбои превышают порог, он открывается: вызовы падают сразу, и "
                   "больной сервис получает время прийти в себя. Через паузу он становится полуоткрытым и "
                   "пропускает один пробный вызов. Если проба удалась, он закрывается. Если нет - снова "
                   "открывается."),
             points=[
                 ("Without a breaker, retries pile onto a dead service and can cause a cascading failure (a "
                  "\"thundering herd\" that stops it from ever starting again).",
                  "Без выключателя повторы наваливаются на мёртвый сервис и могут вызвать каскадный отказ "
                  "(\"thundering herd\", из-за которого сервис вообще не может подняться)."),
                 ("The phrase interviewers love: \"retry with exponential backoff and jitter\".",
                  "Фраза, которую любят интервьюеры: \"повтор с экспоненциальной паузой и jitter\"."),
                 ("Idempotent means safe to repeat. GET and DELETE should be; POST needs a key.",
                  "Идемпотентный - значит безопасно повторять. GET и DELETE такими должны быть, а POST нужен ключ."),
             ]),
    ],
    hints=[
        ("How many requests per second does polling every second create for 50,000 viewers? What do most of the "
         "answers contain?",
         "Сколько запросов в секунду создаёт опрос раз в секунду у 50 000 зрителей? Что лежит в большинстве "
         "ответов?"),
        ("Do viewers ever send data on the live channel? Then which is enough, SSE or WebSocket?",
         "Отправляют ли зрители что-нибудь по живому каналу? Тогда что достаточно: SSE или WebSocket?"),
        ("If every bid is pushed to every viewer, how many messages per second is that? How can you cut it?",
         "Сколько сообщений в секунду, если каждую ставку отправлять каждому зрителю? Как это сократить?"),
        ("A mobile bid request times out. What goes wrong if the app simply sends it again?",
         "Запрос на ставку с мобильного завершился таймаутом. Что пойдёт не так, если приложение просто "
         "отправит его снова?"),
    ],
    rubric=[
        ("Junior: knows what DNS, TCP and HTTP do in one page load and picks REST for the API.",
         "Начинающий: знает, что делают DNS, TCP и HTTP при загрузке одной страницы, и выбирает REST для API."),
        ("Mid-level: replaces polling with SSE or WebSocket and justifies it with numbers, and puts a load "
         "balancer in front of several servers.",
         "Middle: заменяет опрос на SSE или WebSocket и обосновывает цифрами, ставит балансировщик перед "
         "несколькими серверами."),
        ("Senior: compares L4 and L7, picks least connections for streams, uses idempotency keys, backoff with "
         "jitter and timeouts, and trims the fan-out.",
         "Senior: сравнивает L4 и L7, берёт least connections для потоков, применяет ключи идемпотентности, "
         "паузу с jitter и таймауты, сокращает рассылку."),
        ("Staff: adds circuit breakers and graceful reconnects, thinks about regions, CDN and data locality, and "
         "makes the balancer itself redundant.",
         "Staff: добавляет circuit breaker и плавные переподключения, думает о регионах, CDN и близости данных "
         "и резервирует сам балансировщик."),
    ],
    pitfalls=[
        ("Choosing WebSocket for everything without saying why.",
         "Брать WebSocket для всего без объяснения, зачем."),
        ("Retrying without an idempotency key (a double charge) or without backoff (a retry storm).",
         "Повторять без ключа идемпотентности (двойное списание) или без паузы (шторм повторов)."),
        ("Forgetting that the load balancer can fail too, or using plain round robin for long-lived connections.",
         "Забыть, что балансировщик тоже может упасть, или взять простой round robin для долгих соединений."),
        ("Trusting fields in the request body, such as the user id, because \"it is HTTPS\".",
         "Доверять полям тела запроса, например id пользователя, потому что \"это же HTTPS\"."),
    ],
    followups=[
        ("How would you deploy a new version of the push servers without dropping 50,000 connections at once?",
         "Как выкатить новую версию push-серверов, не оборвав разом 50 000 соединений?"),
        ("How would you lower latency for Australian users?",
         "Как снизить задержку для пользователей из Австралии?"),
        ("What changes if bidders can also chat inside an auction room?",
         "Что изменится, если участники смогут ещё и общаться в чате внутри аукциона?"),
    ],
    figures=[
        dict(svg=sequence(["Browser", "DNS", "Server"],
                          [(0, 1, "1. IP of auction.example?"), (1, 0, "93.184.0.7", "dash"),
                           (0, 2, "2. SYN"), (2, 0, "SYN-ACK", "dash"), (0, 2, "ACK: connected"),
                           (0, 2, "3. GET /items/42"), (2, 0, "200 OK + page", "dash")], cw=170),
             caption=("One page load: DNS turns the name into an IP, TCP opens a connection with three messages, "
                      "then HTTP asks for the page. HTTPS adds a TLS handshake after step 2. Each arrow can cost a "
                      "full round trip, which is why we reuse connections.",
                      "Одна загрузка страницы: DNS превращает имя в IP, TCP открывает соединение тремя "
                      "сообщениями, потом HTTP просит страницу. HTTPS добавляет TLS-рукопожатие после шага 2. Каждая "
                      "стрелка может стоить полного круга по сети, поэтому соединения переиспользуют."),
             after="question"),
        dict(svg=arch({"b": (0, 1.2, "Browsers\nand apps", "client"), "cdn": (1, 0, "CDN\nstatic files", "cache"),
                       "l7": (1, 1, "L7 load\nbalancer", "lb"), "l4": (1, 2.4, "L4 load\nbalancer", "lb"),
                       "api": (2, 1, "API servers\nREST, HTTPS", "worker"), "push": (2, 2.4, "Push servers\nSSE streams", "worker"),
                       "bid": (3, 1, "Bid service\n(gRPC inside)"), "db": (3, 0, "Database", "db"),
                       "q": (3, 2.4, "Queue\nprice events")},
                      [("b", "cdn", "static"), ("b", "l7"), ("b", "l4", "stream"), ("l7", "api"), ("l4", "push"),
                       ("api", "bid"), ("bid", "db"), ("bid", "q"), ("q", "push")], cw=135, bw=92),
             caption=("The strong design: static files from a CDN, bids over REST through an L7 balancer, the live "
                      "price over SSE through an L4 balancer, gRPC between services, and a queue that carries "
                      "price events to the push servers.",
                      "Сильный дизайн: статика из CDN, ставки по REST через L7-балансировщик, живая цена по SSE "
                      "через L4-балансировщик, gRPC между сервисами и очередь, которая несёт события о цене на "
                      "push-серверы."),
             after=3),
        dict(svg=gtable([["Protocol", "What it gives", "Use it for"],
                         ["TCP", "reliable, ordered stream;\nneeds a handshake", "almost everything (default)"],
                         ["UDP", "no connection, no guarantees;\nvery fast", "live video, games, DNS"],
                         ["REST over HTTPS", "simple resources and verbs,\nstateless", "public and client APIs"],
                         ["gRPC", "binary, typed, fast;\nHTTP/2", "calls between services"],
                         ["SSE", "server pushes many messages\nover one response; one-way", "live prices, notifications"],
                         ["WebSocket", "two-way persistent channel;\ninfra must support it", "chat, games, editing"],
                         ["WebRTC", "browser to browser,\nneeds signaling and STUN/TURN", "video and audio calls"]],
                        [120, 240, 190], first_bold=True),
             caption=("Cheat sheet of the protocols from this lesson.",
                      "Шпаргалка по протоколам из этого урока."),
             after="d1"),
        dict(svg=gtable([["", "Layer 4 balancer", "Layer 7 balancer"],
                         ["Looks at", "IP address and port only", "URL, headers, cookies"],
                         ["Connection", "keeps the client's TCP\nconnection tied to one server",
                          "ends the client connection,\nopens a new one to a server"],
                         ["Cost", "very fast, little CPU", "slower, needs more CPU"],
                         ["Good for", "WebSocket, SSE, raw speed", "HTTP APIs, routing by path,\nsticky by cookie"]],
                        [100, 220, 230], first_bold=True),
             caption=("L4 against L7: what each balancer sees and when to choose it.",
                      "L4 против L7: что видит каждый балансировщик и когда его выбирать."),
             after="d2"),
        dict(svg=arch({"c": (0, 0, "Closed\n(normal calls)"), "o": (2.2, 0, "Open\n(fail fast)"),
                       "h": (1.1, 1.7, "Half-open\n(one test call)")},
                      [("c", "o", "too many failures"), ("o", "h", "after a pause"), ("h", "c", "test works")]),
             caption=("Circuit breaker states. If the test call in the half-open state fails, the breaker goes back "
                      "to open and waits again.",
                      "Состояния circuit breaker. Если пробный вызов в полуоткрытом состоянии не удался, выключатель "
                      "возвращается в открытое состояние и снова ждёт."),
             after="d3"),
    ],
)
