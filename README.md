# NewsHub

NewsHub е приложение за новини с публичен каталог и потребителски функции, създадено с Django.

## Технологии

- Python 3.12+
- Django 6.1.3
- Django REST Framework 3.18.3
- Celery 5.7.0
- Pillow 13.0.0
- SQLite локално; PostgreSQL чрез `DATABASE_URL` в production

Пълният списък със зависимости е в `requirements.txt`.

## Функционалности

- Публичен каталог с търсене, категория, таг, сортиране и странициране
- Свързани новини и оценка на времето за четене
- Личен списък със запазени новини за влезлите читатели
- Регистрация, вход/изход, потребителски профили и частно табло
- Групи `Contributors` и `Moderators` с различни разрешения
- Новини и коментари, които потребителите редактират според собствеността си
- Отговори към коментари и сигнали за съдържание с модерация
- Модераторска опашка със статуси, филтри по тип съдържание и странициране
- Пълен CRUD за новини, коментари, категории и тагове
- REST API: `GET/POST /api/articles/` и `GET/PATCH/DELETE /api/articles/<id>/`
- Асинхронен JSON feed: `/news/async-feed/`
- Celery задача във фонов режим увеличава броя преглеждания; списъкът може да се сортира по популярност
- 51 Django теста за акаунти, CRUD, права за достъп, сигнали, API и модерация
- Собствени template filters, custom 404/500 страници, reusable partials и responsive стилизация

## Структура

```text
newshub_project/
├── accounts/                 # Регистрация, профили и роли
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── signals.py
│   ├── tests.py
│   └── urls.py
├── catalog/                  # Категории и тагове
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── tests.py
│   └── urls.py
├── comments/                 # Коментари и отговори
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── tests.py
│   └── urls.py
├── news/                     # Новини, филтри и REST API
│   ├── migrations/
│   ├── templatetags/
│   ├── admin.py
│   ├── models.py
│   ├── serializers.py
│   ├── api.py
│   ├── api_urls.py
│   ├── forms.py
│   ├── tasks.py
│   ├── views.py
│   ├── tests.py
│   └── urls.py
├── reports/                  # Сигнали и модерация
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── tests.py
│   └── urls.py
├── newshub_project/          # Настройки и основни URL адреси
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   ├── __init__.py
│   ├── asgi.py
│   └── wsgi.py
├── templates/                # Страници и повтарно използваеми части
│   ├── accounts/
│   ├── catalog/
│   ├── comments/
│   ├── news/
│   ├── reports/
│   ├── partials/
│   ├── 404.html
│   └── 500.html
├── static/css/
│   └── styles.css
├── media/
├── manage.py
├── requirements.txt
├── .env.example
├── render.yaml
└── README.md
```

## Локално стартиране в Windows PowerShell

Използвай Python 3.12 или по-нова версия:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py runserver
```

Отвори <http://127.0.0.1:8000/>. При локална работа може да остане генериран временен ключ; за production задай `DJANGO_SECRET_KEY` през средата.

Основните настройки са `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `DATABASE_URL` и `RENDER_EXTERNAL_HOSTNAME`. Не записвай production secrets в Git.

## Тестове

```powershell
python manage.py collectstatic --noinput
python manage.py test
```

Проектът съдържа 51 Django теста за акаунти, CRUD, права за достъп, сигнали, API, модерация и запазени новини.

## Деплой в Render

`render.yaml` описва уеб услуга, PostgreSQL база, Redis-съвместима опашка и отделен Celery worker. Свържи GitHub репозитория в Render като Blueprint. При изграждане се инсталират зависимостите и се събират статичните файлове; при стартиране се прилагат миграциите и се пуска Gunicorn. `DJANGO_SECRET_KEY` се генерира от Render, `DATABASE_URL` сочи към базата, а `CELERY_BROKER_URL` към опашката. Worker-ът използва платен compute план; провери текущите тарифи преди създаване. Redis free е без устойчиво съхранение и е подходящ за учебно демо. Автоматичното публикуване при нов commit е изключено в конфигурацията.

Заредените изображения се пазят в `MEDIA_ROOT`. За запазване на качени файлове при повторно разполагане настрой отделно постоянно хранилище за media; Blueprint-ът не добавя платен disk или външно object storage.

## Django Admin

По желание създай администратор локално:

```powershell
python manage.py createsuperuser
```
