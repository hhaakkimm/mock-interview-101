"""Key technologies: proximity (geo) search, framed as "find the drivers near a rider"."""
from figs import *
from sdfigs import *


def _strip():
    """A map, a search circle, and the grey band a latitude-only index would return."""
    out = [rect(2, 2, 320, 200, "w"), rect(2, 84, 320, 36, "g", stroke="#666", sw=1)]
    for x, y in [(30, 95), (80, 110), (130, 90), (175, 100), (215, 112), (255, 92), (295, 105), (60, 40), (240, 160),
                 (120, 170), (290, 45)]:
        out.append(circle(x, y, 3, "k"))
    out.append(circle(162, 102, 24, "none", dash=True))
    out.append(circle(162, 102, 4, "w"))
    out.append(text(162, 138, "rider, 1 km", 11))
    out.append(text(330, 102, "all rows with lat in [a, b]", 11, anchor="start", italic=True))
    return svg(480, 206, *out)


def _quad():
    """Quadtree: one square, split where the points are dense."""
    S = 240
    out = [rect(2, 2, S, S, "w")]
    mid = 2 + S / 2
    out += [line(mid, 2, mid, 2 + S), line(2, mid, 2 + S, mid)]
    # dense top-right quadrant split again
    m2x, m2y = mid + S / 4, 2 + S / 4
    out += [line(m2x, 2, m2x, mid), line(mid, m2y, 2 + S, m2y)]
    # one sub-quadrant split once more
    m3x, m3y = mid + S / 8, 2 + S / 8
    out += [line(m3x, 2, m3x, m2y), line(mid, m3y, m2x, m3y)]
    pts = [(mid + 12, 14), (mid + 30, 22), (mid + 20, 40), (mid + 48, 30), (mid + 90, 20), (mid + 100, 70),
           (mid + 70, 90), (mid + 44, 80), (50, 60), (90, 180), (190, 190), (40, 200)]
    for x, y in pts:
        out.append(circle(x, y, 3, "k"))
    out.append(text(2 + S / 4, 2 + S - 12, "sparse: a big cell", 11, italic=True))
    out.append(text(2 + S + 14, 40, "dense downtown:", 11, anchor="start", italic=True))
    out.append(text(2 + S + 14, 56, "split again and again", 11, anchor="start", italic=True))
    return svg(420, S + 6, *out)


def _cells():
    """3x3 block of cells, rider near the left edge of the middle cell, driver just across the border."""
    c = 76
    x0, y0 = 20, 8
    out = []
    names = [["NW", "N", "NE"], ["W", "dr5ru", "E"], ["SW", "S", "SE"]]
    for r in range(3):
        for k in range(3):
            fill = "g" if (r, k) == (1, 1) else "w"
            out.append(rect(x0 + k * c, y0 + r * c, c, c, fill))
            out.append(text(x0 + k * c + c / 2, y0 + r * c + 12, names[r][k], 11, fill="#444"))
    rx, ry = x0 + c + 10, y0 + c + 40
    out.append(circle(rx, ry, 5, "k"))
    out.append(text(rx + 12, ry + 14, "rider", 11, anchor="start"))
    dx, dy = x0 + c - 12, y0 + c + 52
    out.append(circle(dx, dy, 4, "w"))
    out.append(text(dx + 2, dy + 15, "driver, 10 m", 11, anchor="end"))
    out.append(text(x0 + 3 * c + 16, y0 + c + 30, "Prefix scan of", 11, anchor="start", italic=True))
    out.append(text(x0 + 3 * c + 16, y0 + c + 46, "the middle cell only", 11, anchor="start", italic=True))
    out.append(text(x0 + 3 * c + 16, y0 + c + 62, "misses the driver.", 11, anchor="start", italic=True))
    return svg(470, 3 * c + 16, *out)


