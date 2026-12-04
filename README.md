# Блог

Учебный проект курса «Веб-разработка на Python»: блог, в котором публикации
читают все посетители, а создавать и редактировать записи могут только
авторизованные авторы. Пользователь редактирует только собственные публикации.

## Стек

| Компонент | Версия / роль |
| --- | --- |
| Python | 3.12 |
| Django | 5.2 LTS |
| База данных | SQLite (`db.sqlite3`) |
| Оформление | django-bootstrap4 (Bootstrap 4, CSS/JS с CDN) |
| Прод-сервер | Gunicorn |
| Статика | WhiteNoise |
| Запуск | Docker Compose |

## Возможности

- публичный список всех публикаций, новые записи первыми;
- регистрация с автоматическим входом, вход и выход (выход только POST);
- создание публикации через `ModelForm`;
- редактирование только своей публикации (чужой ID возвращает 404);
- автоматическое назначение автора при создании;
- административный интерфейс: список, поиск по заголовку и тексту,
  фильтры по дате и автору;
- пустое состояние, если публикаций ещё нет;
- адаптивная вёрстка на Bootstrap 4.

## Структура проекта

```text
blog/
├── manage.py
├── blog/                      # настройки проекта
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── blogs/                     # публикации
│   ├── models.py              # BlogPost
│   ├── forms.py               # BlogPostForm
│   ├── views.py               # index, post_create, post_edit
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py               # 12 тестов
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_blogpost_owner.py
│   │   └── 0003_alter_blogpost_options.py
│   └── templates/blogs/
│       ├── base.html
│       ├── index.html
│       └── post_form.html
├── users/                     # регистрация, вход, выход
│   ├── urls.py
│   ├── views.py
│   └── templates/registration/
│       ├── login.html
│       ├── register.html
│       └── logged_out.html
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── .env.example
├── .dockerignore
└── .gitignore
```

## Быстрый старт (Docker)

```sh
cp .env.example .env      # Windows: Copy-Item .env.example .env
docker compose up -d --build
docker compose ps          # контейнер должен быть Up (healthy)
```

Блог: <http://127.0.0.1:8000/>

Создать администратора для `/admin/`:

```sh
docker compose exec web python manage.py createsuperuser
```

Логи и остановка:

```sh
docker compose logs -f web
docker compose down          # база в томе blog_data сохраняется
docker compose down -v       # удалить и базу
```

## Запуск без Docker (виртуальное окружение)

Нужен Python 3.12.

```sh
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Тесты

```sh
docker compose exec web python manage.py test
```

Ожидаемый результат: `Ran 12 tests` и `OK`. Проверяются:

- публичный доступ к списку публикаций;
- порядок публикаций — новые первыми;
- сообщение пустого блога;
- запрет создания публикации без входа;
- автоматическое назначение автора;
- редактирование своей публикации;
- запрет редактирования чужой публикации (404);
- видимость ссылки редактирования только автору;
- ответ 404 для отсутствующего ID;
- невозможность сменить автора через скрытое поле;
- регистрация нового пользователя с автоматическим входом;
- `GET /users/logout/` возвращает 405 и не завершает сеанс.

## Переменные окружения

Файл `.env` содержит настройки конкретного сервера и в Git не попадает. Перечень
переменных — в `.env.example`.

| Переменная | Назначение | Пример |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | секретный ключ Django | длинная случайная строка |
| `DJANGO_DEBUG` | режим отладки | `False` на сервере |
| `DJANGO_ALLOWED_HOSTS` | разрешённые адреса через запятую | `192.168.1.11,localhost,127.0.0.1` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | доверенные источники для POST | `http://192.168.1.11:20030` |
| `DJANGO_USE_HTTPS` | `True`, если приложение открывается по HTTPS | `False` |
| `SQLITE_PATH` | путь к базе внутри контейнера | `/app/data/db.sqlite3` |
| `APP_BIND_IP` | адрес публикации порта | `0.0.0.0` на учебном сервере |
| `APP_PORT` | внешний порт приложения | первый порт диапазона `newproject` |

Сгенерировать секретный ключ:

```sh
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## Развёртывание на учебном сервере

1. На сервере создайте каталог проекта (имя начинается с фамилии латиницей):

   ```sh
   ssh student@192.168.1.11
   newproject <фамилия>-blog
   exit
   ```

   Команда выведет каталог `~/projects/<фамилия>-blog` и диапазон портов.
   Запишите первый порт — он нужен в `APP_PORT` и `DJANGO_CSRF_TRUSTED_ORIGINS`.

2. Загрузите код на сервер:

   ```sh
   ssh student@192.168.1.11
   cd ~/projects/<фамилия>-blog
   git init -q
   git remote add origin https://github.com/shalexan/blog.git
   git pull origin main
   ```

3. Заполните существующий `.env` (строки `COMPOSE_PROJECT_NAME`, `PORT1` и другие,
   созданные `newproject`, не удаляйте):

   ```dotenv
   DJANGO_SECRET_KEY=свой-длинный-ключ
   DJANGO_DEBUG=False
   DJANGO_ALLOWED_HOSTS=192.168.1.11,localhost,127.0.0.1
   DJANGO_CSRF_TRUSTED_ORIGINS=http://192.168.1.11:20030
   DJANGO_USE_HTTPS=False
   SQLITE_PATH=/app/data/db.sqlite3
   APP_BIND_IP=0.0.0.0
   APP_PORT=20030
   ```

4. Запустите приложение:

   ```sh
   docker compose up -d --build
   docker compose ps
   docker compose exec web python manage.py createsuperuser
   ```

   Блог откроется по адресу `http://192.168.1.11:20030/`.

5. Обновление после `git push`:

   ```sh
   git pull origin HEAD
   docker compose up -d --build
   ```

   Миграции и `collectstatic` выполняются автоматически при старте контейнера.

### Домен и HTTPS

Если приложение публикуется через прокси с доменом:

- `DJANGO_ALLOWED_HOSTS` — домен и локальные адреса;
- `DJANGO_CSRF_TRUSTED_ORIGINS` — полный адрес со схемой, `https://example.com`;
- `DJANGO_USE_HTTPS=True` — включает `Secure` для cookie сессии и CSRF.

После правки `.env` примените настройки: `docker compose up -d`.

## Частые проблемы

| Симптом | Причина и решение |
| --- | --- |
| `port is already allocated` | занят `APP_PORT`; выполните `newproject <имя>` и возьмите первый порт диапазона |
| `Bad Request (400)` | адреса нет в `DJANGO_ALLOWED_HOSTS` — добавьте IP и локальные адреса |
| `CSRF verification failed` | в `DJANGO_CSRF_TRUSTED_ORIGINS` нужен полный адрес со схемой и портом |
| не выполняется вход по IP | `DJANGO_USE_HTTPS=False`, затем `docker compose up -d` |
| `no such table: blogs_blogpost` | не применены миграции: `docker compose exec web python manage.py showmigrations` |
| `No module named 'bootstrap4'` | пакета нет в `requirements.txt`; пересобрать образ |
| контейнер `unhealthy` | смотреть `docker compose logs web` |
| изменения не видны | код копируется при сборке: `docker compose up -d --build` |

## Что не попадает в репозиторий

`.env`, `db.sqlite3`, `.venv/`, `__pycache__/`, `staticfiles/`.
Список переменных для настройки сервера — в `.env.example` и в разделе выше.
