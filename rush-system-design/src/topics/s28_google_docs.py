"""Google Docs (source: 24-breakdowns/12-google-docs). Shape of s18_bitly.py."""
from figs import *
from sdfigs import *


def _ot():
    """Same text twice: without OT the delete hits the comma, with OT it hits the exclamation mark."""
    cw, ch, x0 = 30, 26, 4
    s = "Hello, world!"
    out = [text(x0, 8, 'Text after A inserted ", world" (7 chars). B still says DELETE(5).', 11, anchor="start", italic=True)]

    def row(y, label, hit, mark_txt):
        out.append(text(x0, y, label, 11, anchor="start", bold=True))
        for i, ch_ in enumerate(s):
            out.append(rect(x0 + i * cw, y + 8, cw, ch, "d" if i == hit else "w"))
            out.append(text(x0 + i * cw + cw / 2, y + 8 + ch / 2, ch_, 13, fill="#fff" if i == hit else "#000"))
            out.append(text(x0 + i * cw + cw / 2, y + 8 + ch + 9, i, 9.5, fill="#555"))
        out.append(text(x0 + hit * cw + cw / 2, y + 8 + ch + 24, mark_txt, 10.5, bold=True,
                        anchor="end" if hit > 8 else "middle"))

    row(26, "No transform:", 5, "deletes the comma (wrong)")
    row(100, "With OT: DELETE(5) becomes DELETE(12)", 12, "deletes the ! (right)")
    return svg(x0 + len(s) * cw + 4, 172, *out)


