"""Design WhatsApp (medium). Chat servers, WebSockets, inbox, pub/sub routing, multi-device. Pairs are (EN, RU)."""
from figs import *
from sdfigs import *

TOPIC = dict(
    level="Medium",
    group="Classic designs",
    topics=["WhatsApp", "WebSocket", "Pub/Sub", "Offline delivery"],
    title=("Design WhatsApp", "Дизайн WhatsApp"),
    statement=(
        "Design a chat app like WhatsApp. Users create chats of 2 to 100 people, send text and media, and "
        "receive messages in real time. If a user is offline, the message waits and is delivered when they "
        "come back, for up to 30 days.\n\n"
        "Messages should not sit on our servers longer than needed.",
        "Спроектируйте мессенджер вроде WhatsApp. Пользователи создают чаты на 2-100 человек, отправляют текст "
        "и медиа и получают сообщения в реальном времени. Если пользователь не в сети, сообщение ждёт и "
        "доставляется, когда он вернётся, - до 30 дней.\n\n"
        "Сообщения не должны лежать на наших серверах дольше, чем нужно.",
    ),
    examples="""\
Scale / Масштаб:
  1B users, 200M online at once / 1 млрд пользователей, 200 млн в сети одновременно
  ~20 messages per active user per day / ~20 сообщений на активного пользователя в день
  delivery < 500 ms to online users / доставка < 500 мс онлайн-пользователям
  chats of 2 to 100 people, up to 30 days of storage / чаты на 2-100 человек, хранение до 30 дней""",
    clarify=[
        ("What is in scope? Group chats (limit 100), sending and receiving messages, delivery to people who "
         "were offline (up to 30 days) and media. Calls, business accounts and sign-up are out of scope.",
         "Что входит в задачу? Групповые чаты (до 100), отправка и получение сообщений, доставка тем, кто был "
         "не в сети (до 30 дней), и медиа. Звонки, бизнес-аккаунты и регистрация - за рамками."),
        ("Are most chats 1-to-1? Yes. A 1-to-1 chat is just a chat with 2 people, so we design for the general "
         "case and 1-to-1 comes for free.",
         "Большинство чатов один на один? Да. Чат на двоих - это просто чат из 2 человек, поэтому проектируем "
         "общий случай, а чат один на один получается сам."),
        ("Must a message never be lost? Yes. We guarantee delivery. The client confirms receipt with an "
         "acknowledgement (ack).",
         "Нельзя терять сообщения? Да. Мы гарантируем доставку. Клиент подтверждает получение "
         "подтверждением (ack)."),
        ("Does a user have several devices? Yes: phone, laptop, tablet. We add this after the basics.",
         "У пользователя несколько устройств? Да: телефон, ноутбук, планшет. Добавим это после основы."),
    ],
    requirements=dict(
        functional=[
            ("Create group chats with several participants (limit 100).",
             "Создавать групповые чаты с несколькими участниками (до 100)."),
            ("Send and receive messages.", "Отправлять и получать сообщения."),
            ("Receive messages that were sent while the user was offline (up to 30 days).",
             "Получать сообщения, отправленные, пока пользователь был не в сети (до 30 дней)."),
            ("Send and receive media (photos, video, files).",
             "Отправлять и получать медиа (фото, видео, файлы)."),
        ],
        nonfunctional=[
            ("Messages reach online users in under 500 ms.",
             "Сообщения доходят до онлайн-пользователей быстрее 500 мс."),
            ("Delivery is guaranteed: messages are not lost.", "Доставка гарантирована: сообщения не теряются."),
            ("Billions of users and high throughput.", "Миллиарды пользователей и высокая пропускная способность."),
            ("Messages are kept on our servers no longer than necessary.",
             "Сообщения хранятся на наших серверах не дольше необходимого."),
            ("The system survives failures of single components.",
             "Система переживает отказ отдельных компонентов."),
        ],
        estimates=[
            ("Message rate: 200M active users x 20 messages = 4B per day. 4B / 100,000 seconds (a day rounded "
             "to 100K seconds) = about 40,000 messages per second.",
             "Поток сообщений: 200 млн активных пользователей x 20 сообщений = 4 млрд в день. 4 млрд / "
             "100 000 секунд (сутки, округлённые до 100 тысяч секунд) = около 40 000 сообщений в секунду."),
            ("Writes: each 1-to-1 message is written twice (the Messages table and the recipient's Inbox), "
             "so about 80,000 writes per second. Group chats add more. This is easy for a key-value "
             "store like DynamoDB.",
             "Записи: каждое сообщение один на один пишется дважды (таблица сообщений и Inbox получателя), "
             "то есть около 80 000 записей в секунду. Группы добавляют ещё. Для key-value хранилища вроде "
             "DynamoDB это легко."),
            ("Connections: 200M users online. If one chat server holds about 1M open connections, we need "
             "200M / 1M = about 200 servers. WhatsApp famously ran 1 to 2M connections per host.",
             "Соединения: 200 млн пользователей в сети. Если один чат-сервер держит около 1 млн открытых "
             "соединений, нужно 200 млн / 1 млн = около 200 серверов. WhatsApp, как известно, держал "
             "1-2 млн соединений на хост."),
            ("Storage in the \"one Kafka topic per user\" idea: 1B topics x about 50 KB overhead = 50 TB "
             "before a single message. This is why that idea fails.",
             "Хранение в идее \"один топик Kafka на пользователя\": 1 млрд топиков x около 50 КБ служебных "
             "данных = 50 ТБ ещё до первого сообщения. Поэтому эта идея не работает."),
        ],
    ),
    api=dict(
        text=("A chat sends and receives small messages all the time, so a normal request-response REST API "
              "is a poor fit. We use a WebSocket: one long-lived two-way connection between the app and the "
              "server, over TLS. Both sides can send at any time. Below are the commands the client sends "
              "(`->`) and receives (`<-`). Each received command is acknowledged by the client with "
              "`RECEIVED` so we know it arrived.",
              "Чат всё время шлёт и получает мелкие сообщения, поэтому обычный REST по схеме "
              "запрос-ответ подходит плохо. Берём WebSocket: одно долгоживущее двустороннее соединение между "
              "приложением и сервером, поверх TLS. Любая сторона может писать в любой момент. Ниже команды, "
              "которые клиент отправляет (`->`) и получает (`<-`). Каждую полученную команду клиент "
              "подтверждает ответом `RECEIVED`, чтобы мы знали, что она дошла."),
        code="""\
-> createChat   { participants[], name }                  => { chatId }
-> sendMessage  { chatId, message, attachments[] }        => { status, messageId }
-> getAttachmentTarget { }                                => { presigned_url }   (upload media)
-> modifyChatParticipants { chatId, userId, ADD|REMOVE }  => SUCCESS | FAILURE

<- newMessage   { chatId, userId, message, attachments[] }   client replies RECEIVED
<- chatUpdate   { chatId, participants[] }                   client replies RECEIVED""",
    ),
    data_model=dict(
        text=("Chats and who is in them, all messages, and one Inbox per client with the ids of messages not yet "
              "delivered. DynamoDB or a similar key-value store fits. Each item gets a TTL of 30 days so old "
              "data deletes itself.",
              "Чаты и кто в них состоит, все сообщения и по одному Inbox на клиент с id ещё не доставленных "
              "сообщений. Подходит DynamoDB или похожее key-value хранилище. У каждой записи TTL 30 дней, "
              "поэтому старые данные удаляются сами."),
        code="""\
Chat             chatId PK, name
ChatParticipant  chatId (partition key), participantId (sort key)
                 + index: participantId -> chatId   (all chats of a user)
Message          messageId PK, chatId, senderId, body, attachments, created_at   (TTL 30 days)
Inbox            clientId (partition key), messageId (sort key)                   (TTL 30 days)
Clients          userId (partition key), clientId   (a few devices per user)""",
    ),
    solutions=[
        dict(name=("Weak: one chat server with an in-memory map", "Слабо: один чат-сервер с картой в памяти"),
             text=("One Chat server behind a load balancer holds all WebSockets. In memory it keeps a hash map "
                   "`userId -> connection`. To send a message it reads the chat's participants from the "
                   "database and writes the message to each participant's connection.\n\n"
                   "Good to explain the mechanics. Say aloud that it cannot scale.",
                   "Один чат-сервер за балансировщиком держит все WebSocket. В памяти у него хеш-таблица "
                   "`userId -> соединение`. Чтобы отправить сообщение, он читает участников чата из базы и "
                   "пишет сообщение в соединение каждого.\n\n"
                   "Это удобно, чтобы объяснить механику. Скажите вслух, что так не масштабируется."),
             points=[
                 ("Messages for offline users are lost: nothing is stored.",
                  "Сообщения для оффлайн-пользователей теряются: ничего не сохраняется."),
                 ("One machine cannot hold 200M connections.", "Одна машина не удержит 200 млн соединений."),
                 ("If the server restarts, every user is disconnected and in-flight messages vanish.",
                  "Если сервер перезапустится, все пользователи отключатся, а сообщения в пути исчезнут."),
             ]),
        dict(name=("Good: durable Inbox with acks, media via presigned URLs",
                   "Хорошо: надёжный Inbox с подтверждениями, медиа через presigned URL"),
             text=("Store every message in a Messages table and also put an entry into each recipient's Inbox. "
                   "If the recipient is online, push the message through the WebSocket. When the client sends "
                   "an ack, delete the Inbox entry. If the recipient is offline, the entry stays. On "
                   "reconnect the client gets everything from its Inbox. TTL cleans up after 30 days.\n\n"
                   "Media goes the other way. The app asks the Chat server for a presigned URL (a temporary "
                   "link that lets the app upload straight to blob storage like S3, without the Chat server "
                   "touching the file). It then sends the message with a link to the media.",
                   "Каждое сообщение сохраняем в таблицу сообщений и ещё кладём запись в Inbox каждого "
                   "получателя. Если получатель онлайн, пушим сообщение по WebSocket. Когда клиент присылает "
                   "ack, удаляем запись из Inbox. Если получатель оффлайн, запись остаётся. При "
                   "переподключении клиент получает всё из своего Inbox. TTL чистит всё через 30 дней.\n\n"
                   "Медиа идёт другим путём. Приложение просит у чат-сервера presigned URL (временную ссылку, "
                   "которая позволяет загрузить файл прямо в blob-хранилище вроде S3, минуя чат-сервер). "
                   "Затем отправляет сообщение со ссылкой на медиа."),
             points=[
                 ("The delivery guarantee comes from \"write first, delete only after ack\".",
                  "Гарантия доставки получается из правила \"сначала записать, удалить только после ack\"."),
                 ("Sending media through the database or the Chat server wastes bandwidth and does not suit "
                  "big binary blobs.",
                  "Отправка медиа через базу или чат-сервер тратит канал и не подходит для больших двоичных "
                  "файлов."),
                 ("Still a single host: the sender and recipient must be on the same server.",
                  "Всё ещё один хост: отправитель и получатель должны быть на одном сервере."),
             ]),
        dict(name=("Strong: many chat servers routed by pub/sub, per-device inboxes",
                   "Сильно: много чат-серверов, маршрутизация через pub/sub, Inbox на устройство"),
             text=("Run about 200 Chat servers behind an L4 load balancer. When a user connects, the server "
                   "subscribes to a Redis Pub/Sub channel named after that user. To deliver a message, the "
                   "sender's server first writes it to the Messages table and the Inboxes (durable), returns "
                   "success to the sender and then publishes it to each recipient's channel (best effort). "
                   "Whichever server holds the recipient's connection receives it and forwards it.\n\n"
                   "If the publish is lost, nothing is lost: the Inbox still has the message. Add a Clients "
                   "table so each device has its own Inbox. Close dead WebSockets quickly using ack "
                   "timeouts.",
                   "Запускаем около 200 чат-серверов за L4-балансировщиком. Когда пользователь подключается, "
                   "сервер подписывается на канал Redis Pub/Sub с именем этого пользователя. Чтобы доставить "
                   "сообщение, сервер отправителя сначала записывает его в таблицу сообщений и Inbox "
                   "(надёжно), возвращает отправителю успех и затем публикует в канал каждого получателя "
                   "(по возможности). Тот сервер, на котором висит соединение получателя, получает "
                   "сообщение и пересылает его.\n\n"
                   "Если публикация потерялась, ничего не потеряно: сообщение всё ещё лежит в Inbox. "
                   "Добавляем таблицу Clients, чтобы у каждого устройства был свой Inbox. Мёртвые WebSocket "
                   "быстро закрываем по таймауту ack."),
             points=[
                 ("Pub/Sub adds a few milliseconds and is at-most-once, but the Inbox protects delivery.",
                  "Pub/Sub добавляет несколько миллисекунд и работает по принципу \"не больше одного раза\", "
                  "но доставку защищает Inbox."),
                 ("Redis Pub/Sub keeps no messages. Only a light list of subscribers lives in memory.",
                  "Redis Pub/Sub не хранит сообщения. В памяти живёт только лёгкий список подписчиков."),
                 ("Trade-off: every chat server connects to the Redis cluster, so keep the number of "
                  "machines modest by using big servers.",
                  "Компромисс: каждый чат-сервер соединяется с кластером Redis, поэтому держите число машин "
                  "умеренным, используя мощные серверы."),
             ]),
    ],
    deep_dives=[
        dict(title=("How do we deliver a message when users sit on different servers?",
                    "Как доставить сообщение, если пользователи сидят на разных серверах?"),
             text=("With 200 servers, A may be on server 1 and B on server 7. Server 1 does not have B's "
                   "connection. Options:\n\n"
                   "Just a load balancer: broken. The server that gets the message cannot reach all "
                   "recipients.\n\n"
                   "One Kafka topic per user: each server subscribes to its users' topics. It fails at scale: "
                   "Kafka pays about 50 KB per topic, so 1B users cost 50 TB.\n\n"
                   "Consistent hashing: the user id decides which server a user must connect to, so everybody "
                   "knows who owns whom. A registry (ZooKeeper or etcd) keeps the map. Servers call each "
                   "other directly. It works but is hard to operate: every server talks to every other, "
                   "and adding servers needs careful moving of connections.\n\n"
                   "Redis Pub/Sub: the simplest good answer. Each server subscribes to `user:{id}` for every "
                   "connected user. Publishing to that channel reaches whichever server has the user.",
                   "При 200 серверах A может сидеть на сервере 1, а B на сервере 7. У сервера 1 нет "
                   "соединения B. Варианты:\n\n"
                   "Просто балансировщик: не работает. Сервер, получивший сообщение, не дотянется до всех "
                   "получателей.\n\n"
                   "Один топик Kafka на пользователя: каждый сервер подписывается на топики своих "
                   "пользователей. На масштабе ломается: Kafka тратит около 50 КБ на топик, и 1 млрд "
                   "пользователей стоят 50 ТБ.\n\n"
                   "Консистентное хеширование: id пользователя определяет, на какой сервер ему подключаться, "
                   "поэтому все знают, кто чей. Карту хранит реестр (ZooKeeper или etcd). Серверы звонят "
                   "друг другу напрямую. Работает, но тяжело в эксплуатации: каждый сервер общается с "
                   "каждым, а добавление серверов требует аккуратного переноса соединений.\n\n"
                   "Redis Pub/Sub: самый простой хороший ответ. Каждый сервер подписывается на "
                   "`user:{id}` для каждого подключённого пользователя. Публикация в этот канал доходит до "
                   "того сервера, на котором сидит пользователь."),
             points=[
                 ("Per-user channels or per-chat channels? For 1-to-1 chats with a user in about 250 chats, "
                  "per-user is better: 1 subscription per user instead of 250.",
                  "Каналы на пользователя или на чат? Для чатов один на один, когда пользователь состоит "
                  "примерно в 250 чатах, лучше на пользователя: 1 подписка вместо 250."),
                 ("For a 100-person chat, per-user means 99 publishes per message. A smart hybrid: use a "
                  "chat channel for big chats (above about 25 people) and user channels for the rest.",
                  "В чате на 100 человек \"канал на пользователя\" - это 99 публикаций на сообщение. Умный "
                  "гибрид: канал чата для больших чатов (больше 25 человек) и каналы пользователей для "
                  "остальных."),
             ]),
        dict(title=("How do we handle several devices per user?",
                    "Как обработать несколько устройств у одного пользователя?"),
             text=("A phone got the message, but the laptop was switched off. When the laptop wakes up, it must "
                   "get the same message. So delivery is per device, not per user.\n\n"
                   "Changes to the design:\n\n"
                   "- A `Clients` table maps `userId` to its devices.\n"
                   "- When we look up participants of a chat, we expand each user into their devices.\n"
                   "- The Inbox is per client: one entry for the phone and one for the laptop. Each is "
                   "deleted when that device acks.\n"
                   "- Pub/Sub does not change: the channel is still by user, and each server forwards to all "
                   "devices of that user connected to it.\n\n"
                   "Limit devices (say 3 per account) to keep storage and write rate under control, and "
                   "deactivate devices that were never seen for a long time.",
                   "Телефон получил сообщение, а ноутбук был выключен. Когда ноутбук включится, он должен "
                   "получить то же сообщение. Значит, доставка идёт на устройство, а не на пользователя.\n\n"
                   "Что меняется в дизайне:\n\n"
                   "- Таблица `Clients` сопоставляет `userId` его устройствам.\n"
                   "- Когда мы ищем участников чата, каждого пользователя раскрываем в его устройства.\n"
                   "- Inbox - на клиента: одна запись для телефона и одна для ноутбука. Каждая удаляется, "
                   "когда это устройство пришлёт ack.\n"
                   "- Pub/Sub не меняется: канал по-прежнему на пользователя, и каждый сервер пересылает "
                   "всем устройствам этого пользователя, которые к нему подключены.\n\n"
                   "Ограничьте число устройств (скажем, 3 на аккаунт), чтобы держать хранилище и поток "
                   "записей под контролем, и отключайте устройства, которых давно не видели."),
             points=[
                 ("Multiple devices multiply Inbox writes. Another reason for the limit.",
                  "Несколько устройств умножают записи в Inbox. Ещё одна причина для лимита."),
             ]),
        dict(title=("What if a WebSocket silently dies?", "Что если WebSocket тихо умер?"),
             text=("On a bad network the socket can look open but be dead. TCP keepalive may need minutes to "
                   "notice, which is too slow for chat.\n\n"
                   "Do nothing special: the user may stare at a \"connected\" app that is dead. Not acceptable.\n\n"
                   "Better: use the ack we already have. After the server sends `newMessage`, it waits for "
                   "`RECEIVED` for about 0.5 to 2 seconds. If it does not come, retry. After a few failed "
                   "retries, close the socket. The client reconnects and fetches its Inbox.\n\n"
                   "Gap: this notices a dead socket only when we send something. A quiet connection may stay "
                   "dead for a while. Add a heartbeat: a tiny ping every N seconds in each direction. No "
                   "pong in time means dead. Close it and let the client reconnect.",
                   "В плохой сети сокет может выглядеть открытым, но быть мёртвым. TCP keepalive может "
                   "замечать это минутами, а для чата это слишком долго.\n\n"
                   "Ничего не делать: пользователь может смотреть на \"подключённое\" приложение, которое "
                   "мертво. Недопустимо.\n\n"
                   "Лучше: использовать уже имеющийся ack. После отправки `newMessage` сервер ждёт "
                   "`RECEIVED` примерно от 0,5 до 2 секунд. Не пришёл - повторяем. После нескольких "
                   "неудачных повторов закрываем сокет. Клиент переподключается и забирает свой Inbox.\n\n"
                   "Пробел: так мы замечаем мёртвый сокет, только когда что-то отправляем. Тихое соединение "
                   "может оставаться мёртвым какое-то время. Добавьте heartbeat: крошечный ping раз в N "
                   "секунд в обе стороны. Нет pong вовремя - соединение мёртвое. Закрываем, клиент "
                   "переподключается."),
             points=[
                 ("When many users reconnect at once after a server restart, spread them out with random "
                  "delays so they do not all arrive in the same second (a thundering herd).",
                  "Когда после перезапуска сервера переподключается много пользователей, разведите их "
                  "случайными задержками, чтобы они не пришли в одну секунду (thundering herd)."),
             ]),
    ],
    hints=[
        ("If the recipient is offline, where does the message wait? When can it be deleted?",
         "Если получатель не в сети, где ждёт сообщение? Когда его можно удалить?"),
        ("Why can a plain load balancer not route a message to the right chat server?",
         "Почему обычный балансировщик не может направить сообщение на нужный чат-сервер?"),
        ("Why does \"one Kafka topic per user\" break at a billion users? Do the arithmetic.",
         "Почему \"один топик Kafka на пользователя\" ломается на миллиарде пользователей? Посчитайте."),
        ("Which should be written first, the durable copy or the real-time push? Why?",
         "Что нужно записывать первым: надёжную копию или real-time пуш? Почему?"),
    ],
    rubric=[
        ("Junior: WebSocket idea, a database with chats and messages, a user-to-connection map on one server.",
         "Начинающий: идея WebSocket, база с чатами и сообщениями, карта пользователь-соединение на одном "
         "сервере."),
        ("Mid-level: adds an Inbox and acks for offline delivery, uses presigned URLs for media, notices that "
         "one server is not enough.",
         "Middle: добавляет Inbox и ack для оффлайн-доставки, использует presigned URL для медиа, замечает, "
         "что одного сервера мало."),
        ("Senior: routes between servers with pub/sub and justifies it against Kafka and hashing; orders "
         "durable write before push; handles multi-device.",
         "Senior: маршрутизирует между серверами через pub/sub и обосновывает выбор против Kafka и "
         "хеширования; ставит надёжную запись раньше пуша; обрабатывает несколько устройств."),
        ("Staff: per-user vs per-chat channels with numbers, hybrid for big chats, heartbeats, reconnect "
         "storms and TTL data policy.",
         "Staff: каналы на пользователя против каналов на чат с цифрами, гибрид для больших чатов, heartbeat, "
         "шторм переподключений и политика TTL."),
    ],
    pitfalls=[
        ("Publishing to pub/sub first and writing to storage later: a crash loses the message.",
         "Сначала публиковать в pub/sub и лишь потом писать в хранилище: при сбое сообщение теряется."),
        ("Deleting the Inbox entry when the server sends, not when the client acks.",
         "Удалять запись из Inbox, когда сервер отправил, а не когда клиент прислал ack."),
        ("Passing media through the Chat server or the database.",
         "Пропускать медиа через чат-сервер или базу данных."),
        ("Putting a plain load balancer in front of many chat servers with no routing between them.",
         "Ставить обычный балансировщик перед многими чат-серверами без маршрутизации между ними."),
    ],
    followups=[
        ("How would you add read receipts and \"typing...\" indicators?",
         "Как бы вы добавили отметки о прочтении и индикатор \"печатает...\"?"),
        ("How would end-to-end encryption change the design?",
         "Как сквозное шифрование изменило бы дизайн?"),
        ("How would you support channels with a million subscribers?",
         "Как бы вы поддержали каналы с миллионом подписчиков?"),
    ],
    figures=[
        dict(svg=arch({"c": (0, 0, "Phone app", "client"), "lb": (1, 0, "L4 load\nbalancer", "lb"),
                       "s": (2, 0, "Chat server\n(user -> socket)", "worker"), "d": (3, 0, "Database", "db")},
                      [("c", "lb", "", "both"), ("lb", "s", "", "both"), ("s", "d", "", "both")],
                      cw=150, bw=108, bh=48),
             caption=("One Chat server keeps a map from each user to a WebSocket and reads chats from a "
                      "database.",
                      "Один чат-сервер хранит карту \"пользователь - WebSocket\" и читает чаты из базы."),
             after=1),
        dict(svg=sequence(["Sender", "Chat server", "Database", "Recipient"],
                          [(0, 1, "sendMessage"), (1, 2, "save Message + Inbox"), (1, 0, "SUCCESS + id", "dash"),
                           (1, 3, "newMessage"), (3, 1, "RECEIVED (ack)", "dash"), (1, 2, "delete Inbox entry")]),
             caption=("Durable delivery: write first, push second, delete the Inbox entry only after the ack. "
                      "An offline recipient simply gets the message later from the Inbox.",
                      "Надёжная доставка: сначала запись, потом пуш, запись из Inbox удаляем только после ack. "
                      "Оффлайн-получатель просто получит сообщение позже из Inbox."),
             after=2),
        dict(svg=arch({"a": (0, 0, "User A", "client"), "b": (0, 2, "User B", "client"),
                       "s1": (1, 0, "Chat server 1", "worker"), "s2": (1, 2, "Chat server 2", "worker"),
                       "r": (2, 1, "Redis Pub/Sub\nchannel user:B", "cache"),
                       "d": (3, 1, "Messages +\nInbox", "db")},
                      [("a", "s1", "WebSocket", "both"), ("b", "s2", "WebSocket", "both"),
                       ("s1", "r", "2. publish"), ("r", "s2", "3. deliver"), ("s1", "d", "1. save first", "dash")],
                      cw=165, bh=52),
             caption=("Routing across servers. Server 2 subscribed to the channel for user B when B connected. "
                      "Server 1 saves the message first, then publishes to that channel.",
                      "Маршрутизация между серверами. Сервер 2 подписался на канал пользователя B, когда B "
                      "подключился. Сервер 1 сначала сохраняет сообщение, затем публикует в этот канал."),
             after=3),
        dict(svg=table([["Inbox key", "messageId", "state"],
                        ["phone-A1", "m101", "waiting"], ["phone-A1", "m102", "waiting"],
                        ["laptop-A2", "m101", "waiting"]], cw=130, ch=28),
             caption=("Per-device Inbox: the same message m101 has one entry per device. Each entry is deleted "
                      "after that device acks, or expires after 30 days.",
                      "Inbox на устройство: у одного сообщения m101 по записи на каждое устройство. Запись "
                      "удаляется после ack этого устройства или истекает через 30 дней."),
             after="d2"),
    ],
)
