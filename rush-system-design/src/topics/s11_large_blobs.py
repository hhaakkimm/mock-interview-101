"""System-design rush 11: Handling Large Blobs (Patterns). Source: devplus 23-patterns/02-large-blobs."""
from figs import *
from sdfigs import *


def parts_fig():
    """100 parts drawn as 20 blocks of 5 parts. 12 blocks (60 parts) are uploaded."""
    cw, x0 = 26, 4
    out = []
    for i in range(20):
        done = i < 12
        out.append(rect(x0 + i * cw, 30, cw, 30, "g" if done else "w"))
    out.append(text(x0 + 6 * cw, 14, "parts 1-60 are already stored (12 blocks x 5 parts)", 11.5, bold=True))
    out.append(line(x0 + 12 * cw + 2, 80, x0 + 12 * cw + 2, 64, arrow=True))
    out.append(text(x0 + 12 * cw + 8, 90, "connection drops here: resume at part 61, re-send only 40 parts (2 GB)", 11.5,
                    anchor="start"))
    out.append(text(x0, 112, "5 GB file = 100 parts of 50 MB. Each block above stands for 5 parts.", 11, anchor="start",
                    italic=True, fill="#444"))
    return svg(x0 + 20 * cw + 4, 124, *out)


TOPIC = dict(
    level="Medium",
    group="Patterns",
    topics=["Blob storage", "Presigned URLs", "Multipart upload", "CDN", "Eventual consistency"],
    title=("Handling Large Blobs", "Работа с большими файлами"),
    statement=(
        "ClipShare lets people upload videos of up to 5 GB from phones and laptops, and watch them all over the "
        "world. About 500,000 videos are uploaded per day, 500 MB on average. Today the app servers receive every "
        "upload and forward it to blob storage (object storage such as S3). The servers are overloaded, uploads "
        "fail halfway, and users on bad mobile networks have to start again from zero.\n\n"
        "Redesign how big files get into and out of the system. Explain who moves the bytes, how an interrupted "
        "upload continues, and how the database and the storage stay in agreement.",
        "ClipShare позволяет загружать видео до 5 ГБ с телефонов и ноутбуков и смотреть их по всему миру. В день "
        "загружают около 500 000 видео, в среднем по 500 МБ. Сейчас серверы приложения принимают каждую загрузку и "
        "пересылают её в blob-хранилище (объектное хранилище вроде S3). Серверы перегружены, загрузки обрываются "
        "на полпути, а пользователям с плохой мобильной сетью приходится начинать с нуля.\n\n"
        "Перепроектируйте путь больших файлов в систему и из неё. Объясните, кто переносит байты, как "
        "продолжается прерванная загрузка и как база данных и хранилище остаются согласованными.",
    ),
    examples="""\
Scale / Масштаб:
  500,000 uploads/day x 500 MB = 250 TB/day / 500 000 загрузок/день x 500 МБ = 250 ТБ/день
  max file 5 GB; a 100 Mbps phone needs ~7 minutes / макс. файл 5 ГБ; телефону на 100 Мбит/с нужно ~7 минут
  viewers all over the world / зрители по всему миру""",
    clarify=[
        ("What files and how big? Mostly videos up to 5 GB. Small files (avatars, JSON) also exist and can use the "
         "normal API.",
         "Какие файлы и какого размера? В основном видео до 5 ГБ. Есть и мелкие файлы (аватары, JSON), они "
         "могут идти через обычный API."),
        ("Must files be checked before anyone can watch them? Yes: virus scan and format check. A delay of a few "
         "minutes is fine.",
         "Нужно ли проверять файлы до просмотра? Да: антивирус и проверка формата. Задержка в несколько минут "
         "допустима."),
        ("Do we need resume and a progress bar? Yes. Mobile connections drop all the time.",
         "Нужны ли докачка и индикатор прогресса? Да. Мобильная связь постоянно рвётся."),
        ("Who may download? The owner and anyone with a link. Links should expire.",
         "Кто может скачивать? Владелец и любой, у кого есть ссылка. Ссылки должны истекать."),
    ],
    requirements=dict(
        functional=[
            ("Upload a large file with resume and progress.", "Загрузить большой файл с докачкой и прогрессом."),
            ("Download or stream a file quickly from anywhere.",
             "Скачать или смотреть файл быстро из любой точки мира."),
            ("Keep metadata (owner, name, status) in a database and share files by link.",
             "Хранить метаданные (владелец, имя, статус) в базе и делиться файлами по ссылке."),
        ],
        nonfunctional=[
            ("Application servers never carry file bytes.",
             "Серверы приложения никогда не пропускают байты файлов."),
            ("An interrupted upload resumes without starting over.",
             "Прерванная загрузка продолжается, а не начинается заново."),
            ("A file is not visible before the checks pass, and its status in the database is always correct.",
             "Файл не виден, пока не прошли проверки, а его статус в базе всегда верен."),
        ],
        estimates=[
            ("Bytes through servers today: 500,000 x 500 MB = 250 TB per day = about 2.9 GB/s = about 23 Gbps on "
             "average, and about 70 Gbps at 3x peak. One server network card does 25 Gbps, so we need 3+ servers "
             "only to copy bytes, and downloads are on top of that.",
             "Байты через серверы сегодня: 500 000 x 500 МБ = 250 ТБ в день = около 2,9 ГБ/с = около 23 Гбит/с в "
             "среднем и около 70 Гбит/с в пике (x3). Одна сетевая карта сервера даёт 25 Гбит/с, значит, нужно 3+ "
             "серверов только на копирование байтов, а ещё есть скачивание."),
            ("One big upload: 5 GB is 40,000 Mbit. At 100 Mbps that is 400 seconds, about 7 minutes. A failure at "
             "99% wastes all of it.",
             "Одна большая загрузка: 5 ГБ - это 40 000 Мбит. При 100 Мбит/с это 400 секунд, около 7 минут. Сбой на "
             "99% выбрасывает всё."),
            ("Parts: with 50 MB parts, 5 GB is 100 parts. If 60 are stored when the connection drops, we re-send 40 "
             "parts (2 GB), not 100.",
             "Части: при частях по 50 МБ файл в 5 ГБ - это 100 частей. Если к обрыву сохранено 60, мы досылаем 40 "
             "частей (2 ГБ), а не 100."),
            ("Metadata: 500,000 rows x 1 KB = 500 MB per day. Small. The database holds only metadata, never the "
             "files.",
             "Метаданные: 500 000 строк x 1 КБ = 500 МБ в день. Мало. База хранит только метаданные, никогда "
             "сами файлы."),
        ],
    ),
    api=dict(
        text=("The app server only hands out permission and records state. The bytes go straight to storage.",
              "Сервер приложения только выдаёт разрешения и записывает состояние. Байты идут прямо в хранилище."),
        code="""\
POST /files   { "name": "trip.mp4", "size": 5000000000, "type": "video/mp4" }
  -> { "file_id": "f_91", "part_urls": ["https://storage/...?sig=...", ... 100 URLs] }

PUT <part_url>            (client -> storage, one per part; storage returns a checksum)

POST /files/{id}/complete { "parts": [ {"n": 1, "checksum": "..."}, ... ] }
  -> 202 Accepted         (status becomes "processing", then "available")

GET  /files/{id}          -> { "status": "available", "url": "https://cdn/...?sig=...&exp=..." }""",
    ),
    data_model=dict(
        text=("Metadata lives in the database. The storage key is chosen by the server, never by the client, and "
              "the row exists before the file does.",
              "Метаданные лежат в базе. Ключ в хранилище выбирает сервер, а не клиент, и строка существует раньше, "
              "чем файл."),
        code="""\
files
  id            PRIMARY KEY
  user_id
  name, size_bytes, content_type
  storage_key   -- uploads/{user_id}/{uuid}, made by the server
  upload_id     -- id of the multipart session
  status        'pending' | 'uploading' | 'processing' | 'available' | 'failed'
  created_at, updated_at""",
    ),
    solutions=[
        dict(name=("Weak: the app servers carry the bytes", "Слабо: серверы приложения несут байты"),
             text=("The client sends the whole file to an app server, and the server forwards it to blob storage. "
                   "To download, storage sends the file to the server, and the server sends it to the client.\n\n"
                   "It works for small files. For big ones the server is a dumb pipe: it adds latency and cost and "
                   "gives nothing back.",
                   "Клиент отправляет весь файл на сервер приложения, а сервер пересылает его в blob-хранилище. "
                   "Для скачивания хранилище отдаёт файл серверу, а сервер - клиенту.\n\n"
                   "Для мелких файлов это работает. Для больших сервер - глупая труба: он добавляет задержку и "
                   "стоимость и ничего не даёт взамен."),
             points=[
                 ("About 23 Gbps of average upload traffic goes through servers that have 25 Gbps cards. We "
                  "need a fleet just to copy bytes.",
                  "Около 23 Гбит/с среднего трафика загрузки идёт через серверы с картами на 25 Гбит/с. Нужен "
                  "целый парк просто для копирования байтов."),
                 ("Each upload keeps a server connection busy for 7 minutes, so slow phones eat server capacity.",
                  "Каждая загрузка держит соединение сервера занятым 7 минут, поэтому медленные телефоны "
                  "съедают ресурсы серверов."),
                 ("A failure at 99% means starting over, and there is no progress bar.",
                  "Сбой на 99% означает начать заново, а индикатора прогресса нет."),
             ]),
        dict(name=("Good: presigned URLs, direct to storage and CDN", "Хорошо: presigned URL, напрямую в хранилище и CDN"),
             text=("The app server stops carrying bytes and only checks permissions. It validates the user and "
                   "quota, then creates a presigned URL: a temporary link that allows one upload to one location "
                   "for a short time (15 minutes to 1 hour). The client sends the file straight to storage with an "
                   "HTTP PUT.\n\n"
                   "Creating the URL is a local calculation: the server signs the request details with its secret "
                   "key. Storage repeats the calculation and accepts the upload only if the signature matches and "
                   "the link has not expired. Downloads work the same way: a signed link to the CDN (a network of "
                   "servers near users) that caches the file.",
                   "Сервер приложения перестаёт носить байты и только проверяет права. Он проверяет пользователя и "
                   "квоту, затем создаёт presigned URL: временную ссылку, которая разрешает одну загрузку в одно "
                   "место на короткое время (от 15 минут до 1 часа). Клиент отправляет файл прямо в хранилище "
                   "через HTTP PUT.\n\n"
                   "Создание ссылки - локальное вычисление: сервер подписывает данные запроса своим секретным "
                   "ключом. Хранилище повторяет вычисление и принимает загрузку, только если подпись совпала и "
                   "срок не истёк. Скачивание устроено так же: подписанная ссылка на CDN (сеть серверов рядом с "
                   "пользователями), который кэширует файл."),
             points=[
                 ("Anyone with the URL can use it, so bake limits into the signature: `content-length-range` and "
                  "`content-type`. A URL made for a 5 MB image rejects a 500 MB video.",
                  "Ссылкой может воспользоваться любой, у кого она есть, поэтому зашивайте ограничения в подпись: "
                  "`content-length-range` и `content-type`. Ссылка на картинку в 5 МБ отвергнет видео в 500 МБ."),
                 ("A single PUT of 5 GB still fails at 99% and gives no progress.",
                  "Один PUT на 5 ГБ всё равно упадёт на 99% и не даёт прогресса."),
                 ("Now the database and the storage are two systems that update at different times.",
                  "Теперь база и хранилище - две системы, которые обновляются в разное время."),
             ]),
        dict(name=("Strong: resumable parts, events, reconciliation and quarantine",
                   "Сильно: докачиваемые части, события, сверка и карантин"),
             text=("Upload in parts (multipart upload): the client gets one presigned URL per part, sends parts "
                   "(also in parallel), and keeps the checksum of each. After a drop it asks storage which parts "
                   "exist and continues from the first missing one. When all parts are in, it calls \"complete\" "
                   "and the storage assembles one object.\n\n"
                   "The server creates the database row `pending` before the upload. Storage then sends an event "
                   "when the file appears, and a worker sets the status. A periodic job re-checks rows stuck in "
                   "`pending`. New files go to a quarantine bucket first, get scanned, and only then move to the "
                   "public bucket and become `available`.",
                   "Загружаем по частям (multipart upload): клиент получает по одному presigned URL на часть, "
                   "отправляет части (в том числе параллельно) и хранит контрольную сумму каждой. После обрыва он "
                   "спрашивает у хранилища, какие части уже есть, и продолжает с первой недостающей. Когда все "
                   "части загружены, он вызывает \"complete\", и хранилище собирает один объект.\n\n"
                   "Перед загрузкой сервер создаёт в базе строку `pending`. Когда файл появляется, хранилище "
                   "присылает событие, и воркер ставит статус. Периодическая задача перепроверяет строки, "
                   "застрявшие в `pending`. Новые файлы сначала попадают в карантинный бакет, проходят проверку и "
                   "только потом переезжают в публичный бакет и становятся `available`."),
             points=[
                 ("Each of the three ideas fixes one gap: parts fix resuming, events and reconciliation fix status "
                  "drift, quarantine fixes abuse.",
                  "Каждая из трёх идей закрывает одну дыру: части - докачку, события и сверка - расхождение "
                  "статусов, карантин - злоупотребления."),
                 ("Clouds use different names for the same ideas: presigned URLs (AWS), signed URLs (Google), SAS "
                  "tokens (Azure).",
                  "Облака по-разному называют одни и те же идеи: presigned URL (AWS), signed URL (Google), SAS-токены "
                  "(Azure)."),
             ]),
    ],
    deep_dives=[
        dict(title=("What if the upload fails at 99%? Resumable multipart uploads",
                    "Что если загрузка оборвалась на 99%? Докачиваемая multipart-загрузка"),
             text=("A 5 GB upload at 100 Mbps takes about 7 minutes, and a phone connection can drop at any moment. "
                   "All big clouds solve it with chunked uploads. In AWS S3 each part (at least 5 MB) gets its own "
                   "presigned URL. Google Cloud Storage and Azure give one session URL and you send chunks with "
                   "range headers.\n\n"
                   "The client tracks the checksum that storage returns for each part. After a drop, it asks "
                   "storage which parts are there (`ListParts` in S3) and resumes from the first missing one. "
                   "Progress is simple: parts done divided by parts total. At the end the client calls the "
                   "completion endpoint with the part numbers and checksums, and storage assembles one object. "
                   "Until that call succeeds there is no accessible file, only stored parts.\n\n"
                   "Unfinished uploads cost money, because stored parts are billed. Set a lifecycle rule that "
                   "deletes incomplete uploads after 24-48 hours. Keep the upload id on the client (even in local "
                   "storage), so the upload can continue after the app restarts.",
                   "Загрузка 5 ГБ при 100 Мбит/с занимает около 7 минут, а мобильная связь может оборваться в "
                   "любой момент. Все крупные облака решают это загрузкой кусками. В AWS S3 каждая часть (не "
                   "меньше 5 МБ) получает свой presigned URL. Google Cloud Storage и Azure дают один URL сессии, "
                   "а куски отправляются с заголовками диапазона.\n\n"
                   "Клиент запоминает контрольную сумму, которую хранилище возвращает для каждой части. После "
                   "обрыва он спрашивает у хранилища, какие части уже есть (`ListParts` в S3), и продолжает с "
                   "первой недостающей. Прогресс прост: загруженные части делить на все части. В конце клиент "
                   "вызывает завершающий запрос с номерами и контрольными суммами, и хранилище собирает один "
                   "объект. Пока этот вызов не прошёл, доступного файла нет, есть только сохранённые части.\n\n"
                   "Незавершённые загрузки стоят денег, потому что сохранённые части тарифицируются. Задайте "
                   "правило жизненного цикла, которое удаляет неоконченные загрузки через 24-48 часов. Храните id "
                   "загрузки на клиенте (даже в локальном хранилище), чтобы загрузка могла продолжиться после "
                   "перезапуска приложения."),
             points=[
                 ("A checksum is just a hash of the part, cheap to compute and to check.",
                  "Контрольная сумма - это просто хеш части, её дёшево считать и проверять."),
                 ("Parts can be sent in parallel, which also speeds up the upload on a fast connection.",
                  "Части можно слать параллельно, что ещё и ускоряет загрузку на быстрой связи."),
             ]),
        dict(title=("Keeping the database and the storage in sync", "Как держать базу и хранилище согласованными"),
             text=("With direct uploads the file lives in storage and its status lives in the database. They "
                   "update at different times. The naive way is to trust the client: after uploading, it calls "
                   "\"done!\". This breaks in four ways. The row may say `completed` before the file exists (a race). "
                   "The client may crash before calling, leaving an orphan file with no record. A malicious client "
                   "may say \"done\" without uploading anything. The call itself may get lost.\n\n"
                   "Better: when issuing the URL, create the row with status `pending` and a storage key made by the "
                   "server (for example `uploads/{user}/{uuid}`). Never let the client choose the key: that "
                   "invites overwrites and attacks. When a file arrives, the storage publishes an event (S3 sends "
                   "it to a queue) that contains the key. A worker finds the row by that key and updates the "
                   "status. Now the storage itself confirms what exists.\n\n"
                   "Events can be delayed or lost, so add reconciliation: a periodic job looks for rows stuck in "
                   "`pending` for too long and checks the storage directly. Events plus reconciliation give "
                   "consistency without carrying bytes through our servers. A small delay in the status is a fair "
                   "price.",
                   "При прямой загрузке файл лежит в хранилище, а его статус - в базе. Они обновляются в разное "
                   "время. Наивный путь - довериться клиенту: после загрузки он вызывает \"готово!\". Это ломается "
                   "четырьмя способами. Строка может сказать `completed` раньше, чем файл появился (гонка). "
                   "Клиент может упасть до вызова, оставив файл-сироту без записи. Злоумышленник может сказать "
                   "\"готово\", ничего не загрузив. Сам вызов может потеряться.\n\n"
                   "Лучше так: при выдаче ссылки создайте строку со статусом `pending` и ключом в хранилище, "
                   "который выбрал сервер (например, `uploads/{user}/{uuid}`). Никогда не позволяйте клиенту "
                   "выбирать ключ: это приглашение к перезаписи и атакам. Когда файл приходит, хранилище "
                   "публикует событие (S3 отправляет его в очередь) с этим ключом. Воркер находит строку по ключу и "
                   "обновляет статус. Теперь само хранилище подтверждает, что существует.\n\n"
                   "События могут задержаться или потеряться, поэтому добавьте сверку: периодическая задача ищет "
                   "строки, слишком долго застрявшие в `pending`, и проверяет хранилище напрямую. События плюс "
                   "сверка дают согласованность, не пропуская байты через наши серверы. Небольшая задержка статуса - "
                   "справедливая цена."),
             points=[
                 ("Keep rich metadata in the database, not in object tags: you cannot efficiently find \"all "
                  "PDFs of user X from last week\" by scanning tags.",
                  "Подробные метаданные держите в базе, а не в тегах объектов: \"все PDF пользователя X за "
                  "прошлую неделю\" по тегам эффективно не найти."),
                 ("Make completion idempotent: the same event delivered twice must not break anything.",
                  "Делайте завершение идемпотентным: одно и то же событие, доставленное дважды, ничего не должно "
                  "ломать."),
             ]),
        dict(title=("Abuse, fast downloads and when not to use this pattern",
                    "Злоупотребления, быстрые скачивания и когда не использовать паттерн"),
             text=("Abuse. The best defence is not to let users reach what they just uploaded. Uploads land in a "
                   "quarantine bucket. A worker runs a virus scan, checks the real file type (a \"photo\" must not be "
                   "an executable) and the size. Only clean files move to the public bucket and get status "
                   "`available`. Always put a size limit in the presigned URL, or someone can push terabytes "
                   "through a link meant for a small image.\n\n"
                   "Fast downloads. A user in Sydney reading from storage in Virginia pays about 200 ms per "
                   "request. A CDN caches the file at the edge, so later users nearby get it in a few milliseconds. "
                   "CDN links are signed differently from storage links: the CDN checks the signature itself at the "
                   "edge with a public key, with no call back to us. Big files also need range requests: the "
                   "client asks for `Range: bytes=0-10485759` (the first 10 MB) and, after a drop, fetches only "
                   "the missing ranges. Browsers and download managers do this on their own.\n\n"
                   "When not to use it. Files under about 10 MB are fine through the normal API. If you must "
                   "validate the content before accepting it, or the law requires inspecting data in a certified "
                   "system, or the user needs an instant result from the file (live face detection), keep the proxy.",
                   "Злоупотребления. Лучшая защита - не давать пользователям добраться до только что загруженного. "
                   "Загрузки попадают в карантинный бакет. Воркер запускает антивирус, проверяет настоящий тип "
                   "файла (\"фото\" не должно быть исполняемым файлом) и размер. Только чистые файлы переезжают в "
                   "публичный бакет и получают статус `available`. Всегда ставьте ограничение размера в "
                   "presigned URL, иначе кто-то протолкнёт терабайты по ссылке, выданной для маленькой "
                   "картинки.\n\n"
                   "Быстрое скачивание. Пользователь из Сиднея, читающий из хранилища в Вирджинии, платит около "
                   "200 мс за запрос. CDN кэширует файл на границе, поэтому следующие пользователи рядом получают "
                   "его за несколько миллисекунд. Ссылки CDN подписываются иначе, чем ссылки хранилища: CDN "
                   "проверяет подпись сам на границе по открытому ключу, не обращаясь к нам. Большим файлам "
                   "нужны ещё range-запросы: клиент просит `Range: bytes=0-10485759` (первые 10 МБ) и после "
                   "обрыва докачивает только недостающие диапазоны. Браузеры и менеджеры загрузок делают это "
                   "сами.\n\n"
                   "Когда не использовать. Файлы меньше примерно 10 МБ спокойно идут через обычный API. Если "
                   "содержимое нужно проверить до приёма, или закон требует инспекции данных в сертифицированной "
                   "системе, или пользователю нужен мгновенный результат по файлу (распознавание лица на лету), "
                   "оставьте прокси."),
             points=[
                 ("Do not make a CDN the default for rarely read files: direct storage links are cheaper for "
                  "infrequent downloads.",
                  "Не делайте CDN выбором по умолчанию для редко читаемых файлов: прямые ссылки на хранилище "
                  "дешевле при нечастых скачиваниях."),
                 ("The delay before a file becomes visible also slows down automated abuse, since attackers "
                  "cannot see at once whether it worked.",
                  "Задержка до появления файла ещё и тормозит автоматизированные атаки, ведь злоумышленник не "
                  "сразу видит, сработало ли."),
             ]),
    ],
    hints=[
        ("How much traffic per second does the current design push through the app servers? Do they add any "
         "value to those bytes?",
         "Сколько трафика в секунду проходит через серверы приложения в текущем дизайне? Добавляют ли они "
         "что-нибудь этим байтам?"),
        ("How can the client send a file to storage without the storage trusting just anybody? Think of a "
         "temporary signed link.",
         "Как клиенту отправить файл в хранилище, чтобы хранилище не доверяло кому попало? Подумайте про "
         "временную подписанную ссылку."),
        ("A phone uploads 5 GB and the connection drops at 99%. How could it avoid sending everything again?",
         "Телефон загружает 5 ГБ, и связь рвётся на 99%. Как ему не отправлять всё заново?"),
        ("The client says \"upload complete\". Why should the database not simply believe it? Who else can "
         "confirm?",
         "Клиент говорит \"загрузка завершена\". Почему база не должна просто поверить? Кто ещё может это "
         "подтвердить?"),
    ],
    rubric=[
        ("Junior: puts files in blob storage and metadata in the database, and knows why not to store files in the "
         "database.",
         "Начинающий: кладёт файлы в blob-хранилище, а метаданные в базу и знает, почему не хранить файлы в базе."),
        ("Mid-level: replaces the proxy with presigned URLs and a CDN, and adds limits (size, type, expiry) to "
         "the URLs.",
         "Middle: заменяет прокси на presigned URL и CDN и добавляет в ссылки ограничения (размер, тип, срок)."),
        ("Senior: designs multipart resumable uploads, the `pending` row with a server-made key, storage events "
         "plus reconciliation, and cleanup of incomplete uploads.",
         "Senior: проектирует multipart-загрузку с докачкой, строку `pending` с ключом от сервера, события "
         "хранилища плюс сверку и очистку неоконченных загрузок."),
        ("Staff: adds the quarantine pipeline, range downloads, signature differences between storage and CDN, "
         "and knows when the pattern does not fit (compliance, synchronous validation).",
         "Staff: добавляет карантинный конвейер, докачку скачиваний по диапазонам, различия подписей хранилища и "
         "CDN и знает, когда паттерн не подходит (комплаенс, синхронная проверка)."),
    ],
    pitfalls=[
        ("Proxying big files through app servers, or storing them in the database.",
         "Пропускать большие файлы через серверы приложения или хранить их в базе."),
        ("Trusting the client's \"upload complete\" call, or letting the client choose the storage key.",
         "Верить вызову клиента \"загрузка завершена\" или позволять клиенту выбирать ключ в хранилище."),
        ("Presigned URLs without size and type limits, or long-lived ones.",
         "Presigned URL без ограничений размера и типа или с долгим сроком жизни."),
        ("Forgetting to clean up incomplete multipart uploads, which are billed.",
         "Забыть чистить неоконченные multipart-загрузки, которые тарифицируются."),
    ],
    followups=[
        ("How would you let a user cancel an upload and free the stored parts?",
         "Как позволить пользователю отменить загрузку и освободить сохранённые части?"),
        ("How would you serve a 2-hour video so that playback starts quickly and seeking works?",
         "Как отдавать двухчасовое видео, чтобы воспроизведение стартовало быстро, а перемотка работала?"),
        ("Two users upload the same 2 GB file. How would you store it only once?",
         "Два пользователя загружают один и тот же файл на 2 ГБ. Как хранить его только один раз?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "s": (1.5, 0, "App server\n(just a pipe)", "worker"),
                       "b": (3, 0, "Blob storage", "blob")},
                      [("c", "s", "5 GB"), ("s", "b", "5 GB again")], cw=140, bh=52),
             caption=("The weak design: every byte of every video goes through the app server on its way to "
                      "storage, and again on the way back.",
                      "Слабый дизайн: каждый байт каждого видео проходит через сервер приложения по дороге в "
                      "хранилище и ещё раз на обратном пути."),
             after=1),
        dict(svg=sequence(["Client", "App server", "Blob storage"],
                          [(0, 1, "1. I want to upload"), (1, 1, "check user, quota"),
                           (1, 0, "presigned URL (15 min)", "dash"), (0, 2, "2. PUT the file directly"),
                           (2, 0, "200 OK", "dash")], cw=180, rowh=30),
             caption=("Direct upload: the app server only grants permission. The bytes never touch it.",
                      "Прямая загрузка: сервер приложения только выдаёт разрешение. Байты его не касаются."),
             after=2),
        dict(svg=parts_fig(),
             caption=("Multipart upload. The storage already holds 60 of 100 parts, so after a drop the client "
                      "re-sends only the missing 40.",
                      "Multipart-загрузка. Хранилище уже держит 60 из 100 частей, поэтому после обрыва клиент "
                      "досылает только недостающие 40."),
             after="d1"),
        dict(svg=arch({"c": (0, 1.6, "Client", "client"), "b": (1, 1.6, "Blob storage", "blob"),
                       "q": (2, 1.6, "Event\nqueue"), "w": (3, 1.6, "Status\nworker", "worker"),
                       "d": (3, 0, "Database", "db"), "r": (1, 0, "Reconcile job\n(periodic)", "worker")},
                      [("c", "b", "PUT"), ("b", "q", "event"), ("q", "w"),
                       ("w", "d", "completed"), ("r", "b", "exists?", "dash"),
                       ("r", "d", "fix stuck rows", "dash")], cw=140, rh=64, bw=86, bh=50),
             caption=("Status stays correct in two ways: storage events update the row, and a periodic job checks "
                      "rows stuck in `pending` against the storage. The `pending` row was created when the URL was "
                      "issued.",
                      "Статус остаётся верным двумя путями: события хранилища обновляют строку, а периодическая "
                      "задача сверяет с хранилищем строки, застрявшие в `pending`. Строка `pending` была создана "
                      "при выдаче ссылки."),
             after="d2"),
        dict(svg=arch({"c": (0, 0, "Client", "client"), "qb": (1, 0, "Quarantine\nbucket", "blob"),
                       "sc": (2, 0, "Scan worker\nvirus, type, size", "worker"), "pb": (3, 0, "Public\nbucket", "blob"),
                       "d": (1, 1.7, "Database\nstatus", "db"), "cdn": (3, 1.7, "CDN\n(signed URLs)", "cache"),
                       "v": (2, 1.7, "Viewers", "client")},
                      [("c", "qb", "upload"), ("qb", "sc", "event"), ("sc", "pb", "move"),
                       ("sc", "d", "available"), ("pb", "cdn", "origin"), ("cdn", "v", "")],
                      cw=140, rh=64, bw=86, bh=50),
             caption=("Quarantine pipeline: new files are scanned before they become visible, and viewers get "
                      "them only through the CDN with signed URLs.",
                      "Карантинный конвейер: новые файлы проверяются, прежде чем стать видимыми, а зрители "
                      "получают их только через CDN по подписанным ссылкам."),
             after="d3"),
    ],
)
