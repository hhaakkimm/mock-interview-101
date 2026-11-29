"""Design a Web Crawler (hard). Pipeline, retries, politeness, dedup, scale. Pairs are (EN, RU)."""
from figs import *
from sdfigs import *


def bloom_fig():
    """Bloom filter: 12 bits, two URLs hashed by 3 functions each; a third URL finds a 0 bit -> definitely new."""
    cell, x0, top = 34, 10, 70
    bits = [0] * 12
    a, b = [1, 5, 9], [3, 5, 10]
    for i in a + b:
        bits[i] = 1
    o = []
    for i, v in enumerate(bits):
        x = x0 + i * cell
        o.append(rect(x, top, cell, cell, "g" if v else "w"))
        o.append(text(x + cell / 2, top + cell / 2, v, 13))
        o.append(text(x + cell / 2, top + cell + 12, i, 10, fill="#555"))
    for lab, idxs, xx in (("URL A", a, 90), ("URL B", b, 330)):
        o.append(rect(xx - 28, 4, 56, 24, "w", rx=3))
        o.append(text(xx, 16, lab, 11))
        for i in idxs:
            o.append(line(xx, 28, x0 + i * cell + cell / 2, top - 1, arrow=True))
    o.append(text(x0 + 6 * cell, top + cell + 34, "bit 5 is set by both URLs", 10.5, italic=True))
    return svg(x0 * 2 + 12 * cell, top + cell + 50, *o)


TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Web crawler", "Queues and retries", "Politeness", "Deduplication"],
    title=("Design a Web Crawler", "Поисковый робот (Web Crawler)"),
    statement=(
        "Design a web crawler. It starts from a list of seed URLs, downloads each page, saves the text of the "
        "page, finds the links on it and follows them to new pages. Repeat until the web is covered.\n\n"
        "The text is collected to train a large language model. Assume 10 billion pages and a deadline of "
        "5 days for a full crawl.",
        "Спроектируйте поисковый робот (web crawler). Он стартует со списка начальных адресов (seed URL), "
        "скачивает каждую страницу, сохраняет её текст, находит ссылки и переходит по ним на новые страницы. "
        "Так повторяется, пока веб не будет охвачен.\n\n"
        "Текст собирают для обучения большой языковой модели. Считайте, что страниц 10 миллиардов, а полный "
        "обход нужно уложить в 5 суток.",
    ),
    examples="""\
Scale / Масштаб:
  10B pages, ~2 MB each / 10 млрд страниц, ~2 МБ каждая
  full crawl in 5 days / полный обход за 5 суток
  at most 1 request per second to one site / не больше 1 запроса в секунду к одному сайту
  must survive crashes without losing progress / переживать сбои без потери прогресса""",
    clarify=[
        ("What do we do with the pages? We extract the text and store it for later processing, for example "
         "for LLM training. Ranking, indexing and training are out of scope.",
         "Что делаем со страницами? Достаём текст и сохраняем для последующей обработки, например для "
         "обучения LLM. Ранжирование, индексация и обучение - за рамками."),
        ("What kinds of content? Only text from normal HTML pages. Images, video, pages rendered by JavaScript "
         "and pages behind a login are out of scope.",
         "Какой контент? Только текст из обычных HTML-страниц. Картинки, видео, страницы, которые строит "
         "JavaScript, и страницы за логином - за рамками."),
        ("Do we crawl the whole internet? No, most of it. Some tiny sites in dark corners are unreachable, "
         "and that is fine.",
         "Обходим весь интернет? Нет, почти весь. Часть крошечных сайтов в дальних углах недостижима, и это "
         "нормально."),
        ("Are there rules? Yes: be polite to websites. Obey `robots.txt` and do not overload any site.",
         "Есть ли правила? Да: быть вежливыми к сайтам. Соблюдать `robots.txt` и не перегружать ни один сайт."),
    ],
    requirements=dict(
        functional=[
            ("Crawl the web starting from a given set of seed URLs.",
             "Обходить веб, начиная с заданного набора начальных адресов."),
            ("Extract the text from each page and store it for later processing.",
             "Извлекать текст каждой страницы и сохранять его для последующей обработки."),
        ],
        nonfunctional=[
            ("Fault tolerance: failures do not lose progress, and the crawl can resume.",
             "Отказоустойчивость: сбои не теряют прогресс, обход можно продолжить."),
            ("Politeness: follow `robots.txt` and do not overload sites.",
             "Вежливость: соблюдать `robots.txt` и не перегружать сайты."),
            ("Efficiency: finish a full crawl in under 5 days.",
             "Эффективность: полный обход меньше чем за 5 суток."),
            ("Scalability: handle 10 billion pages.", "Масштабируемость: 10 млрд страниц."),
        ],
        estimates=[
            ("Data volume: 10B pages x 2 MB = 20 PB (petabytes) of traffic. 2 MB is a generous size that counts "
             "inline resources; the HTML alone is about 30 KB.",
             "Объём: 10 млрд страниц x 2 МБ = 20 ПБ (петабайт) трафика. 2 МБ - щедрая оценка, которая учитывает "
             "встроенные ресурсы; один HTML - около 30 КБ."),
            ("One strong machine has about 200 Gbps of network = 25 GB/s. 25 GB/s / 2 MB = 12,500 pages per "
             "second at the theoretical limit. Latency, DNS, retries and politeness waste a lot, so assume "
             "30%: about 3,750 pages per second.",
             "У одной мощной машины около 200 Гбит/с сети = 25 ГБ/с. 25 ГБ/с / 2 МБ = 12 500 страниц в секунду "
             "в теории. Задержки, DNS, повторы и вежливость съедают много, поэтому берём 30%: около 3 750 "
             "страниц в секунду."),
            ("One machine: 10B / 3,750 = 2.67M seconds, about 31 days. For 5 days (432,000 seconds) we need "
             "10B / 432,000 = 23,000 pages per second, so about 23,000 / 3,750 = 6.2, say 7 machines. In "
             "practice add a safety margin and load-test.",
             "Одна машина: 10 млрд / 3 750 = 2,67 млн секунд, около 31 дня. Для 5 суток (432 000 секунд) "
             "нужно 10 млрд / 432 000 = 23 000 страниц в секунду, то есть около 23 000 / 3 750 = 6,2, то "
             "есть 7 машин. На практике добавьте запас и сделайте нагрузочный тест."),
            ("Why 3,750 pages per second is compatible with 1 request per second per site: we crawl millions of "
             "different sites at once, and each site sees only a trickle.",
             "Почему 3 750 страниц в секунду не противоречат 1 запросу в секунду на сайт: мы обходим миллионы "
             "разных сайтов одновременно, и каждый видит лишь тонкую струйку."),
        ],
    ),
    api=dict(
        text=("A crawler has no users. It has an input and an output, and a short data flow.",
              "У краулера нет пользователей. У него есть вход, выход и короткий поток данных."),
        code="""\
Input : seed URLs
Output: extracted text stored in blob storage (one object per page)

Data flow:
1. take a URL from the frontier (the queue of URLs to visit)
2. ask DNS for the site's IP address
3. download the HTML
4. extract the text, save it
5. extract the links, add new ones to the frontier
6. repeat""",
    ),
    data_model=dict(
        text=("A queue of URLs to visit, blob storage for big files, and a small metadata database for state.",
              "Очередь адресов для обхода, blob-хранилище для больших файлов и небольшая база метаданных для "
              "состояния."),
        code="""\
Frontier queue   message = { url, depth }          (SQS)
Blob storage     raw HTML object, extracted text object (S3)

URL table  (Metadata DB, e.g. DynamoDB)
  url PK, status, html_blob_url, text_blob_url, content_hash (indexed), fetched_at

Domain table
  domain PK, robots_rules, crawl_delay, last_crawl_time""",
    ),
    solutions=[
        dict(name=("Weak: one crawler does everything", "Слабо: один краулер делает всё"),
             text=("One program takes a URL from the queue, resolves DNS, downloads the page, extracts text and "
                   "links, saves the text and pushes new links back to the queue. It follows the data flow "
                   "exactly.\n\n"
                   "It is a fine start and shows you understand the loop.",
                   "Одна программа берёт адрес из очереди, узнаёт IP через DNS, скачивает страницу, достаёт "
                   "текст и ссылки, сохраняет текст и возвращает новые ссылки в очередь. Она в точности "
                   "повторяет поток данных.\n\n"
                   "Это хороший старт, он показывает, что вы понимаете цикл."),
             points=[
                 ("Downloading fails often (a site is down, slow or huge). A failure loses the work of the "
                  "whole program.",
                  "Скачивание часто падает (сайт не работает, тормозит или огромный). Сбой теряет работу всей "
                  "программы."),
                 ("It ignores politeness: it may hammer one site with requests.",
                  "Она игнорирует вежливость: может засыпать один сайт запросами."),
                 ("One machine needs about 31 days for 10B pages, not 5.",
                  "Одной машине на 10 млрд страниц нужно около 31 дня, а не 5."),
             ]),
        dict(name=("Good: a pipeline of stages with a queue, retries and a metadata DB",
                   "Хорошо: конвейер из этапов с очередью, повторами и базой метаданных"),
             text=("Split the work into stages joined by queues and blob storage (S3).\n\n"
                   "Stage 1, the URL fetcher: downloads the HTML and saves it in S3. Stage 2, the parser: reads "
                   "the HTML from S3, extracts text and links, stores the text in S3 and adds new links to the "
                   "frontier. A failure in one stage is retried without redoing the other stage. You can also "
                   "change text extraction later and re-run it on the saved HTML.\n\n"
                   "The frontier is an SQS queue (a managed message queue). A Metadata DB records each URL and "
                   "where its files are. Failed fetches are retried with exponential backoff (wait 1 minute, "
                   "then 2, then 4...). After 5 failures the URL goes to a dead-letter queue (DLQ), a side "
                   "queue for messages that keep failing.",
                   "Делим работу на этапы, связанные очередями и blob-хранилищем (S3).\n\n"
                   "Этап 1, загрузчик: скачивает HTML и кладёт в S3. Этап 2, парсер: читает HTML из S3, "
                   "достаёт текст и ссылки, сохраняет текст в S3 и добавляет новые ссылки во frontier. Сбой "
                   "одного этапа повторяется без переделки другого. Ещё можно позже поменять извлечение "
                   "текста и перезапустить его на сохранённом HTML.\n\n"
                   "Frontier - это очередь SQS (управляемая очередь сообщений). База метаданных хранит каждый "
                   "адрес и где лежат его файлы. Неудачные загрузки повторяются с экспоненциальной "
                   "задержкой (ждём 1 минуту, потом 2, потом 4...). После 5 неудач адрес уходит в "
                   "dead-letter queue (DLQ) - побочную очередь для сообщений, которые всё время падают."),
             points=[
                 ("A message is deleted from SQS only after the work is stored. If a crawler dies, the message "
                  "becomes visible again and another crawler takes it.",
                  "Сообщение удаляется из SQS только после того, как работа сохранена. Если краулер упал, "
                  "сообщение снова становится видимым, и его берёт другой краулер."),
                 ("Still missing: politeness rules and duplicate removal.",
                  "Пока нет: правил вежливости и удаления дубликатов."),
             ]),
        dict(name=("Strong: polite, deduplicated, many parallel workers",
                   "Сильно: вежливый, без дубликатов, много параллельных рабочих"),
             text=("Add to the pipeline: `robots.txt` rules stored per domain, a per-domain lock so that no two "
                   "crawlers hit a site at once, and a rate limit of 1 request per second per domain. Add two "
                   "layers of duplicate removal (by URL and by content hash) and a maximum depth against "
                   "traps. Run about 7 or more crawler machines, each holding thousands of connections, with "
                   "DNS caching and several DNS providers. Parsers scale with the queue length.\n\n"
                   "The details are in the deep dives.",
                   "К конвейеру добавляем: правила `robots.txt`, сохранённые по доменам, блокировку по домену, "
                   "чтобы два краулера не били по сайту одновременно, и лимит 1 запрос в секунду на домен. "
                   "Добавляем два уровня удаления дубликатов (по адресу и по хешу содержимого) и максимальную "
                   "глубину против ловушек. Запускаем около 7 и больше машин-краулеров, каждая держит тысячи "
                   "соединений, с кэшем DNS и несколькими DNS-провайдерами. Парсеры масштабируются вслед за "
                   "длиной очереди.\n\n"
                   "Детали - в разборах."),
             points=[
                 ("Politeness and speed pull in opposite directions: spread work over many domains.",
                  "Вежливость и скорость тянут в разные стороны: распределяйте работу по многим доменам."),
                 ("Back-of-envelope numbers decide the machine count, but load testing gives the real answer.",
                  "Прикидки определяют число машин, но реальный ответ даёт нагрузочное тестирование."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we survive failures and retry fetching?",
                    "Как пережить сбои и повторять загрузку?"),
             text=("Fetching is the step that fails most: sites go down, are slow or return junk. Never keep "
                   "the retry timer in program memory: if the crawler dies, the timer dies with it.\n\n"
                   "With Kafka you would build retries yourself: a topic for failed URLs plus a service that "
                   "reads it and waits. It works, but it is work. SQS has the tools. A received message "
                   "becomes invisible for a visibility timeout (30 seconds by default). If the crawler does "
                   "not delete the message, it reappears. After a failure the crawler extends the timeout "
                   "using `ChangeMessageVisibility`, for example `30 s x 2^attempts`. That is exponential "
                   "backoff. After 5 failed receives (`maxReceiveCount`), SQS moves the message to a DLQ and "
                   "we mark the site as offline.\n\n"
                   "If a crawler or parser crashes in the middle, nothing is lost: the message was never "
                   "deleted, so it comes back.",
                   "Загрузка - самый частый источник сбоев: сайты падают, тормозят или отдают мусор. Никогда не "
                   "держите таймер повтора в памяти программы: если краулер упал, таймер умирает вместе с ним.\n\n"
                   "С Kafka повторы пришлось бы строить самим: топик для неудачных адресов и сервис, который "
                   "его читает и ждёт. Это работает, но это работа. В SQS инструменты есть. Полученное "
                   "сообщение становится невидимым на время visibility timeout (по умолчанию 30 секунд). Если "
                   "краулер его не удалил, оно появляется снова. После неудачи краулер продлевает таймаут "
                   "через `ChangeMessageVisibility`, например `30 с x 2^попытки`. Это и есть экспоненциальная "
                   "задержка. После 5 неудачных получений (`maxReceiveCount`) SQS перекладывает сообщение в "
                   "DLQ, а сайт мы помечаем как недоступный.\n\n"
                   "Если краулер или парсер упал посреди работы, ничего не теряется: сообщение так и не было "
                   "удалено, поэтому оно возвращается."),
             points=[
                 ("Both Kafka and SQS can work. Pick one and justify it. SQS gives backoff and a DLQ almost "
                  "for free.",
                  "И Kafka, и SQS подходят. Выберите одно и обоснуйте. SQS даёт задержки и DLQ почти из "
                  "коробки."),
                 ("Saved raw HTML means a parsing bug can be fixed and replayed without downloading again.",
                  "Сохранённый сырой HTML значит, что ошибку парсинга можно исправить и перепрогнать без новой "
                  "загрузки."),
             ]),
        dict(title=("How do we stay polite and obey robots.txt?", "Как быть вежливыми и соблюдать robots.txt?"),
             text=("Politeness means not hurting the sites we visit. A site owner publishes a `robots.txt` "
                   "file with the rules:\n\n"
                   "`User-agent: *` (applies to every crawler), `Disallow: /private/` (do not crawl this "
                   "folder), `Crawl-delay: 10` (wait 10 seconds between requests; some big crawlers ignore "
                   "it, but we follow it).\n\n"
                   "Steps: download `robots.txt` once per domain and store the parsed rules in the Metadata "
                   "DB. When a URL comes off the queue, check the rules. If the page is disallowed, delete "
                   "the message and move on. If the last crawl of that domain was too recent, put the "
                   "message back with `ChangeMessageVisibility` so it returns later. Otherwise crawl it and "
                   "update `last_crawl_time`.\n\n"
                   "Two crawlers may take URLs of the same domain at the same time and both see an old "
                   "`last_crawl_time`. Prevent it with an atomic lock per domain: Redis `SET domain NX EX "
                   "delay`. If the lock exists, defer the URL.\n\n"
                   "Also keep a global limit of about 1 request per second per domain in Redis. Add small "
                   "random delays (jitter), or all waiting crawlers wake up at the same moment and fight "
                   "again.",
                   "Вежливость - это не вредить сайтам, которые мы посещаем. Владелец сайта публикует файл "
                   "`robots.txt` с правилами:\n\n"
                   "`User-agent: *` (относится ко всем краулерам), `Disallow: /private/` (не обходить эту "
                   "папку), `Crawl-delay: 10` (ждать 10 секунд между запросами; некоторые крупные краулеры "
                   "это игнорируют, а мы соблюдаем).\n\n"
                   "Шаги: скачиваем `robots.txt` один раз на домен и сохраняем разобранные правила в базе "
                   "метаданных. Когда адрес выходит из очереди, проверяем правила. Если страница запрещена, "
                   "удаляем сообщение и идём дальше. Если последний обход этого домена был слишком недавно, "
                   "возвращаем сообщение через `ChangeMessageVisibility`, чтобы оно вернулось позже. Иначе "
                   "обходим и обновляем `last_crawl_time`.\n\n"
                   "Два краулера могут взять адреса одного домена одновременно и оба увидеть старый "
                   "`last_crawl_time`. Предотвращаем атомарной блокировкой на домен: Redis `SET domain NX EX "
                   "delay`. Если блокировка есть, откладываем адрес.\n\n"
                   "Ещё держим в Redis общий лимит около 1 запроса в секунду на домен. Добавляем небольшие "
                   "случайные паузы (jitter), иначе все ждущие краулеры проснутся в один момент и снова "
                   "подерутся."),
             points=[
                 ("Re-download `robots.txt` now and then, because rules change. A one-time download is fine "
                  "for the interview.",
                  "Время от времени перекачивайте `robots.txt`, ведь правила меняются. Для интервью хватит "
                  "одной загрузки."),
             ]),
        dict(title=("How do we crawl 10B pages in 5 days?", "Как обойти 10 млрд страниц за 5 суток?"),
             text=("Do the arithmetic from the estimates: about 7 machines of 3,750 pages per second each. Note "
                   "this task is I/O bound (it waits on the network), so each machine keeps thousands of "
                   "connections open at once.\n\n"
                   "Parsers are easier: they read HTML from S3 and write text back. Scale them automatically "
                   "with the number of messages waiting in the queue.\n\n"
                   "DNS is a hidden bottleneck. At thousands of requests per second to millions of "
                   "different domains, every first visit needs several network round-trips. Two fixes: cache "
                   "DNS answers inside the crawlers (all URLs of one domain reuse one lookup), and spread "
                   "lookups over several DNS providers to dodge each provider's rate limit.\n\n"
                   "Save scaling for the end of the interview, so you do not miss bottlenecks such as parsers "
                   "and DNS.",
                   "Считаем по оценкам: около 7 машин по 3 750 страниц в секунду. Задача упирается в ввод-"
                   "вывод (ждём сеть), поэтому каждая машина держит открытыми тысячи соединений сразу.\n\n"
                   "Парсеры проще: они читают HTML из S3 и пишут текст обратно. Масштабируйте их "
                   "автоматически по числу сообщений, ждущих в очереди.\n\n"
                   "DNS - скрытое узкое место. При тысячах запросов в секунду к миллионам разных доменов "
                   "каждый первый визит требует нескольких сетевых обращений. Два решения: кэшировать ответы "
                   "DNS внутри краулеров (все адреса одного домена используют один запрос) и распределять "
                   "запросы по нескольким DNS-провайдерам, чтобы не упереться в лимит каждого.\n\n"
                   "Масштабирование оставляйте на конец интервью, чтобы не пропустить узкие места вроде "
                   "парсеров и DNS."),
             points=[
                 ("Many assumptions go into 30% utilisation. Say they are assumptions, and propose a load test.",
                  "В 30% загрузки заложено много допущений. Скажите, что это допущения, и предложите "
                  "нагрузочный тест."),
             ]),
        dict(title=("How do we avoid duplicates and crawler traps?",
                    "Как избежать дубликатов и ловушек для краулеров?"),
             text=("Level 1, URL dedup: before adding a link to the queue, look it up in the URL table. If it "
                   "is there, skip it.\n\n"
                   "Level 2, content dedup: different URLs can hold the same page, for example `example.com` "
                   "and `www.example.com`, or copied sites. Hash the content and keep the hash in an indexed "
                   "column. If the hash exists, skip the page. An index on this column is perfectly fine.\n\n"
                   "A cheaper helper is a Bloom filter: a bit array. To add an item, hash it with several "
                   "functions and set those bits to 1. To check, look at the same bits. A 0 means \"definitely "
                   "new\". All 1s mean \"probably seen\". There are false positives, so a few pages are skipped "
                   "by mistake, but never a missing duplicate. Redis Stack has `BF.ADD` and `BF.EXISTS`.\n\n"
                   "Crawler traps: pages that link to endless fresh pages (a calendar with next-month links "
                   "forever). Set a maximum depth, counted in link hops from a seed: the seed is depth 0, its "
                   "links depth 1, and so on. Store depth in the queue message and stop at a limit.",
                   "Уровень 1, дедупликация по адресу: перед добавлением ссылки в очередь ищем её в таблице "
                   "адресов. Если есть, пропускаем.\n\n"
                   "Уровень 2, дедупликация по содержимому: разные адреса могут вести на одну страницу, "
                   "например `example.com` и `www.example.com`, или на копии сайтов. Считаем хеш содержимого "
                   "и храним его в столбце с индексом. Если такой хеш уже есть, страницу пропускаем. Индекс "
                   "по этому столбцу вполне допустим.\n\n"
                   "Дешёвый помощник - фильтр Блума (Bloom filter): битовый массив. Чтобы добавить "
                   "элемент, хешируем его несколькими функциями и ставим эти биты в 1. Чтобы проверить, "
                   "смотрим те же биты. 0 значит \"точно новый\". Все 1 значат \"вероятно уже видели\". "
                   "Бывают ложные срабатывания, поэтому несколько страниц пропустятся по ошибке, но пропущенного "
                   "дубликата не бывает. В Redis Stack есть `BF.ADD` и `BF.EXISTS`.\n\n"
                   "Ловушки для краулеров: страницы, которые ссылаются на бесконечные новые страницы "
                   "(календарь со ссылкой \"следующий месяц\" без конца). Задайте максимальную глубину, "
                   "считая в переходах по ссылкам от seed: seed - глубина 0, его ссылки - глубина 1 и так "
                   "далее. Храните глубину в сообщении очереди и останавливайтесь на лимите."),
             points=[
                 ("The Bloom filter must be rebuilt after a cache failure: it can be recreated from the URL "
                  "table, but that is slow at scale.",
                  "Фильтр Блума придётся пересобрать после сбоя кэша: его можно воссоздать из таблицы "
                  "адресов, но на больших объёмах это медленно."),
             ]),
    ],
    hints=[
        ("What can fail while a page is downloaded, and what should survive a crash?",
         "Что может сломаться при скачивании страницы и что должно пережить сбой?"),
        ("Where would you keep a retry timer so that a crashed crawler does not lose it?",
         "Где хранить таймер повтора, чтобы упавший краулер его не потерял?"),
        ("If every site gets at most 1 request per second, how can the whole crawler still do thousands per "
         "second?",
         "Если к каждому сайту не больше 1 запроса в секунду, как краулер всё равно делает тысячи в секунду?"),
        ("Two different URLs can return the same page. What are two ways to catch it?",
         "Два разных адреса могут вернуть одну страницу. Назовите два способа это поймать."),
    ],
    rubric=[
        ("Junior: the basic loop (queue, fetch, extract, store) and the idea of blob storage.",
         "Начинающий: базовый цикл (очередь, загрузка, извлечение, сохранение) и идея blob-хранилища."),
        ("Mid-level: splits the crawler into stages, retries with backoff, reads `robots.txt` and knows that "
         "one machine is too slow.",
         "Middle: делит краулер на этапы, повторяет с задержкой, читает `robots.txt` и понимает, что одной "
         "машины мало."),
        ("Senior: explains queue mechanics (visibility timeout, DLQ), a per-domain lock and rate limit, and "
         "does the machine-count arithmetic including DNS.",
         "Senior: объясняет механику очереди (visibility timeout, DLQ), блокировку и лимит по домену и "
         "считает число машин, включая DNS."),
        ("Staff: adds content dedup with Bloom filters, crawler traps, re-crawl policy and a plan to "
         "load-test and monitor.",
         "Staff: добавляет дедупликацию по содержимому с фильтрами Блума, ловушки, политику повторного "
         "обхода и план нагрузочных тестов и мониторинга."),
    ],
    pitfalls=[
        ("Keeping a retry timer or a half-done URL only in a crawler's memory.",
         "Держать таймер повтора или недоделанный адрес только в памяти краулера."),
        ("Ignoring politeness, so several workers hit the same site together.",
         "Игнорировать вежливость: несколько рабочих бьют в один сайт одновременно."),
        ("Forgetting DNS as a scaling bottleneck.", "Забыть про DNS как узкое место при масштабировании."),
        ("Following links without a depth limit or a visited check, and falling into a trap.",
         "Идти по ссылкам без лимита глубины и проверки посещённых и попасть в ловушку."),
    ],
    followups=[
        ("How would you re-crawl pages that change often (news) more frequently than static pages?",
         "Как бы вы обходили повторно часто меняющиеся страницы (новости) чаще, чем статичные?"),
        ("How would you support pages that need JavaScript to render?",
         "Как бы вы поддержали страницы, которым нужен JavaScript для отрисовки?"),
        ("How would you prioritise which URLs to crawl first?",
         "Как бы вы приоритизировали, какие адреса обходить в первую очередь?"),
    ],
    figures=[
        dict(svg=arch({"fq": (0, 0, "Frontier\n(queue)"), "c": (1, 0, "Crawler", "worker"),
                       "dns": (2, 0, "DNS", "ext"), "w": (1, 1.4, "Web page", "ext"),
                       "s3": (2, 1.4, "Text storage\n(S3)", "blob")},
                      [("fq", "c"), ("c", "dns", "", "both"), ("c", "w", "", "both"), ("c", "s3"),
                       ("c", "fq", "new links", "dash")], cw=170, bh=54),
             caption=("The simple loop: one crawler takes a URL, resolves DNS, downloads, stores text and adds "
                      "new links to the frontier.",
                      "Простой цикл: один краулер берёт адрес, узнаёт DNS, скачивает, сохраняет текст и "
                      "добавляет новые ссылки во frontier."),
             after=1),
        dict(svg=arch({"fq": (0, 0, "Frontier\n(queue)"), "f": (1, 0, "URL fetcher", "worker"),
                       "h": (2, 0, "Raw HTML\n(S3)", "blob"), "p": (3, 0, "Parser", "worker"),
                       "t": (3, 1.4, "Text\n(S3)", "blob"), "m": (1, 1.4, "Metadata DB", "db"),
                       "dl": (0, 1.4, "Dead-letter\nqueue")},
                      [("fq", "f"), ("f", "h"), ("h", "p"), ("p", "t"), ("f", "m", "", "both"), ("fq", "dl", "after 5 fails", "dash")], cw=140, bw=104, bh=54),
             caption=("A pipeline: fetcher and parser are separate stages (the parser also pushes new links back to the "
                      "frontier). Failed URLs are retried and finally land in a dead-letter queue.",
                      "Конвейер: загрузчик и парсер - отдельные этапы (парсер ещё возвращает новые ссылки во frontier). "
                      "Неудачные адреса повторяются и в итоге попадают в dead-letter queue."),
             after=2),
        dict(svg=arch({"fq": (0, 0, "Frontier\n(queue)"), "c": (1, 0, "Crawler\nfleet (7+)", "worker"),
                       "r": (2, 0, "Redis\ndomain lock + rate", "cache"), "m": (2, 1.4, "Metadata DB\nrobots, dedup", "db"),
                       "d": (1, 1.4, "DNS cache +\nproviders", "ext"), "s3": (3, 0, "S3", "blob")},
                      [("fq", "c"), ("c", "r", "", "both"), ("c", "m", "", "both"), ("c", "d", "", "both"),
                       ("c", "s3", "", "dash")], cw=140, bw=110, bh=54),
             caption=("The strong version: each crawler checks rules and a per-domain lock before it fetches, "
                      "and asks the DNS cache first.",
                      "Сильная версия: каждый краулер перед загрузкой проверяет правила и блокировку домена и "
                      "сначала спрашивает кэш DNS."),
             after=3),
        dict(svg=sequence(["Crawler", "SQS", "Site"],
                          [(0, 1, "receive URL"), (0, 2, "GET page"), (2, 0, "timeout", "dash"),
                           (0, 1, "ChangeVisibility 2x"), (1, 0, "again after wait", "dash"),
                           (0, 2, "GET page"), (2, 0, "200 OK", "dash"), (0, 1, "delete message")]),
             caption=("A fetch with backoff. If the crawler dies before the last step, the message is never "
                      "deleted and reappears for another crawler.",
                      "Загрузка с задержкой повтора. Если краулер умрёт до последнего шага, сообщение так и не "
                      "удалится и появится для другого краулера."),
             after="d1"),
        dict(svg=bloom_fig(),
             caption=("A Bloom filter with 12 bits and 3 hash functions. Zero at any checked bit means "
                      "\"never seen\". All ones means \"probably seen\".",
                      "Фильтр Блума из 12 бит и 3 хеш-функций. Ноль в любом проверенном бите значит \"не "
                      "видели\". Все единицы значат \"вероятно, видели\"."),
             after="d4"),
    ],
)
