"""Design a Price Tracker (CamelCamelCamel). Follows the shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def tbl(rows, widths, ch=26, size=12, bold_first_col=False):
    """Small grey-header table with custom column widths (first row = header)."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, v in enumerate(row):
            hd = r == 0
            out.append(rect(x, y, widths[c], ch, "g" if hd else "w"))
            out.append(text(x + widths[c] / 2, y + ch / 2, v, size, bold=hd or (bold_first_col and c == 0)))
            x += widths[c]
        y += ch
    return svg(sum(widths) + 4, len(rows) * ch + 4, *out)


TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["Web crawling", "Event-driven notifications", "Time-series data"],
    title=("Design a Price Tracker (CamelCamelCamel)", "Трекер цен (CamelCamelCamel)"),
    statement=(
        "Design a price tracking service like CamelCamelCamel. It watches the prices of Amazon products over time. "
        "A user can open a chart with the price history of a product, and can subscribe to an alert such as "
        "\"tell me when this product costs less than $50\".\n\n"
        "The service also has a Chrome extension. It shows the price chart right on the Amazon product page and lets "
        "the user subscribe with one click. Amazon gives us no API and does not like scrapers, so getting the prices "
        "is part of the problem.",
        "Спроектируйте сервис отслеживания цен вроде CamelCamelCamel. Он следит за ценами товаров на Amazon. "
        "Пользователь может открыть график истории цены товара и подписаться на уведомление вида \"сообщи, "
        "когда этот товар станет дешевле $50\".\n\n"
        "У сервиса есть расширение для Chrome. Оно показывает график прямо на странице товара на Amazon и "
        "позволяет подписаться одним кликом. API у Amazon нет, а парсеры там не любят, поэтому добыча цен - тоже "
        "часть задачи.",
    ),
    examples="""\
Scale / Масштаб:
  500M Amazon products / 500 млн товаров на Amazon
  ~3,000 new products per day / ~3 000 новых товаров в день
  1M Chrome extension users / 1 млн пользователей расширения
  chart < 500 ms, alert within 1 hour / график < 500 мс, уведомление в течение часа""",
    clarify=[
        ("Do we need search, comparing prices between shops or reviews? No, those are out of scope. We only track "
         "prices and send alerts.",
         "Нужны ли поиск, сравнение цен между магазинами и отзывы? Нет, это за рамками задачи. Мы только следим за "
         "ценами и отправляем уведомления."),
        ("Does Amazon give us a price API? No. We have to collect prices ourselves, and Amazon allows only about "
         "1 request per second from one IP address.",
         "Есть ли у Amazon API с ценами? Нет. Цены мы собираем сами, а Amazon разрешает примерно 1 запрос в "
         "секунду с одного IP-адреса."),
        ("Must the data be strongly consistent? No. A chart that is a bit stale is fine, so availability matters "
         "more than consistency.",
         "Нужна ли строгая консистентность данных? Нет. График, который слегка устарел, - не беда, поэтому "
         "доступность важнее консистентности."),
        ("How fast must alerts be? Within 1 hour of the price change. Sub-minute alerts are not required.",
         "Как быстро должны приходить уведомления? В течение часа после изменения цены. Уведомления за секунды "
         "не требуются."),
    ],
    requirements=dict(
        functional=[
            ("View the price history of a product (website or Chrome extension).",
             "Смотреть историю цены товара (сайт или расширение Chrome)."),
            ("Subscribe to a price drop alert with a threshold (website or Chrome extension).",
             "Подписаться на уведомление о снижении цены с порогом (сайт или расширение Chrome)."),
        ],
        nonfunctional=[
            ("Availability over consistency: eventual consistency is fine.",
             "Доступность важнее консистентности: допустима согласованность в конечном счёте."),
            ("The system tracks 500 million products.", "Система отслеживает 500 млн товаров."),
            ("A price history query takes less than 500 ms.", "Запрос истории цены занимает меньше 500 мс."),
            ("An alert reaches the user within 1 hour of the price change.",
             "Уведомление доходит до пользователя в течение часа после изменения цены."),
        ],
        estimates=[
            ("Crawling: one pass over 500M pages at 1 page per second per IP is 500M seconds, about 16 years for one "
             "IP. With 1,000 IPs it is about 5.8 days. Crawling everything often is impossible.",
             "Краулинг: один проход по 500 млн страниц при 1 странице в секунду с одного IP - это 500 млн секунд, "
             "около 16 лет для одного IP. С 1 000 IP - около 5,8 суток. Обходить всё и часто невозможно."),
            ("Extension traffic: 1M users x about 10 product pages a day = 10M price reports per day, about 115 per "
             "second. That is small.",
             "Трафик от расширения: 1 млн пользователей x около 10 страниц товаров в день = 10 млн сообщений о "
             "цене в день, примерно 115 в секунду. Это немного."),
            ("Storage: if we keep about 1 price point per product per day, that is 500M rows x about 40 bytes = "
             "20 GB per day, roughly 7 TB per year. Price rows are append-only, so this is a time-series workload.",
             "Хранилище: если хранить около 1 точки цены на товар в день, это 500 млн строк x около 40 байт = "
             "20 ГБ в день, примерно 7 ТБ в год. Строки цен только добавляются, значит, это нагрузка "
             "временных рядов."),
        ],
    ),
    api=dict(
        text=("Two endpoints cover both features. The product id is in the URL path, so the chart responses are "
              "easy to cache.",
              "Обе функции закрывают два запроса. Идентификатор товара лежит в пути, поэтому ответы с графиками "
              "легко кэшировать."),
        code="""\
GET /products/{product_id}/price?period=30d&granularity=daily
-> [ { "ts": "2026-03-01", "price": 49.99 }, ... ]

POST /subscriptions
{ "product_id": "B08XYZ",
  "price_threshold": 50.00,
  "notification_type": "email" }
-> 200

POST /prices        // internal: used by the extension and the crawlers
{ "product_id": "B08XYZ", "price": 47.99, "source": "extension" }""",
    ),
    data_model=dict(
        text=("Users, products and subscriptions are small and use ordinary CRUD, so they go to one regular database. "
              "Prices are different: billions of rows, only appended, read by time range. They get their own "
              "store.",
              "Пользователи, товары и подписки небольшие и работают как обычный CRUD, поэтому лежат в одной "
              "обычной базе. Цены другие: миллиарды строк, только добавление, чтение по диапазону времени. Для "
              "них отдельное хранилище."),
        code="""\
Primary DB (regular SQL)
  products       product_id PK, title, url, current_price, last_checked_at, priority
  users          user_id PK, email
  subscriptions  user_id, product_id, price_threshold, last_notified_at
                 INDEX (product_id, price_threshold)

Price DB (time-series)
  prices         product_id, ts, price, source
                 INDEX (product_id, ts)""",
    ),
    solutions=[
        dict(name=("Weak: crawl everything, check with a cron job every 2 hours",
                   "Слабо: обходить всё краулером, проверять cron-задачей раз в 2 часа"),
             text=("A web crawler (a program that opens pages and reads data from them) walks through Amazon, follows "
                   "product links and saves each price in the price database. A history service reads that database "
                   "and draws charts.\n\n"
                   "Alerts come from a cron job (a task that runs on a timer). Every 2 hours it looks for changed "
                   "prices, finds subscriptions whose threshold is reached and sends emails.",
                   "Веб-краулер (программа, которая открывает страницы и читает из них данные) ходит по Amazon, "
                   "переходит по ссылкам на товары и сохраняет каждую цену в базе цен. Сервис истории читает эту "
                   "базу и рисует графики.\n\n"
                   "Уведомления делает cron-задача (задача, которая запускается по таймеру). Раз в 2 часа она ищет "
                   "изменившиеся цены, находит подписки с достигнутым порогом и отправляет письма."),
             points=[
                 ("The arithmetic fails: one pass over 500M pages takes 16 years on one IP, 5.8 days on 1,000 IPs. "
                  "Prices change many times meanwhile.",
                  "Арифметика не сходится: один проход по 500 млн страниц - 16 лет на одном IP и 5,8 суток на "
                  "1 000 IP. За это время цены много раз изменятся."),
                 ("The cron job misses the 1 hour goal (up to 2 hours of delay) and scans the database again and "
                  "again.",
                  "Cron-задача не укладывается в 1 час (задержка до 2 часов) и снова и снова сканирует базу."),
             ]),
        dict(name=("Good: extension as data source, priority crawling, event-driven alerts",
                   "Хорошо: расширение как источник данных, приоритетный краулинг, уведомления по событиям"),
             text=("First, use the 1 million extension users as a distributed crawler. When they open an Amazon page, "
                   "the extension sends the product id and price to our price report service. This covers the "
                   "products people really look at, with no scraping.\n\n"
                   "Second, our own crawlers check products by priority: many subscriptions means every few hours, "
                   "an unpopular product once a week.\n\n"
                   "Third, events replace the cron job. When a new price differs from the old one, the service puts "
                   "a `price changed` message into a message queue (a buffer where one service leaves messages and "
                   "another picks them up, for example Kafka). The notification service reads it, finds the "
                   "subscribers of that product and sends emails at once.",
                   "Во-первых, используем 1 млн пользователей расширения как распределённый краулер. Когда они "
                   "открывают страницу Amazon, расширение отправляет id товара и цену в наш сервис приёма цен. Так "
                   "покрываются товары, которые люди реально смотрят, и парсить не нужно.\n\n"
                   "Во-вторых, наши краулеры проверяют товары по приоритету: много подписок - каждые несколько "
                   "часов, непопулярный товар - раз в неделю.\n\n"
                   "В-третьих, события заменяют cron. Если новая цена отличается от старой, сервис кладёт "
                   "сообщение `price changed` в очередь сообщений (буфер, куда один сервис оставляет сообщения, а "
                   "другой их забирает, например Kafka). Сервис уведомлений читает его, находит подписчиков "
                   "товара и сразу отправляет письма."),
             points=[
                 ("Alerts now follow a price change within minutes, with no table scans.",
                  "Уведомления идут за изменением цены в течение минут, без сканирования таблиц."),
                 ("Problem: extension data can be wrong or faked. One report of `$0.01` would alert thousands of "
                  "people.",
                  "Проблема: данные расширения могут быть неверными или поддельными. Один отчёт `$0.01` разошлёт "
                  "уведомления тысячам людей."),
             ]),
        dict(name=("Strong: trust but verify, and a time-series database for charts",
                   "Сильно: доверяй, но проверяй, и база временных рядов для графиков"),
             text=("Keep the good design and add two things.\n\n"
                   "Trust but verify. Accept an extension report at once, so alerts stay fast. If it looks "
                   "suspicious (a huge drop, a user with a bad record, a product with many subscribers), put a "
                   "check job into a high-priority crawler queue. A crawler checks Amazon within 1-5 minutes. If the "
                   "report was wrong, send a correction and lower that user's trust.\n\n"
                   "Charts from a time-series database. Store prices in TimescaleDB, a PostgreSQL extension for data "
                   "indexed by time. It splits data by time and computes daily or weekly averages fast enough for "
                   "the 500 ms goal.",
                   "Оставляем хороший дизайн и добавляем две вещи.\n\n"
                   "Доверяй, но проверяй. Отчёт расширения принимаем сразу, чтобы уведомления были быстрыми. Если он "
                   "подозрительный (огромное падение, пользователь с плохой репутацией, товар с множеством "
                   "подписчиков), кладём задачу проверки в очередь краулера с высоким приоритетом. Краулер "
                   "проверяет Amazon за 1-5 минут. Если отчёт был неверным, отправляем исправление и снижаем "
                   "доверие к пользователю.\n\n"
                   "Графики из базы временных рядов. Храним цены в TimescaleDB - расширении PostgreSQL для данных, "
                   "индексируемых по времени. Оно делит данные по времени и считает средние за день или неделю "
                   "достаточно быстро для цели в 500 мс."),
             points=[
                 ("Most reports are fine, so alerts stay fast. Only rare odd reports cost an extra crawl.",
                  "Большинство отчётов нормальные, поэтому уведомления быстрые. Лишний краулинг нужен только для "
                  "редких странных отчётов."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we track 500 million products?", "Как отслеживать 500 миллионов товаров?"),
             text=("Two problems: discovery (find all products and the 3,000 new ones per day) and monitoring (keep "
                   "prices fresh). The 1 request per second per IP rule limits both, and a plain crawler fails, "
                   "as the table shows. So we spend our small crawl budget wisely.\n\n"
                   "Priority tiers. Interest follows the Pareto rule: a small share of products gets most of the "
                   "attention. Score each product by subscriptions and views. High score: check every few hours. "
                   "Medium: daily. Low: weekly or rarer.\n\n"
                   "Crowdsourcing. The extension reports every product its users view, so popular items refresh for "
                   "free, and a page seen for the first time is added to the products table. Our crawlers handle "
                   "only products that no extension user has reported recently.",
                   "Две задачи: поиск (найти все товары и 3 000 новых в день) и мониторинг (держать цены "
                   "свежими). Правило 1 запрос в секунду с IP ограничивает обе, и простой краулер не справляется, "
                   "как видно из таблицы. Поэтому небольшой бюджет обхода тратим с умом.\n\n"
                   "Приоритетные уровни. Интерес подчиняется правилу Парето: небольшая доля товаров получает "
                   "большую часть внимания. Оцениваем товар по подпискам и просмотрам. Высокий балл: проверка "
                   "раз в несколько часов. Средний: раз в сутки. Низкий: раз в неделю или реже.\n\n"
                   "Краудсорсинг. Расширение сообщает о каждом товаре, который смотрят пользователи, поэтому "
                   "популярные товары обновляются бесплатно, а страница, увиденная впервые, добавляется в таблицу "
                   "товаров. Наши краулеры занимаются только товарами, о которых давно не сообщало ни одно "
                   "расширение."),
             points=[
             ]),
        dict(title=("How do we handle fake or wrong price reports?",
                    "Как справиться с ложными и ошибочными отчётами о цене?"),
             text=("Some of 1 million users will send wrong prices, by mistake or on purpose. Example: someone "
                   "reports a new iPhone at $0.01. Thousands of subscribers rush to Amazon and see the normal price, "
                   "and trust in our alerts is gone.\n\n"
                   "Option A, validate by committee: wait until N different users report the same price (say 3). One "
                   "bad actor cannot start an alert. The cost is delay: a niche product may wait days for N "
                   "reports, and a flash sale may end first.\n\n"
                   "Option B, trust but verify (better): accept the report and alert at once. If it is suspicious, "
                   "queue a high-priority crawl that checks Amazon in 1-5 minutes. If the crawler disagrees, send a "
                   "correction and lower that user's reputation.",
                   "Часть из 1 млн пользователей будет присылать неверные цены - по ошибке или нарочно. Пример: "
                   "кто-то сообщает, что новый iPhone стоит $0.01. Тысячи подписчиков бегут на Amazon и видят "
                   "обычную цену, доверие к нашим уведомлениям потеряно.\n\n"
                   "Вариант A, проверка по большинству: ждём, пока одну и ту же цену сообщат N разных "
                   "пользователей (скажем, 3). Один злоумышленник уведомление не запустит. Цена - задержка: "
                   "нишевый товар может ждать N отчётов днями, а распродажа успеет закончиться.\n\n"
                   "Вариант B, доверяй, но проверяй (лучше): принимаем отчёт и уведомляем сразу. Если он "
                   "подозрительный, ставим в очередь краулинг с высоким приоритетом, который проверит Amazon за "
                   "1-5 минут. Если краулер не согласен, отправляем исправление и снижаем репутацию "
                   "пользователя."),
             points=[
                 ("Suspicious means: a big drop in percent, a user with past mistakes, or a product with many "
                  "subscribers.",
                  "Подозрительным считаем: большое падение в процентах, пользователя с прошлыми ошибками или "
                  "товар с множеством подписчиков."),
             ]),
        dict(title=("How do we notify subscribers within an hour, without scanning tables?",
                    "Как уведомлять подписчиков в течение часа, не сканируя таблицы?"),
             text=("The cron job asks the wrong question, \"what changed in the last 2 hours?\" We should ask "
                   "\"who cares about this change?\" at the moment it happens. So every price change publishes an "
                   "event. Two ways to do it.\n\n"
                   "Change data capture (CDC): the database itself writes each new row into a stream such as Kafka. "
                   "Application code does not need to remember anything, but even tiny changes become events.\n\n"
                   "Dual write: the service that saves the price also publishes the event. We can drop tiny changes, "
                   "but if one of the two writes fails, the database and the stream disagree.\n\n"
                   "Then the notification service runs one query, \"subscriptions of this product with threshold >= "
                   "new price\", using the index `(product_id, price_threshold)`, and sends emails.",
                   "Cron задаёт не тот вопрос: \"что изменилось за последние 2 часа?\" Нужно спрашивать \"кому "
                   "важно это изменение?\" в момент, когда оно произошло. Поэтому каждое изменение цены "
                   "публикует событие. Есть два способа.\n\n"
                   "Change data capture (CDC): сама база записывает каждую новую строку в поток, например Kafka. "
                   "Коду приложения ничего помнить не нужно, но событиями становятся даже мелкие изменения.\n\n"
                   "Двойная запись: сервис, который сохраняет цену, сам публикует и событие. Мелкие изменения "
                   "можно отбросить, но если одна из двух записей не удастся, база и поток разойдутся.\n\n"
                   "Дальше сервис уведомлений делает один запрос \"подписки на этот товар с порогом >= новой "
                   "цены\" по индексу `(product_id, price_threshold)` и отправляет письма."),
             points=[
                 ("Messages can arrive twice, so sending must be safe to repeat: check `last_notified_at`.",
                  "Сообщения могут прийти дважды, поэтому отправка должна быть безопасна при повторе: "
                  "проверяйте `last_notified_at`."),
             ]),
        dict(title=("How do we serve price charts in under 500 ms?",
                    "Как отдавать графики цен быстрее 500 мс?"),
             text=("A popular product has thousands of price points over years. A 2-year chart needs averages by "
                   "day or week, and computing them from raw rows on every request is too slow in an ordinary "
                   "table.\n\n"
                   "Option A, pre-aggregation: a nightly job writes daily and monthly summaries (average, min, max) "
                   "into a separate table. A 2-year chart reads 24 monthly rows. Fast, but charts can be 24 hours "
                   "old.\n\n"
                   "Option B, a time-series database such as TimescaleDB: it splits data into time-based chunks, "
                   "compresses old ones and runs `time_bucket('1 day', ts)` with `avg(price)` quickly. No batch "
                   "jobs, any granularity on demand, and we stay in PostgreSQL.",
                   "У популярного товара тысячи точек цены за годы. Графику за 2 года нужны средние по дням или "
                   "неделям, а считать их из сырых строк на каждый запрос в обычной таблице слишком "
                   "медленно.\n\n"
                   "Вариант A, предагрегация: ночная задача пишет дневные и месячные сводки (среднее, минимум, "
                   "максимум) в отдельную таблицу. График за 2 года читает 24 месячные строки. Быстро, но график "
                   "может отставать на сутки.\n\n"
                   "Вариант B, база временных рядов вроде TimescaleDB: она делит данные на чанки по времени, "
                   "сжимает старые и быстро выполняет `time_bucket('1 day', ts)` с `avg(price)`. Без пакетных "
                   "задач, любая детализация по запросу, и мы остаёмся в PostgreSQL."),
             points=[
             ]),
    ],
    hints=[
        ("How long would one crawler need to visit 500M pages at 1 page per second? What about 1,000 crawlers?",
         "Сколько времени одному краулеру нужно, чтобы обойти 500 млн страниц при 1 странице в секунду? А "
         "тысяче краулеров?"),
        ("Do all products deserve the same crawl frequency? Who is interested in a product, and how can you "
         "measure it?",
         "Заслуживают ли все товары одинаковой частоты обхода? Кому интересен товар и как это измерить?"),
        ("You have an extension running in 1 million browsers. Can it help to collect prices?",
         "У вас есть расширение в 1 млн браузеров. Может ли оно помочь собирать цены?"),
        ("What if an extension user sends a fake price of $0.01? How can you check it without slowing down real "
         "alerts?",
         "Что, если пользователь расширения отправит ложную цену $0.01? Как проверить её, не замедляя настоящие "
         "уведомления?"),
    ],
    rubric=[
        ("Junior: working design with a price table, subscriptions table, crawler and a polling job. Needs help "
         "to see why it does not scale.",
         "Начинающий: рабочий дизайн с таблицей цен, таблицей подписок, краулером и опросом по таймеру. Нужна "
         "помощь, чтобы увидеть, почему это не масштабируется."),
        ("Mid-level: computes the crawl arithmetic, explains why polling is wasteful and proposes events with a "
         "queue.",
         "Middle: считает арифметику краулинга, объясняет, почему опрос расточителен, и предлагает события через "
         "очередь."),
        ("Senior: finds the data collection as the core problem, uses the extension and priority tiers, and "
         "designs trust-but-verify and time-series storage.",
         "Senior: видит сбор данных как главную проблему, использует расширение и приоритетные уровни, "
         "проектирует схему \"доверяй, но проверяй\" и хранилище временных рядов."),
        ("Staff: ties technical choices to trust and retention, plans the evolution from simple to scaled, and "
         "discusses legal and blocking risks with Amazon.",
         "Staff: связывает технические решения с доверием и удержанием пользователей, планирует развитие от "
         "простого к масштабному и обсуждает юридические риски и блокировки со стороны Amazon."),
    ],
    pitfalls=[
        ("Skipping the question \"how do we get the prices?\" and treating the crawler as a black box.",
         "Пропустить вопрос \"откуда мы берём цены?\" и считать краулер чёрным ящиком."),
        ("Believing that we can just add more crawler servers. Every IP is limited to about 1 request per second.",
         "Считать, что можно просто добавить серверов-краулеров. Каждый IP ограничен примерно одним запросом "
         "в секунду."),
        ("Trusting extension data blindly, or blocking all alerts until many users confirm.",
         "Слепо доверять данным расширения или, наоборот, блокировать все уведомления, пока их не подтвердят "
         "многие пользователи."),
    ],
    followups=[
        ("How would you support alerts for \"price lower than the 90-day average\" instead of a fixed threshold?",
         "Как поддержать уведомления \"цена ниже средней за 90 дней\" вместо фиксированного порога?"),
        ("How would you spread crawler IPs and avoid being blocked by Amazon?",
         "Как распределять IP краулеров и не попасть под блокировку Amazon?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "g": (1, 0, "API gateway"), "h": (2, 0, "Price history\nservice"),
                       "p": (3, 0, "Price DB", "db"),
                       "a": (2, 1, "Amazon", "ext"), "cr": (3, 1, "Web crawler", "worker"),
                       "cj": (1, 2, "Cron job\n(every 2 h)", "worker"), "pd": (3, 2, "Primary DB\n(subs, users)", "db"),
                       "em": (0, 2, "Email", "ext")},
                      [("c", "g"), ("g", "h"), ("h", "p", "", "both"), ("cr", "a"), ("cr", "p", "write"),
                       ("cj", "pd", "find subscribers"), ("cj", "em")],
                      cw=130, bw=94, bh=52),
             caption=("The first design: a crawler fills the price database, a history service draws charts, and a "
                      "cron job sends emails every 2 hours.",
                      "Первый вариант: краулер наполняет базу цен, сервис истории рисует графики, а cron-задача "
                      "рассылает письма раз в 2 часа."),
             after=1),
        dict(svg=arch({"ex": (0, 0, "Chrome\nextension", "client"), "rs": (1, 0, "Price report\nservice"),
                       "ev": (2, 0, "Kafka", "queue"), "no": (3, 0, "Notification\nservice"),
                       "cr": (1, 1, "Crawlers\n(by priority)", "worker"), "p": (2, 1, "Price DB", "db"),
                       "su": (3, 1, "Subs\nDB", "db"),
                       "u": (0, 2, "Website\nclient", "client"), "h": (1, 2, "Price history\nservice")},
                      [("ex", "rs"), ("cr", "rs", "price"), ("rs", "p", "store"), ("rs", "ev"),
                       ("ev", "no"), ("no", "su", "who cares?"), ("u", "h"), ("h", "p")],
                      cw=130, bw=94, bh=52),
             caption=("With the extension as a data source, priority crawlers and a price-change event stream "
                      "instead of the cron job.",
                      "Расширение как источник данных, краулеры с приоритетами и поток событий об изменении цены "
                      "вместо cron-задачи."),
             after=2),
        dict(svg=tbl([("Crawler IPs (1 page/s each)", "One pass over 500M pages"),
                      ("1", "about 16 years"), ("100", "about 58 days"),
                      ("1,000", "about 5.8 days"), ("10,000", "about 14 hours")], [200, 180]),
             caption=("Why a plain crawler fails: even 1,000 IPs need almost 6 days for one pass. Prices change "
                      "many times a day.",
                      "Почему простой краулер не работает: даже 1 000 IP нужно почти 6 суток на один проход. Цены "
                      "меняются много раз в день."),
             after="d1"),
        dict(svg=sequence(["Extension", "Price service", "Crawler queue", "Crawler"],
                          [(0, 1, "report $499 -> $5"), (1, 1, "accept, send alert"), (1, 2, "suspicious: verify"),
                           (2, 3, "high-priority job"), (3, 1, "real price (Amazon)", "dash"),
                           (1, 1, "wrong? send correction")]),
             caption=("Trust but verify: the report is accepted at once, and a suspicious one is checked by a crawler "
                      "within 1-5 minutes.",
                      "Доверяй, но проверяй: отчёт принимается сразу, а подозрительный проверяет краулер за "
                      "1-5 минут."),
             after="d2"),
    ],
)