TOPIC = dict(
    level="Medium",
    group="Key technologies",
    topics=["Proximity search", "Geohash", "Quadtree", "R-tree", "PostGIS", "H3"],
    title=("Proximity Search", "Поиск по близости (геопоиск)"),
    statement=(
        "You build the dispatch part of a ride-hailing app. About 1 million drivers are online. Each driver's phone "
        "sends its position every 5 seconds. When a rider opens the app, you must show up to 20 drivers within 1 km "
        "in under 100 ms.\n\n"
        "A teammate says: \"Easy, we store `lat` and `lon` in the database and add an index.\" Explain why this "
        "does not work, which index structures solve it, and which one you would pick for moving drivers. Also "
        "say what you would use for restaurant delivery zones, which are static polygons.",
        "Вы делаете часть подбора водителей в приложении такси. Онлайн около 1 миллиона водителей. Телефон каждого "
        "отправляет позицию раз в 5 секунд. Когда пассажир открывает приложение, нужно за 100 мс показать до 20 "
        "водителей в радиусе 1 км.\n\n"
        "Коллега говорит: «Просто хранить `lat` и `lon` в базе и добавить индекс». Объясните, почему так не "
        "работает, какие структуры индекса решают задачу и какую вы выберете для движущихся водителей. Скажите "
        "также, что взять для зон доставки ресторанов, которые являются неподвижными многоугольниками.",
    ),
    examples="""\
Scale / Масштаб:
  1M drivers online / 1 млн водителей онлайн
  1 location update per driver every 5 s = 200,000 writes/s / 1 обновление на водителя раз в 5 с = 200 000 записей/с
  ~5,000 nearby searches/s, answer < 100 ms / ~5 000 поисков рядом в секунду, ответ < 100 мс""",
    clarify=[
        ("How exact must the answer be? Return drivers truly within 1 km, nearest first. A location that is 10 "
         "seconds old is fine.",
         "Насколько точным должен быть ответ? Нужны водители, реально находящиеся в 1 км, ближайшие первыми. "
         "Позиция десятисекундной давности допустима."),
        ("Do points move? Drivers move all the time. Restaurants never move, but each has a delivery zone shaped "
         "like a polygon.",
         "Двигаются ли точки? Водители двигаются постоянно. Рестораны не двигаются, но у каждого есть зона "
         "доставки в виде многоугольника."),
        ("Must old positions be kept? No. Only the latest position of each driver matters.",
         "Нужно ли хранить старые позиции? Нет. Важна только последняя позиция каждого водителя."),
        ("One city or the whole world? The whole world, but a search never crosses a city, so we can split "
         "the data by region.",
         "Один город или весь мир? Весь мир, но поиск никогда не выходит за пределы города, поэтому данные можно "
         "делить по регионам."),
    ],
    requirements=dict(
        functional=[
            ("Update a driver's position.", "Обновить позицию водителя."),
            ("Find up to 20 drivers within 1 km of a point, nearest first.",
             "Найти до 20 водителей в радиусе 1 км от точки, ближайшие первыми."),
            ("Check whether an address is inside a restaurant's delivery zone.",
             "Проверить, попадает ли адрес в зону доставки ресторана."),
        ],
        nonfunctional=[
            ("Search under 100 ms.", "Поиск быстрее 100 мс."),
            ("200,000 position updates per second, so a write must be very cheap.",
             "200 000 обновлений позиции в секунду, поэтому запись должна быть очень дешёвой."),
            ("Position data may be a few seconds stale. Losing it on a crash is acceptable, drivers re-send "
             "within 5 s.",
             "Позиции могут быть устаревшими на несколько секунд. Потеря при сбое допустима, водители пришлют "
             "заново в течение 5 с."),
        ],
        estimates=[
            ("State size: 1M drivers x about 50 bytes (id, lat, lon, time) is only about 50 MB. The whole "
             "\"who is where\" table fits in the memory of one machine.",
             "Размер состояния: 1 млн водителей x около 50 байт (id, lat, lon, время) - всего около 50 МБ. "
             "Вся таблица «кто где» помещается в память одной машины."),
            ("Writes: 1M / 5 s = 200,000 per second. One Redis node does about 100,000 writes per second, so "
             "split by region into at least 3 shards.",
             "Запись: 1 млн / 5 с = 200 000 в секунду. Один узел Redis делает около 100 000 записей в секунду, "
             "поэтому делим по регионам минимум на 3 шарда."),
            ("Reads: 5,000 searches per second is small next to the writes. The write path is the hard part.",
             "Чтение: 5 000 поисков в секунду - немного рядом с записью. Трудная часть - путь записи."),
        ],
    ),
    api=dict(
        text=("Two calls. The first is called constantly, the second only when a rider opens the app.",
              "Два запроса. Первый вызывается постоянно, второй - только когда пассажир открывает приложение."),
        code="""\
PUT /drivers/{id}/location
{ "lat": 40.7484, "lon": -73.9857 }          -> 204

GET /drivers/nearby?lat=40.74&lon=-73.98&radius_m=1000&limit=20
-> [ { "driver_id": "d7", "distance_m": 130 }, ... ]""",
    ),
    solutions=[
        dict(name=("Weak: two numbers and a normal index", "Слабо: два числа и обычный индекс"),
             text=("Store `lat` and `lon` as two columns and add a B-tree index. A B-tree keeps values sorted, so "
                   "\"age between 20 and 25\" is one jump and a short read. Then query "
                   "`WHERE lat BETWEEN a AND b AND lon BETWEEN c AND d`.\n\n"
                   "The catch: a B-tree can sort by only one number. An index on `lat` returns a whole "
                   "horizontal strip of the Earth, and our 1 km circle is a tiny part of it. A composite index "
                   "`(lat, lon)` sorts by `lat` first and uses `lon` only to break ties, so it has the same "
                   "problem. Points that are neighbours on the map can be far apart in a one-dimensional order.",
                   "Храним `lat` и `lon` двумя колонками и ставим B-дерево. B-дерево хранит значения "
                   "отсортированными, поэтому «возраст от 20 до 25» - это один переход и короткое чтение. Потом "
                   "запрашиваем `WHERE lat BETWEEN a AND b AND lon BETWEEN c AND d`.\n\n"
                   "Подвох: B-дерево умеет сортировать только по одному числу. Индекс по `lat` вернёт целую "
                   "горизонтальную полосу Земли, а наш круг в 1 км - крошечная её часть. Составной индекс "
                   "`(lat, lon)` сортирует сначала по `lat`, а `lon` использует только при равенстве, так что "
                   "проблема та же. Точки-соседи на карте в одномерном порядке могут оказаться далеко друг от "
                   "друга."),
             points=[
                 ("A strip can hold millions of drivers, so this is close to a full table scan.",
                  "В полосе могут оказаться миллионы водителей, так что это почти полный перебор таблицы."),
                 ("200,000 updates per second also hammer a disk-based index.",
                  "К тому же 200 000 обновлений в секунду бьют по индексу на диске."),
             ]),
        dict(name=("Good: a spatial tree (PostGIS)", "Хорошо: пространственное дерево (PostGIS)"),
             text=("Use a tree built for 2D data. In Postgres, the PostGIS extension adds a `GIST` index that "
                   "behaves like an R-tree. It wraps every object in a bounding box (the smallest rectangle that "
                   "contains it), groups nearby boxes into bigger boxes, and so on. A search walks down only "
                   "through boxes that touch the query area.\n\n"
                   "This is the right tool for shapes: polygons, roads, delivery zones, questions like \"is this "
                   "address inside this zone?\". For our drivers it is a poor fit: every position update "
                   "changes a rectangle and may rebalance the tree.",
                   "Берём дерево, созданное для двумерных данных. В Postgres расширение PostGIS добавляет индекс "
                   "`GIST`, который работает как R-дерево. Он оборачивает каждый объект в ограничивающий "
                   "прямоугольник (наименьший прямоугольник, который его содержит), объединяет близкие "
                   "прямоугольники в более крупные и так далее. Поиск спускается только по прямоугольникам, "
                   "которые пересекаются с областью запроса.\n\n"
                   "Это правильный инструмент для фигур: многоугольники, дороги, зоны доставки, вопросы вроде "
                   "«этот адрес внутри зоны?». Для наших водителей он подходит плохо: каждое обновление позиции "
                   "меняет прямоугольник и может перестраивать дерево."),
             points=[
                 ("Handles points, lines and polygons, with exact geometry math (distance, contains, "
                  "intersects).",
                  "Работает с точками, линиями и многоугольниками, с точной геометрией (расстояние, содержит, "
                  "пересекает)."),
                 ("Writes are the weak side: fine for 5,000 restaurants, painful for 200,000 moves per second.",
                  "Слабое место - запись: нормально для 5 000 ресторанов, больно для 200 000 перемещений в "
                  "секунду."),
             ]),
        dict(name=("Strong: cell IDs in memory, then an exact filter",
                   "Сильно: идентификаторы ячеек в памяти и точный фильтр"),
             text=("Cut the map into cells of about 1 km and give each cell an ID (geohash, S2 or H3). Every "
                   "driver stores the ID of the cell they are in. Now \"drivers near me\" is an ordinary lookup: "
                   "take the rider's cell plus its 8 neighbours and ask for the drivers in those 9 cells.\n\n"
                   "A move is one small update of one value, with no tree to rebalance. Keep it in memory, for "
                   "example Redis `GEOADD` / `GEOSEARCH`, split by region. The cells only give candidates. "
                   "Finally compute the exact distance for the few candidates, sort and return the top 20.",
                   "Режем карту на ячейки примерно по 1 км и даём каждой ячейке идентификатор (geohash, S2 или "
                   "H3). Каждый водитель хранит идентификатор ячейки, в которой он находится. Теперь «водители "
                   "рядом со мной» - обычный поиск: берём ячейку пассажира и её 8 соседей и спрашиваем "
                   "водителей в этих 9 ячейках.\n\n"
                   "Перемещение - это маленькое обновление одного значения, никакое дерево перестраивать не надо. "
                   "Держим всё в памяти, например Redis `GEOADD` / `GEOSEARCH`, с разбиением по регионам. Ячейки "
                   "дают только кандидатов. В конце считаем точное расстояние для немногих кандидатов, "
                   "сортируем и отдаём первые 20."),
             points=[
                 ("Cheap writes and cheap candidate lookup: this is why it scales to millions of updates per "
                  "second.",
                  "Дешёвая запись и дешёвая выборка кандидатов: поэтому решение масштабируется до миллионов "
                  "обновлений в секунду."),
                 ("Best for points. For polygons (delivery zones) keep PostGIS next to it.",
                  "Лучше всего для точек. Для многоугольников (зон доставки) оставьте рядом PostGIS."),
                 ("Trade-off: if the node dies, positions are lost until drivers re-send within 5 s, which is "
                  "acceptable here.",
                  "Компромисс: если узел умер, позиции теряются, пока водители не пришлют их снова в течение "
                  "5 с, для нас это допустимо."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do spatial trees work?", "Как работают пространственные деревья?"),
             text=("All of them turn \"check every row\" into \"check a few rows\" by splitting space.\n\n"
                   "Quadtree: the map is the root. Split it into 4 quadrants. Split any quadrant that still has "
                   "too many points, and repeat. Dense places (Manhattan) get deep, empty places (a lake) stay "
                   "one big cell. Problems: depth depends on the place, and it is a tree of pointers, which is "
                   "bad on disk.\n\n"
                   "k-d tree: split by x, then by y, alternating, always at the median, so the tree stays "
                   "balanced. Its block version (BKD) packs points into disk pages and is built in batches. "
                   "Elasticsearch uses it for geo fields. It is almost write-once.\n\n"
                   "R-tree: wraps objects (points, lines, polygons) in bounding rectangles and nests them. It is "
                   "balanced like a B-tree and made for disks, but rectangles can overlap, so a search may "
                   "follow two branches. PostGIS `GIST` is R-tree style.",
                   "Все они превращают «проверить каждую строку» в «проверить несколько строк», разбивая "
                   "пространство.\n\n"
                   "Квадродерево: корень - вся карта. Делим её на 4 четверти. Каждую четверть, где всё ещё много "
                   "точек, делим снова, и так далее. Плотные места (Манхэттен) получают глубину, пустые (озеро) "
                   "остаются одной большой ячейкой. Проблемы: глубина зависит от места, и это дерево указателей, "
                   "что плохо на диске.\n\n"
                   "k-d дерево: делим по x, потом по y, по очереди, всегда по медиане, поэтому дерево "
                   "сбалансировано. Блочная версия (BKD) упаковывает точки в страницы диска и строится пачками. "
                   "Её использует Elasticsearch для гео-полей. Это почти структура «записал один раз».\n\n"
                   "R-дерево: оборачивает объекты (точки, линии, многоугольники) в ограничивающие прямоугольники "
                   "и вкладывает их друг в друга. Оно сбалансировано, как B-дерево, и создано для диска, но "
                   "прямоугольники могут пересекаться, поэтому поиск иногда идёт по двум веткам. `GIST` в "
                   "PostGIS устроен как R-дерево."),
             points=[
                 ("Rule of thumb: spatial tree for shapes, encoded cells for moving points.",
                  "Правило: пространственное дерево для фигур, закодированные ячейки для движущихся точек."),
                 ("A tree never gives the final answer. It gives candidates, and exact math finishes the job.",
                  "Дерево никогда не даёт окончательный ответ. Оно даёт кандидатов, а точная математика "
                  "завершает работу."),
             ]),
        dict(title=("How does geohash work, and what is its catch?",
                    "Как работает geohash и в чём его подвох?"),
             text=("Geohash cuts the world into a grid of 32 cells, each named by one character. Cut the chosen "
                   "cell into 32 again for the second character, and so on. Each extra character zooms in: 5 "
                   "characters is a cell of about 5 km, 6 characters about 1 km. Example: `dr5ru`.\n\n"
                   "The useful property: two points with the same prefix are in the same cell, so they are "
                   "close. So \"near me\" is a prefix scan on any sorted index. Redis does this inside: `GEOADD` "
                   "stores a 52-bit geohash as the score of a sorted set.\n\n"
                   "The catch is cell borders. A driver 10 m away can sit in the next cell and have a "
                   "completely different prefix. The standard fix: compute your cell and its 8 neighbours (the "
                   "3x3 trick), query all 9, then filter by exact distance. Choose a cell size close to the "
                   "search radius, so 3x3 always covers the circle.",
                   "Geohash режет мир на сетку из 32 ячеек, каждая названа одним символом. Выбранную ячейку "
                   "снова режем на 32 для второго символа, и так далее. Каждый новый символ приближает: 5 "
                   "символов - ячейка около 5 км, 6 символов - около 1 км. Пример: `dr5ru`.\n\n"
                   "Полезное свойство: две точки с одинаковым префиксом лежат в одной ячейке, то есть близко. "
                   "Поэтому «рядом со мной» - это просмотр по префиксу в любом отсортированном индексе. Redis "
                   "делает так внутри: `GEOADD` хранит 52-битный geohash как оценку (score) в отсортированном "
                   "множестве.\n\n"
                   "Подвох - границы ячеек. Водитель в 10 м может оказаться в соседней ячейке с совершенно другим "
                   "префиксом. Стандартное решение: считаем свою ячейку и 8 соседних (приём 3x3), запрашиваем "
                   "все 9, затем фильтруем по точному расстоянию. Размер ячейки берите близким к радиусу "
                   "поиска, тогда 3x3 всегда накрывает круг."),
             points=[
                 ("Geohash treats the Earth as a flat rectangle, so cells get thin near the poles. S2 (Google) "
                  "uses a cube projected on the sphere and gives cells of similar size everywhere.",
                  "Geohash считает Землю плоским прямоугольником, поэтому у полюсов ячейки становятся тонкими. "
                  "S2 (Google) проецирует куб на сферу и даёт ячейки схожего размера везде."),
                 ("H3 (Uber) uses hexagons: all 6 neighbours are at the same distance. Cell IDs are not ordered "
                  "by place, so you compute the ring of cells and look up exactly those IDs.",
                  "H3 (Uber) использует шестиугольники: все 6 соседей на одном расстоянии. Идентификаторы не "
                  "упорядочены по месту, поэтому вы вычисляете кольцо ячеек и ищете именно эти идентификаторы."),
             ]),
        dict(title=("How does one search run end to end?", "Как выполняется один поиск от начала до конца?"),
             text=("Driver phones send a position every 5 s. The location service turns it into a cell ID and "
                   "overwrites the driver's single entry. That is the whole write.\n\n"
                   "A rider's search: compute the rider's cell and its 8 neighbours, read the drivers from those "
                   "9 cells, compute the real distance to each, drop those farther than 1 km, sort, return 20.\n\n"
                   "Scaling: 200,000 writes per second is more than one Redis node, so shard by region "
                   "(a city or a country). A search never crosses regions, so it asks one shard. Add a replica "
                   "of each shard for failover. Nothing needs history, so a lost shard refills in 5 seconds.",
                   "Телефоны водителей шлют позицию раз в 5 с. Сервис локаций превращает её в идентификатор "
                   "ячейки и перезаписывает единственную запись водителя. Это вся запись.\n\n"
                   "Поиск пассажира: считаем ячейку пассажира и 8 соседних, читаем водителей из этих 9 ячеек, "
                   "считаем реальное расстояние до каждого, отбрасываем дальше 1 км, сортируем, отдаём 20.\n\n"
                   "Масштабирование: 200 000 записей в секунду - больше, чем один узел Redis, поэтому шардируем "
                   "по регионам (город или страна). Поиск никогда не выходит за регион, поэтому обращается к "
                   "одному шарду. Для отказоустойчивости добавляем реплику каждого шарда. Истории не нужно, "
                   "поэтому потерянный шард заполнится заново за 5 секунд."),
             points=[
                 ("A very dense cell (a stadium after a game) returns many candidates. Use smaller cells there "
                  "or cap the candidate list.",
                  "Очень плотная ячейка (стадион после матча) возвращает много кандидатов. Используйте там "
                  "меньшие ячейки или ограничьте список кандидатов."),
                 ("Keep PostGIS for static data: delivery zones, \"is the address inside the polygon\".",
                  "PostGIS оставьте для статических данных: зоны доставки, «внутри ли адрес многоугольника»."),
             ]),
    ],
    hints=[
        ("Why is \"age between 20 and 25\" fast and \"within 1 km\" slow, with the same data volume?",
         "Почему «возраст от 20 до 25» работает быстро, а «в радиусе 1 км» медленно при том же объёме данных?"),
        ("What if you put a 2D grid over the map and stored the cell name for each driver?",
         "Что если накрыть карту двумерной сеткой и хранить для каждого водителя имя ячейки?"),
        ("A rider stands on the border between two cells. Who gets missed, and how do you fix it?",
         "Пассажир стоит на границе двух ячеек. Кого мы пропустим и как это исправить?"),
        ("An index only returns candidates. What is the last step before you answer?",
         "Индекс возвращает только кандидатов. Какой последний шаг перед ответом?"),
    ],
    rubric=[
        ("Junior: knows that nearby search needs a special index and can describe a grid of cells.",
         "Начинающий: знает, что для поиска рядом нужен особый индекс, и может описать сетку из ячеек."),
        ("Mid-level: explains why a B-tree on lat/lon fails, names geohash or PostGIS and the exact-distance "
         "post-filter.",
         "Middle: объясняет, почему B-дерево по lat/lon не работает, называет geohash или PostGIS и точный "
         "фильтр по расстоянию."),
        ("Senior: chooses between a tree (shapes) and cell IDs (moving points) with numbers, handles cell "
         "borders with the 3x3 trick, sizes cells to the radius.",
         "Senior: выбирает между деревом (фигуры) и идентификаторами ячеек (движущиеся точки) на цифрах, решает "
         "границы приёмом 3x3, подбирает размер ячейки под радиус."),
        ("Staff: shards by region, discusses dense hot spots, S2/H3 trade-offs and mixes PostGIS (static "
         "zones) with in-memory cells (live drivers).",
         "Staff: шардирует по регионам, обсуждает плотные горячие точки, компромиссы S2/H3 и совмещает PostGIS "
         "(статические зоны) с ячейками в памяти (живые водители)."),
    ],
    pitfalls=[
        ("Indexing `lat` and `lon` with a normal index and expecting it to work.",
         "Ставить обычный индекс на `lat` и `lon` и ждать, что это сработает."),
        ("Forgetting the neighbour cells, so drivers across a border are missed.",
         "Забыть про соседние ячейки, из-за чего водители через границу пропускаются."),
        ("Skipping the exact distance filter: a cell is a square, and its corners are farther than the "
         "radius.",
         "Пропустить точный фильтр по расстоянию: ячейка - это квадрат, и её углы дальше радиуса."),
        ("When NOT to use a tree: for 200,000 moves per second. When NOT to use cells: for polygons and "
         "\"does this contain that\" questions.",
         "Когда НЕ брать дерево: для 200 000 перемещений в секунду. Когда НЕ брать ячейки: для многоугольников "
         "и вопросов «содержит ли одно другое»."),
    ],
    followups=[
        ("How would you find the 20 nearest drivers if there are only 3 within 1 km?",
         "Как найти 20 ближайших водителей, если в радиусе 1 км их всего 3?"),
        ("How would you match a rider to a driver by road time, not straight-line distance?",
         "Как подобрать водителя по времени в пути, а не по расстоянию по прямой?"),
        ("What changes if you also need the history of every trip (a path, not a point)?",
         "Что изменится, если ещё нужна история каждой поездки (путь, а не точка)?"),
    ],
    figures=[
        dict(svg=_strip(),
             caption=("An index on latitude alone returns the whole grey strip, but only the small circle is "
                      "needed.",
                      "Индекс только по широте вернёт всю серую полосу, а нужен лишь маленький круг."),
             after=1),
        dict(svg=_quad(),
             caption=("A quadtree: the square is split only where points are dense.",
                      "Квадродерево: квадрат делится только там, где точки расположены плотно."),
             after="d1"),
        dict(svg=_cells(),
             caption=("Geohash border problem: the nearest driver is in the neighbour cell. Query the 3x3 block "
                      "of cells, then filter by exact distance.",
                      "Проблема границы в geohash: ближайший водитель в соседней ячейке. Запрашиваем блок 3x3 "
                      "ячеек, затем фильтруем по точному расстоянию."),
             after="d2"),
        dict(svg=arch({"p": (0, 0, "Driver phones", "client"), "l": (1.4, 0, "Location\nservice", "worker"),
                       "r": (2.9, 0, "Redis GEO\n(per region)", "cache"), "q": (1.4, 1.6, "Rider app", "client"),
                       "s": (2.9, 1.6, "Search\nservice", "worker")},
                      [("p", "l", "every 5 s"), ("l", "r", "cell update"), ("q", "s", "nearby?"),
                       ("s", "r", "9 cells", "both")], cw=140),
             caption=("Writes touch one value per driver. A search reads 9 cells, then filters by exact "
                      "distance in the service.",
                      "Запись трогает одно значение на водителя. Поиск читает 9 ячеек, затем сервис фильтрует по "
                      "точному расстоянию."),
             after="d3"),
    ],
)
