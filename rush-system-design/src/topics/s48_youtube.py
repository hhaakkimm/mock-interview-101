"""Design YouTube (medium). Upload large videos, process into segments, adaptive streaming, CDN. Pairs are (EN, RU)."""
from figs import *
from sdfigs import *


def manifest_fig():
    """Adaptive streaming: rows = quality levels, columns = 4-second segments; the player switches rows."""
    cw, ch, x0, y0 = 54, 30, 70, 26
    rows = ["1080p", "720p", "360p"]
    path_ = [0, 0, 1, 2, 2, 1]  # chosen row for each segment
    o = []
    for c in range(6):
        o.append(text(x0 + c * cw + cw / 2, 11, "seg %d" % (c + 1), 11, fill="#555"))
    for r, name in enumerate(rows):
        o.append(text(x0 - 8, y0 + r * ch + ch / 2, name, 11, anchor="end"))
        for c in range(6):
            chosen = path_[c] == r
            o.append(rect(x0 + c * cw, y0 + r * ch, cw, ch, "d" if chosen else "w"))
            o.append(text(x0 + c * cw + cw / 2, y0 + r * ch + ch / 2, "%d" % (c + 1), 11, fill="#fff" if chosen else "#888"))
    o.append(text(x0 + 3 * cw, y0 + 3 * ch + 16, "dark = segments the player downloaded (network got worse, then better)",
                  10.5, italic=True))
    return svg(x0 + 6 * cw + 20, y0 + 3 * ch + 30, *o)


TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["YouTube", "Large blobs", "Video transcoding", "CDN", "Adaptive streaming"],
    title=("Design YouTube", "Дизайн YouTube"),
    statement=(
        "Design a video sharing platform like YouTube. Users upload videos, which can be tens of gigabytes. "
        "Other users watch them on phones, laptops and TVs, even on a slow network.\n\n"
        "Focus on the two core flows: upload and watch. Search, comments and recommendations are out of scope.",
        "Спроектируйте видеохостинг вроде YouTube. Пользователи загружают видео, которые могут весить десятки "
        "гигабайт. Другие пользователи смотрят их на телефонах, ноутбуках и телевизорах, в том числе при "
        "медленной сети.\n\n"
        "Сосредоточьтесь на двух главных сценариях: загрузка и просмотр. Поиск, комментарии и рекомендации - "
        "за рамками.",
    ),
    examples="""\
Scale / Масштаб:
  ~1M videos uploaded per day / ~1 млн загруженных видео в день
  ~100M videos watched per day / ~100 млн просмотров в день
  videos up to tens of GB / видео до десятков ГБ
  resumable upload, low-latency playback on slow networks / докачка загрузки, быстрый старт на медленной сети""",
    clarify=[
        ("What is in scope? Uploading videos and watching (streaming) them. View counts, search, comments, "
         "recommendations and channels are out of scope.",
         "Что входит в задачу? Загрузка видео и просмотр (стриминг). Счётчики просмотров, поиск, "
         "комментарии, рекомендации и каналы - за рамками."),
        ("How big are videos? Up to tens of gigabytes. An upload must survive a lost connection and continue "
         "where it stopped.",
         "Насколько большие видео? До десятков гигабайт. Загрузка должна пережить обрыв связи и продолжиться "
         "с того же места."),
        ("What matters more, availability or consistency? Availability. A new video may take a few minutes "
         "to become playable.",
         "Что важнее, доступность или согласованность? Доступность. Новое видео может стать доступным для "
         "просмотра через несколько минут."),
        ("What devices and networks? All kinds, including weak mobile networks. Playback must start fast and "
         "must not freeze.",
         "Какие устройства и сети? Любые, включая слабую мобильную сеть. Воспроизведение должно начинаться "
         "быстро и не зависать."),
    ],
    requirements=dict(
        functional=[
            ("Users can upload videos.", "Пользователи могут загружать видео."),
            ("Users can watch (stream) videos.", "Пользователи могут смотреть (стримить) видео."),
        ],
        nonfunctional=[
            ("High availability, availability over consistency.",
             "Высокая доступность, доступность важнее согласованности."),
            ("Support uploading and streaming large videos (tens of GB).",
             "Поддержка загрузки и стриминга больших видео (десятки ГБ)."),
            ("Low-latency streaming, even on slow networks.",
             "Быстрый старт воспроизведения даже в медленной сети."),
            ("Scale: about 1M uploads and 100M views per day.",
             "Масштаб: около 1 млн загрузок и 100 млн просмотров в день."),
            ("Resumable uploads.", "Загрузка с докачкой."),
        ],
        estimates=[
            ("Traffic: 1M uploads per day / 86,400 seconds is about 12 uploads per second. 100M views per day "
             "is about 1,200 per second. Request counts are small. The cost is in bytes.",
             "Трафик: 1 млн загрузок в день / 86 400 секунд - это около 12 загрузок в секунду. 100 млн "
             "просмотров в день - около 1 200 в секунду. Запросов мало. Основная цена - в байтах."),
            ("Metadata: 1M videos per day x 365 = about 365M rows per year. Small rows, easy to partition.",
             "Метаданные: 1 млн видео в день x 365 = около 365 млн строк в год. Строки маленькие, их легко "
             "разбить на части."),
            ("Why not download the whole file: a 10 GB video is 80 gigabits. At 100 Mbit/s that is 80,000 / "
             "100 = 800 seconds, over 13 minutes, before playback can even begin.",
             "Почему нельзя качать файл целиком: видео на 10 ГБ - это 80 гигабит. При 100 Мбит/с это "
             "80 000 / 100 = 800 секунд, больше 13 минут до начала воспроизведения."),
            ("Chunks: with 5 to 10 MB chunks a 10 GB upload is about 1,000 to 2,000 parts, and a lost "
             "connection costs at most one part. As an assumption, 1M uploads x 500 MB = 500 TB of originals "
             "per day, so video must go to blob storage, not a database.",
             "Части: при кусках по 5-10 МБ загрузка 10 ГБ - это примерно 1 000-2 000 частей, и обрыв связи "
             "стоит максимум одной части. По допущению 1 млн загрузок x 500 МБ = 500 ТБ оригиналов в день, "
             "поэтому видео должно лежать в blob-хранилище, а не в базе."),
        ],
    ),
    api=dict(
        text=("The first idea (`POST /upload` with the file) does not survive big files, so the upload becomes "
              "\"ask for a presigned URL, then upload to storage directly\". A presigned URL is a temporary "
              "signed link: it lets the client write one object straight into blob storage (S3) without our "
              "servers carrying the bytes. For watching, the server returns only metadata, which contains the "
              "link to the manifest (explained below).",
              "Первая идея (`POST /upload` с файлом) не переживает большие файлы, поэтому загрузка "
              "превращается в \"запросить presigned URL и грузить в хранилище напрямую\". Presigned URL - "
              "это временная подписанная ссылка: она позволяет клиенту записать один объект прямо в "
              "blob-хранилище (S3), а наши серверы байты не таскают. Для просмотра сервер возвращает только "
              "метаданные, в которых есть ссылка на manifest (объяснение ниже)."),
        code="""\
POST /presigned_url   { VideoMetadata (title, description, size) }
-> { videoId, upload_url(s) }                 (multipart: one URL per chunk)

PATCH /videos/{id}/chunks   { chunk, etag }    -> marks the chunk Uploaded
GET   /videos/{videoId}                        -> VideoMetadata { manifest_url, ... }""",
    ),
    data_model=dict(
        text=("Metadata is small and goes to a database that can be partitioned by `videoId` (for example "
              "Cassandra). The video data itself goes to blob storage: the original, the segments and the "
              "manifests.",
              "Метаданные небольшие и идут в базу, которую можно делить по `videoId` (например, Cassandra). "
              "Сами видеоданные идут в blob-хранилище: оригинал, сегменты и manifest-файлы."),
        code="""\
VideoMetadata   videoId (partition key), uploader_id, title, description,
                status (uploading | processing | ready), manifest_url,
                chunks[ { fingerprint, status: NotUploaded | Uploaded } ]

Blob storage (S3)
  original/{videoId}
  segments/{videoId}/{format}/seg_0001.ts ...
  manifests/{videoId}/primary.m3u8, 1080p.m3u8, 720p.m3u8 ...""",
    ),
    solutions=[
        dict(name=("Weak: upload the file to our server, download the whole file to watch",
                   "Слабо: загружать файл на наш сервер, для просмотра качать файл целиком"),
             text=("`POST /upload` sends the file and metadata to the Video service, which writes the file to "
                   "storage. To watch, the client downloads the stored file with a normal link and plays it "
                   "once it has arrived.\n\n"
                   "It is a fine \"hello world\" and shows what is missing.",
                   "`POST /upload` отправляет файл и метаданные сервису видео, который пишет файл в хранилище. "
                   "Чтобы посмотреть, клиент скачивает сохранённый файл по обычной ссылке и проигрывает "
                   "его, когда он дошёл.\n\n"
                   "Это неплохой \"hello world\", и он показывает, чего не хватает."),
             points=[
                 ("Tens of GB through our app servers waste their bandwidth and can break on one dropped "
                  "connection.",
                  "Десятки ГБ через наши серверы приложения тратят их канал и могут сорваться на одном "
                  "обрыве."),
                 ("Different devices need different formats. One stored file cannot play everywhere.",
                  "Разным устройствам нужны разные форматы. Один сохранённый файл не будет играть везде."),
                 ("Waiting 13+ minutes to download 10 GB is not streaming. A network glitch ruins the whole "
                  "download.",
                  "Ждать 13+ минут, пока скачаются 10 ГБ, - это не стриминг. Сбой сети портит всю загрузку."),
             ]),
        dict(name=("Good: direct upload, transcoding to formats, play by segments",
                   "Хорошо: прямая загрузка, транскодирование в форматы, воспроизведение по сегментам"),
             text=("Upload: the client gets a presigned URL and uploads straight to S3 in chunks. Metadata goes "
                   "to a partitioned database. When the last chunk lands, S3 fires an event that wakes a "
                   "video processing service.\n\n"
                   "Processing: cut the video into segments of a few seconds. Transcode each segment (convert "
                   "it into another video format: different codec, container and resolution) so that every "
                   "device has something it can play. Store all segments in S3.\n\n"
                   "Watching: the client downloads one segment at a time in the format it chooses and starts "
                   "playing after the first one. It keeps downloading the next segments in the background.",
                   "Загрузка: клиент получает presigned URL и грузит прямо в S3 по частям. Метаданные идут в "
                   "базу с разбиением на части. Когда приземляется последняя часть, S3 шлёт событие, которое "
                   "будит сервис обработки видео.\n\n"
                   "Обработка: режем видео на сегменты по несколько секунд. Транскодируем каждый сегмент "
                   "(переводим в другой формат: другой кодек, контейнер и разрешение), чтобы у каждого "
                   "устройства нашёлся подходящий вариант. Все сегменты кладём в S3.\n\n"
                   "Просмотр: клиент качает по одному сегменту в выбранном формате и начинает играть после "
                   "первого. Следующие сегменты подгружаются в фоне."),
             points=[
                 ("Playback starts after one few-second segment, not after the full file.",
                  "Воспроизведение начинается после одного сегмента в несколько секунд, а не после всего "
                  "файла."),
                 ("A retry after a bad connection re-downloads one segment, not the whole video.",
                  "Повтор после плохой связи перекачивает один сегмент, а не всё видео."),
                 ("The format is fixed at start. If the network gets worse, 1080p segments stall.",
                  "Формат выбирается на старте. Если сеть ухудшилась, сегменты 1080p начинают тормозить."),
             ]),
        dict(name=("Strong: adaptive streaming with a manifest, a processing DAG, resumable uploads and a CDN",
                   "Сильно: адаптивный стриминг с manifest, DAG обработки, докачка загрузки и CDN"),
             text=("Adaptive bitrate streaming. Processing also writes a manifest: a small text file that lists "
                   "every quality level (1080p, 720p, 360p) and the URL of every segment in each level. The "
                   "player downloads the manifest first, then picks a quality for each segment. If the "
                   "network gets slower it switches to 360p for the next segment. If it improves, it goes "
                   "back up. Viewers rarely see a freeze.\n\n"
                   "Processing is a DAG (a graph of steps, each step runs when its inputs are ready), run "
                   "by an orchestrator such as Temporal and spread over many workers. Uploads can be "
                   "resumed by tracking chunk status. A CDN (content delivery network: servers near "
                   "viewers around the world, keeping copies of popular files) serves segments and "
                   "manifests.",
                   "Адаптивный стриминг (adaptive bitrate). Обработка ещё пишет manifest - небольшой текстовый "
                   "файл, в котором перечислены все уровни качества (1080p, 720p, 360p) и адрес каждого "
                   "сегмента в каждом уровне. Плеер сначала скачивает manifest, а потом выбирает качество для "
                   "каждого сегмента. Если сеть замедлилась, на следующий сегмент он берёт 360p. Если "
                   "улучшилась - снова поднимается выше. Зависания зрители видят редко.\n\n"
                   "Обработка - это DAG (граф шагов, каждый шаг запускается, когда готовы его входные "
                   "данные), которым управляет оркестратор вроде Temporal на множестве рабочих узлов. "
                   "Загрузку можно продолжить, отслеживая статус частей. CDN (content delivery network: "
                   "серверы рядом со зрителями по всему миру, хранящие копии популярных файлов) раздаёт "
                   "сегменты и manifest."),
             points=[
                 ("The client is an active part of the system: it chooses the quality. That is a feature.",
                  "Клиент - активная часть системы: он выбирает качество. Это особенность, а не недостаток."),
                 ("More moving parts: segmentation, per-segment transcoding, manifests. Worth it for the "
                  "viewing experience.",
                  "Больше движущихся частей: нарезка, транскодирование каждого сегмента, manifest. Это "
                  "окупается качеством просмотра."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we process a video into streamable pieces?",
                    "Как превратить видео в кусочки для стриминга?"),
             text=("Some words first. A codec compresses video (H.264, for example). A container is a file "
                   "format that holds video, audio and metadata (MP4, for example). Bitrate is the number of "
                   "bits per second. A bigger resolution means a bigger bitrate. A \"video format\" here means "
                   "a codec and container pair.\n\n"
                   "The pipeline, step by step:\n\n"
                   "- Split the original into segments (tools like ffmpeg do this).\n"
                   "- Transcode each segment into every needed format. Also handle audio and, if you want, "
                   "make a transcript. These steps are independent for each segment, so they run in "
                   "parallel on many workers. Transcoding is the heavy, CPU-bound part.\n"
                   "- Create manifest files: one primary manifest that lists the quality levels, and one media "
                   "manifest per level that lists its segments.\n"
                   "- Mark the video as ready.\n\n"
                   "The steps form a DAG with fan-out (one video becomes many segments) and fan-in (all "
                   "segments finish, then manifests are made). An orchestrator such as Temporal tracks the "
                   "graph and hands work to workers. Intermediate files live in S3, and workers pass only "
                   "URLs.",
                   "Сначала слова. Кодек сжимает видео (например, H.264). Контейнер - формат файла, в котором "
                   "лежат видео, звук и метаданные (например, MP4). Bitrate - число бит в секунду. Больше "
                   "разрешение - больше bitrate. \"Формат видео\" здесь значит пару кодек и контейнер.\n\n"
                   "Конвейер по шагам:\n\n"
                   "- Нарезать оригинал на сегменты (это делают инструменты вроде ffmpeg).\n"
                   "- Транскодировать каждый сегмент во все нужные форматы. Заодно обработать звук и, если "
                   "хочется, сделать транскрипт. Эти шаги независимы для каждого сегмента, поэтому "
                   "выполняются параллельно на многих рабочих узлах. Транскодирование - самая тяжёлая часть, "
                   "она упирается в процессор.\n"
                   "- Создать manifest-файлы: один основной со списком уровней качества и по одному "
                   "медиа-manifest на уровень со списком его сегментов.\n"
                   "- Пометить видео как готовое.\n\n"
                   "Шаги образуют DAG с разветвлением (одно видео превращается во много сегментов) и "
                   "слиянием (все сегменты готовы, затем делаются manifest). Оркестратор вроде Temporal "
                   "следит за графом и раздаёт работу рабочим узлам. Промежуточные файлы лежат в S3, а "
                   "рабочие передают только ссылки."),
             points=[
                 ("Faster uploads: the client can cut the video into segments while uploading, so the "
                  "backend starts processing before the upload ends.",
                  "Ускорение загрузки: клиент может резать видео на сегменты прямо во время загрузки, и "
                  "бэкенд начнёт обработку до конца загрузки."),
                 ("Scale the workers with the queue length of waiting jobs.",
                  "Масштабируйте рабочие узлы по длине очереди ожидающих задач."),
             ]),
        dict(title=("How do we support resumable uploads?", "Как поддержать загрузку с докачкой?"),
             text=("The client splits the file into chunks of 5 to 10 MB. For each chunk it computes a "
                   "fingerprint (a hash of the bytes). Then:\n\n"
                   "- The client tells the backend the list of chunks. Each starts as `NotUploaded` in "
                   "`VideoMetadata`.\n"
                   "- The client uploads each chunk to S3 with its presigned URL. S3 answers with a part "
                   "number and an `ETag` (a fingerprint it computed).\n"
                   "- The client reports that to the backend. The backend checks the ETag with S3 and marks "
                   "the chunk `Uploaded`.\n"
                   "- After the last chunk, the client calls `CompleteMultipartUpload`. S3 emits one event "
                   "that starts processing.\n\n"
                   "If the connection drops, the client fetches `VideoMetadata`, sees which chunks are "
                   "`Uploaded` and sends only the missing ones. S3's multipart upload gives this out of the "
                   "box, but you should be able to explain the steps.",
                   "Клиент режет файл на части по 5-10 МБ. Для каждой части считает fingerprint (хеш байтов). "
                   "Дальше:\n\n"
                   "- Клиент сообщает бэкенду список частей. В `VideoMetadata` каждая начинается как "
                   "`NotUploaded`.\n"
                   "- Клиент загружает каждую часть в S3 по её presigned URL. S3 отвечает номером части и "
                   "`ETag` (отпечатком, который он посчитал).\n"
                   "- Клиент сообщает это бэкенду. Бэкенд сверяет ETag с S3 и помечает часть `Uploaded`.\n"
                   "- После последней части клиент вызывает `CompleteMultipartUpload`. S3 присылает одно "
                   "событие, которое запускает обработку.\n\n"
                   "Если связь оборвалась, клиент берёт `VideoMetadata`, видит, какие части уже `Uploaded`, и "
                   "отправляет только недостающие. Multipart upload в S3 даёт это из коробки, но вы должны "
                   "уметь объяснить шаги."),
             points=[
                 ("This tracks the progress of the original upload only. Processing has its own status.",
                  "Так отслеживается прогресс только исходной загрузки. У обработки свой статус."),
             ]),
        dict(title=("How do we scale to 1M uploads and 100M views a day?",
                    "Как масштабироваться до 1 млн загрузок и 100 млн просмотров в день?"),
             text=("Go through each part and ask \"what breaks first?\"\n\n"
                   "- Video service: stateless, many copies behind a load balancer.\n"
                   "- Metadata database: Cassandra partitioned by `videoId` spreads writes evenly. A very "
                   "popular video makes one partition hot. Fix: more replicas for reads and a cache in front "
                   "that holds popular metadata.\n"
                   "- Processing service: has a queue inside that absorbs upload bursts. The length of the "
                   "queue decides how many workers to run.\n"
                   "- S3: scales very well, but a bucket lives in one region. A viewer on the other side of "
                   "the planet gets a slow download.\n\n"
                   "For that last point use a CDN. It keeps copies of popular segments and manifests on edge "
                   "servers near viewers, so the bytes travel a short distance. 100M views per day are "
                   "dominated by a small set of popular videos, so a CDN has a high hit rate and saves our "
                   "storage and bandwidth.",
                   "Идём по каждой части и спрашиваем \"что сломается первым?\"\n\n"
                   "- Сервис видео: без состояния, много копий за балансировщиком.\n"
                   "- База метаданных: Cassandra с разбиением по `videoId` равномерно распределяет записи. "
                   "Очень популярное видео делает одну партицию горячей. Решение: больше реплик для чтения и "
                   "кэш перед базой с популярными метаданными.\n"
                   "- Сервис обработки: внутри очередь, которая поглощает всплески загрузок. Длина очереди "
                   "определяет, сколько рабочих запускать.\n"
                   "- S3: масштабируется очень хорошо, но бакет живёт в одном регионе. Зритель на другой "
                   "стороне планеты получит медленную загрузку.\n\n"
                   "Для последнего пункта используйте CDN. Он хранит копии популярных сегментов и manifest "
                   "на edge-серверах рядом со зрителями, поэтому байты проходят короткий путь. Среди 100 млн "
                   "просмотров в день преобладает небольшой набор популярных видео, так что у CDN высокий "
                   "процент попаданий, и он экономит наше хранилище и канал."),
             points=[
                 ("Keep the CDN in front of both segments and manifests, so the first request is fast too.",
                  "Ставьте CDN перед сегментами и перед manifest, чтобы и первый запрос был быстрым."),
                 ("Resume where the user left off needs one more record per user and video. Mention it if "
                  "asked.",
                  "Продолжить с места остановки - это ещё одна запись на пользователя и видео. Упомяните "
                  "это, если спросят."),
             ]),
    ],
    hints=[
        ("Where do the bytes of a 10 GB video go if they pass through your application servers?",
         "Куда уходят байты видео на 10 ГБ, если они идут через ваши серверы приложения?"),
        ("What do you store so that a client can download only a part of a video?",
         "Что нужно хранить, чтобы клиент мог скачать только часть видео?"),
        ("The viewer's network gets worse in the middle of the video. What can the player do?",
         "У зрителя ухудшилась сеть посреди видео. Что может сделать плеер?"),
        ("An upload dies at 90%. What do you need to know to continue instead of starting over?",
         "Загрузка оборвалась на 90%. Что нужно знать, чтобы продолжить, а не начинать заново?"),
    ],
    rubric=[
        ("Junior: upload and watch endpoints, blob storage for video, a database for metadata.",
         "Начинающий: запросы загрузки и просмотра, blob-хранилище для видео, база для метаданных."),
        ("Mid-level: direct multipart upload with presigned URLs, segments and several formats, playback by "
         "segments.",
         "Middle: прямая multipart-загрузка по presigned URL, сегменты и несколько форматов, "
         "воспроизведение по сегментам."),
        ("Senior: manifest files and adaptive bitrate streaming, a DAG for processing with parallel "
         "transcoding, resumable uploads with chunk tracking.",
         "Senior: manifest-файлы и адаптивный стриминг, DAG для обработки с параллельным транскодированием, "
         "докачка загрузки с отслеживанием частей."),
        ("Staff: CDN and hot-video strategy, pipelined upload and processing, queue-driven autoscaling, and "
         "clear numbers for each choice.",
         "Staff: CDN и стратегия для горячих видео, конвейер загрузки и обработки, автомасштабирование по "
         "очереди и чёткие цифры для каждого выбора."),
    ],
    pitfalls=[
        ("Sending video bytes through application servers or storing them in a database.",
         "Пропускать байты видео через серверы приложения или хранить их в базе."),
        ("Storing only the original file, so clients cannot download a part or pick a quality.",
         "Хранить только оригинал: клиент не может скачать часть или выбрать качество."),
        ("Forgetting the manifest, so the player has no way to find or switch segments.",
         "Забыть про manifest: плеер не может найти сегменты или переключаться между ними."),
        ("Ignoring the CDN, so every view comes from one region's storage.",
         "Игнорировать CDN: каждый просмотр идёт из хранилища одного региона."),
    ],
    followups=[
        ("How would you count views for each video at this scale?",
         "Как бы вы считали просмотры каждого видео в таком масштабе?"),
        ("How would you add search over titles and descriptions?",
         "Как бы вы добавили поиск по названиям и описаниям?"),
        ("How would you reduce the cost of storing all formats of videos nobody watches?",
         "Как бы вы снизили стоимость хранения всех форматов видео, которые никто не смотрит?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0.5, "Client", "client"), "v": (1, 0, "Video service", "worker"),
                       "m": (2, 0, "Metadata DB", "db"), "s": (2, 1.4, "S3 storage", "blob")},
                      [("c", "v", "1. URL", ""), ("v", "m", "", "both"), ("c", "s", "2. chunks", ""),
                       ("v", "s", "", "dash")], cw=170, bh=50),
             caption=("Upload: the client gets a presigned URL from the Video service and sends the file "
                      "directly to S3. The service only handles metadata.",
                      "Загрузка: клиент получает presigned URL от сервиса видео и отправляет файл прямо в S3. "
                      "Сервис занимается только метаданными."),
             after=2),
        dict(svg=arch({"s": (0, 0, "S3 original", "blob"), "sp": (1, 0, "Split into\nsegments", "worker"),
                       "t1": (2, 0, "Transcode\nsegment 1", "worker"), "t2": (2, 1, "Transcode\nsegment 2", "worker"),
                       "t3": (2, 2, "Transcode\nsegment N", "worker"), "mf": (3, 1, "Make manifests", "worker"),
                       "o": (4, 1, "S3 output", "blob")},
                      [("s", "sp"), ("sp", "t1"), ("sp", "t2"), ("sp", "t3"), ("t1", "mf"), ("t2", "mf"),
                       ("t3", "mf"), ("mf", "o")], cw=125, bw=102, bh=50),
             caption=("The processing DAG: split once, transcode all segments in parallel, then build the "
                      "manifests (fan-out, then fan-in).",
                      "DAG обработки: нарезаем один раз, транскодируем все сегменты параллельно, затем "
                      "строим manifest (разветвление, затем слияние)."),
             after="d1"),
        dict(svg=arch({"c": (0, 1, "Player", "client"), "cdn": (1, 1, "CDN edge\n(cached)", "cache"),
                       "s3": (2, 1, "S3 storage", "blob"), "api": (1, 0, "Video service", "worker"),
                       "m": (2, 0, "Metadata DB", "db")},
                      [("c", "api", "1. metadata", ""), ("api", "m", "", "both"), ("c", "cdn", "2. manifest,\nsegments", "both"),
                       ("cdn", "s3", "on miss", "dash")], cw=170, bw=112, bh=50),
             caption=("Watching: the player gets metadata, then fetches the manifest and segments from the CDN "
                      "edge. Only a miss reaches S3.",
                      "Просмотр: плеер получает метаданные, затем забирает manifest и сегменты с edge CDN. До "
                      "S3 доходит только промах."),
             after="d3"),
        dict(svg=manifest_fig(),
             caption=("Adaptive streaming: each column is a 4-second segment available in 3 qualities. The "
                      "player picks one per segment (dark cells) and switches when the network changes.",
                      "Адаптивный стриминг: каждый столбец - сегмент по 4 секунды, доступный в 3 качествах. "
                      "Плеер выбирает по одному на сегмент (тёмные клетки) и переключается, когда меняется "
                      "сеть."),
             after=3),
        dict(svg=sequence(["Client", "Video service", "S3"],
                          [(0, 1, "metadata + chunk list"), (1, 0, "presigned URLs", "dash"),
                           (0, 2, "upload chunk 1, 2, 3"), (2, 0, "ETag per chunk", "dash"),
                           (0, 1, "PATCH chunk Uploaded"), (0, 2, "CompleteMultipartUpload"),
                           (2, 1, "event: start processing", "dash")]),
             caption=("Resumable upload. If the client drops after chunk 2, it asks for the metadata, sees "
                      "chunks 1 and 2 as Uploaded and sends only chunk 3 onward.",
                      "Загрузка с докачкой. Если клиент отвалился после части 2, он берёт метаданные, видит "
                      "части 1 и 2 как Uploaded и отправляет только часть 3 и далее."),
             after="d2"),
    ],
)
