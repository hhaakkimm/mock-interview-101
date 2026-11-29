"""In the wild: How Figma multiplayer works (source: devplus 25-in-the-wild/02-figma-multiplayer)."""
from figs import *
from sdfigs import *


def cell_table(rows, widths, hl=(), ch=28):
    """Table; rows[0] is the header; hl = set of (row, col) cells to shade."""
    out, y = [], 2
    for r, row in enumerate(rows):
        x = 2
        for c, cell in enumerate(row):
            out.append(rect(x, y, widths[c], ch, "g" if (r == 0 or (r, c) in hl) else "w"))
            out.append(text(x + widths[c] / 2, y + ch / 2, cell, 11.5, bold=(r == 0)))
            x += widths[c]
        y += ch
    return svg(sum(widths) + 4, len(rows) * ch + 4, *out)


def position_line():
    """Siblings on a 0..1 line; a new layer lands between 0.25 and 0.5 at 0.375."""
    x0, x1, y = 30, 470, 60
    px = lambda v: x0 + v * (x1 - x0)
    out = [line(x0, y, x1, y, sw=1.3)]
    for v in (0, 1):
        out.append(line(px(v), y - 5, px(v), y + 5))
        out.append(text(px(v), y + 20, str(v), 11))
    for v, name, fill in ((0.25, "B", "g"), (0.5, "C", "g"), (0.375, "new", "w")):
        cy = y - 24 if name != "new" else y + 26
        out.append(circle(px(v), y, 4, "k"))
        out.append(rect(px(v) - 22, cy - 11, 44, 22, fill, rx=3))
        out.append(text(px(v), cy, name, 11.5))
        out.append(text(px(v), (y + 20 if name != "new" else y + 52), str(v), 11))
    out.append(line(px(0.375), y + 14, px(0.375), y + 2, arrow=True, sw=1))
    return svg(500, 128, *out)


