# CampusShare: full-stack приложение (Assignment 8)

Студенты университета дают друг другу на время учебники, калькуляторы, музыкальные инструменты и спортивный инвентарь (до 14 дней). Проект объединяет фронтенд, бэкенд на FastAPI и базу данных PostgreSQL в одно работающее веб-приложение с JWT-аутентификацией и ролями.

## 🌐 Развёрнутое приложение

| Часть | Ссылка |
|---|---|
| Фронтенд (сайт) | **https://campus-share-web.onrender.com** ← *заменить на свою ссылку после деплоя* |
| Бэкенд (API) | **https://campus-share-api.onrender.com** ← *заменить* |
| Swagger UI | https://campus-share-api.onrender.com/docs |
| Health-check (API + БД) | https://campus-share-api.onrender.com/health |

Демо-аккаунты (создаются автоматически при `SEED_DEMO_DATA=true`):

| Роль | Email | Пароль |
|---|---|---|
| `admin` | `admin@uni.edu.kz` | `AdminPass123!` |
| `user` | `alikhan@uni.edu.kz` | `StudentPass123!` |
| `user` | `dana@uni.edu.kz` | `StudentPass123!` |
| `user` | `timur@uni.edu.kz` | `StudentPass123!` |

> На бесплатном тарифе Render сервер «засыпает» после 15 минут без запросов, поэтому первый запрос может идти до минуты. Фронтенд в этом случае показывает сообщение «The server is waking up…».

![Каталог](docs/screenshots/catalog.png)

## Архитектура

```
 Браузер ──► Фронтенд (HTML/CSS/JS, static site)
                │  fetch + Authorization: Bearer <JWT>
                ▼
            FastAPI backend (Render web service) ──► PostgreSQL (Render Postgres)
            CORS, JWT, роли, Alembic-миграции          SQLAlchemy 2 + psycopg 3
```

| Папка / файл | Что там |
|---|---|
| `frontend/` | SPA без сборщика: `index.html`, `css/styles.css`, `js/api.js` (клиент API), `js/session.js` (JWT-сессия), `js/app.js` (роутер), `js/views/*` (экраны) |
| `app/` | FastAPI: `routers/`, `services/`, `schemas/`, `models/`, `security.py`, `dependencies.py`, `main.py` |
| `alembic/` | Миграции схемы БД |
| `scripts/seed.py`, `scripts/start.sh` | Демо-данные; production-старт (миграции → сид → uvicorn) |
| `render.yaml` | Render Blueprint: PostgreSQL + API + статический сайт одним кликом |
| `Dockerfile`, `compose.yaml` | Контейнерный вариант деплоя / локальный запуск всего стека |
| `tests/` | pytest (SQLite и PostgreSQL) |
| `e2e/run_e2e.py` | Сквозной тест интерфейса в браузере (Playwright) |
| `.github/workflows/ci.yml` | CI: тесты на SQLite и PostgreSQL + проверка синтаксиса JS |

## Что умеет интерфейс (и какие эндпоинты он вызывает)

| Экран | Возможности | API |
|---|---|---|
| **Каталог** `#/` | Поиск, фильтры по категории, депозиту, доступности; фильтры сохраняются в URL | `GET /items?search&category&max_deposit&available_only` |
| **Регистрация / вход** `#/register`, `#/login` | Валидация на клиенте, ошибки API у нужного поля (409 «email уже занят»), автологин после регистрации | `POST /auth/register`, `POST /auth/login` |
| **Вещь** `#/items/:id` | Описание, рейтинг владельца, отзывы, форма брони (даты не в прошлом, максимум 14 дней); владелец/админ видит «Edit» и «Delete» | `GET /items/{id}`, `GET /items/{id}/reviews`, `POST /bookings`, `DELETE /items/{id}` |
| **Новая вещь / редактирование** | Создание и изменение, переключатель «доступна» | `POST /items`, `PATCH /items/{id}` |
| **Мои вещи** `#/my-items` | Вещи текущего пользователя | `GET /items?owner_id=` |
| **Брони** `#/bookings` | «Запросы на мои вещи» и «Что я беру»; кнопки зависят от роли: одобрить, отклонить, отменить, вернуть; отзыв после возврата | `GET /bookings`, `PATCH /bookings/{id}/status`, `POST /reviews` |
| **Профиль** `#/profile` | Имя, email, смена пароля | `GET /auth/me`, `PATCH /users/{id}` |
| **Админка** `#/admin` (только `admin`) | Список пользователей, создание, смена роли, активация и деактивация, удаление | `GET/POST /users`, `PATCH/DELETE /users/{id}` |