TOPIC = dict(
    level="Hard",
    group="Classic designs",
    topics=["Collaborative editing", "Operational transform", "WebSockets", "Consistent hashing", "Compaction"],
    title=("Design Google Docs", "Дизайн Google Docs"),
    statement=(
        "Design a browser-based text editor where several people edit the same document at the same time, like "
        "Google Docs. Everyone sees the others' changes within a fraction of a second, and sees where the other "
        "editors' cursors are.\n\n"
        "Keep the document simple: plain text. Millions of people are online at once, across billions of "
        "documents, but at most 100 people edit one document together.",
        "Спроектируйте текстовый редактор в браузере, где несколько человек одновременно правят один документ, "
        "как в Google Docs. Все видят изменения других за доли секунды и видят, где находятся курсоры других "
        "редакторов.\n\n"
        "Документ простой: обычный текст. Онлайн одновременно миллионы людей и миллиарды документов, но один "
        "документ правят вместе не более 100 человек.",
    ),
    examples="""\
Scale / Масштаб:
  1B documents x ~50 KB = ~50 TB / 1 млрд документов x ~50 КБ = ~50 ТБ
  5M people online at once, <= 100 editors per document / 5 млн людей онлайн, <= 100 редакторов на документ
  an edit reaches others in < 100 ms / правка доходит до других за < 100 мс
  all editors end with the same text (eventual consistency) / у всех редакторов в итоге один и тот же текст""",
    clarify=[
        ("What features? Create a document, edit together, see changes live, see other cursors. Rich formatting, "
         "permissions and version history are out of scope.",
         "Какие функции? Создать документ, править вместе, видеть изменения вживую, видеть чужие курсоры. "
         "Форматирование, права доступа и история версий вне рамок."),
        ("How many editors per document? At most 100. That is a gift: one document never needs huge write "
         "throughput. (Google Docs also limits editors, newcomers become read-only viewers.)",
         "Сколько редакторов на документ? Не больше 100. Это подарок: одному документу никогда не нужна огромная "
         "пропускная способность на запись. (У Google Docs тоже есть лимит: новые зрители только читают.)"),
        ("What consistency do we need? Eventual: while people type at once their screens may differ for a moment, "
         "but they must all converge to the same text.",
         "Какая нужна консистентность? Итоговая: пока люди печатают одновременно, экраны могут на миг "
         "различаться, но все должны сойтись к одному тексту."),
        ("What about durability? Documents must survive a server restart, so every acknowledged edit is stored.",
         "А долговечность? Документы должны пережить перезапуск сервера, поэтому каждая подтверждённая правка "
         "сохраняется."),
    ],
    requirements=dict(
        functional=[
            ("Create a new document.", "Создать новый документ."),
            ("Several users edit the same document at once.",
             "Несколько пользователей правят один документ одновременно."),
            ("Everyone sees the others' changes in real time.",
             "Каждый видит изменения других в реальном времени."),
            ("Everyone sees the cursor positions and presence of the other editors.",
             "Каждый видит положение курсоров и присутствие других редакторов."),
        ],
        nonfunctional=[
            ("Eventual consistency: everyone ends up with the same text.",
             "Итоговая консистентность: у всех получается один и тот же текст."),
            ("Updates reach other editors in under 100 ms.",
             "Правки доходят до других редакторов меньше чем за 100 мс."),
            ("Scale: millions of people online, billions of documents, at most 100 editors per document.",
             "Масштаб: миллионы людей онлайн, миллиарды документов, не более 100 редакторов на документ."),
            ("Durability: documents survive server restarts.",
             "Долговечность: документы переживают перезапуск серверов."),
        ],
        estimates=[
            ("Storage: 1B documents x 50 KB = 50 TB. Big, but easy to spread across machines.",
             "Хранилище: 1 млрд документов x 50 КБ = 50 ТБ. Много, но легко распределить по машинам."),
            ("Connections: 5M people online, one server holds about 50K WebSockets (each is a long-lived "
             "two-way connection), so we need about 5M / 50K = 100 servers.",
             "Соединения: 5 млн людей онлайн, один сервер держит около 50 тыс. WebSocket (долгоживущее "
             "двустороннее соединение), значит нужно около 5 млн / 50 тыс. = 100 серверов."),
            ("Edits: if 10% of the 5M type at 2 operations per second, that is 500K x 2 = 1M operations per "
             "second, about 10K per server. One document has at most 100 x 2 = 200 per second, trivial for one "
             "server.",
             "Правки: если 10% из 5 млн печатают по 2 операции в секунду, это 500 тыс. x 2 = 1 млн операций в "
             "секунду, около 10 тыс. на сервер. У одного документа не больше 100 x 2 = 200 в секунду, это "
             "ничтожно для одного сервера."),
            ("Operation log: 1M ops/s x 50 bytes = 50 MB/s, about 4 TB per day. A document with 1M old "
             "operations is 50 MB to replay for each newcomer, so the log must be compacted.",
             "Журнал операций: 1 млн оп/с x 50 байт = 50 МБ/с, около 4 ТБ в сутки. Документ с 1 млн старых "
             "операций - это 50 МБ для проигрывания каждому новому участнику, поэтому журнал нужно сжимать."),
        ],
    ),
    api=dict(
        text=("A normal REST call creates a document. Editing needs messages in both directions, so the editor "
              "opens a WebSocket for the document and sends and receives small messages.",
              "Обычный REST-запрос создаёт документ. Для правки нужны сообщения в обе стороны, поэтому редактор "
              "открывает для документа WebSocket и обменивается маленькими сообщениями."),
        code="""\
POST /docs   { "title": "..." }  ->  { "docId": "..." }

WS /docs/{docId}
  SEND { "type": "insert", "pos": 5, "text": ", world", "baseVersion": 12 }
  SEND { "type": "delete", "pos": 5, "len": 1, "baseVersion": 12 }
  SEND { "type": "updateCursor", "pos": 5 }
  RECV { "type": "update", ... }    // someone else's operation (already transformed)""",
    ),
    data_model=dict(
        text=("Metadata is small and relational. Operations are an append-only log, written very fast and read in "
              "order, so a wide-column store such as Cassandra fits. Cursors live only in the server's memory.",
              "Метаданные небольшие и реляционные. Операции - журнал, в который только добавляют; пишется очень "
              "быстро, читается по порядку, поэтому подходит wide-column хранилище вроде Cassandra. Курсоры живут "
              "только в памяти сервера."),
        code="""\
documents(Postgres)   doc_id PK | title | owner | version_id
operations(Cassandra) PARTITION KEY doc_id, version_id | CLUSTER KEY seq
                      -> op_type | position | text | author | ts
cursors               in memory only: doc_id -> { user -> position }""",
    ),
    solutions=[
        dict(name=("Weak: send the whole document on every change", "Слабо: слать весь документ при каждом изменении"),
             text=("Each time a user types, their browser sends the whole text to a server, which saves it in blob "
                   "storage (such as S3). The server tells everyone to reload.\n\n"
                   "Take a document \"Hello!\". User A makes \"Hello, world!\", user B deletes the \"!\" and "
                   "makes \"Hello\". Both send at the same moment. Whoever arrives last wins and the other edit is "
                   "lost.",
                   "Каждый раз, когда пользователь печатает, браузер шлёт на сервер весь текст, а сервер "
                   "сохраняет его в blob-хранилище (например, S3). Всем сообщается перезагрузить документ.\n\n"
                   "Возьмём документ \"Hello!\". Пользователь A делает \"Hello, world!\", пользователь B удаляет "
                   "\"!\" и получает \"Hello\". Оба отправляют одновременно. Побеждает тот, кто пришёл "
                   "последним, а чужая правка теряется."),
             points=[
                 ("Edits are lost whenever two people type at once, and we move hundreds of KB per keystroke.",
                  "Правки теряются, когда двое печатают одновременно, и мы гоняем сотни КБ на каждое нажатие "
                  "клавиши."),
             ]),
        dict(name=("Good: send operations, transform them on one server (OT)",
                   "Хорошо: слать операции и преобразовывать их на одном сервере (OT)"),
             text=("Send small operations instead of the whole text: `INSERT(pos, text)` and `DELETE(pos)`. This "
                   "alone is not enough: an operation depends on the text it was made for. B's `DELETE(5)` meant "
                   "\"delete the `!`\" in the text B saw. If A's insert lands first, index 5 is now the comma.\n\n"
                   "Operational Transformation (OT) fixes this. All operations of a document go to one server. "
                   "The server puts them in one order, and rewrites each operation to account for the operations "
                   "that came before it. B's `DELETE(5)` becomes `DELETE(12)`.\n\n"
                   "The server appends the operation to the log (Cassandra) and only then confirms it, so it is "
                   "durable. Then it sends the operation to all editors connected to it over WebSockets. Cursor "
                   "positions are kept in memory and sent over the same sockets.",
                   "Шлём маленькие операции вместо всего текста: `INSERT(pos, text)` и `DELETE(pos)`. Одного "
                   "этого мало: операция зависит от текста, для которого её сделали. `DELETE(5)` у B означало "
                   "\"удали `!`\" в тексте, который видел B. Если вставка A пришла первой, индекс 5 - это уже "
                   "запятая.\n\n"
                   "Operational Transformation (OT) решает это. Все операции документа идут на один сервер. "
                   "Сервер выстраивает их в один порядок и переписывает каждую операцию с учётом тех, что были "
                   "до неё. `DELETE(5)` у B превращается в `DELETE(12)`.\n\n"
                   "Сервер добавляет операцию в журнал (Cassandra) и только потом подтверждает её, поэтому "
                   "она долговечна. Затем отправляет операцию всем подключённым к нему редакторам по "
                   "WebSocket. Положения курсоров хранятся в памяти и передаются по тем же сокетам."),
             points=[
                 ("Edits are small, nothing is lost, everyone converges.",
                  "Правки маленькие, ничего не теряется, все сходятся к одному тексту."),
                 ("Problem: one server for everything. It does not scale beyond thousands of users and is a "
                  "single point of failure.",
                  "Проблема: один сервер на всё. Он не масштабируется дальше тысяч пользователей и является "
                  "единой точкой отказа."),
             ]),
        dict(name=("Strong: many document servers on a hash ring, plus compaction",
                   "Сильно: много серверов документов на хеш-кольце и сжатие журнала"),
             text=("Run about 100 Document Servers. Each document must always be handled by one server (OT needs "
                   "one order), and all its editors must connect to that server. We use a consistent hash ring: "
                   "the hash of the `docId` says which server owns it. ZooKeeper (a small coordination service) "
                   "stores the ring.\n\n"
                   "A client connects to any server over HTTP. If that server does not own the document, it "
                   "redirects the client to the right one. Then the connection is upgraded to a WebSocket. A "
                   "Compaction process shrinks old operations into snapshots so the log stays small.",
                   "Запускаем около 100 серверов документов. Каждый документ всегда обслуживает один сервер (OT "
                   "нужен один порядок), и все его редакторы должны подключаться к этому серверу. Используем "
                   "кольцо консистентного хеширования: хеш от `docId` говорит, какой сервер им владеет. "
                   "ZooKeeper (небольшой сервис координации) хранит кольцо.\n\n"
                   "Клиент подключается по HTTP к любому серверу. Если тот не владеет документом, он "
                   "перенаправляет клиента на нужный. Затем соединение апгрейдится до WebSocket. Процесс "
                   "сжатия сворачивает старые операции в снимки, чтобы журнал оставался небольшим."),
             points=[
                 ("Servers need no coordination for one document, and adding a server moves only a small share "
                  "of documents.",
                  "Серверам не нужна координация внутри одного документа, а добавление сервера переносит лишь "
                  "небольшую долю документов."),
                 ("Trade-off: moving documents between servers means moving state (open connections, loaded "
                  "operations) and requires client reconnection logic.",
                  "Компромисс: перенос документов между серверами - это перенос состояния (открытые соединения, "
                  "загруженные операции), и клиентам нужна логика переподключения."),
             ]),
    ],
    deep_dives=[
        dict(title=("Why do edits conflict, and what are OT and CRDT?",
                    "Почему правки конфликтуют и что такое OT и CRDT?"),
             text=("An operation is always relative to a text version. When two operations are made from the same "
                   "version, applying them in a different order can give a different result. We need a rule that "
                   "makes everyone end with the same text. There are two families.\n\n"
                   "OT (Operational Transformation): a central server decides the order and rewrites later "
                   "operations to fit earlier ones, as in the figure. Clients do the same rewrite for operations "
                   "they receive while their own change is still on the way. It uses little memory and works "
                   "well for text, but it needs a central server and is tricky to get right. Google Docs uses "
                   "OT.\n\n"
                   "CRDT (Conflict-free Replicated Data Type): make every operation order-independent. Each "
                   "character gets a unique position id that never changes, for example a number between 4 and "
                   "5 such as 4.3. A deleted character stays as a hidden tombstone. Any order of arrival gives "
                   "the same result and no central server is needed, even offline. The price: memory only "
                   "grows, and conflicts at the same spot can look odd (\"t,here\").\n\n"
                   "We pick OT: at most 100 editors per document makes a central server per document easy.",
                   "Операция всегда относится к версии текста. Если две операции сделаны из одной версии, их "
                   "применение в разном порядке может дать разный результат. Нужно правило, чтобы все пришли к "
                   "одному тексту. Есть два семейства.\n\n"
                   "OT (Operational Transformation): центральный сервер решает порядок и переписывает более "
                   "поздние операции под более ранние, как на рисунке. Клиенты делают такое же переписывание для "
                   "операций, которые получают, пока их собственная правка ещё в пути. Памяти нужно мало, для "
                   "текста работает хорошо, но нужен центральный сервер, и реализовать это сложно. Google Docs "
                   "использует OT.\n\n"
                   "CRDT (Conflict-free Replicated Data Type): делаем каждую операцию независимой от порядка. "
                   "У каждого символа уникальный id позиции, который никогда не меняется, например число между "
                   "4 и 5 вроде 4.3. Удалённый символ остаётся скрытым как tombstone (надгробие). Любой порядок "
                   "прихода даёт один результат, центральный сервер не нужен, даже офлайн. Цена: память только "
                   "растёт, а конфликты в одном месте могут выглядеть странно (\"t,here\").\n\n"
                   "Выбираем OT: не более 100 редакторов на документ делает центральный сервер на документ "
                   "простым."),
             points=[
                 ("Use CRDT (for example the Yjs library) if you need peer-to-peer or offline editing.",
                  "Берите CRDT (например, библиотеку Yjs), если нужна правка peer-to-peer или офлайн."),
             ]),
        dict(title=("How do we scale to millions of WebSockets?",
                    "Как масштабироваться до миллионов WebSocket?"),
             text=("One server cannot hold 5M connections, and OT needs all editors of a document on the same "
                   "server. So the question is: how does a client find the server that owns its document?\n\n"
                   "Consistent hashing: place servers on a ring and send each `docId` to the server whose "
                   "range contains its hash. When we add or remove a server, only a small part of documents "
                   "moves. Servers watch ZooKeeper for ring changes. The client opens HTTP to any server, gets "
                   "redirected to the owner, upgrades to WebSocket, and the owner loads the document's "
                   "operations.\n\n"
                   "Why handle WebSockets at the edge, in the Document Server? Connections are stateful and "
                   "awkward. Terminating them early keeps the other services stateless.\n\n"
                   "Things to say aloud: during ring changes the old and new ring both matter, a failed server's "
                   "documents must move fast, clients must reconnect with retry, and we must watch for hot "
                   "servers.",
                   "Один сервер не вытянет 5 млн соединений, а OT требует, чтобы все редакторы документа были "
                   "на одном сервере. Значит, вопрос такой: как клиент находит сервер, которому принадлежит его "
                   "документ?\n\n"
                   "Консистентное хеширование: размещаем серверы на кольце и отправляем каждый `docId` на "
                   "сервер, в диапазон которого попадает его хеш. При добавлении или удалении сервера "
                   "переносится лишь небольшая часть документов. Серверы следят за изменениями кольца в "
                   "ZooKeeper. Клиент открывает HTTP к любому серверу, его перенаправляют к владельцу, он "
                   "апгрейдится до WebSocket, а владелец загружает операции документа.\n\n"
                   "Зачем обрабатывать WebSocket на краю, в сервере документов? Соединения хранят состояние и "
                   "неудобны. Если закончить их рано, остальные сервисы остаются без состояния.\n\n"
                   "Что сказать вслух: при изменении кольца важны и старое, и новое кольцо, документы упавшего "
                   "сервера нужно быстро перенести, клиентам нужны переподключения с повторами, а за "
                   "перегруженными серверами нужно следить."),
             points=[
                 ("Client reconnect logic is part of the design, not an afterthought.",
                  "Логика переподключения клиента - часть дизайна, а не запоздалая мысль."),
             ]),
        dict(title=("How do we keep the operation log small?",
                    "Как не дать журналу операций разрастись?"),
             text=("50 TB of documents is fine, but the log of operations is the problem: a document with 1M "
                   "operations must be fully replayed for each new editor, and an active document lives in "
                   "memory. We compact: collapse many operations into one snapshot operation (often a single "
                   "big insert).\n\n"
                   "The risk is changing operations under a live document. We solve it with a version pointer: "
                   "the documents table has `version_id`, and operations are stored per `(doc_id, version_id)`. "
                   "To compact, write the snapshot under a new version, then flip `version_id` from old to new "
                   "through the Document Server, so no race is possible.\n\n"
                   "Who compacts? A separate Compaction service works, but it needs careful coordination and "
                   "throttling. Simpler: the Document Server compacts when the last editor leaves, because it "
                   "owns the document alone then. Run the work in a low-priority process so the tail latency of "
                   "live edits does not suffer.",
                   "50 ТБ документов - нормально, проблема в журнале операций: документ с 1 млн операций нужно "
                   "целиком проиграть для каждого нового редактора, а активный документ живёт в памяти. Мы "
                   "сжимаем: сворачиваем много операций в одну операцию-снимок (часто это одна большая "
                   "вставка).\n\n"
                   "Риск в том, чтобы не менять операции под живым документом. Решаем указателем версии: в "
                   "таблице документов есть `version_id`, а операции хранятся по `(doc_id, version_id)`. Для "
                   "сжатия записываем снимок под новой версией, затем переключаем `version_id` со старой на "
                   "новую через сервер документов, так что гонки невозможны.\n\n"
                   "Кто сжимает? Отдельный сервис сжатия подойдёт, но нужна аккуратная координация и "
                   "ограничение нагрузки. Проще: сервер документов сжимает, когда ушёл последний редактор, ведь "
                   "тогда документом владеет только он. Запускайте работу в процессе с низким приоритетом, "
                   "чтобы не ухудшать хвост задержек живых правок."),
             points=[
                 ("If versioning (history) is needed later, keep some old snapshots instead of deleting them.",
                  "Если позже понадобится история версий, храните часть старых снимков вместо удаления."),
             ]),
        dict(title=("How do we show cursors and who is online?",
                    "Как показывать курсоры и кто сейчас онлайн?"),
             text=("Cursor positions are temporary: we only care where someone is now, not an hour ago. So we do "
                   "not store them in the document or the database. Each client sends `updateCursor`; the "
                   "Document Server keeps it in memory and broadcasts it to the others on the same WebSocket. "
                   "A new editor receives the current cursors from memory. If the server dies, cursors simply "
                   "reappear as users reconnect.",
                   "Положения курсоров временные: важно, где человек сейчас, а не час назад. Поэтому мы не "
                   "храним их ни в документе, ни в базе. Клиент шлёт `updateCursor`, сервер документов хранит "
                   "его в памяти и рассылает остальным по тому же WebSocket. Новый редактор получает текущие "
                   "курсоры из памяти. Если сервер упал, курсоры просто появятся снова, когда пользователи "
                   "переподключатся."),
             points=[]),
    ],
    hints=[
        ("Two people edit \"Hello!\" at once: A inserts, B deletes. What goes wrong if you send the whole text "
         "each time?",
         "Двое одновременно правят \"Hello!\": A вставляет, B удаляет. Что пойдёт не так, если каждый раз "
         "слать весь текст?"),
        ("B's `DELETE(5)` arrives after A's insert of 7 characters. Which character is now at index 5? How "
         "would you fix the operation?",
         "`DELETE(5)` от B приходит после вставки A из 7 символов. Какой символ теперь на индексе 5? Как "
         "исправить операцию?"),
        ("All editors of one document must use one server. How does a client find it, and what happens when you "
         "add a server?",
         "Все редакторы одного документа должны использовать один сервер. Как клиент его находит и что "
         "происходит при добавлении сервера?"),
        ("A document has 1M old operations. What does a new editor have to download, and how can you shrink it "
         "safely?",
         "В документе 1 млн старых операций. Что должен скачать новый редактор и как безопасно это сократить?"),
    ],
    rubric=[
        ("Junior: REST for create, WebSocket for edits, and sees that sending the whole text loses edits.",
         "Начинающий: REST для создания, WebSocket для правок, видит, что отправка всего текста теряет правки."),
        ("Mid-level: sends operations and explains with an example why positions shift; stores operations in an "
         "append-only log.",
         "Middle: шлёт операции и на примере объясняет, почему позиции сдвигаются; хранит операции в журнале, в "
         "который только добавляют."),
        ("Senior: chooses OT or CRDT with reasons, and scales with a consistent hash ring and redirects.",
         "Senior: выбирает OT или CRDT с обоснованием и масштабируется через кольцо консистентного хеширования "
         "и перенаправления."),
        ("Staff: designs compaction with a version flip, thinks about rebalancing, reconnects and tail "
         "latency, and sizes it from numbers.",
         "Staff: проектирует сжатие с переключением версии, думает о перебалансировке, переподключениях и "
         "хвосте задержек, оценивает всё от цифр."),
    ],
    pitfalls=[
        ("Sending whole snapshots and trusting the last writer: edits are lost.",
         "Слать снимки целиком и верить последнему писателю: правки теряются."),
        ("Using positions without transforming them: a delete hits the wrong character.",
         "Использовать позиции без преобразования: удаление попадает не в тот символ."),
        ("Letting two servers handle one document: there is no single order of operations.",
         "Позволить двум серверам обрабатывать один документ: нет единого порядка операций."),
        ("Storing cursors in the database, or never compacting the operation log.",
         "Хранить курсоры в базе или никогда не сжимать журнал операций."),
    ],
    followups=[
        ("How would you add a read-only mode that millions of people can use?",
         "Как добавить режим только для чтения, которым могут пользоваться миллионы людей?"),
        ("How would you support version history (restore an old version)?",
         "Как поддержать историю версий (восстановление старой версии)?"),
        ("What would change to support offline editing?",
         "Что изменится ради правки офлайн?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.5, "Editors\n(browser)", "client"), "s": (1.4, 0.5, "Document\nserver"),
                       "o": (2.8, 0, "Ops log", "db"), "m": (2.8, 1.2, "Metadata", "db")},
                      [("c", "s", "WebSocket", "both"), ("s", "o", "append op", "both"), ("s", "m", "", "dash both")],
                      cw=150, bw=100, rh=82),
             caption=("One Document server orders and transforms operations, saves them, and pushes them to all "
                      "connected editors.",
                      "Один сервер документов упорядочивает и преобразует операции, сохраняет их и рассылает всем "
                      "подключённым редакторам."),
             after=2),
        dict(svg=arch({"c": (0, 0, "Editors", "client"), "lb": (1, 0, "Any server", "lb"),
                       "z": (2, 0, "ZooKeeper\n(hash ring)", "cache"), "d": (1, 1.5, "Document\nservers", "worker"),
                       "o": (2, 1.5, "Ops log", "db")},
                      [("c", "lb", "HTTP, then\nredirect", "both"), ("lb", "z", "owner?", "both"),
                       ("c", "d", "WebSocket", "both"), ("d", "o", "ops", "both")],
                      cw=175, bw=96),
             caption=("Strong design: the hash ring (kept in ZooKeeper) tells which Document server owns a "
                      "document; the client is redirected there.",
                      "Сильный вариант: хеш-кольцо (хранится в ZooKeeper) подсказывает, какой сервер документов "
                      "владеет документом; клиента перенаправляют туда."),
             after=3),
        dict(svg=_ot(),
             caption=("Same operation, two outcomes: without OT the delete removes the comma, with OT the index "
                      "shifts by 7 and the `!` is deleted.",
                      "Одна и та же операция, два итога: без OT удаляется запятая, с OT индекс сдвигается на 7 и "
                      "удаляется `!`."),
             after="d1"),
        dict(svg=sequence(["Client", "Any server", "Owner server", "Operations DB"],
                          [(0, 1, "GET /docs/42"), (1, 0, "redirect to owner", "dash"),
                           (0, 2, "open WebSocket"), (2, 3, "load ops of doc 42"),
                           (3, 2, "ops (or snapshot)", "dash"), (2, 0, "document + cursors", "dash"),
                           (0, 2, "insert(5, \"x\")"), (2, 3, "append, then confirm"), (2, 0, "ack + broadcast", "dash")],
                          cw=140),
             caption=("Joining and editing: redirect to the owner, load the log, then every operation is saved "
                      "before it is confirmed.",
                      "Подключение и правка: перенаправление к владельцу, загрузка журнала, затем каждая "
                      "операция сохраняется до подтверждения."),
             after="d2"),
        dict(svg=arch({"a": (0, 0, "Ops v7\n1.2M operations"), "b": (1.4, 0, "Compaction\n(low priority)", "worker"),
                       "c": (2.8, 0, "Ops v8\n1 snapshot op"), "m": (1.4, 1.3, "documents.version_id\n7 -> 8")},
                      [("a", "b", "read"), ("b", "c", "write"), ("b", "m", "flip via\nDocument server", "dash")],
                      cw=150, bw=120, rh=80),
             caption=("Compaction: write the snapshot under a new version, then flip the version pointer. Live "
                      "readers never see half-written data.",
                      "Сжатие: записываем снимок под новой версией, затем переключаем указатель версии. Живые "
                      "читатели не видят наполовину записанных данных."),
             after="d3"),
    ],
)