TOPIC = dict(
    level="Hard",
    group="In the wild",
    topics=["Figma", "Real-time collaboration", "CRDT", "Last-writer-wins", "WebSockets"],
    title=("How Figma Multiplayer Works", "Как работает совместное редактирование в Figma"),
    statement=(
        "You are building Figma, a design tool that runs in the browser. Designers draw screens and icons on a "
        "canvas. In 2016 no design tool let several people edit one file at the same time, and you want to ship "
        "exactly that.\n\n"
        "Everyone in a file must see the others' changes live. When the editing stops, all copies of the file must be "
        "identical. Edits must feel instant, and a designer on a plane should be able to keep working and merge "
        "back later. Design the sync system.\n\n"
        "This is a real case. The solutions follow what Figma's engineers studied, rejected and finally built.",
        "Вы делаете Figma, инструмент для дизайна, который работает в браузере. Дизайнеры рисуют на холсте экраны и "
        "иконки. В 2016 году ни один дизайнерский инструмент не позволял нескольким людям править один файл "
        "одновременно, и вы хотите выпустить именно это.\n\n"
        "Все, кто открыл файл, должны видеть изменения друг друга вживую. Когда правки закончились, все копии файла "
        "должны быть одинаковыми. Правки должны применяться мгновенно, а дизайнер в самолёте должен мочь "
        "продолжать работу и потом слить изменения. Спроектируйте систему синхронизации.\n\n"
        "Это реальный случай. Решения повторяют путь инженеров Figma: что они изучили, отвергли и в итоге "
        "построили.",
    ),
    examples="""\
Constraints / Ограничения:
  a file is a tree: document > pages > frames > shapes, text / файл - дерево: документ > страницы > фреймы > фигуры, текст
  edits show instantly, sync happens after / правки видны сразу, синхронизация потом
  offline work may last hours / работа офлайн может длиться часами
  no object may be duplicated or lost / ни один объект нельзя дублировать или потерять""",
    clarify=[
        ("What are we syncing? A design file: a tree of objects (frames, shapes, text). Each object has properties "
         "such as position, size and fill color. Long text documents are not the goal.",
         "Что синхронизируем? Дизайн-файл: дерево объектов (фреймы, фигуры, текст). У каждого объекта есть "
         "свойства: позиция, размер, цвет заливки. Длинные текстовые документы - не цель."),
        ("Must an edit show instantly? Yes. Nobody waits for a server round trip before a dragged shape moves. The "
         "client applies the edit at once and syncs afterwards.",
         "Должна ли правка появляться мгновенно? Да. Никто не ждёт ответа сервера, прежде чем перетаскиваемая "
         "фигура сдвинется. Клиент применяет правку сразу и синхронизирует позже."),
        ("Do we need offline editing? Yes. Offline can last seconds or hours, so the system must absorb a whole "
         "batch of old edits.",
         "Нужна ли работа офлайн? Да. Офлайн может длиться секунды или часы, поэтому система должна принять целую "
         "пачку старых правок."),
        ("What if two people edit the same property at the same moment? One of them loses a race. That is fine in a "
         "design tool: the loss is visible on screen and the person can just edit again.",
         "Что если двое правят одно свойство в один момент? Один проигрывает гонку. Для дизайн-инструмента это "
         "нормально: проигрыш виден на экране, и человек может просто повторить правку."),
    ],
    requirements=dict(
        functional=[
            ("Several people edit one file at once and see each other's changes live.",
             "Несколько человек правят один файл одновременно и видят правки друг друга вживую."),
            ("Create, delete, change and move objects (move = put an object into another frame). Undo works.",
             "Создавать, удалять, менять и перемещать объекты (переместить - положить в другой фрейм). Undo "
             "работает."),
            ("Keep working offline and merge back on reconnect.",
             "Работать офлайн и сливать правки после переподключения."),
        ],
        nonfunctional=[
            ("Convergence: when edits stop, every copy of the file is identical.",
             "Сходимость: когда правки прекратились, все копии файла одинаковы."),
            ("Edits feel instant on the editor's own screen.",
             "Правки мгновенно видны на экране самого автора."),
            ("The tree stays a tree: no object has two parents, no loops, nothing lost.",
             "Дерево остаётся деревом: ни у одного объекта нет двух родителей, нет циклов, ничего не теряется."),
        ],
    ),
    solutions=[
        dict(name=("Weak: save the whole file, last save wins", "Слабо: сохранять весь файл, побеждает последнее сохранение"),
             text=("Generic first idea, not what Figma did. Each client edits its own copy. When it saves, it uploads "
                   "the whole file and the server keeps it.\n\n"
                   "Example: Anna and Ben open the same file. Anna moves a button and saves. Ben changes a color and "
                   "saves a second later. Ben's file does not have Anna's move, so the server now has no move.",
                   "Общая первая идея, так Figma не делала. Каждый клиент правит свою копию. При сохранении он "
                   "загружает весь файл, и сервер его запоминает.\n\n"
                   "Пример: Аня и Боря открыли один файл. Аня передвинула кнопку и сохранила. Боря через секунду "
                   "поменял цвет и сохранил. В файле Бори нет Аниного сдвига, и теперь на сервере сдвига нет."),
             points=[
                 ("One person's save erases the other's work, and nobody sees changes live.",
                  "Сохранение одного стирает работу другого, и живых изменений никто не видит."),
             ]),
        dict(name=("Good: operational transformation or a full CRDT (studied, then rejected)",
                   "Хорошо: operational transformation или полноценный CRDT (изучили и отвергли)"),
             text=("The field offered two known answers. Figma looked at both.\n\n"
                   "Operational transformation (OT, used by Google Docs). Every edit is an operation, and operations "
                   "are transformed against concurrent ones. If someone adds 3 characters before your 'insert at "
                   "position 5', yours becomes 'insert at position 8'. It is famously hard to get right: even for "
                   "plain text with just two operations, formal proofs are complicated and error-prone. A design "
                   "document has many more operations.\n\n"
                   "CRDT (conflict-free replicated data type). Each copy accepts edits on its own, and merging gives "
                   "the same result in any order. A basic piece is the last-writer-wins register: one value, every "
                   "write has a timestamp, merging keeps the newer one. It fits Figma better, but a full CRDT "
                   "is built for systems with no central server.",
                   "В отрасли было два известных ответа. Figma посмотрела на оба.\n\n"
                   "Operational transformation (OT, его использует Google Docs). Каждая правка - операция, и "
                   "операции преобразуются относительно параллельных. Если кто-то добавил 3 символа перед вашей "
                   "'вставкой в позицию 5', ваша станет 'вставкой в позицию 8'. Его делают правильно с большим "
                   "трудом: даже для простого текста с двумя операциями формальные доказательства сложны и "
                   "подвержены ошибкам. А в дизайн-документе операций гораздо больше.\n\n"
                   "CRDT (conflict-free replicated data type, тип данных без конфликтов при репликации). Каждая копия "
                   "принимает правки сама, а слияние даёт один результат при любом порядке. Базовый кирпичик - "
                   "last-writer-wins регистр: одно значение, у каждой записи метка времени, при слиянии остаётся "
                   "более новая. Это ближе к нужному, но полноценный CRDT рассчитан на системы без центрального "
                   "сервера."),
             points=[
                 ("A full CRDT carries extra bookkeeping: timestamps on every value, and delete markers instead of "
                  "real deletes, because nobody is in charge of order.",
                  "У полноценного CRDT много лишней бухгалтерии: метки времени на каждом значении и маркеры "
                  "удаления вместо настоящего удаления, потому что порядок не определяет никто."),
             ]),
        dict(name=("Strong: a central server and last-writer-wins per property (what Figma built)",
                   "Сильно: центральный сервер и last-writer-wins по свойствам (что построила Figma)"),
             text=("Figma noticed it already has what CRDTs are designed to live without: a central server. Every edit "
                   "goes through it, so the server can decide the order. Timestamps and most bookkeeping disappear. "
                   "The register rule stays, and 'last' now means 'last to reach the server'. The result is a "
                   "simplified CRDT.\n\n"
                   "The document is a tree of objects. Each object has an id and properties:\n"
                   "`Map<ObjectID, Map<Property, Value>>`.\n"
                   "Each property is a last-writer-wins register without a timestamp. Clients apply edits to their own "
                   "screen at once (optimistically), send them to the server, and the server relays them to others.\n\n"
                   "One server process owns one open document and every editor of that file connects to it. So the "
                   "ordering problem is just 'who arrived first'.",
                   "Figma заметила, что у неё уже есть то, без чего CRDT рассчитан обходиться: центральный сервер. "
                   "Каждая правка идёт через него, поэтому порядок может определять сервер. Метки времени и почти "
                   "вся бухгалтерия исчезают. Правило регистра остаётся, а 'последний' теперь значит 'последний "
                   "дошедший до сервера'. Получился упрощённый CRDT.\n\n"
                   "Документ - дерево объектов. У каждого объекта есть id и свойства:\n"
                   "`Map<ObjectID, Map<Property, Value>>`.\n"
                   "Каждое свойство - last-writer-wins регистр без метки времени. Клиенты применяют правки на своём "
                   "экране сразу (оптимистично), отправляют их серверу, а сервер рассылает остальным.\n\n"
                   "Один серверный процесс владеет одним открытым документом, и все редакторы этого файла "
                   "подключаются к нему. Поэтому задача упорядочивания сводится к 'кто пришёл раньше'."),
             points=[
                 ("Trade-off: concurrent edits to the same text value never merge letter by letter. Figma says it "
                  "does not optimise for simultaneous text typing.",
                  "Компромисс: одновременные правки одного текстового значения не сливаются по буквам. Figma прямо "
                  "говорит, что не оптимизируется под одновременный набор текста."),
                 ("It swaps a hard algorithm problem for an infrastructure problem: the process must be started, "
                  "found and replaced when it dies (deep dive 3).",
                  "Это меняет сложную задачу алгоритма на задачу инфраструктуры: процесс нужно запускать, находить и "
                  "заменять, когда он падает (deep dive 3)."),
             ]),
    ],
    deep_dives=[
        dict(title=("Last writer wins on each property", "Побеждает последний писавший, по каждому свойству"),
             text=("Say Alice recolors a rectangle while Bob resizes it. They touch different properties, so both "
                   "edits survive. If both recolor it at the same moment, the value that reaches the server last "
                   "wins. There is no sensible way to merge red and blue anyway.\n\n"
                   "The unit of atomicity is the property value. If a text value is 'B' and one client makes it "
                   "'AB' while another makes it 'BC', the file ends up with 'AB' or 'BC', never 'ABC'. For a text "
                   "editor that would be a failure. For visual objects, where an edit sets a whole value such as "
                   "a color, it is just right.\n\n"
                   "The client has its own conflict. You set a fill to red, the server relays a teammate's older "
                   "blue, blue flashes on your screen, then red returns once the server acknowledges you. "
                   "Fix: the client throws away incoming changes that conflict with its own unacknowledged writes.\n\n"
                   "Create and delete are simple. A client creates an object with an id of its own (the client id is "
                   "part of it, so two clients never clash, even offline). Delete removes the entry completely: "
                   "files live for years, and remembering every delete would make them grow forever. A property "
                   "write can never create an object, so a stale edit aimed at a deleted id just hits nothing. "
                   "Undo still works, because the client kept the deleted properties in its own undo history.",
                   "Допустим, Алиса перекрашивает прямоугольник, а Боб меняет его размер. Они трогают разные "
                   "свойства, поэтому обе правки выживают. Если оба перекрашивают его в один момент, побеждает "
                   "значение, дошедшее до сервера последним. Разумного способа смешать красный и синий всё равно "
                   "нет.\n\n"
                   "Единица атомарности - значение свойства. Если текстовое значение 'B', один клиент делает его "
                   "'AB', а другой 'BC', в файле будет 'AB' или 'BC', но не 'ABC'. Для текстового редактора это "
                   "провал. Для визуальных объектов, где правка задаёт значение целиком, например цвет, это как "
                   "раз то, что нужно.\n\n"
                   "У клиента есть свой конфликт. Вы ставите заливку красной, сервер присылает более старый синий "
                   "цвет коллеги, на вашем экране мелькает синий, а потом красный возвращается, когда сервер "
                   "подтвердил вашу правку. Решение: клиент выбрасывает входящие изменения, которые конфликтуют с "
                   "его собственными неподтверждёнными записями.\n\n"
                   "Создание и удаление просты. Клиент создаёт объект с собственным id (в него входит id клиента, "
                   "поэтому два клиента не столкнутся, даже офлайн). Удаление убирает запись целиком: файлы живут "
                   "годами, и если помнить каждое удаление, они росли бы бесконечно. Запись свойства никогда не "
                   "создаёт объект, поэтому устаревшая правка, адресованная удалённому id, просто ни во что не "
                   "попадает. Undo работает, потому что клиент хранит удалённые свойства в своей истории отмены."),
             ),
        dict(title=("Moving objects and ordering siblings", "Перемещение объектов и порядок соседей"),
             text=("Moving an object into another frame (reparenting) is the hardest part. Many editors implement "
                   "move as delete plus recreate. In multiplayer that fails: the new object has a new id, so a "
                   "teammate's concurrent recolor aims at an id that no longer exists and vanishes.\n\n"
                   "Figma stores the parent link as an ordinary property of the child. A move is one property "
                   "write, the object keeps its identity, and other edits to it survive. One property holds one "
                   "value, so an object with two parents cannot even be written down.\n\n"
                   "What per-property rules cannot guarantee is a tree. Client 1 sets A's parent to B, while client 2 "
                   "sets B's parent to A. Each write is valid alone, but together A and B are each other's "
                   "ancestors. The server checks this and rejects any parent change that would make a loop. "
                   "A client that applied such a move optimistically hides the looped objects until the server "
                   "answers.\n\n"
                   "Siblings need an order too. Numbering children 1, 2, 3 breaks: inserting in the middle renumbers "
                   "all the following siblings. So each child gets a position, a fraction between 0 and 1, stored "
                   "together with the parent. Inserting between siblings at 0.25 and 0.5 takes the average, 0.375, "
                   "and nothing else is rewritten.",
                   "Переместить объект в другой фрейм (смена родителя) - самое сложное. Многие редакторы делают "
                   "перемещение как удаление плюс создание заново. В режиме совместной работы это ломается: у нового "
                   "объекта новый id, поэтому параллельная перекраска коллеги адресована id, которого больше нет, и "
                   "пропадает.\n\n"
                   "Figma хранит ссылку на родителя как обычное свойство потомка. Перемещение - одна запись "
                   "свойства, объект сохраняет идентичность, и другие правки к нему выживают. Одно свойство хранит "
                   "одно значение, поэтому объект с двумя родителями нельзя даже записать.\n\n"
                   "А вот гарантировать дерево правила по отдельным свойствам не могут. Клиент 1 ставит родителем "
                   "A объект B, а клиент 2 ставит родителем B объект A. Каждая запись по отдельности допустима, но "
                   "вместе A и B оказываются предками друг друга. Это проверяет сервер и отклоняет любую смену "
                   "родителя, которая создала бы цикл. Клиент, оптимистично применивший такое перемещение, прячет "
                   "зациклившиеся объекты, пока не ответит сервер.\n\n"
                   "Соседям нужен и порядок. Нумерация детей 1, 2, 3 ломается: вставка в середину сдвигает номера "
                   "всех следующих. Поэтому у каждого потомка есть позиция - дробь между 0 и 1, она хранится "
                   "вместе с родителем. Вставка между соседями 0,25 и 0,5 берёт среднее, 0,375, и больше ничего "
                   "переписывать не нужно."),
             points=[
             ]),
        dict(title=("One process per document, reconnect and offline", "Один процесс на документ, переподключение и офлайн"),
             text=("'Last write to reach the server' means something only if one place sees every write. So Figma "
                   "starts one server process per open document, and all editors of that file connect to it. "
                   "There is no coordination between servers to get wrong.\n\n"
                   "Opening a file downloads a full copy. From then on the client keeps a WebSocket (a "
                   "two-way connection that stays open) to that one process, and edits flow both ways.\n\n"
                   "If a client drops, Figma does not try to resume its old session. The client downloads the "
                   "document again, replays on top of it whatever edits it made while away, and opens a new "
                   "socket. So offline support comes free: being offline for 4 hours is the same as being "
                   "disconnected for a few seconds.\n\n"
                   "A crashed process is handled the same way for clients: reconnect to the replacement, download "
                   "fresh, replay what was not acknowledged. The hard part is for infrastructure: something must "
                   "notice the failure and give the file to a new process without two processes ever accepting "
                   "writes for the same file.",
                   "'Последняя запись, дошедшая до сервера' имеет смысл, только если одно место видит все записи. "
                   "Поэтому Figma запускает один серверный процесс на каждый открытый документ, и все редакторы "
                   "файла подключаются к нему. Между серверами нет координации, в которой можно ошибиться.\n\n"
                   "При открытии файла скачивается полная копия. Дальше клиент держит WebSocket (двустороннее "
                   "соединение, которое остаётся открытым) с этим процессом, и правки идут в обе стороны.\n\n"
                   "Если клиент отвалился, Figma не пытается возобновить старую сессию. Клиент скачивает документ "
                   "заново, накладывает на него правки, сделанные за время отсутствия, и открывает новый сокет. "
                   "Поэтому поддержка офлайна достаётся бесплатно: быть офлайн 4 часа - то же, что быть отключённым "
                   "несколько секунд.\n\n"
                   "Упавший процесс для клиентов обрабатывается так же: подключиться к замене, скачать свежую копию, "
                   "наложить неподтверждённое. Сложная часть - у инфраструктуры: кто-то должен заметить сбой и "
                   "передать файл новому процессу так, чтобы два процесса никогда не принимали записи по одному "
                   "файлу."),
             points=[
                 ("Cost: processes must start and stop, every client must find the right one, and a failover must "
                  "never produce two writers. Figma paid in operations to make the algorithm trivial.",
                  "Цена: процессы нужно запускать и останавливать, каждый клиент должен найти нужный, а при "
                  "переключении нельзя получить двух писателей. Figma заплатила эксплуатацией, чтобы алгоритм стал "
                  "тривиальным."),
                 ("Generic note, not from the source: today this design is a standard product category (sync "
                  "engines, one-object-per-document platforms). Concurrent text editing still needs a real text "
                  "CRDT such as Yjs.",
                  "Общее замечание, не из источника: сегодня такой дизайн - стандартная категория продуктов "
                  "(движки синхронизации, платформы с одним объектом на документ). Одновременное редактирование "
                  "текста по-прежнему требует настоящего текстового CRDT, например Yjs."),
             ]),
    ],
    hints=[
        ("Why is saving the whole file wrong the moment two people edit? Give a two-step example.",
         "Почему сохранение всего файла ломается, как только правят двое? Приведите пример из двух шагов."),
        ("What is the extra thing Figma has that a general CRDT cannot assume? What can it simplify with it?",
         "Что есть у Figma такого, чего общий CRDT предположить не может? Что с его помощью можно упростить?"),
        ("Two people change different properties of one rectangle. Does a conflict even exist? And the same "
         "property?",
         "Двое меняют разные свойства одного прямоугольника. Есть ли тут вообще конфликт? А если то же свойство?"),
        ("How can you move an object so that a teammate's concurrent edit to it is not lost?",
         "Как переместить объект так, чтобы параллельная правка коллеги не пропала?"),
    ],
    rubric=[
        ("Junior: sees that whole-file saves overwrite work, and proposes edits as small changes sent to a "
         "server.",
         "Начинающий: видит, что сохранение всего файла затирает работу, и предлагает отправлять серверу "
         "маленькие изменения."),
        ("Mid-level: models the file as objects with properties, applies edits optimistically, and explains "
         "last-writer-wins per property.",
         "Middle: моделирует файл как объекты со свойствами, применяет правки оптимистично и объясняет "
         "last-writer-wins по свойствам."),
        ("Senior: explains why OT and full CRDTs are overkill with a central server, handles unacknowledged "
         "writes, and models move as a parent property with cycle rejection.",
         "Senior: объясняет, почему OT и полный CRDT избыточны при центральном сервере, обрабатывает "
         "неподтверждённые записи и моделирует перемещение как свойство родителя с отклонением циклов."),
        ("Staff: argues the trade of an algorithm problem for an infrastructure problem, designs "
         "process-per-document with failover and reconnect, and names where text needs a real CRDT.",
         "Staff: аргументирует обмен алгоритмической задачи на инфраструктурную, проектирует процесс на документ "
         "с переключением и переподключением и называет, где тексту нужен настоящий CRDT."),
    ],
    pitfalls=[
        ("Reaching for OT or a full CRDT without asking whether a central server is available.",
         "Хвататься за OT или полный CRDT, не спросив, есть ли центральный сервер."),
        ("Implementing move as delete plus recreate, which loses concurrent edits.",
         "Делать перемещение как удаление плюс создание заново: параллельные правки теряются."),
        ("Numbering siblings with integers, so one insert rewrites many rows.",
         "Нумеровать соседей целыми числами: одна вставка переписывает много записей."),
        ("Forgetting the client's unacknowledged writes, which makes values flicker.",
         "Забыть про неподтверждённые записи клиента: значения начинают мигать."),
    ],
    followups=[
        ("How would you let two people type in one text box at the same time?",
         "Как позволить двоим печатать в одном текстовом блоке одновременно?"),
        ("How would you detect a crashed document process and avoid two writers?",
         "Как заметить упавший процесс документа и не получить двух писателей?"),
    ],
    figures=[
        dict(svg=cell_table([("object id", "parent", "fill", "width"),
                             ("rect-7", "frame-2", "red", "100"),
                             ("icon-9", "frame-2", "blue", "24")],
                            [110, 110, 90, 90], hl={(1, 2), (1, 3)}),
             caption=("The document as Map<ObjectID, Map<Property, Value>>. Alice recolors rect-7 and Bob resizes it: "
                      "different cells (shaded), so both edits survive. If both recolor, the last to reach the server "
                      "wins.",
                      "Документ как Map<ObjectID, Map<Property, Value>>. Алиса перекрашивает rect-7, а Боб меняет его "
                      "размер: разные ячейки (серые), поэтому обе правки выживают. Если оба перекрашивают, побеждает "
                      "дошедшая до сервера последней."),
             after=3),
        dict(svg=sequence(["Client A", "Server", "Client B"],
                          [(0, 1, "1. set fill = red"), (2, 1, "2. set fill = blue"), (1, 0, "3. ack red", "dash"),
                           (1, 2, "4. relay red", "dash"), (1, 2, "5. ack blue", "dash"),
                           (1, 0, "6. relay blue", "dash")], cw=150),
             caption=("Both clients recolor at once. The server takes red first, then blue. Client B ignores message "
                      "4, because it has its own unacknowledged write. Everyone ends with blue and nothing flickers.",
                      "Оба клиента перекрашивают одновременно. Сервер принимает сначала красный, потом синий. Клиент B "
                      "игнорирует сообщение 4, потому что у него есть своя неподтверждённая запись. Все приходят к "
                      "синему, и ничего не мигает."),
             after="d1"),
        dict(svg=position_line(),
             caption=("Fractional positions: a layer dropped between B (0.25) and C (0.5) gets 0.375. No other "
                      "sibling is rewritten.",
                      "Дробные позиции: слой, брошенный между B (0,25) и C (0,5), получает 0,375. Никакие другие "
                      "соседи не переписываются."),
             after="d2"),
        dict(svg=arch({"a": (0, 0, "Editor A", "client"), "b": (0, 1, "Editor B", "client"),
                       "c": (0, 2, "Editor C", "client"), "p": (2, 1, "One server\nprocess per file", "worker"),
                       "d": (3, 1, "Saved file", "db")},
                      [("a", "p", "WebSocket", "both"), ("b", "p", "", "both"), ("c", "p", "", "both"), ("p", "d")],
                      cw=130),
             caption=("One server process owns one open document. Every editor of that file connects to it, so arrival "
                      "order at this process is the order of edits.",
                      "Один серверный процесс владеет одним открытым документом. Все редакторы этого файла "
                      "подключаются к нему, поэтому порядок прихода в этот процесс и есть порядок правок."),
             after="d3"),
    ],
)