### Как фронтенд работает с JWT
1. `POST /auth/login` возвращает `access_token` и `expires_in`; токен хранится в `localStorage` вместе со временем истечения.
2. Каждый запрос из `js/api.js` добавляет заголовок `Authorization: Bearer <token>`.
3. Если API отвечает `401` (токен истёк, подделан, пользователь удалён), сессия очищается, пользователь попадает на страницу входа с параметром `?next=`, чтобы вернуться обратно.
4. При загрузке страницы токен перепроверяется через `GET /auth/me`, поэтому деактивированный админом аккаунт (`403`) разлогинивается.
5. Защищённые страницы закрыты и на клиенте (роутер), и на сервере (зависимости `get_current_user` / `require_admin`). Сервер остаётся главным источником правды: кнопки, которые пользователь не видит, всё равно отклоняются API с `403`.

### Обработка ответов и ошибок
- `422` → сообщения Pydantic разбираются и показываются под конкретными полями формы.
- `401` / `403` / `404` / `409` → понятный текст из поля `detail` (например, «Cannot delete item with booking history. Mark it unavailable instead.»).
- `500` → JSON `{"detail": ...}` с CORS-заголовками (см. журнал отладки), сеть недоступна → «Can't reach the server…».
- Состояния загрузки, пустые списки, блокировка кнопок во время запроса («Saving…»), уведомления-тосты.

## Локальный запуск

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d --wait          # PostgreSQL
alembic upgrade head
python -m scripts.seed               # демо-аккаунты
uvicorn app.main:app --reload        # API: http://127.0.0.1:8000/docs
```

Фронтенд, два варианта:
- **тот же сервер:** открыть http://127.0.0.1:8000/app/ (FastAPI раздаёт папку `frontend/`);
- **отдельно, как на хостинге:** `python -m http.server 5500 -d frontend` и открыть http://127.0.0.1:5500 (адрес API `http://127.0.0.1:8000` определяется автоматически, запросы идут через CORS).

Весь стек в Docker: `docker compose --profile app up --build`, затем открыть http://127.0.0.1:8000/app/.

## Деплой (Render, бесплатный тариф)

Файл `render.yaml` описывает всю инфраструктуру, поэтому деплой занимает несколько кликов:

1. Загрузить проект в GitHub-репозиторий команды.
2. https://dashboard.render.com → **New → Blueprint** → выбрать репозиторий → **Apply**.
   Render создаст три ресурса:
   - `campus-share-db`: PostgreSQL;
   - `campus-share-api`: FastAPI; `DATABASE_URL` подставляется из БД автоматически, `JWT_SECRET_KEY` генерируется случайно, при старте `scripts/start.sh` выполняет `alembic upgrade head` и сид демо-данных;
   - `campus-share-web`: статический сайт из `frontend/`; `build.sh` записывает адрес API в `config.js`.
3. Проверить, что адрес API в Render совпадает с `API_BASE_URL` у `campus-share-web` (по умолчанию `https://campus-share-api.onrender.com`). Если Render выдал другой адрес, поменять переменную в **campus-share-web → Environment** и нажать **Manual Deploy**.
4. Открыть `https://<api>/health`: ответ должен быть `{"status":"ok","database":"ok"}`. Затем открыть сайт и войти под демо-аккаунтом.
5. (Рекомендуется) В `campus-share-api → Environment` заменить `CORS_ORIGINS=*` на точный адрес сайта, например `https://campus-share-web.onrender.com`.
6. Вписать итоговые ссылки в таблицу «Развёрнутое приложение» вверху этого файла и закоммитить.

> Бесплатная PostgreSQL на Render работает ограниченное время (дату окончания видно в дашборде). Для долгого хранения можно взять бесплатную БД на Neon или Supabase и вставить её строку подключения в `DATABASE_URL`: URL вида `postgres://…` / `postgresql://…` приложение само переводит на драйвер psycopg 3.

