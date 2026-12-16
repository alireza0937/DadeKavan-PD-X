# DadeKavan-PD-X

A market-data processing project that collects order-book data from TSETMC, publishes structured market data through Redis Pub/Sub, consumes the messages with a background worker, and stores the results in MySQL. The project also provides Django web pages and FastAPI endpoints for retrieving current and historical market data.

## Architecture

```text
                         TSETMC
                            |
                            v
                    +---------------+
                    |    WorkerA    |
                    | Fetch/process |
                    +---------------+
                            |
                            | JSON publish
                            v
                    +---------------+
                    | Redis Pub/Sub |
                    | DadeKavan-PD-X|
                    +---------------+
                            |
                            | Subscribe
                            v
                    +---------------+
                    |    WorkerB    |
                    | Consume/save  |
                    +---------------+
                            |
                            v
                       +--------+
                       | MySQL  |
                       +--------+
                         ^    ^
                         |    |
                 +-------+    +--------+
                 |                     |
          +-------------+       +-------------+
          |   Django    |       |   FastAPI   |
          | Web pages   |       | Read APIs   |
          +-------------+       +-------------+
```

Django, FastAPI, and the workers use the same MySQL database. Redis is used as the message broker between WorkerA and WorkerB.

## Main Components

- **Django** — user-facing web application, including account pages.
- **FastAPI** — HTTP API for current and historical market data.
- **WorkerA (Publisher)** — fetches and processes TSETMC market data, then publishes structured JSON messages to Redis.
- **WorkerB (Subscriber)** — subscribes to the Redis channel and stores received market-data records in MySQL.
- **Redis** — transports messages through Pub/Sub.
- **MySQL** — stores application and market-data records.

## Project Structure

```text
DadeKavan-PD-X/
├── api/
│   ├── database.py
│   ├── main.py
│   └── models.py
├── app/
│   ├── accounts/
│   │   ├── migrations/
│   │   ├── static/
│   │   ├── templates/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── iconfig/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── media/
│   ├── manage.py
│   └── requirements.txt
├── workers/
│   ├── get_data.py
│   ├── mysql_connection.py
│   ├── redis_connection.py
│   ├── worker_a.py
│   └── worker_b.py
└── .env
```

> The `.env` file is local configuration and must not be committed to version control.

## Requirements

- Python 3.12 (or a compatible version)
- pip
- Docker Engine
- Docker Compose is not required; the services can be started with `docker run`.
- Access to the TSETMC market-data endpoint

## Installation

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd DadeKavan-PD-X
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the Python dependencies:

```bash
pip install --upgrade pip
pip install -r app/requirements.txt
```

The dependency file is located at `app/requirements.txt`.

## Environment Configuration

Create a `.env` file in the project root. Add the configuration keys required by the application:

```env
# Django
DJANGO_SECRET_KEY=replace-with-a-new-secret-key
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1

# MySQL
MYSQL_DATABASE=your_database_name
MYSQL_USER=your_mysql_user
MYSQL_PASSWORD=your_mysql_password
MYSQL_ROOT_PASSWORD=your_mysql_root_password
MYSQL_HOST=127.0.0.1
MYSQL_PORT=6206

# Redis
REDIS_HOST=127.0.0.1
REDIS_PORT=6204
REDIS_PASSWORD=your_redis_password
REDIS_DB=0

# FastAPI
API_KEY=replace-with-your-api-key
```

Use strong, unique values for secrets and passwords. Do not copy production credentials into this file in a public repository.

Ensure `.env` is ignored by Git. A safe `.gitignore` entry is:

```gitignore
.env
venv/
__pycache__/
*.py[cod]
```

For sharing the project, provide a `.env.example` containing placeholder values only.

## Start MySQL and Redis

Run these commands from the project root, where the `.env` file is located.

### MySQL

```bash
docker run -d \
  --name dade-mysql \
  --restart unless-stopped \
  --env-file .env \
  -p 6206:3306 \
  -v dade_mysql_data:/var/lib/mysql \
  mysql:latest
```

The named Docker volume `dade_mysql_data` keeps MySQL data between container restarts and replacements.

### Redis

```bash
docker run -d \
  --name dade-kavan-redis \
  --restart unless-stopped \
  --env-file .env \
  -p 6204:6379 \
  redis:alpine3.19 \
  sh -c 'redis-server --requirepass "$REDIS_PASSWORD"'
```

### Check container status

```bash
docker ps
```

