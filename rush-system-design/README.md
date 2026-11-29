# System design rush / Раш по системному дизайну

Same layout as `../rush-bigtech`: cover, contents, interview rules, the question, requirements, solutions from weak to strong, deep dives, hints, rubric. English and Russian in one file.

PDFs are split by topic into `1-fundamentals/`, `2-patterns/`, `3-classic-designs/`, `4-key-technologies/`, `5-in-the-wild/`; each folder also has `all_<topic>.pdf` with every rush of that topic. Rebuild: `python3 src/build_sd.py`.

Оформление как в `../rush-bigtech`. PDF разложены по темам, в каждой папке есть общий файл `all_<тема>.pdf`.

| # | Topic / Тема | Level | Group | PDF |
|---|---|---|---|---|
| 01 | API Design / Проектирование API | Easy | Fundamentals | [1-fundamentals/01_api_design.pdf](1-fundamentals/01_api_design.pdf) |
| 02 | Caching / Кэширование | Medium | Fundamentals | [1-fundamentals/02_caching.pdf](1-fundamentals/02_caching.pdf) |
| 03 | CAP Theorem / CAP-теорема | Medium | Fundamentals | [1-fundamentals/03_cap_theorem.pdf](1-fundamentals/03_cap_theorem.pdf) |
| 04 | Consistent Hashing / Консистентное хеширование | Hard | Fundamentals | [1-fundamentals/04_consistent_hashing.pdf](1-fundamentals/04_consistent_hashing.pdf) |
| 05 | Data Modeling / Моделирование данных | Medium | Fundamentals | [1-fundamentals/05_data_modeling.pdf](1-fundamentals/05_data_modeling.pdf) |
| 06 | Database Indexing / Индексы в базах данных | Medium | Fundamentals | [1-fundamentals/06_db_indexing.pdf](1-fundamentals/06_db_indexing.pdf) |
| 07 | Networking Essentials / Основы сетей | Medium | Fundamentals | [1-fundamentals/07_networking_essentials.pdf](1-fundamentals/07_networking_essentials.pdf) |
| 08 | Numbers to Know (Estimation) / Цифры, которые нужно знать (оценки) | Easy | Fundamentals | [1-fundamentals/08_numbers_to_know.pdf](1-fundamentals/08_numbers_to_know.pdf) |
| 09 | Sharding / Шардирование | Medium | Fundamentals | [1-fundamentals/09_sharding.pdf](1-fundamentals/09_sharding.pdf) |
| 10 | Dealing with Contention / Борьба за общий ресурс (конкуренция) | Medium | Patterns | [2-patterns/10_dealing_with_contention.pdf](2-patterns/10_dealing_with_contention.pdf) |
| 11 | Handling Large Blobs / Работа с большими файлами | Medium | Patterns | [2-patterns/11_large_blobs.pdf](2-patterns/11_large_blobs.pdf) |
| 12 | Long-Running Tasks / Долгие задачи | Medium | Patterns | [2-patterns/12_long_running_tasks.pdf](2-patterns/12_long_running_tasks.pdf) |
| 13 | Multi-Step Processes / Многошаговые процессы | Hard | Patterns | [2-patterns/13_multi_step_processes.pdf](2-patterns/13_multi_step_processes.pdf) |
| 14 | Real-Time Updates / Обновления в реальном времени | Medium | Patterns | [2-patterns/14_realtime_updates.pdf](2-patterns/14_realtime_updates.pdf) |
| 15 | Scaling Reads / Масштабирование чтения | Medium | Patterns | [2-patterns/15_scaling_reads.pdf](2-patterns/15_scaling_reads.pdf) |
| 16 | Scaling Writes / Масштабирование записи | Hard | Patterns | [2-patterns/16_scaling_writes.pdf](2-patterns/16_scaling_writes.pdf) |
| 17 | Design an Ad Click Aggregator / Агрегатор кликов по рекламе | Hard | Classic designs | [3-classic-designs/17_ad_click_aggregator.pdf](3-classic-designs/17_ad_click_aggregator.pdf) |
| 18 | Design a URL Shortener (Bitly) / Сервис коротких ссылок (Bitly) | Easy | Classic designs | [3-classic-designs/18_bitly.pdf](3-classic-designs/18_bitly.pdf) |
| 19 | Design a Price Tracker (CamelCamelCamel) / Трекер цен (CamelCamelCamel) | Medium | Classic designs | [3-classic-designs/19_camelcamelcamel.pdf](3-classic-designs/19_camelcamelcamel.pdf) |
| 20 | Design ChatGPT / Дизайн ChatGPT | Hard | Classic designs | [3-classic-designs/20_chatgpt.pdf](3-classic-designs/20_chatgpt.pdf) |
| 21 | Design a Distributed Cache / Распределённый кэш | Medium | Classic designs | [3-classic-designs/21_distributed_cache.pdf](3-classic-designs/21_distributed_cache.pdf) |
| 22 | Design a Distributed Rate Limiter / Распределённый ограничитель запросов | Medium | Classic designs | [3-classic-designs/22_distributed_rate_limiter.pdf](3-classic-designs/22_distributed_rate_limiter.pdf) |
| 23 | Design Dropbox / Дизайн Dropbox | Easy | Classic designs | [3-classic-designs/23_dropbox.pdf](3-classic-designs/23_dropbox.pdf) |
| 24 | Design Facebook Live Comments / Комментарии в прямом эфире (Facebook Live) | Medium | Classic designs | [3-classic-designs/24_fb_live_comments.pdf](3-classic-designs/24_fb_live_comments.pdf) |
| 25 | Design Facebook News Feed / Лента новостей Facebook | Medium | Classic designs | [3-classic-designs/25_fb_news_feed.pdf](3-classic-designs/25_fb_news_feed.pdf) |
| 26 | Design Facebook Post Search / Поиск по постам Facebook | Hard | Classic designs | [3-classic-designs/26_fb_post_search.pdf](3-classic-designs/26_fb_post_search.pdf) |
| 27 | Design a Flash Sale System / Система flash-распродаж | Hard | Classic designs | [3-classic-designs/27_flash_sale.pdf](3-classic-designs/27_flash_sale.pdf) |
| 28 | Design Google Docs / Дизайн Google Docs | Hard | Classic designs | [3-classic-designs/28_google_docs.pdf](3-classic-designs/28_google_docs.pdf) |
| 29 | Design Google News / Агрегатор новостей (Google News) | Medium | Classic designs | [3-classic-designs/29_google_news.pdf](3-classic-designs/29_google_news.pdf) |
| 30 | Design Gopuff (Local Delivery) / Сервис быстрой доставки (Gopuff) | Easy | Classic designs | [3-classic-designs/30_gopuff.pdf](3-classic-designs/30_gopuff.pdf) |
| 31 | Design Instagram / Дизайн Instagram | Medium | Classic designs | [3-classic-designs/31_instagram.pdf](3-classic-designs/31_instagram.pdf) |
| 32 | Design a Job Scheduler / Планировщик задач | Medium | Classic designs | [3-classic-designs/32_job_scheduler.pdf](3-classic-designs/32_job_scheduler.pdf) |
| 33 | Design LeetCode / Дизайн LeetCode | Medium | Classic designs | [3-classic-designs/33_leetcode.pdf](3-classic-designs/33_leetcode.pdf) |
| 34 | Design Metrics Monitoring / Система мониторинга метрик | Hard | Classic designs | [3-classic-designs/34_metrics_monitoring.pdf](3-classic-designs/34_metrics_monitoring.pdf) |
| 35 | Design a Notification System / Система уведомлений | Medium | Classic designs | [3-classic-designs/35_notification_system.pdf](3-classic-designs/35_notification_system.pdf) |
| 36 | Design an Online Auction / Онлайн-аукцион | Medium | Classic designs | [3-classic-designs/36_online_auction.pdf](3-classic-designs/36_online_auction.pdf) |
| 37 | Design Online Chess / Онлайн-шахматы | Hard | Classic designs | [3-classic-designs/37_online_chess.pdf](3-classic-designs/37_online_chess.pdf) |
| 38 | Design a Payment System / Платёжная система | Hard | Classic designs | [3-classic-designs/38_payment_system.pdf](3-classic-designs/38_payment_system.pdf) |
| 39 | Design Robinhood (Stock Trading) / Брокерское приложение (Robinhood) | Hard | Classic designs | [3-classic-designs/39_robinhood.pdf](3-classic-designs/39_robinhood.pdf) |
| 40 | Design Strava / Дизайн Strava | Medium | Classic designs | [3-classic-designs/40_strava.pdf](3-classic-designs/40_strava.pdf) |
| 41 | Design Ticketmaster / Продажа билетов (Ticketmaster) | Medium | Classic designs | [3-classic-designs/41_ticketmaster.pdf](3-classic-designs/41_ticketmaster.pdf) |
| 42 | Design Tinder / Дизайн Tinder | Medium | Classic designs | [3-classic-designs/42_tinder.pdf](3-classic-designs/42_tinder.pdf) |
| 43 | Design Top-K (Trending Items) / Топ-K популярных элементов | Hard | Classic designs | [3-classic-designs/43_top_k.pdf](3-classic-designs/43_top_k.pdf) |
| 44 | Design Uber / Дизайн Uber | Hard | Classic designs | [3-classic-designs/44_uber.pdf](3-classic-designs/44_uber.pdf) |
| 45 | Design a Web Crawler / Поисковый робот (Web Crawler) | Hard | Classic designs | [3-classic-designs/45_web_crawler.pdf](3-classic-designs/45_web_crawler.pdf) |
| 46 | Design WhatsApp / Дизайн WhatsApp | Medium | Classic designs | [3-classic-designs/46_whatsapp.pdf](3-classic-designs/46_whatsapp.pdf) |
| 47 | Design Yelp / Дизайн Yelp | Easy | Classic designs | [3-classic-designs/47_yelp.pdf](3-classic-designs/47_yelp.pdf) |
| 48 | Design YouTube / Дизайн YouTube | Medium | Classic designs | [3-classic-designs/48_youtube.pdf](3-classic-designs/48_youtube.pdf) |
| 49 | API Gateway / API Gateway | Easy | Key technologies | [4-key-technologies/49_api_gateway.pdf](4-key-technologies/49_api_gateway.pdf) |
| 50 | Cassandra / Cassandra | Medium | Key technologies | [4-key-technologies/50_cassandra.pdf](4-key-technologies/50_cassandra.pdf) |
| 51 | Change Data Capture (CDC) / Change Data Capture (CDC) | Medium | Key technologies | [4-key-technologies/51_change_data_capture.pdf](4-key-technologies/51_change_data_capture.pdf) |
| 52 | Data Structures for Big Data / Структуры данных для больших данных | Medium | Key technologies | [4-key-technologies/52_data_structures_big_data.pdf](4-key-technologies/52_data_structures_big_data.pdf) |
| 53 | DynamoDB / DynamoDB | Medium | Key technologies | [4-key-technologies/53_dynamodb.pdf](4-key-technologies/53_dynamodb.pdf) |
| 54 | Elasticsearch / Elasticsearch | Medium | Key technologies | [4-key-technologies/54_elasticsearch.pdf](4-key-technologies/54_elasticsearch.pdf) |
| 55 | Apache Flink / Apache Flink | Hard | Key technologies | [4-key-technologies/55_flink.pdf](4-key-technologies/55_flink.pdf) |
| 56 | Kafka / Kafka | Hard | Key technologies | [4-key-technologies/56_kafka.pdf](4-key-technologies/56_kafka.pdf) |
| 57 | Postgres / Postgres | Medium | Key technologies | [4-key-technologies/57_postgres.pdf](4-key-technologies/57_postgres.pdf) |
| 58 | Proximity Search / Поиск по близости (геопоиск) | Medium | Key technologies | [4-key-technologies/58_proximity_search.pdf](4-key-technologies/58_proximity_search.pdf) |
| 59 | Redis / Redis | Medium | Key technologies | [4-key-technologies/59_redis.pdf](4-key-technologies/59_redis.pdf) |
| 60 | Temporal (Durable Workflows) / Temporal (надёжные workflow) | Medium | Key technologies | [4-key-technologies/60_temporal.pdf](4-key-technologies/60_temporal.pdf) |
| 61 | Time-Series Databases / Базы данных временных рядов | Medium | Key technologies | [4-key-technologies/61_time_series_databases.pdf](4-key-technologies/61_time_series_databases.pdf) |
| 62 | Vector Databases / Векторные базы данных | Medium | Key technologies | [4-key-technologies/62_vector_databases.pdf](4-key-technologies/62_vector_databases.pdf) |
| 63 | ZooKeeper / ZooKeeper | Hard | Key technologies | [4-key-technologies/63_zookeeper.pdf](4-key-technologies/63_zookeeper.pdf) |
| 64 | How Discord Stores Trillions of Messages / Как Discord хранит триллионы сообщений | Medium | In the wild | [5-in-the-wild/64_discord_messages_scylladb.pdf](5-in-the-wild/64_discord_messages_scylladb.pdf) |
| 65 | How Figma Multiplayer Works / Как работает совместное редактирование в Figma | Hard | In the wild | [5-in-the-wild/65_figma_multiplayer.pdf](5-in-the-wild/65_figma_multiplayer.pdf) |
| 66 | Meta's ZGateway and ZippyDB / ZGateway и ZippyDB в Meta | Medium | In the wild | [5-in-the-wild/66_meta_zgateway_zippydb.pdf](5-in-the-wild/66_meta_zgateway_zippydb.pdf) |
| 67 | How Shopify Reserves Inventory / Как Shopify резервирует товары | Hard | In the wild | [5-in-the-wild/67_shopify_inventory_reservations.pdf](5-in-the-wild/67_shopify_inventory_reservations.pdf) |
| 68 | How Slack Runs Its Job Queue / Как устроена очередь задач в Slack | Medium | In the wild | [5-in-the-wild/68_slack_job_queue.pdf](5-in-the-wild/68_slack_job_queue.pdf) |
| 69 | Spotify Data Lake Point Queries / Точечные запросы к data lake в Spotify | Hard | In the wild | [5-in-the-wild/69_spotify_data_lake_point_queries.pdf](5-in-the-wild/69_spotify_data_lake_point_queries.pdf) |
