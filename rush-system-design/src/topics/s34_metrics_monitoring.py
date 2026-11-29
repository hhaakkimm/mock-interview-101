"""Design metrics monitoring: agents + Kafka ingestion, time-series DB, rollups, alerts, cardinality."""
from figs import *
from sdfigs import *

BIG = dict(cw=170, bw=104, bh=52, rh=92)

TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Time-series database", "Ingestion pipeline", "Alerting", "Scaling writes"],
    title=("Design Metrics Monitoring", "Система мониторинга метрик"),
    statement=(
        "Design a metrics monitoring platform like Datadog or Prometheus with Grafana. Servers and services send "
        "numbers about themselves (CPU load, memory, request latency, error counters). The platform stores them, "
        "draws them on dashboards, and sends an alert (Slack, email, a pager) when something looks wrong, for "
        "example \"p99 latency above 500 ms for 5 minutes\".\n\n"
        "Engineers use it during incidents, so it must work exactly when everything else is on fire.",
        "Спроектируйте платформу мониторинга метрик вроде Datadog или Prometheus с Grafana. Серверы и сервисы "
        "присылают числа о себе (нагрузка CPU, память, задержка запросов, счётчики ошибок). Платформа хранит их, "
        "рисует на дашбордах и отправляет алерт (Slack, почта, пейджер), когда что-то выглядит плохо, например "
        "\"p99 задержки выше 500 мс в течение 5 минут\".\n\n"
        "Инженеры пользуются ей во время аварий, поэтому она должна работать именно тогда, когда всё остальное "
        "горит.",
    ),
    examples="""\
Scale / Масштаб:
  500,000 servers, 100 metrics each every 10 s / 500 000 серверов, по 100 метрик каждые 10 с
  = 5M data points per second, ~1 GB/s raw / = 5 млн точек в секунду, ~1 ГБ/с сырых данных
  dashboards in seconds, alert < 1 minute / дашборды за секунды, алерт < 1 минуты""",
    clarify=[
        ("Do we need logs, traces or ML anomaly detection? No. Only metrics.",
         "Нужны ли логи, трейсы и поиск аномалий через ML? Нет. Только метрики."),
        ("How fast must an alert fire? Within 1 minute of the event. Alerts are usually set on averages over "
         "several minutes, so a few seconds do not matter.",
         "Как быстро должен срабатывать алерт? В течение 1 минуты после события. Алерты обычно ставят на средние "
         "за несколько минут, поэтому несколько секунд не важны."),
        ("What if data arrives late or out of order? It happens often because of the network. The system must "
         "accept it.",
         "Что если данные приходят поздно или не по порядку? Это бывает часто из-за сети. Система должна их "
         "принимать."),
        ("Is eventual consistency fine? Yes for dashboards. Alert evaluation must be reliable.",
         "Допустима ли согласованность в конечном счёте? Да для дашбордов. Проверка алертов должна быть "
         "надёжной."),
    ],
    requirements=dict(
        functional=[
            ("Ingest metrics (CPU, memory, latency, custom counters) from services.",
             "Принимать метрики (CPU, память, задержки, свои счётчики) от сервисов."),
            ("Query and chart metrics with filters, aggregations and time ranges.",
             "Запрашивать и рисовать метрики с фильтрами, агрегациями и диапазонами времени."),
            ("Define alert rules: a condition over a time window.",
             "Задавать правила алертов: условие на временном окне."),
            ("Notify people when an alert fires (email, Slack, PagerDuty).",
             "Уведомлять людей, когда алерт сработал (почта, Slack, PagerDuty)."),
        ],
        nonfunctional=[
            ("Ingest 5 million data points per second from 500,000 servers.",
             "Принимать 5 млн точек в секунду от 500 000 серверов."),
            ("Dashboard queries return in seconds, even over weeks of data.",
             "Запросы дашбордов возвращаются за секунды, даже по данным за недели."),
            ("Alerts fire within 1 minute.", "Алерты срабатывают в течение 1 минуты."),
            ("Highly available. Late and out-of-order data is handled.",
             "Высокая доступность. Поздние и неупорядоченные данные обрабатываются."),
        ],
        estimates=[
            ("Ingestion: 500,000 servers x 100 metrics / 10 s = 5,000,000 points per second. At about 200 bytes each "
             "that is 1 GB per second, or 86 TB per day raw.",
             "Приём: 500 000 серверов x 100 метрик / 10 с = 5 000 000 точек в секунду. По примерно 200 байт это "
             "1 ГБ в секунду, или 86 ТБ в сутки сырыми."),
            ("Requests: if each server agent sends one batch every 10 s, that is 500,000 / 10 = 50,000 requests per "
             "second, not 5 million.",
             "Запросы: если агент каждого сервера шлёт одну пачку раз в 10 с, это 500 000 / 10 = 50 000 запросов в "
             "секунду, а не 5 млн."),
            ("A raw 30-day dashboard query: 30 days x 8,640 points per day = 259,200 points per series. For 1,000 "
             "pods that is 259M rows, about 25 GB for one chart. Far too slow, so we need rollups.",
             "Сырой запрос дашборда за 30 дней: 30 дней x 8 640 точек в день = 259 200 точек на серию. Для 1 000 "
             "подов это 259 млн строк, около 25 ГБ на один график. Слишком медленно, поэтому нужны rollup-и."),
            ("Alert rules: 10,000 rules checked every 15 s = about 670 queries per second.",
             "Правила алертов: 10 000 правил раз в 15 с = около 670 запросов в секунду."),
        ],
    ),
    api=dict(
        text=("Three endpoints. Ingestion is batched, and in real life it would use a compact binary format "
              "(protobuf) instead of JSON. The query language is modelled on PromQL, the Prometheus language.",
              "Три запроса. Приём идёт пачками, а в реальности вместо JSON использовали бы компактный бинарный "
              "формат (protobuf). Язык запросов устроен по образцу PromQL, языка Prometheus."),
        code="""\
POST /metrics/ingest
{ "metrics": [ { "name": "cpu_usage", "labels": {"host": "server-1"},
                 "value": 0.75, "timestamp": 1640000000 }, ... ] }

GET /metrics/query?query=avg(cpu_usage{region="us-east"})&start=A&end=B&step=60
-> { "timestamps": [...], "values": [...] }

POST /alerts/rules
{ "name": "High CPU", "query": "avg(cpu_usage{region='us-east'}) > 0.9",
  "for": "5m", "notifications": ["slack:#oncall", "pagerduty:infra"] }""",
    ),
    data_model=dict(
        text=("Three words. A metric is a named measurement (`cpu_usage`). Labels are key-value tags that say where "
              "it came from (`host=server-1`, `region=us-east`). A series is one unique metric + labels "
              "combination followed over time: `cpu_usage{host=server-1}` is one series, `cpu_usage{host=server-2}` "
              "is another. 500,000 servers mean 500,000 series for this one metric.",
              "Три слова. Метрика - это именованное измерение (`cpu_usage`). Labels - пары ключ-значение, которые "
              "говорят, откуда оно (`host=server-1`, `region=us-east`). Серия (series) - одна уникальная "
              "комбинация метрика + labels, наблюдаемая во времени: `cpu_usage{host=server-1}` - одна серия, "
              "`cpu_usage{host=server-2}` - другая. 500 000 серверов дают 500 000 серий этой одной метрики."),
        code="""\
data point      series_id (hash of name + labels), timestamp, value
alert_rules     rule_id PK, name, query, for_duration, notifications[]   (Postgres)
dashboards      dashboard_id PK, panels[ { title, query } ]              (Postgres)
Rollups         raw 10 s: 15 days | 1 min: 90 days | 1 hour: 1 year""",
    ),
    solutions=[
        dict(name=("Weak: servers write straight to Postgres",
                   "Слабо: серверы пишут прямо в Postgres"),
             text=("Each server sends points to an ingestion service, which inserts a row per point into Postgres "
                   "(`metric_name, labels, value, timestamp`). Dashboards run SQL with `GROUP BY` time bucket. "
                   "Alerts are a cron script that runs SQL.\n\n"
                   "For a few hundred servers this is fine.",
                   "Каждый сервер шлёт точки в сервис приёма, который вставляет по строке на точку в Postgres "
                   "(`metric_name, labels, value, timestamp`). Дашборды делают SQL с `GROUP BY` по временному "
                   "интервалу. Алерты - cron-скрипт с SQL.\n\n"
                   "Для пары сотен серверов это нормально."),
             points=[
                 ("5 million inserts per second is far beyond Postgres. Sharding breaks queries that span shards.",
                  "5 млн вставок в секунду Postgres не потянет. Шардирование ломает запросы по нескольким шардам."),
                 ("Queries slow down as the table grows, and deleting old rows (retention) hurts a lot.",
                  "Запросы замедляются с ростом таблицы, а удаление старых строк (retention) очень дорого."),
                 ("No buffer: if the database slows down, points are simply lost.",
                  "Буфера нет: если база тормозит, точки просто теряются."),
             ]),
        dict(name=("Good: agents, Kafka and a time-series database",
                   "Хорошо: агенты, Kafka и база временных рядов"),
             text=("A small agent runs on every server. It collects metrics locally, batches them, and sends a batch "
                   "every 10 seconds. So the platform gets 50,000 requests per second instead of 5 million. The "
                   "ingestion service validates the batch and publishes it to Kafka. Kafka is a durable log: it "
                   "stores messages on disk and consumers read at their own pace, so spikes are absorbed. Consumers "
                   "write into a time-series database (TSDB), a database built for numbers stamped with time.\n\n"
                   "A separate query service sits in front of the TSDB for dashboards. The alert evaluator is a "
                   "service that reads rules from Postgres and runs them as queries on the same TSDB on a schedule "
                   "(every 15-60 s), exactly like Prometheus.",
                   "На каждом сервере работает маленький агент. Он собирает метрики локально, группирует их и шлёт "
                   "пачку раз в 10 секунд. Платформа получает 50 000 запросов в секунду вместо 5 млн. Сервис "
                   "приёма проверяет пачку и публикует её в Kafka. Kafka - это надёжный журнал: хранит сообщения на "
                   "диске, а потребители читают в своём темпе, поэтому всплески сглаживаются. Потребители пишут в "
                   "базу временных рядов (TSDB) - базу, созданную для чисел с отметкой времени.\n\n"
                   "Перед TSDB стоит отдельный сервис запросов для дашбордов. Проверка алертов - сервис, который "
                   "читает правила из Postgres и по расписанию (каждые 15-60 с) выполняет их как запросы к той же "
                   "TSDB, как это делает Prometheus."),
             points=[
                 ("A TSDB suits this load: append-only writes, data cut into time chunks, strong compression, and "
                  "built-in rollups.",
                  "TSDB подходит под нагрузку: запись только в конец, данные нарезаны по времени, сильное сжатие и "
                  "встроенные rollup-и."),
                 ("Still weak: long dashboard queries scan too much data, a series explosion can overload the TSDB, "
                  "and alerts call Slack directly.",
                  "Остаётся слабым: долгие запросы дашбордов читают слишком много, взрыв числа серий может "
                  "перегрузить TSDB, а алерты ходят в Slack напрямую."),
             ]),
        dict(name=("Strong: rollups + cache, notification service, cardinality limits, redundancy",
                   "Сильно: rollup-и + кэш, сервис уведомлений, лимиты cardinality, избыточность"),
             text=("Add what the Good design lacked.\n\n"
                   "Reads: store data at several resolutions (rollups) and put a Redis cache in front of the query "
                   "service. Alerts: send firing alerts to a Notification service that groups, deduplicates and "
                   "retries, instead of calling Slack directly. Safety: every stage is redundant (several ingestion "
                   "servers, replicated Kafka, replicated TSDB), agents buffer locally when the network is down, and "
                   "ingestion enforces limits on the number of series.",
                   "Добавляем то, чего не хватало в хорошем варианте.\n\n"
                   "Чтение: храним данные в нескольких разрешениях (rollup-и) и ставим кэш Redis перед сервисом "
                   "запросов. Алерты: отправляем сработавшие алерты в сервис уведомлений, который группирует, "
                   "убирает дубли и повторяет отправку, вместо прямого вызова Slack. Надёжность: каждый этап "
                   "дублирован (несколько серверов приёма, Kafka с репликами, TSDB с репликами), агенты буферизуют "
                   "данные локально при сбое сети, а приём ограничивает число серий."),
             points=[
                 ("Dashboards load from rollups and cache in well under a second.",
                  "Дашборды грузятся из rollup-ов и кэша значительно быстрее секунды."),
                 ("When things break we should lose freshness, not correctness: late data still arrives.",
                  "При сбоях мы теряем свежесть, а не корректность: запоздавшие данные всё равно доходят."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we ingest 5 million points per second?", "Как принимать 5 млн точек в секунду?"),
             text=("Three layers of defence.\n\n"
                   "Agents at the edge: each server batches its own points, so 5M points per second become 50,000 "
                   "requests per second. Agents can also pre-aggregate (compute percentiles locally).\n\n"
                   "Kafka in the middle: absorbs spikes, keeps data durable, and lets many consumers write in "
                   "parallel. Partition by a hash of the series (metric + labels), so one series stays in order.\n\n"
                   "A write-friendly TSDB at the end (InfluxDB, TimescaleDB, VictoriaMetrics), sharded by time and "
                   "by series hash.\n\n"
                   "A warning about the queue: if the platform is down for 5 minutes, it must later replay 5 minutes "
                   "of data on top of live data. If you are at 75% capacity, catching up takes a long time. "
                   "For monitoring it is often better to drop some old data than to run behind forever.",
                   "Три уровня защиты.\n\n"
                   "Агенты на краю: каждый сервер группирует свои точки, так что 5 млн точек в секунду превращаются "
                   "в 50 000 запросов в секунду. Агенты могут ещё и предагрегировать (считать перцентили "
                   "локально).\n\n"
                   "Kafka посередине: сглаживает всплески, хранит данные надёжно и позволяет многим потребителям "
                   "писать параллельно. Партиционируем по хешу серии (метрика + labels), чтобы одна серия шла по "
                   "порядку.\n\n"
                   "В конце - TSDB, удобная для записи (InfluxDB, TimescaleDB, VictoriaMetrics), шардированная по "
                   "времени и хешу серии.\n\n"
                   "Предупреждение про очередь: если платформа лежала 5 минут, потом ей надо проиграть 5 минут "
                   "данных поверх живых. При загрузке 75% догонять придётся долго. В мониторинге часто лучше "
                   "отбросить часть старых данных, чем вечно отставать."),
             points=[
                 ("Late and out-of-order points are accepted: the TSDB places them by their own timestamp.",
                  "Запоздавшие и неупорядоченные точки принимаются: TSDB ставит их по их собственной метке времени."),
             ]),
        dict(title=("How do we make dashboards fast over weeks of data?",
                    "Как сделать дашборды быстрыми на данных за недели?"),
             text=("Walk the math first: 30 days of 10-second points is 259,200 points per series. For 1,000 pods "
                   "that is 259 million rows, about 25 GB, minutes of work for one chart.\n\n"
                   "Rollups: pre-compute coarser versions. Raw 10 s kept 15 days, 1-minute averages 90 days, "
                   "1-hour averages 1 year. A 30-day chart reads the hourly rollup: 720 points per series instead of "
                   "259,200. The price: rollups lose detail. You cannot get a p99 from averages, so percentile "
                   "metrics must store histograms at each level.\n\n"
                   "Cache: two dashboard refreshes 10 seconds apart share almost all data. Split a query into "
                   "old part (served from Redis) and the last 2 hours (read fresh from the TSDB). Popular dashboards "
                   "can even be pre-computed on a schedule.",
                   "Сначала цифры: 30 дней точек по 10 секунд - это 259 200 точек на серию. Для 1 000 подов "
                   "259 млн строк, около 25 ГБ, минуты работы на один график.\n\n"
                   "Rollup-и: заранее считаем более грубые версии. Сырые 10 с храним 15 дней, средние по минуте - 90 "
                   "дней, средние по часу - год. График за 30 дней читает часовой rollup: 720 точек на серию вместо "
                   "259 200. Цена: rollup-ы теряют детали. p99 из средних не получить, поэтому для перцентилей на "
                   "каждом уровне нужно хранить гистограммы.\n\n"
                   "Кэш: два обновления дашборда с разницей в 10 секунд делят почти все данные. Разбиваем запрос "
                   "на старую часть (из Redis) и последние 2 часа (свежие из TSDB). Популярные дашборды можно "
                   "даже предрасчитывать по расписанию."),
             points=[
                 ("The query service picks the resolution from the time range and the requested step.",
                  "Сервис запросов выбирает разрешение по диапазону времени и запрошенному шагу."),
                 ("When data is backfilled or corrected, invalidate the affected cache entries.",
                  "Когда данные доливаются или исправляются, сбрасывайте затронутые записи кэша."),
             ]),
        dict(title=("How do alerts work, and how do we make them reliable?",
                    "Как работают алерты и как сделать их надёжными?"),
             text=("Alerts are scheduled queries. The alert evaluator reads rules from Postgres, runs each as a "
                   "query on the TSDB every 15-60 seconds, and keeps a state per rule: OK, pending (condition true "
                   "but not for long enough), firing. 10,000 rules every 15 s is about 670 queries per second, which "
                   "is acceptable. For the few critical alerts that need seconds, a stream processor such as Flink "
                   "can read the Kafka topic and evaluate windows in memory. Most teams do not need it.\n\n"
                   "Never call Slack or PagerDuty directly from the evaluator. If the provider is slow, the alert is "
                   "lost. Write the alert event to Kafka and let a Notification service deliver it. This service "
                   "deduplicates (the same incident each minute is one page, not sixty), groups (100 servers in one "
                   "cluster become one message), supports silencing during maintenance, retries, and escalates if "
                   "nobody acknowledges.\n\n"
                   "Do not monitor the monitoring system with itself: use a small independent watchdog.",
                   "Алерты - это запросы по расписанию. Проверщик алертов читает правила из Postgres, выполняет "
                   "каждое как запрос к TSDB каждые 15-60 секунд и держит состояние по каждому правилу: OK, pending "
                   "(условие истинно, но недостаточно долго), firing. 10 000 правил каждые 15 с - это около 670 "
                   "запросов в секунду, это приемлемо. Для нескольких критичных алертов, которым нужны секунды, "
                   "потоковый процессор вроде Flink может читать топик Kafka и считать окна в памяти. Большинству "
                   "команд он не нужен.\n\n"
                   "Никогда не вызывайте Slack или PagerDuty прямо из проверщика. Если провайдер тормозит, алерт "
                   "теряется. Пишите событие алерта в Kafka, а доставляет его сервис уведомлений. Он убирает дубли "
                   "(один и тот же инцидент каждую минуту - это одно сообщение, а не шестьдесят), группирует (100 "
                   "серверов одного кластера - одно сообщение), поддерживает заглушение на время работ, повторяет "
                   "отправку и эскалирует, если никто не подтвердил.\n\n"
                   "Не мониторьте систему мониторинга ею же самой: нужен небольшой независимый сторожевой процесс."),
             points=[
                 ("Rules: a condition plus a `for` duration, so a 10-second blip does not wake anybody.",
                  "Правила: условие плюс длительность `for`, чтобы всплеск на 10 секунд никого не будил."),
             ]),
        dict(title=("What is cardinality explosion and how do we stop it?",
                    "Что такое cardinality explosion и как её остановить?"),
             text=("Every unique metric + labels combination is a new series. A metric `http_requests` with labels "
                   "host (1,000), region (5), endpoint (200), status (10) and method (5) can reach 1,000 x 5 x 200 x "
                   "10 x 5 = 50 million series. Add a label like `user_id` and it becomes billions. Each series costs "
                   "memory and index space, writes slow down, and any total over the metric has to read every series.\n\n"
                   "Defence at ingestion: keep a policy per metric (allowed label keys, maximum series count). "
                   "For each point: drop label keys not in the allowlist, hash the rest into a series id, check in "
                   "Redis whether the series exists, and if it is new, check the cap. Over the cap: drop the point, "
                   "increase a `dropped_metrics` counter, and alert the owner.",
                   "Каждая уникальная комбинация метрика + labels - новая серия. Метрика `http_requests` с labels "
                   "host (1 000), region (5), endpoint (200), status (10) и method (5) может дойти до 1 000 x 5 x "
                   "200 x 10 x 5 = 50 млн серий. Добавьте label вроде `user_id` - и это миллиарды. Каждая серия "
                   "стоит памяти и места в индексе, запись замедляется, а любая сумма по метрике читает все "
                   "серии.\n\n"
                   "Защита при приёме: для каждой метрики хранится политика (разрешённые ключи labels, максимум "
                   "серий). Для каждой точки: убираем ключи labels не из белого списка, хешируем остальное в id "
                   "серии, проверяем в Redis, существует ли серия, а если она новая - проверяем лимит. Сверх лимита: "
                   "точку отбрасываем, увеличиваем счётчик `dropped_metrics` и оповещаем владельца."),
             points=[
                 ("Never use unbounded values (user id, request id, URL with ids) as labels.",
                  "Никогда не используйте неограниченные значения (id пользователя, id запроса, URL с id) как "
                  "labels."),
             ]),
    ],
    hints=[
        ("Why is 5 million inserts per second a problem for Postgres? How many requests per second do you get "
         "if each server sends one batch every 10 seconds?",
         "Почему 5 млн вставок в секунду - проблема для Postgres? Сколько запросов в секунду получится, если "
         "каждый сервер шлёт одну пачку раз в 10 секунд?"),
        ("What does Kafka give you between ingestion and storage? What if the database is slow for 5 minutes?",
         "Что даёт Kafka между приёмом и хранилищем? Что если база тормозит 5 минут?"),
        ("How many points does a 30-day chart read from raw 10-second data? How can you read fewer?",
         "Сколько точек читает график за 30 дней из сырых данных по 10 секунд? Как читать меньше?"),
        ("Why must the alert evaluator not call Slack directly? What does 100 servers breaching at once look like "
         "to an on-call engineer?",
         "Почему проверщик алертов не должен звонить в Slack напрямую? Как выглядят 100 серверов, нарушивших "
         "порог одновременно, для дежурного инженера?"),
    ],
    rubric=[
        ("Junior: three endpoints, the metric / label / series idea, and a database for metrics plus a dashboard "
         "query.",
         "Начинающий: три запроса, идея metric / label / series, база для метрик и запрос для дашборда."),
        ("Mid-level: sees that Postgres cannot take 5M writes per second, adds Kafka, picks a time-series database, "
         "alerts as scheduled queries.",
         "Middle: видит, что Postgres не потянет 5 млн записей в секунду, добавляет Kafka, выбирает базу "
         "временных рядов, алерты как запросы по расписанию."),
        ("Senior: agents for batching, rollups with resolutions, query cache with splitting, a separate "
         "Notification service with dedup and grouping.",
         "Senior: агенты для пакетирования, rollup-и с разрешениями, кэш запросов с разбиением, отдельный сервис "
         "уведомлений с дедупликацией и группировкой."),
        ("Staff: cardinality enforcement, the backlog-vs-drop trade-off, stream alerting only where justified, and "
         "watchdog for the monitor itself.",
         "Staff: контроль cardinality, компромисс очередь или отбрасывание, потоковые алерты только где "
         "оправдано и сторожевой процесс для самого мониторинга."),
    ],
    pitfalls=[
        ("Using a general SQL database for 5M writes per second and weeks of history.",
         "Брать универсальную SQL-базу под 5 млн записей в секунду и историю за недели."),
        ("Letting every server push straight into storage with no agent and no buffer.",
         "Пускать каждый сервер писать прямо в хранилище без агента и без буфера."),
        ("Calling the notification provider directly, so one Slack outage loses the alert.",
         "Звонить провайдеру уведомлений напрямую, из-за чего один сбой Slack теряет алерт."),
        ("Allowing unlimited label values, so series count explodes.",
         "Разрешать неограниченные значения labels, из-за чего число серий взрывается."),
    ],
    followups=[
        ("How would you compute an accurate p99 across thousands of servers from rollups?",
         "Как посчитать точный p99 по тысячам серверов из rollup-ов?"),
        ("How would you monitor the monitoring system itself?",
         "Как бы вы мониторили саму систему мониторинга?"),
        ("How would you extend this to multiple regions?",
         "Как расширить это на несколько регионов?"),
    ],
    figures=[
        dict(svg=arch({"s": (0, 0.5, "500K servers", "client"), "i": (1, 0.5, "Ingestion\nservice", "worker"),
                       "d": (2, 0.5, "Postgres", "db")},
                      [("s", "i", "5M points/s"), ("i", "d", "5M inserts/s", "both")], **BIG),
             caption=("The weak design: every point goes straight into Postgres, with no buffer.",
                      "Слабый вариант: каждая точка идёт прямо в Postgres, без буфера."),
             after=1),
        dict(svg=arch({"a": (0, 0, "Agents on\nservers", "client"), "i": (1, 0, "Ingestion\nservice", "worker"),
                       "k": (2, 0, "Kafka", "queue"), "w": (2, 1, "Writers", "worker"),
                       "t": (1, 1, "Time-series\nDB", "db"), "q": (0, 2, "Query service", "worker"),
                       "e": (1, 2, "Alert evaluator", "worker"), "p": (2, 2, "Rules\n(Postgres)", "db")},
                      [("a", "i", "50K req/s"), ("i", "k"), ("k", "w"), ("w", "t"), ("q", "t", "", "dash both"),
                       ("e", "t", "", "dash both"), ("e", "p", "rules", "dash both")], **BIG),
             caption=("Agents batch the data (5M points/s become 50K requests/s), Kafka buffers, a time-series "
                      "database stores. Queries and alerts read from the same store.",
                      "Агенты пакетируют данные (5 млн точек/с превращаются в 50 тыс. запросов/с), Kafka "
                      "буферизует, база временных рядов хранит. Запросы и алерты читают из того же хранилища."),
             after=2),
        dict(svg=arch({"e": (0, 0, "Alert\nevaluator", "worker"), "k": (1, 0, "Kafka\n(alert events)", "queue"),
                       "n": (2, 0, "Notification\nservice", "worker"), "sl": (3, 0, "Slack / email\n/ pager", "ext"),
                       "dd": (2, 1, "Dedup, group,\nsilence state", "db")},
                      [("e", "k", "firing"), ("k", "n"), ("n", "sl", "retry"), ("n", "dd", "", "dash both")],
                      cw=150, bw=104, bh=52, rh=92),
             caption=("Alerts become events in Kafka; the Notification service deduplicates, groups, retries and "
                      "delivers.",
                      "Алерты становятся событиями в Kafka; сервис уведомлений убирает дубли, группирует, повторяет "
                      "и доставляет."),
             after=3),
        dict(svg=table([["resolution", "kept for", "points per series for 30 days"],
                        ["raw, 10 s", "15 days", "259,200"],
                        ["1 minute", "90 days", "43,200"],
                        ["1 hour", "1 year", "720"]], cw=170, ch=30),
             caption=("Rollups: a 30-day chart reads the hourly level, 720 points per series instead of 259,200.",
                      "Rollup-и: график за 30 дней читает часовой уровень, 720 точек на серию вместо 259 200."),
             after="d2"),
        dict(svg=sequence(["Ingestion", "Redis", "Kafka"],
                          [(0, 0, "drop labels not in allowlist"), (0, 1, "series id exists?"),
                           (1, 0, "no (new series)", "dash"), (0, 1, "count < cap? then add"),
                           (0, 2, "publish point"), (0, 0, "if over cap: drop + count")], cw=190),
             caption=("Cardinality check at ingestion: a new series is accepted only while the metric is under its "
                      "cap.",
                      "Проверка cardinality при приёме: новая серия принимается, только пока метрика ниже лимита."),
             after="d4"),
    ],
)