If the containers already exist, start them instead of running the `docker run` commands again:

```bash
docker start dade-mysql
docker start dade-kavan-redis
```

Wait until MySQL is ready to accept connections before starting Django, FastAPI, or the workers.

## Run the Application

Start each component in a separate terminal. Run the commands from the specified working directory.

### 1. Django

```bash
cd app
python manage.py migrate
python manage.py runserver 0.0.0.0:6280
```

Open the Django application at:

```text
http://localhost:6280/
```

### 2. FastAPI

From the project root:

```bash
uvicorn api.main:app --host 0.0.0.0 --port 6288 --reload
```

FastAPI base URL:

```text
http://localhost:6288/
```

Interactive API documentation:

```text
http://localhost:6288/docs
```

### 3. WorkerB — Subscriber

Start WorkerB before WorkerA so it is already subscribed when new Pub/Sub messages are published.

```bash
cd workers
python worker_b.py
```

WorkerB listens to the Redis Pub/Sub channel and writes received market-data messages to MySQL.

### 4. WorkerA — Publisher

In another terminal:

```bash
cd workers
python worker_a.py
```

WorkerA fetches and processes TSETMC market data, then publishes structured JSON messages to Redis.

## Redis Pub/Sub

The Redis Pub/Sub channel used by the workers is:

```text
DadeKavan-PD-X
```

WorkerA publishes JSON-formatted market-data messages to this channel. WorkerB subscribes to the same channel and processes the incoming messages.

Pub/Sub is a transient messaging mechanism: Redis does not retain messages for subscribers that are disconnected or not yet subscribed. Start WorkerB before WorkerA when running the system.

## FastAPI Endpoints

The API provides current and historical market-data retrieval by instrument ID.

### Current Market Data

```http
GET /api/RTDS/get/current/{id}
```

Returns the most recent stored record for the requested instrument.

Example:

```bash
curl http://localhost:6288/api/RTDS/get/current/IRO3SAIZ0001
```

The endpoint selects the record with the latest timestamp.

### Historical Market Data

```http
GET /api/RTDS/get/historical/{id}
```

Returns the available stored records for the requested instrument as a JSON array.

Example:

```bash
curl http://localhost:6288/api/RTDS/get/historical/IRO3SAIZ0001
```

The endpoint returns the instrument's stored history, ordered from oldest to newest if timestamp ordering is configured in the query.

Both endpoints return HTTP `404` when no record exists for the requested instrument.

## Database

The RTDS table stores market-data records in MySQL. Each received instrument record is stored with its instrument identifier, structured JSON payload, and timestamp. The separate instrument identifier allows the API to filter records efficiently.

Django and FastAPI/workers connect to the same MySQL database using the environment variables defined in `.env`.

## Suggested Startup Order

For a normal local run, use this order:

1. Start the MySQL and Redis Docker containers.
2. Wait for MySQL to become ready.
3. Run Django migrations when needed, then start Django.
4. Start FastAPI.
5. Start WorkerB (Subscriber).
6. Start WorkerA (Publisher).

Keep each long-running process open in its own terminal.

## Troubleshooting

### MySQL connection errors

- Confirm the MySQL container is running: `docker ps`.
- Check its logs: `docker logs dade-mysql`.
- Confirm the host port in `.env` matches the published Docker port (`6206`).
- Wait for MySQL initialization to finish before starting dependent processes.

### Redis authentication or connection errors

- Confirm the Redis container is running: `docker ps`.
- Check its logs: `docker logs dade-kavan-redis`.
- Confirm `REDIS_HOST`, `REDIS_PORT`, and `REDIS_PASSWORD` match the Redis container configuration.
- The host port is `6204`, mapped to Redis container port `6379`.

### No messages received by WorkerB

- Confirm WorkerB is subscribed to `DadeKavan-PD-X`.
- Start WorkerB before WorkerA.
- Confirm both workers use the same Redis host, port, password, database, and channel name.

### API returns 404

- Confirm WorkerB has successfully inserted records into MySQL.
- Verify that the requested instrument ID exists in the RTDS table.
- Check that FastAPI is connected to the same MySQL database used by WorkerB.

## Notes

- Do not commit `.env`, passwords, API keys, or Django secret keys.
- Redis Pub/Sub does not provide durable message storage or automatic redelivery. A message published while WorkerB is disconnected can be missed.
- For production deployment, configure secure secrets, set `DEBUG=False`, restrict allowed hosts and network access, and run processes under a production process manager.
