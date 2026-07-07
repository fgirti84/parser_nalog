# Parser Director - Сервис поиска директоров на pb.nalog.ru

Сервис для поиска директоров и связанных с ними компаний на сайте «Прозрачный бизнес» (pb.nalog.ru).


## Запуск


1. Скопировать .env-sample в .env 

       cp .env-sample .env

2. Изменить значения параметров в файле .env

       RMQ_URL - подключение к RABBITMQ
       RMQ_STATUS_QUEUE - название для очереди статусов
       RMQ_SEARCH_QUEUE- название для очереди поиска
    
       KAFKA_BOOTSTRAP - подключение kafka
       KAFKA_TOPIC - название топик 
    
       PROXY_ENABLED - влючение прокси
    
       APP_PORT - порт на котором будет работать приложение
       WORKERS_COUNT - количество вооркеров для приложения

3. Запустить сборку контейнера

        docker-compose -f docker-compose.yml build

4. Если не возникло ошибок запустить контейнер

        docker-compose -f docker-compose.yml up -d

После запуска API доступно по адресу: http://localhost:8000

## Использование

### HTTP API

```bash
curl "http://localhost:8000/api/v1/search?search_string=Иванов"
```

### RMQ consumer

Сервис потребляет задачи из очереди `pb.nalog.search.request` в RabbitMQ.  
Формат сообщения: `{"search_string": "Иванов"}`  

Результат отправляется:
- В очередь `pb.nalog.search.status` (RabbitMQ) - статус выполнения
- В топик `pb.nalog.search.response` (Kafka) - по одному сообщению на пару персона-организация