**Альтернативы:** фронтенд на Netlify (`frontend/netlify.toml`, Base directory `frontend`, переменная `API_BASE_URL`); бэкенд в контейнере (`Dockerfile`) на Railway, Fly.io или VPS.

### Переменные окружения

| Переменная | Где | Назначение |
|---|---|---|
| `DATABASE_URL` | API | Строка подключения PostgreSQL |
| `JWT_SECRET_KEY` | API | Секрет подписи токенов (≥ 32 байт). При `APP_ENV=production` API не стартует с дефолтным ключом из репозитория |
| `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES` | API | `HS256`, `60` |
| `APP_ENV` | API | `development` / `production` |
| `CORS_ORIGINS` | API | Разрешённые адреса фронтенда через запятую или `*` |
| `SEED_DEMO_DATA` | API | `true` — создать демо-аккаунты при старте |
| `LOG_LEVEL` | API | Уровень логов (`INFO`) |
| `PORT` | API | Задаёт хостинг |
| `API_BASE_URL` | фронтенд (build) | Публичный адрес API, записывается в `frontend/config.js` |

> ⚠️ Демо-аккаунты с известными паролями (включая `admin`) удобны для проверки преподавателем. В настоящем продакшене поставьте `SEED_DEMO_DATA=false` и смените пароль админа.

## Аутентификация и авторизация (из Assignment 7, без изменений в правилах)

| Эндпоинт | Доступ | Правила авторизации |
|---|---|---|
| `GET /`, `GET /health`, `POST /auth/register`, `POST /auth/login` | Публичный | Регистрация всегда создаёт `role="user"` |
| `GET /items`, `GET /items/{id}`, `GET /items/{id}/reviews` | Публичный | Просмотр каталога и отзывов |
| `GET /auth/me` | `user`, `admin` | Текущий пользователь из JWT |
| `POST /items` | `user`, `admin` | Владелец (`owner_id`) берётся из JWT |
| `PATCH /items/{id}`, `DELETE /items/{id}` | `user`, `admin` | Только владелец или `admin` (`403`; `409` при истории броней) |
| `GET /bookings`, `GET /bookings/{id}` | `user`, `admin` | `admin` видит все; `user` — только свои (как заёмщик или владелец вещи) |
| `POST /bookings` | `user`, `admin` | Заёмщик берётся из JWT; нельзя бронировать своё (`400`); дата начала не в прошлом (`422`) |
| `PATCH /bookings/{id}/status` | `user`, `admin` | `cancelled`: заёмщик или `admin`; `approved`/`rejected`/`returned`: владелец или `admin` |
| `POST /reviews` | `user`, `admin` | Только заёмщик возвращённой брони |
| `GET /users`, `POST /users`, `DELETE /users/{id}` | Только `admin` | Админ не может удалить себя (`400`) или пользователя с данными (`409`) |
| `GET /users/{id}`, `PATCH /users/{id}` | `user`, `admin` | Только свой профиль или `admin`; `role`/`is_active` меняет только `admin`; админ не может снять с себя роль (`400`) |

## Тестирование и отладка

```bash
pip install -r requirements-dev.txt
python -m pytest -v                                    # SQLite: 21 passed, 2 skipped
TEST_DATABASE_URL=postgresql+psycopg://campus:campus_dev@localhost:5432/campus_share_test \
  python -m pytest -v                                  # PostgreSQL: 23 passed
python e2e/run_e2e.py http://127.0.0.1:5500/           # браузерный сценарий (Playwright)
```

`e2e/run_e2e.py` проходит весь путь пользователя в настоящем браузере: каталог и фильтры, редирект без токена, неверный пароль (`401`), ошибки валидации, регистрация, дубликат (`409`), создание вещи, бронь вторым пользователем, запрет админки для `user`, одобрение и возврат владельцем, отзыв, удаление вещи с историей (`409`), профиль, админка, подделанный токен, мобильная вёрстка. Скрипт можно запустить и против развёрнутого сайта.

Журнал найденных и исправленных ошибок и описание того, как использовался ИИ, лежат в [`ASSIGNMENT8_RU.md`](ASSIGNMENT8_RU.md).
