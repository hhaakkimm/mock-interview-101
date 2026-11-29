"""Key technologies: data structures for big data (Bloom filter, Count-Min Sketch, HyperLogLog, histograms)."""
from figs import *
from sdfigs import *


def _bloom():
    """12-bit Bloom filter, k = 2. A sets bits 2 and 7, B sets 4 and 9. C is absent, D is a false positive."""
    x0, cell, y = 20, 40, 34
    ones = {2, 4, 7, 9}
    out = []
    for i in range(12):
        out.append(rect(x0 + i * cell, y, cell, cell, "g" if i in ones else "w"))
        out.append(text(x0 + i * cell + cell / 2, y + cell / 2, 1 if i in ones else 0, 14))
        out.append(text(x0 + i * cell + cell / 2, y + cell + 12, i, 10.5, fill="#555"))
    for i, lab in {2: "A", 7: "A", 4: "B", 9: "B"}.items():
        cx = x0 + i * cell + cell / 2
        out.append(text(cx, 10, "add " + lab, 11.5, bold=True))
        out.append(line(cx, 19, cx, y - 2, arrow=True))
    for i, lab in {2: "D", 4: "C", 5: "C", 9: "D"}.items():
        cx = x0 + i * cell + cell / 2
        out.append(line(cx, 122, cx, y + cell + 24, arrow=True, dash=True))
        out.append(text(cx, 132, "ask " + lab, 11.5, bold=True))
    out.append(text(x0, 156, "C looks at bits 4 and 5. Bit 5 is 0, so C is definitely NOT in the set.", 12,
                    anchor="start"))
    out.append(text(x0, 176, "D looks at bits 2 and 9. Both are 1, so D MAYBE is in the set (here: a false positive).",
                    12, anchor="start"))
    return svg(x0 * 2 + 12 * cell, 190, *out)


def _cms():
    """Count-Min Sketch with d = 3 rows and w = 8 columns; the item X reads one counter per row."""
    rows = [[4, 9, 7, 2, 11, 3, 5, 6], [8, 1, 6, 10, 2, 3, 12, 4], [5, 9, 2, 7, 3, 8, 6, 10]]
    hit = {0: 2, 1: 5, 2: 6}
    x0, y0, cw, ch = 96, 30, 48, 32
    out = [text(x0, 10, "w = 8 columns", 11.5, anchor="start", italic=True)]
    for c in range(8):
        out.append(text(x0 + c * cw + cw / 2, y0 - 8, c, 10.5, fill="#555"))
    for r, row in enumerate(rows):
        out.append(text(x0 - 8, y0 + r * ch + ch / 2, "hash %d" % (r + 1), 12, anchor="end", bold=True))
        for c, v in enumerate(row):
            m = "g" if hit[r] == c else "w"
            out.append(rect(x0 + c * cw, y0 + r * ch, cw, ch, m))
            out.append(text(x0 + c * cw + cw / 2, y0 + r * ch + ch / 2, v, 13, bold=(hit[r] == c)))
    yb = y0 + 3 * ch + 22
    out.append(text(x0, yb, "Ask for X: its three counters (grey) are 7, 3 and 6.", 12, anchor="start"))
    out.append(text(x0, yb + 20, "estimate(X) = min(7, 3, 6) = 3. X was counted at most 3 times.", 12, anchor="start",
                    bold=True))
    return svg(x0 + 8 * cw + 20, yb + 36, *out)


def _hll():
    """Four users hashed to 8 bits: 2 bits pick a bucket, the rest are scanned for leading zeros."""
    rows = [("User", "Hash bits", "Bucket", "Leading zeros + 1"),
            ("u1", "01 | 001011", "01", "2 + 1 = 3"),
            ("u2", "10 | 110001", "10", "0 + 1 = 1"),
            ("u3", "01 | 000110", "01", "3 + 1 = 4"),
            ("u4", "11 | 000010", "11", "4 + 1 = 5")]
    widths = [70, 150, 80, 170]
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, s in enumerate(row):
            out.append(rect(x, y, widths[c], 28, "g" if r == 0 else "w"))
            out.append(text(x + widths[c] / 2, y + 14, s, 12, bold=(r == 0), mono=(c == 1 and r > 0)))
            x += widths[c]
        y += 28
    out.append(text(2, y + 18, "Registers (max per bucket):  bucket 00 = 0  |  01 = 4  |  10 = 1  |  11 = 5", 12,
                    anchor="start", bold=True))
    out.append(text(2, y + 38, "Bucket 01 saw 3 and 4 and keeps 4. A big register means a rare hash, "
                    "so many users.", 12, anchor="start"))
    return svg(sum(widths) + 4, y + 50, *out)


