# NewsHub

NewsHub е уеб приложение за новини, създадено с Django.

## Технологии и версии

- Python 3.12 или по-нова версия
- Django 6.1.3
- Pillow 13.0.0

Зависимостите са описани във файла `requirements.txt`.

## Функционалности

- Създаване, преглеждане, редактиране и изтриване на новини
- Страница с последните 3 новини
- Категории и тагове към новините
- Търсене по заглавие и съдържание
- Филтриране по категория или таг
- Странициране на списъка с новини
- Време за четене на новина
- Коментари и отговори към коментари
- Редактиране и изтриване на коментари и отговори
- Пълен CRUD за категории и тагове
- Сортиране на новините по дата и заглавие
- Свързани новини по категория и общи тагове

## Структура на проекта

```text
newshub_project/
├── catalog/                 # Категории и тагове
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── comments/                # Коментари и отговори
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── news/                    # Новини, списък и детайли
│   ├── migrations/
│   ├── templatetags/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
├── newshub_project/         # Настройки и основни URL адреси
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── templates/
│   ├── catalog/
│   ├── comments/
│   ├── news/
│   └── partials/            # Повторно използваеми части
│       ├── article_card.html
│       ├── messages.html
│       ├── header.html
│       └── footer.html
├── static/
│   └── css/
├── media/                   # Качени изображения
├── manage.py
├── requirements.txt
└── README.md
```

## Изисквания

- Python 3.12 или по-нова версия
- Пакетите от `requirements.txt`

## Настройки на средата

Файлът .env.example показва наличните променливи. Копирай го като .env за локални настройки. При локално стартиране се генерира временен ключ, ако не е зададен. При production DJANGO_SECRET_KEY е задължителен. DATABASE_URL е незадължителна локално и по подразбиране се използва SQLite.

Основни променливи: DJANGO_DEBUG, DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, DJANGO_CSRF_TRUSTED_ORIGINS, DATABASE_URL и RENDER_EXTERNAL_HOSTNAME.

## Стартиране в Windows PowerShell

Отвори PowerShell в папката на проекта и изпълни командите поред:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Приложението стартира и без зададена променлива `DJANGO_SECRET_KEY`, като използва локален ключ по подразбиране. По желание можеш да зададеш собствен ключ в PowerShell преди стартиране:

```powershell
$env:DJANGO_SECRET_KEY = "твоят-локален-ключ"
```

Подготви базата данни и стартирай приложението:

```powershell
python manage.py migrate
python manage.py runserver
```

Отвори приложението на <http://127.0.0.1:8000/>.

## Django Admin (по избор)

Административният панел е на <http://127.0.0.1:8000/admin/>. Той не е необходим за използването на сайта. Категории и тагове могат да се създават от навигацията.

Ако искаш да използваш админ панела локално, създай администратор с:

```powershell
python manage.py createsuperuser
```

## Приложения

- `news` — новини и формата за новина
- `comments` — коментари и отговори
- `catalog` — категории и тагове
