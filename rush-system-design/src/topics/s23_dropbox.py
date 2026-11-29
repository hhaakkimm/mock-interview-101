"""Design Dropbox. Follows the shape of s18_bitly.py."""
from figs import *
from sdfigs import *

G = dict(cw=146, bw=90, bh=52)

TOPIC = dict(
    level="Easy",
    group="Classic designs",
    topics=["Blob storage", "Presigned URLs", "Chunked uploads", "Sync"],
    title=("Design Dropbox", "Дизайн Dropbox"),
    statement=(
        "Design a cloud file storage service like Dropbox. A user uploads a file from one device and downloads it "
        "from any other device. They can share a file with other people and see the files that were shared with "
        "them. Files in a special folder on the computer are synced automatically across all the user's devices.\n\n"
        "Files can be big, up to 50 GB. A user must be able to recover a file if it is lost or damaged.",
        "Спроектируйте облачное файловое хранилище вроде Dropbox. Пользователь загружает файл с одного "
        "устройства и скачивает его с любого другого. Файлом можно делиться с другими людьми и видеть файлы, "
        "которыми поделились с ним. Файлы в специальной папке на компьютере автоматически синхронизируются между "
        "всеми устройствами пользователя.\n\n"
        "Файлы могут быть большими, до 50 ГБ. Пользователь должен иметь возможность восстановить файл, если он "
        "потерян или повреждён.",
    ),
    examples="""\
Scale / Масштаб (assumed / принято для расчётов):
  1M users x about 10 GB = about 10 PB of files / 1 млн пользователей x около 10 ГБ = около 10 ПБ файлов
  100M files, about 1 KB of metadata each / 100 млн файлов, около 1 КБ метаданных на файл
  max file size 50 GB / максимальный размер файла 50 ГБ
  highly available, fast upload, download and sync / высокая доступность, быстрые загрузка, скачивание и sync""",
    clarify=[
        ("Do we edit or preview files in the browser? No. Upload, download, share and sync only.",
         "Нужно ли редактировать файлы или смотреть их в браузере? Нет. Только загрузка, скачивание, шаринг и "
         "синхронизация."),
        ("What matters more, availability or consistency? Availability. If a file uploaded in Germany appears in "
         "the US a few seconds later, nobody is hurt. (Compare with buying a stock: that needs consistency.)",
         "Что важнее: доступность или консистентность? Доступность. Если файл, загруженный в Германии, появится в "
         "США на несколько секунд позже, никто не пострадает. (Сравните с покупкой акций: там нужна "
         "консистентность.)"),
        ("How big can a file be? Up to 50 GB. This is the main difficulty of the problem.",
         "Насколько большим может быть файл? До 50 ГБ. Это главная сложность задачи."),
        ("Do we need versions, per-user quotas and virus scanning? No, they are out of scope. Mention them at the "
         "end.",
         "Нужны ли версии, квоты и проверка на вирусы? Нет, это за рамками задачи. Упомяните их в конце."),
    ],
    requirements=dict(
        functional=[
            ("Upload a file from any device.", "Загрузить файл с любого устройства."),
            ("Download a file on any device.", "Скачать файл на любом устройстве."),
            ("Share a file with other users and see the files shared with me.",
             "Поделиться файлом с другими пользователями и видеть файлы, которыми поделились со мной."),
            ("Sync files automatically across a user's devices.",
             "Автоматически синхронизировать файлы между устройствами пользователя."),
        ],
        nonfunctional=[
            ("Highly available: availability over consistency.",
             "Высокая доступность: доступность важнее консистентности."),
            ("Files up to 50 GB.", "Файлы до 50 ГБ."),
            ("Secure and reliable: lost or damaged files can be recovered.",
             "Безопасность и надёжность: потерянные или повреждённые файлы можно восстановить."),
            ("Upload, download and sync are as fast as possible.",
             "Загрузка, скачивание и синхронизация максимально быстрые."),
        ],
        estimates=[
            ("A single upload of 50 GB on a 100 Mbps connection: 50 GB x 8 bits = 400 Gb, divided by 0.1 Gb/s = "
             "4,000 seconds, about 1.1 hours. That is far too long for one request.",
             "Одна загрузка 50 ГБ по каналу 100 Мбит/с: 50 ГБ x 8 бит = 400 Гбит, делим на 0,1 Гбит/с = "
             "4 000 секунд, около 1,1 часа. Для одного запроса это слишком долго."),
            ("Chunks: split the file into 10 MB pieces: 50 GB / 10 MB = 5,000 chunks. A failed chunk costs a retry of "
             "10 MB x 8 / 100 Mbps = 0.8 seconds, not 1 hour.",
             "Куски: режем файл на части по 10 МБ: 50 ГБ / 10 МБ = 5 000 кусков. Неудачный кусок стоит "
             "повторной отправки 10 МБ x 8 / 100 Мбит/с = 0,8 секунды, а не часа."),
            ("Storage: about 10 PB of file bytes go to blob storage (a service built for huge files). Metadata is "
             "small: 100M files x about 1 KB = about 100 GB, easy for one database.",
             "Хранилище: около 10 ПБ байтов файлов идут в blob-хранилище (сервис, созданный для огромных файлов). "
             "Метаданные малы: 100 млн файлов x около 1 КБ = около 100 ГБ, это легко для одной базы."),
        ],
    ),
    api=dict(
        text=("Upload is a few steps, not one request. The server never touches the file bytes: it hands out "
              "short-lived URLs, and the client talks to storage directly. The user id comes from the session "
              "token, never from the body.",
              "Загрузка - это несколько шагов, а не один запрос. Сервер не касается байтов файла: он выдаёт "
              "короткоживущие URL, а клиент общается с хранилищем напрямую. Id пользователя берётся из токена "
              "сессии, а не из тела запроса."),
        code="""\
POST  /files/uploads       { name, size, mime_type, fingerprint }
      -> { file_id, upload_id, chunk_urls[] }      // or the chunks already uploaded
PATCH /files/{file_id}/chunks   { chunk_no, etag }  // progress
GET   /files/{file_id}/download-url  -> { url }     // short-lived signed URL
POST  /files/{file_id}/share   { emails[] }
GET   /files/changes?since=<timestamp> -> ChangeEvent[]   // { file_id, type, metadata }""",
    ),
    data_model=dict(
        text=("Metadata is a small, simple record, so a regular SQL database (or a key-value store like DynamoDB) "
              "is fine. The bytes themselves are not in the database. Sharing gets its own table so that \"files "
              "shared with me\" is a quick lookup.",
              "Метаданные - это небольшая простая запись, поэтому подойдёт обычная SQL-база (или хранилище "
              "ключ-значение вроде DynamoDB). Сами байты в базе не лежат. У шаринга своя таблица, чтобы \"файлы, "
              "которыми поделились со мной\" находились быстро."),
        code="""\
files         file_id PK (uuid), owner_id, name, size, mime_type, fingerprint,
              status (uploading | uploaded), updated_at
              chunks: [ { chunk_no, status, etag } ]
shared_files  user_id (partition key), file_id (sort key)
Blob storage  the file bytes, one object per file""",
    ),
    solutions=[
        dict(name=("Weak: upload to our own server and keep files on its disk",
                   "Слабо: загружать на свой сервер и хранить файлы на его диске"),
             text=("`POST /files` sends the file and its metadata to our File Service. The server writes the bytes "
                   "to its local disk and saves the metadata in a database. Download reads from the same disk.\n\n"
                   "It is simple and fine for a toy project.",
                   "`POST /files` отправляет файл и метаданные в наш File Service. Сервер записывает байты на "
                   "локальный диск и сохраняет метаданные в базе. Скачивание читает с того же диска.\n\n"
                   "Это просто и годится для учебного проекта."),
             points=[
                 ("More files means more disks and servers. We would build a storage system ourselves.",
                  "Больше файлов - больше дисков и серверов. Пришлось бы самим строить систему хранения."),
                 ("If the server dies, all its files are unreachable. There is no recovery.",
                  "Если сервер умрёт, все его файлы недоступны. Восстановления нет."),
                 ("A 50 GB file cannot go through one request: it takes more than an hour, and gateways limit the "
                  "body (Amazon API Gateway allows only 10 MB).",
                  "Файл в 50 ГБ нельзя передать одним запросом: это больше часа, а шлюзы ограничивают тело "
                  "(Amazon API Gateway допускает всего 10 МБ)."),
             ]),
        dict(name=("Good: blob storage, presigned URLs and a CDN",
                   "Хорошо: blob-хранилище, presigned URL и CDN"),
             text=("Keep the bytes in blob storage such as Amazon S3. It holds practically unlimited files and "
                   "keeps copies in several places, so a dead server loses nothing. Our File Service is only the "
                   "control plane: it manages metadata and gives out permissions.\n\n"
                   "Upload: the client asks for a presigned URL (a link, signed by our server, that allows one "
                   "action on one place in storage for a short time). It sends the file straight to S3 with a "
                   "`PUT`. S3 notifies our backend, which changes the status from `uploading` to `uploaded`.\n\n"
                   "Download: the client gets a signed URL of a CDN (a network of servers around the world that "
                   "keep copies of popular files near the users). The CDN fetches the file from S3 once and then "
                   "serves it from the nearest server.",
                   "Байты храним в blob-хранилище, например Amazon S3. Оно вмещает практически неограниченное "
                   "число файлов и хранит копии в нескольких местах, поэтому смерть сервера ничего не теряет. "
                   "Наш File Service - только плоскость управления: он ведёт метаданные и выдаёт разрешения.\n\n"
                   "Загрузка: клиент просит presigned URL (ссылку, подписанную нашим сервером, которая "
                   "разрешает одно действие в одном месте хранилища на короткое время). Он отправляет файл "
                   "прямо в S3 через `PUT`. S3 уведомляет наш бэкенд, и тот меняет статус с `uploading` на "
                   "`uploaded`.\n\n"
                   "Скачивание: клиент получает подписанный URL CDN (сети серверов по всему миру, которые "
                   "хранят копии популярных файлов рядом с пользователями). CDN один раз забирает файл из S3 и "
                   "дальше отдаёт с ближайшего сервера."),
             points=[
                 ("The file never passes through our servers, so uploads and downloads are faster and cheaper.",
                  "Файл не проходит через наши серверы, поэтому загрузка и скачивание быстрее и дешевле."),
                 ("Still open: a 50 GB upload that breaks at 99% starts from zero, and sync is not solved.",
                  "Остаётся открытым: загрузка 50 ГБ, оборвавшаяся на 99%, начинается с нуля, а синхронизация "
                  "не решена."),
             ]),
        dict(name=("Strong: chunked resumable uploads, hybrid sync, secure signed links",
                   "Сильно: загрузка кусками с докачкой, гибридная синхронизация, защищённые ссылки"),
             text=("Add three things on top of the good design.\n\n"
                   "Chunks. The client cuts the file into 5-10 MB chunks and uploads them one by one or in "
                   "parallel using S3 multipart upload. The server records each chunk, so the upload can resume "
                   "and show progress.\n\n"
                   "Sync. Each device keeps one WebSocket connection, and the server pushes \"file X changed\". As a "
                   "safety net the device also polls `GET /files/changes?since=...` every few minutes.\n\n"
                   "Security. HTTPS in transit, encryption at rest in S3, an access list for sharing, and signed "
                   "URLs that expire in about 5 minutes.",
                   "К хорошему дизайну добавляем три вещи.\n\n"
                   "Куски. Клиент режет файл на куски по 5-10 МБ и загружает их по очереди или параллельно через "
                   "S3 multipart upload. Сервер записывает каждый кусок, поэтому загрузку можно продолжить и "
                   "показывать прогресс.\n\n"
                   "Синхронизация. Каждое устройство держит одно WebSocket-соединение, а сервер присылает "
                   "\"файл X изменился\". Как страховка устройство ещё и раз в несколько минут опрашивает "
                   "`GET /files/changes?since=...`.\n\n"
                   "Безопасность. HTTPS при передаче, шифрование в S3 при хранении, список доступа для шаринга и "
                   "подписанные URL, которые истекают примерно через 5 минут."),
             points=[
                 ("Huge files and flaky networks are handled: only the broken chunk is repeated.",
                  "Огромные файлы и нестабильные сети обработаны: повторяется только оборвавшийся кусок."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we upload files up to 50 GB?", "Как загружать файлы до 50 ГБ?"),
             text=("One request is a bad idea: it takes 1.1 hours (timeouts), gateways limit the body size, any "
                   "network drop means starting over, and the user sees no progress. So we use chunking, done on "
                   "the client. (Chunking on the server makes no sense, as the whole file would already have "
                   "arrived.)\n\n"
                   "Resuming: keep a `chunks` list in the file record (each chunk: not-uploaded, uploading or "
                   "uploaded). After a failure the client asks which chunks are done and sends only the rest. To "
                   "know if this file was already started, use a fingerprint: a hash of the file content (SHA-256). "
                   "File names are not unique, content hashes are. The same hash also reveals duplicates.\n\n"
                   "Who updates the chunk status? Trusting the client alone is risky (it can claim chunks that "
                   "were never uploaded). So we trust but verify: the client reports a chunk with its ETag (the "
                   "receipt that S3 returns), and our server checks with S3's `ListParts` before marking the chunk "
                   "uploaded. When all chunks are uploaded, the server calls `CompleteMultipartUpload`, S3 "
                   "assembles the file, and only then does the status become `uploaded`.",
                   "Один запрос - плохая идея: это 1,1 часа (таймауты), шлюзы ограничивают размер тела, любой "
                   "обрыв сети означает начинать заново, а пользователь не видит прогресса. Поэтому мы режем "
                   "файл на куски, и делает это клиент. (Резать на сервере бессмысленно: весь файл уже был бы "
                   "доставлен.)\n\n"
                   "Докачка: в записи файла храним список `chunks` (у каждого куска статус: не загружен, "
                   "загружается или загружен). После сбоя клиент спрашивает, какие куски готовы, и отправляет "
                   "только остальные. Чтобы понять, начинали ли мы уже этот файл, используем fingerprint: хеш "
                   "содержимого файла (SHA-256). Имена файлов не уникальны, а хеши содержимого уникальны. Этот "
                   "же хеш помогает находить дубликаты.\n\n"
                   "Кто обновляет статус куска? Доверять одному клиенту рискованно (он может заявить о кусках, "
                   "которые не загружал). Поэтому доверяй, но проверяй: клиент сообщает о куске вместе с его "
                   "ETag (квитанцией, которую возвращает S3), а наш сервер проверяет через `ListParts` в S3, "
                   "прежде чем отметить кусок загруженным. Когда все куски загружены, сервер вызывает "
                   "`CompleteMultipartUpload`, S3 собирает файл, и только потом статус становится `uploaded`."),
             points=[
                 ("Downloads need no chunks: after assembly the file is one object. Large downloads can use HTTP "
                  "Range requests to resume or go in parallel.",
                  "Для скачивания куски не нужны: после сборки файл - один объект. Большие файлы можно качать "
                  "с HTTP Range, чтобы докачивать или идти параллельно."),
             ]),
        dict(title=("How do we share files and list \"shared with me\"?",
                    "Как делиться файлами и показывать \"доступно мне\"?"),
             text=("First idea: a `sharelist` array inside the file record. Checking access is easy, and listing "
                   "my own files is easy (index on `owner_id`). But \"files shared with me\" means scanning the "
                   "sharelist of every file. Too slow.\n\n"
                   "Better: a separate table `shared_files(user_id, file_id)` with `user_id` as partition key and "
                   "`file_id` as sort key. One query by `user_id` returns everything shared with that user, and "
                   "the table is the single source of truth, so nothing can get out of sync. Keeping a second "
                   "copy (a sharelist in the file plus a cache) works too, but then both must be updated in one "
                   "transaction.",
                   "Первая идея: массив `sharelist` внутри записи файла. Проверять доступ легко, и список "
                   "собственных файлов найти легко (индекс по `owner_id`). Но \"файлы, которыми поделились со "
                   "мной\" - это перебор sharelist каждого файла. Слишком медленно.\n\n"
                   "Лучше: отдельная таблица `shared_files(user_id, file_id)`, где `user_id` - ключ партиции, а "
                   "`file_id` - ключ сортировки. Один запрос по `user_id` возвращает всё, чем поделились с этим "
                   "пользователем, а таблица - единственный источник истины, поэтому рассинхрона не будет. "
                   "Держать вторую копию (sharelist в файле плюс кэш) тоже можно, но тогда оба места надо "
                   "обновлять в одной транзакции."),
             points=[
             ]),
        dict(title=("How does automatic sync work?", "Как работает автоматическая синхронизация?"),
             text=("Every device keeps a local copy, and the cloud is the source of truth. Two directions.\n\n"
                   "Local to remote: a sync agent on the computer watches the folder using file system events "
                   "(FSEvents on macOS), queues changed files and uploads them with the normal upload flow. If "
                   "two devices edit the same file, last write wins (versions are out of scope).\n\n"
                   "Remote to local: polling alone is slow and wasteful. Pushing alone can lose messages. Use "
                   "both. Each device keeps one WebSocket (or SSE) connection, not one per file, and the server "
                   "pushes change notifications through it. As a safety net the device polls "
                   "`GET /files/changes?since=<last sync>` every few minutes, which also catches changes missed "
                   "while the connection was down.",
                   "У каждого устройства есть локальная копия, а облако - источник истины. Два направления.\n\n"
                   "Локально в облако: агент синхронизации на компьютере следит за папкой через события файловой "
                   "системы (FSEvents на macOS), ставит изменённые файлы в очередь и загружает их обычным "
                   "потоком загрузки. Если два устройства правят один файл, побеждает последняя запись (версии "
                   "вне задачи).\n\n"
                   "Из облака на устройство: один опрос медленный и расточительный, один push может терять "
                   "сообщения. Используем оба. Каждое устройство держит одно WebSocket-соединение (или SSE), а не "
                   "по соединению на файл, и сервер присылает через него уведомления об изменениях. Как "
                   "страховка устройство раз в несколько минут опрашивает "
                   "`GET /files/changes?since=<последняя синхронизация>`, и это же подхватывает изменения, "
                   "пропущенные, пока соединение было разорвано."),
             points=[
             ]),
        dict(title=("How do we make it fast and keep it secure?", "Как сделать быстро и безопасно?"),
             text=("Speed. The CDN brings downloads closer to the user. Parallel chunks use the whole bandwidth. "
                   "Fixed-size chunks have a catch: inserting one byte at the start shifts every boundary, so all "
                   "later chunks look new. Content-defined chunking (boundaries chosen from the content by a "
                   "rolling hash) limits a small edit to the nearby chunks, so only they are re-uploaded. "
                   "Compression helps for text but not for photos or video. Decide on the client, and compress "
                   "before encrypting.\n\n"
                   "Security. Use HTTPS in transit and encryption at rest. Check the access list (the shared "
                   "table) before giving out a link. A signed URL is a bearer token: whoever has it can use it, so "
                   "it expires in about 5 minutes, which limits the damage if someone posts it online. You can "
                   "also bind it to an IP address.",
                   "Скорость. CDN приближает скачивание к пользователю. Параллельные куски используют всю "
                   "пропускную способность. У кусков фиксированного размера есть подвох: вставка одного байта в "
                   "начало сдвигает все границы, и все дальнейшие куски выглядят новыми. Разбиение по "
                   "содержимому (границы выбираются по содержимому скользящим хешем) ограничивает мелкую правку "
                   "соседними кусками, и заново загружаются только они. Сжатие помогает для текста, но не для "
                   "фото и видео. Решайте на клиенте и сжимайте до шифрования.\n\n"
                   "Безопасность. HTTPS при передаче и шифрование при хранении. Проверяйте список доступа "
                   "(таблицу шаринга), прежде чем выдать ссылку. Подписанный URL - это bearer-токен: кто его "
                   "имеет, тот и может им пользоваться, поэтому он истекает примерно через 5 минут, и это "
                   "ограничивает ущерб, если кто-то выложит его в сеть. Можно ещё привязать его к IP-адресу."),
             points=[
             ]),
    ],
    hints=[
        ("Where do the file bytes live, and where do the file details (name, owner) live? Do they need the same "
         "storage?",
         "Где живут байты файла и где живут сведения о файле (имя, владелец)? Нужно ли им одно и то же "
         "хранилище?"),
        ("Your server receives the file and then sends it to storage. How can you avoid sending it twice?",
         "Ваш сервер получает файл и потом отправляет его в хранилище. Как не отправлять его дважды?"),
        ("A 50 GB upload fails at 99%. How can the user resume instead of starting again?",
         "Загрузка 50 ГБ оборвалась на 99%. Как пользователю продолжить, а не начинать заново?"),
        ("Showing \"files shared with me\" must be fast. Which table or index do you need for that?",
         "Показ \"файлов, доступных мне\" должен быть быстрым. Какая таблица или индекс для этого нужны?"),
    ],
    rubric=[
        ("Junior: clear API and a file metadata table, uploads through the server, stores files in a database or "
         "on disk.",
         "Начинающий: понятный API и таблица метаданных, загрузка через сервер, хранит файлы в базе или на "
         "диске."),
        ("Mid-level: uses blob storage, notices the double upload and, with hints, reaches presigned URLs, a CDN and "
         "chunking.",
         "Middle: использует blob-хранилище, замечает двойную загрузку и с подсказками приходит к presigned URL, CDN "
         "и кускам."),
        ("Senior: designs resumable chunked upload with fingerprints and trust-but-verify, hybrid sync and the "
         "shared-files table.",
         "Senior: проектирует докачиваемую загрузку кусками с fingerprint и \"доверяй, но проверяй\", гибридную "
         "синхронизацию и таблицу шаринга."),
        ("Staff: goes deep on one area (content-defined chunking, security of signed URLs, CDN cost) and treats "
         "the interviewer as a peer.",
         "Staff: уходит вглубь одной области (разбиение по содержимому, безопасность подписанных URL, стоимость "
         "CDN) и говорит с интервьюером на равных."),
    ],
    pitfalls=[
        ("Putting file bytes into the database, or routing them through our servers.",
         "Класть байты файла в базу или пропускать их через наши серверы."),
        ("Chunking the file on the server, when the whole file was already uploaded to get there.",
         "Резать файл на куски на сервере, когда весь файл уже был загружен, чтобы туда попасть."),
        ("Identifying a file by its name, so two users with `photo.jpg` collide.",
         "Определять файл по имени, из-за чего два пользователя с `photo.jpg` конфликтуют."),
    ],
    followups=[
        ("How would you add file versions and let users restore an old one?",
         "Как добавить версии файлов и дать пользователям вернуть старую?"),
        ("How would you detect duplicate files across users to save storage?",
         "Как найти одинаковые файлы у разных пользователей, чтобы сэкономить место?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Client", "client"), "g": (1, 0, "Gateway"),
                       "f": (2, 0, "File service\n(+ local disk)"), "d": (2, 1, "Metadata DB", "db")},
                      [("c", "g", "file bytes", "both"), ("g", "f", "file bytes", "both"), ("f", "d", "metadata", "both")],
                      **G),
             caption=("The first design: the whole file travels through our server and lands on its disk.",
                      "Первый вариант: весь файл едет через наш сервер и оказывается на его диске."),
             after=1),
        dict(svg=arch({"c": (0, 1, "Client", "client"), "f": (1, 0, "File service\n(control plane)"),
                       "d": (2, 0, "Metadata DB", "db"), "s": (3, 1, "S3\n(blob storage)", "blob"),
                       "n": (2, 2, "CDN", "cache")},
                      [("c", "f", "URLs", "both"), ("f", "d", "", "both"), ("c", "s", "PUT file"),
                       ("n", "s", "origin", "dash"), ("c", "n", "GET file", "dash both")], **G),
             caption=("File bytes go straight between the client and S3 (upload) or the CDN (download). The File "
                      "service only keeps metadata and hands out signed URLs.",
                      "Байты файла идут прямо между клиентом и S3 (загрузка) или CDN (скачивание). File service "
                      "только хранит метаданные и выдаёт подписанные URL."),
             after=2),
        dict(svg=array(["1", "2", "3", "4", "5", "6", "7", "8"], marks={0: "g", 1: "g", 2: "g", 3: "g", 4: "g"},
                       above={5: "resume"}, idx=False, below={0: "done", 5: "todo"}),
             caption=("A file as 8 chunks. Grey chunks are uploaded and verified. After a failure the client resumes "
                      "from chunk 6 (50 GB / 10 MB would give 5,000 chunks).",
                      "Файл из 8 кусков. Серые куски загружены и проверены. После сбоя клиент продолжает с куска 6 "
                      "(для 50 ГБ при 10 МБ было бы 5 000 кусков)."),
             after="d1"),
        dict(svg=sequence(["Client", "File service", "S3"],
                          [(0, 1, "start upload + fingerprint"), (1, 2, "CreateMultipartUpload"),
                           (1, 0, "upload_id + chunk URLs", "dash"), (0, 2, "PUT chunk 1 (direct)"),
                           (2, 0, "ETag", "dash"), (0, 1, "PATCH chunk 1 + ETag"), (1, 2, "ListParts (verify)"),
                           (1, 2, "CompleteMultipartUpload")]),
             caption=("Multipart upload: the client sends chunks to S3 directly, the server verifies each ETag and "
                      "finally asks S3 to assemble the file. Steps 4-7 repeat for every chunk.",
                      "Multipart upload: клиент отправляет куски прямо в S3, сервер проверяет каждый ETag и в конце "
                      "просит S3 собрать файл. Шаги 4-7 повторяются для каждого куска."),
             after="d1"),
        dict(svg=sequence(["Device A", "File service", "Device B", "S3 / CDN"],
                          [(0, 1, "upload changed file"), (1, 2, "push: file X changed"),
                           (2, 1, "GET changes?since=T"), (1, 2, "ChangeEvent[]", "dash"),
                           (2, 3, "download file X"), (2, 1, "poll again every few min")]),
             caption=("Sync: the server pushes a notification, device B asks for the changes since its last sync, then "
                      "downloads. Periodic polling is the safety net if a push is lost.",
                      "Синхронизация: сервер присылает уведомление, устройство B запрашивает изменения с последней "
                      "синхронизации и скачивает. Периодический опрос - страховка на случай потери push."),
             after="d3"),
    ],
)