def _hist():
    """Latency histogram, 10,000 requests; cumulative share and where p50, p95 and p99 fall."""
    names = ["0-10 ms", "10-50 ms", "50-100 ms", "100-500 ms", "500+ ms"]
    cnt = [1000, 8000, 800, 180, 20]
    cum = ["10%", "90%", "98%", "99.8%", "100%"]
    mark = {1: "p50", 2: "p95", 3: "p99"}
    x0, bw, gap, base = 20, 70, 24, 150
    out = []
    for i, c in enumerate(cnt):
        x = x0 + i * (bw + gap)
        h = max(c / 8000 * 110, 3)
        out.append(rect(x, base - h, bw, h, "d" if i in mark else "g"))
        out.append(text(x + bw / 2, base - h - 10, "{:,}".format(c), 12, bold=True))
        out.append(text(x + bw / 2, base + 14, names[i], 12))
        out.append(text(x + bw / 2, base + 34, "up to here: " + cum[i], 11, fill="#333"))
        if i in mark:
            out.append(text(x + bw / 2, base + 54, mark[i] + " is here", 12, bold=True))
    out.append(line(x0 - 6, base, x0 + 5 * (bw + gap) - gap + 6, base))
    return svg(x0 * 2 + 5 * bw + 4 * gap, base + 66, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Bloom filter", "Count-Min Sketch", "HyperLogLog", "Histograms and percentiles"],
    title=("Data Structures for Big Data", "Структуры данных для больших данных"),
    statement=(
        "A video platform has 10 billion videos and clips and serves 5 billion views a day. Four teams each "
        "ask for one number:\n\n"
        "- Uploads: \"Have we seen this file fingerprint before?\" There are 20 billion known fingerprints.\n"
        "- Trending: \"Which are the 100 most viewed videos in the last hour?\"\n"
        "- Analytics: \"How many different people watched today?\" (and the same for 10,000 channels, countries "
        "and campaigns).\n"
        "- Reliability: \"What is the p99 latency of the play API?\" (99% of requests are faster than this.)\n\n"
        "Exact answers need far more memory than one machine has. For each question choose a data structure, say "
        "what it costs in accuracy, and say when a plain hash table is still the better answer.",
        "У видеоплатформы 10 миллиардов видео и клипов и 5 миллиардов просмотров в день. Четыре команды "
        "просят по одному числу:\n\n"
        "- Загрузки: \"Видели ли мы уже этот отпечаток файла?\" Известных отпечатков 20 миллиардов.\n"
        "- Тренды: \"Какие 100 видео набрали больше всего просмотров за последний час?\"\n"
        "- Аналитика: \"Сколько разных людей смотрели сегодня?\" (и то же для 10 000 каналов, стран и "
        "кампаний).\n"
        "- Надёжность: \"Какой p99 задержки у API воспроизведения?\" (99% запросов быстрее этого значения.)\n\n"
        "Точные ответы требуют намного больше памяти, чем есть у одной машины. Для каждого вопроса выберите "
        "структуру данных, скажите, чем вы платите в точности, и скажите, когда обычная хеш-таблица всё же "
        "лучше.",
    ),
    examples="""\
Scale / Масштаб:
  5B views per day = 200M per hour / 5 млрд просмотров в день = 200 млн в час
  20B fingerprints, 10B videos and clips / 20 млрд отпечатков, 10 млрд видео и клипов
  up to 1B distinct viewers per day / до 1 млрд разных зрителей в день
  memory budget: about 64 GB per machine / бюджет памяти: около 64 ГБ на машину""",
    clarify=[
        ("Must every number be exact? Not for these four. Small, known errors are fine. Billing is different: it "
         "is counted exactly, somewhere else.",
         "Все ли числа должны быть точными? Для этих четырёх нет. Небольшие и известные ошибки допустимы. "
         "Биллинг - другое дело: его считают точно и в другом месте."),
        ("How fresh must they be? Trending: refreshed every minute. Unique viewers: per day. Latency: live.",
         "Насколько свежими? Тренды: обновление раз в минуту. Уникальные зрители: за день. Задержка: онлайн."),
        ("What is the limit? Memory. About 64 GB per machine for these jobs.",
         "Что ограничивает? Память. Около 64 ГБ на машину под эти задачи."),
    ],
    requirements=dict(
        functional=[
            ("Seen before? Answer \"definitely new\" or \"maybe seen\" for a fingerprint.",
             "Видели ли раньше? Ответить \"точно новый\" или \"возможно видели\" для отпечатка."),
            ("Top 100 videos by views over the last hour.",
             "Топ-100 видео по просмотрам за последний час."),
            ("Number of distinct viewers per day, per channel, country and campaign.",
             "Число разных зрителей за день, по каналам, странам и кампаниям."),
            ("p50, p95 and p99 latency of the play API.", "Задержка p50, p95 и p99 для API воспроизведения."),
        ],
        nonfunctional=[
            ("Memory is bounded and does not grow with the number of items.",
             "Память ограничена и не растёт вместе с числом элементов."),
            ("Each update and each query takes about a millisecond or less.",
             "Каждое обновление и каждый запрос занимают около миллисекунды или меньше."),
            ("The error is small and known in advance, and we can state it.",
             "Ошибка небольшая, известна заранее, и мы можем её назвать."),
            ("Results from many machines can be merged.",
             "Результаты с многих машин можно объединить."),
        ],
        estimates=[
            ("Seen-before, exact: 20B fingerprints x about 10 bytes = about 200 GB. Bloom filter at 1% false "
             "positives: about 10 bits per item = about 25 GB.",
             "Видели ли раньше, точно: 20 млрд отпечатков x около 10 байт = около 200 ГБ. Фильтр Блума с 1% "
             "ложных срабатываний: около 10 бит на элемент = около 25 ГБ."),
            ("Trending, exact: 10B counters x 16 bytes (id + count) = 160 GB. Count-Min Sketch of 1M columns x "
             "5 rows x 4 bytes = 20 MB.",
             "Тренды, точно: 10 млрд счётчиков x 16 байт (id + число) = 160 ГБ. Count-Min Sketch из 1 млн "
             "столбцов x 5 строк x 4 байта = 20 МБ."),
            ("Unique viewers, exact: a set of up to 1B ids x 8 bytes = 8 GB per counter, 80 TB for 10,000 "
             "counters. HyperLogLog: 12 KB each, 120 MB in total.",
             "Уникальные зрители, точно: множество до 1 млрд id x 8 байт = 8 ГБ на счётчик, 80 ТБ на 10 000 "
             "счётчиков. HyperLogLog: по 12 КБ, всего 120 МБ."),
            ("Latency, exact: 5B values x 8 bytes = 40 GB per day to store and sort. Histogram with 11 "
             "buckets: a few dozen bytes.",
             "Задержка, точно: 5 млрд значений x 8 байт = 40 ГБ в день, которые надо хранить и сортировать. "
             "Гистограмма из 11 корзин: несколько десятков байт."),
        ],
    ),
    solutions=[
        dict(name=("Weak: exact hash tables and sorting everything",
                   "Слабо: точные хеш-таблицы и сортировка всего"),
             text=("Keep a hash set of all fingerprints. Keep a hash map from video to view count. Keep a set of "
                   "viewer ids per counter. Store every latency and sort to find p99. Everything is exact and "
                   "simple.\n\n"
                   "It does not fit. The numbers above are 200 GB, 160 GB, 80 TB and 40 GB per day. Hash "
                   "tables also need extra room for empty slots and pointers.",
                   "Храним хеш-множество всех отпечатков. Храним хеш-таблицу \"видео - число просмотров\". "
                   "Храним множество id зрителей на каждый счётчик. Храним каждую задержку и сортируем, чтобы найти "
                   "p99. Всё точно и просто.\n\n"
                   "Это не помещается. Цифры выше: 200 ГБ, 160 ГБ, 80 ТБ и 40 ГБ в день. Хеш-таблицам к тому "
                   "же нужно место под пустые ячейки и указатели."),
             points=[
                 ("Plain hash tables are the right answer when the data does fit. Do not reach for a sketch "
                  "when 5 GB of exact data is enough.",
                  "Обычные хеш-таблицы - верный ответ, когда данные помещаются. Не берите sketch, если "
                  "хватает 5 ГБ точных данных."),
             ]),
        dict(name=("Workable: exact, but sharded over many machines",
                   "Рабочий вариант: точно, но шардировано по многим машинам"),
             text=("Split the keys over many machines (for example by hash of the id), count exactly on each "
                   "one, and merge the partial results for a final answer. This is the classic "
                   "map-reduce style.\n\n"
                   "The answers are exact, and it is the right choice when exactness is a must (money, legal "
                   "reports). But it costs many machines, and merging big sets or sorted lists is slow, so the "
                   "numbers are minutes old, not seconds.",
                   "Делим ключи между многими машинами (например по хешу id), на каждой считаем точно, а "
                   "частичные результаты объединяем в итоговый ответ. Это классический стиль map-reduce.\n\n"
                   "Ответы точные, и это верный выбор, когда точность обязательна (деньги, юридические отчёты). "
                   "Но это стоит многих машин, а объединение больших множеств и отсортированных списков "
                   "медленное, поэтому числа отстают на минуты, а не на секунды."),
             points=[
                 ("Top K needs care: the global top 100 is not the union of local top 100 lists, so each "
                  "shard must send more than 100 items.",
                  "Top K требует аккуратности: глобальный топ-100 - это не объединение локальных топ-100, "
                  "поэтому каждый шард должен присылать больше 100 элементов."),
             ]),
        dict(name=("Strong: one small sketch per question",
                   "Сильно: один маленький sketch на каждый вопрос"),
             text=("Trade a little accuracy for a lot of memory. Pick the structure that matches the "
                   "question:\n\n"
                   "- Seen before? Bloom filter, in front of the real database.\n"
                   "- How many times? Count-Min Sketch plus a small heap for the top 100.\n"
                   "- How many different? HyperLogLog.\n"
                   "- What is the p99? A histogram with fixed buckets.\n\n"
                   "Each uses fixed memory, updates in constant time and merges across machines.",
                   "Меняем немного точности на много памяти. Берём структуру, подходящую под вопрос:\n\n"
                   "- Видели ли раньше? Фильтр Блума перед настоящей базой.\n"
                   "- Сколько раз? Count-Min Sketch плюс небольшая куча для топ-100.\n"
                   "- Сколько разных? HyperLogLog.\n"
                   "- Каков p99? Гистограмма с фиксированными корзинами.\n\n"
                   "Каждая использует фиксированную память, обновляется за константное время и объединяется "
                   "между машинами."),
             points=[
                 ("Totals: about 25 GB + 20 MB + 120 MB + a few bytes, instead of hundreds of GB and TB.",
                  "Итого: около 25 ГБ + 20 МБ + 120 МБ + несколько байт вместо сотен гигабайт и терабайтов."),
                 ("The price is accuracy: false positives, over-counts, a 1-2% error, a bucket-wide error. "
                  "Always say the number out loud.",
                  "Плата - точность: ложные срабатывания, завышение счёта, ошибка 1-2%, ошибка шириной в "
                  "корзину. Всегда называйте число вслух."),
             ]),
    ],
    deep_dives=[
        dict(title=("Is it in the set? The Bloom filter", "Есть ли он в множестве? Фильтр Блума"),
             text=("A Bloom filter is a long row of bits, all 0 at the start, plus `k` hash functions. To add "
                   "an item, hash it `k` times and set those `k` bits to 1. To ask, hash the item the same way "
                   "and look at the bits. If any bit is 0, the item is definitely not there. If all are 1, it "
                   "is maybe there, because other items may have set the same bits.\n\n"
                   "So there are no false negatives, only false positives. Use it as a shortcut before an "
                   "expensive lookup: \"no\" is final and skips the database, \"maybe\" goes to the real "
                   "database. With 1% false positives, only 1 in 100 new files takes the slow path for nothing.\n\n"
                   "Size it up front: about 10 bits per item for 1%. If you add far more items than planned, "
                   "most bits become 1 and every answer becomes \"maybe\".",
                   "Фильтр Блума - это длинная строка битов, в начале все 0, и `k` хеш-функций. Чтобы добавить "
                   "элемент, хешируем его `k` раз и ставим эти `k` битов в 1. Чтобы спросить, хешируем так же и "
                   "смотрим на биты. Если хоть один бит равен 0, элемента точно нет. Если все равны 1, он "
                   "возможно есть, потому что те же биты могли выставить другие элементы.\n\n"
                   "Значит, ложноотрицательных нет, бывают только ложноположительные. Используйте фильтр как "
                   "короткий путь перед дорогим запросом: \"нет\" окончательно и пропускает базу, \"возможно\" идёт "
                   "в настоящую базу. При 1% ложных срабатываний лишь 1 новый файл из 100 зря идёт медленным "
                   "путём.\n\n"
                   "Размер нужно выбрать заранее: около 10 бит на элемент для 1%. Если добавить намного больше "
                   "элементов, чем планировали, почти все биты станут 1, и каждый ответ будет \"возможно\"."),
             points=[
                 ("A standard Bloom filter cannot delete: a bit may belong to several items. If items "
                  "expire or change, rebuild it from time to time.",
                  "Обычный фильтр Блума не умеет удалять: бит может принадлежать нескольким элементам. Если "
                  "элементы устаревают или меняются, пересобирайте его время от времени."),
                 ("Fits when you query membership, are tight on memory and can live with false positives. "
                  "Typical uses: crawlers (\"visited this URL?\"), a guard in front of a cache or database.",
                  "Подходит, когда проверяете принадлежность, ограничены памятью и можете жить с ложными "
                  "срабатываниями. Типичные случаи: краулеры (\"были на этом URL?\"), страж перед кэшем или базой."),
             ]),
        dict(title=("How many times, and how many different? Count-Min Sketch and HyperLogLog",
                    "Сколько раз и сколько разных? Count-Min Sketch и HyperLogLog"),
             text=("Count-Min Sketch counts events. It is a small grid of counters with `d` rows and `w` columns, "
                   "and one hash function per row. To count a view of video X, add 1 to one counter in each "
                   "row. To ask, read the same `d` counters and take the minimum. Collisions can only add "
                   "extra counts, so the answer is never too low. With `w` = 1M, `d` = 5 and 200M views in "
                   "an hour, it is off by at most about 540 (e x N / w) with more than 99% probability. For a "
                   "video with millions of views that is nothing. For the top 100, add each view to the sketch, "
                   "read the estimate and keep the best 100 ids in a small heap. Use one sketch per hour so "
                   "old data drops out.\n\n"
                   "HyperLogLog counts distinct items. The idea is coin flips: a hash that starts with 3 zeros "
                   "is rare (1 in 16), so seeing one suggests about 16 distinct items. One lucky hash can fool "
                   "you, so the first bits of the hash choose one of many buckets, and each bucket remembers "
                   "its longest run of zeros. Averaging the buckets gives the estimate. Redis has it built in "
                   "(`PFADD`, `PFCOUNT`, `PFMERGE`): 12 KB gives about 0.8% error for billions of items, and two HyperLogLogs merge by taking the maximum "
                   "per bucket, so weekly uniques can come from daily ones.",
                   "Count-Min Sketch считает события. Это небольшая сетка счётчиков из `d` строк и `w` "
                   "столбцов с одной хеш-функцией на строку. Чтобы учесть просмотр видео X, прибавляем 1 к одному "
                   "счётчику в каждой строке. Чтобы спросить, читаем те же `d` счётчиков и берём минимум. "
                   "Коллизии могут только добавлять лишнее, поэтому ответ никогда не занижен. При `w` = 1 млн, "
                   "`d` = 5 и 200 млн просмотров в час ошибка не больше примерно 540 (e x N / w) с вероятностью "
                   "выше 99%. Для видео с миллионами просмотров это ничто. Для топ-100 добавляем каждый просмотр "
                   "в sketch, читаем оценку и держим лучшие 100 id в небольшой куче. Берите по sketch на час, "
                   "чтобы старые данные уходили.\n\n"
                   "HyperLogLog считает разные элементы. Идея в подбрасывании монетки: хеш, начинающийся с "
                   "3 нулей, редкость (1 из 16), поэтому встреча с ним говорит примерно о 16 разных элементах. "
                   "Один везучий хеш может обмануть, поэтому первые биты хеша выбирают одну из многих корзин, а "
                   "каждая корзина помнит свою самую длинную серию нулей. Среднее по корзинам даёт оценку. В Redis он есть "
                   "из коробки (`PFADD`, `PFCOUNT`, `PFMERGE`): 12 КБ дают около 0,8% ошибки для миллиардов элементов, а два HyperLogLog объединяются взятием "
                   "максимума по каждой корзине, так что недельные уникальные считаются из дневных."),
             points=[
                 ("Count-Min Sketch needs known ids (it cannot list items), only gives an upper bound, and is "
                  "a poor fit when other parts of the system need exact counts.",
                  "Count-Min Sketch требует известных id (перечислить элементы он не умеет), даёт только "
                  "верхнюю границу и плохо подходит, если остальным частям системы нужны точные счётчики."),
                 ("HyperLogLog cannot say who was counted or remove anyone. If you expect few distinct "
                  "items, use a plain set: it is exact and costs little.",
                  "HyperLogLog не говорит, кого посчитал, и не умеет удалять. Если разных элементов ожидается "
                  "мало, берите обычное множество: оно точное и стоит недорого."),
             ]),
        dict(title=("What is the p99? Histograms with buckets",
                    "Каков p99? Гистограммы с корзинами"),
             text=("Do not store every latency. Define buckets, for example 0-10 ms, 10-50, 50-100, 100-500 "
                   "and 500+. For each request add 1 to the bucket it falls into. To find p99, add up the "
                   "counts from the fastest bucket until you reach 99% of the total. The bucket where that "
                   "happens contains the p99.\n\n"
                   "The error is at most one bucket width: we know p99 is somewhere in 100-500 ms, not the "
                   "exact value. Choose boundaries to fit your goal, with one right at the SLO (say 100 ms), "
                   "and use exponential buckets (1, 2, 4, 8, ... ms) when values spread widely.\n\n"
                   "Histograms merge: add the counts of two servers, bucket by bucket. That is why "
                   "Prometheus uses them. Never average percentiles from different servers.",
                   "Не храните каждую задержку. Задайте корзины, например 0-10 мс, 10-50, 50-100, 100-500 и "
                   "500+. На каждый запрос прибавляем 1 к корзине, в которую он попал. Чтобы найти p99, "
                   "складываем счётчики, начиная с самой быстрой корзины, пока не наберём 99% от общего числа. "
                   "Корзина, где это случилось, содержит p99.\n\n"
                   "Ошибка не больше ширины одной корзины: мы знаем, что p99 где-то в диапазоне 100-500 мс, но не "
                   "точное значение. Выбирайте границы под цель, поставьте одну точно на SLO (скажем, 100 мс) и "
                   "берите экспоненциальные корзины (1, 2, 4, 8, ... мс), когда значения сильно разбросаны.\n\n"
                   "Гистограммы объединяются: складываем счётчики двух серверов по корзинам. Поэтому их и "
                   "использует Prometheus. Никогда не усредняйте перцентили разных серверов."),
             points=[
                 ("In the figure, the p99 falls in the 100-500 ms bucket: 98% of requests are under 100 ms, "
                  "99.8% are under 500 ms.",
                  "На рисунке p99 попадает в корзину 100-500 мс: 98% запросов быстрее 100 мс, 99,8% быстрее "
                  "500 мс."),
             ]),
    ],
    hints=[
        ("How much memory does an exact answer need for each of the four questions? Does it fit in 64 GB?",
         "Сколько памяти нужно под точный ответ на каждый из четырёх вопросов? Помещается ли он в 64 ГБ?"),
        ("For \"seen before\", can you be wrong in one direction only? Which direction is safe if a real "
         "lookup follows?",
         "Для \"видели ли раньше\": можно ли ошибаться только в одну сторону? Какая сторона безопасна, если "
         "дальше идёт настоящий запрос?"),
        ("If several videos share a counter, is the counter too low or too high? How do several counters "
         "help?",
         "Если несколько видео делят один счётчик, он занижен или завышен? Как помогают несколько счётчиков?"),
        ("Two servers each report a p99. Can you average them? What could you merge instead?",
         "Два сервера прислали по p99. Можно ли их усреднить? Что можно объединить вместо этого?"),
    ],
    rubric=[
        ("Junior: knows a hash set gives exact answers and sees that it eventually runs out of memory.",
         "Начинающий: знает, что хеш-множество даёт точные ответы, и видит, что память у него кончится."),
        ("Mid-level: explains the Bloom filter (no false negatives) and matches each of the four questions to a "
         "structure with its accuracy cost.",
         "Middle: объясняет фильтр Блума (нет ложноотрицательных) и подбирает структуру к каждому из четырёх "
         "вопросов с ценой в точности."),
        ("Senior: uses each structure correctly (min over rows, merge by max, a real lookup behind the "
         "filter), sizes them with numbers and states the error.",
         "Senior: использует каждую структуру правильно (минимум по строкам, объединение по максимуму, "
         "настоящий запрос за фильтром), считает размеры цифрами и называет ошибку."),
        ("Staff: knows the limits (deletes, windows, exactness needs), picks plain structures when they "
         "suffice and shows how sketches merge in a distributed pipeline.",
         "Staff: знает ограничения (удаление, окна, потребность в точности), выбирает простые структуры, "
         "когда их хватает, и показывает, как sketch объединяются в распределённом конвейере."),
    ],
    pitfalls=[
        ("When NOT to use them: the data fits in a hash table (a Bloom filter there is a red flag), or an "
         "exact answer is required (billing, money, legal).",
         "Когда НЕ использовать: данные помещаются в хеш-таблицу (фильтр Блума там - тревожный сигнал) или "
         "нужен точный ответ (биллинг, деньги, юридические отчёты)."),
        ("Not stating the error. \"About 1%\" or \"never too low\" is part of the answer, not a detail.",
         "Не называть ошибку. \"Около 1%\" или \"никогда не занижено\" - часть ответа, а не мелочь."),
        ("Averaging percentiles across servers, instead of merging histograms.",
         "Усреднять перцентили по серверам вместо объединения гистограмм."),
        ("Letting a Bloom filter fill up past its design size, so every answer becomes \"maybe\".",
         "Переполнить фильтр Блума сверх расчётного размера, из-за чего каждый ответ становится "
         "\"возможно\"."),
    ],
    followups=[
        ("The false positive rate must drop from 1% to 0.1%. How does the Bloom filter size change?",
         "Ложных срабатываний должно стать 0,1% вместо 1%. Как изменится размер фильтра Блума?"),
        ("Items in the set expire after 30 days. How do you handle deletes with a Bloom filter?",
         "Элементы множества устаревают через 30 дней. Как обрабатывать удаления при фильтре Блума?"),
        ("How would you keep the top 100 for a sliding last hour, not a fixed hour?",
         "Как держать топ-100 за скользящий последний час, а не за фиксированный?"),
    ],
    figures=[
        dict(svg=_bloom(),
             caption=("A Bloom filter with 12 bits and 2 hashes. A and B were added. C is correctly rejected. D "
                      "was never added, but its bits are set by A and B: a false positive.",
                      "Фильтр Блума на 12 бит и 2 хеша. A и B добавлены. C верно отвергнут. D не добавляли, но "
                      "его биты выставили A и B: ложное срабатывание."),
             after="d1"),
        dict(svg=_cms(),
             caption=("Count-Min Sketch, 3 rows by 8 columns. The estimate is the minimum of the counters the "
                      "item maps to.",
                      "Count-Min Sketch, 3 строки на 8 столбцов. Оценка - минимум из счётчиков, на которые "
                      "отображается элемент."),
             after="d2"),
        dict(svg=_hll(),
             caption=("HyperLogLog on 4 users: 2 bits choose a bucket, each bucket keeps the longest run of "
                      "leading zeros plus 1.",
                      "HyperLogLog на 4 пользователях: 2 бита выбирают корзину, каждая корзина хранит самую "
                      "длинную серию ведущих нулей плюс 1."),
             after="d2"),
        dict(svg=_hist(),
             caption=("A latency histogram of 10,000 requests. Walk from the left until you pass 50%, 95% and "
                      "99%.",
                      "Гистограмма задержек для 10 000 запросов. Идём слева, пока не пройдём 50%, 95% и 99%."),
             after="d3"),
    ],
)
