# Django DRF User Management API

Это backend-приложение на Django + DRF с JWT аутентификацией, регистрацией, редактированием профиля, логаутом, деактивацией аккаунта и Swagger документацией.  

Администратор может управлять всеми пользователями через Django Admin, назначать роли, активировать/деактивировать пользователей.

---

## 📦 Установка

1. Клонируем репозиторий:

```bash
git clone <repo_url>
cd <project_folder>
```


2. Создаем виртуальное окружение и устанавливаем зависимости:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
```

3. Применяем миграции и создаем суперпользователя:
```bash
python manage.py migrate
python manage.py createsuperuser
```

4. Запуск
```bash
python manage.py runserver
```

## 📚 API документация
```bash
Swagger и Redoc доступны по ссылкам:

Swagger UI: http://127.0.0.1:8000/swagger/

Redoc: http://127.0.0.1:8000/redoc/
```

## 📝 Endpoints

Все endpoint’ы находятся по пути `/api/v1/`

| Endpoint           | Method | Body / Params                                                                                                                                                    | Description                                | Auth |
|-------------------|--------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------|------|
| `/register/`       | POST   | `{ "first_name", "last_name", "email", "password1", "password2", "marketing_consent1", "marketing_consent2" }`                                                 | Регистрация нового пользователя            | No   |
| `/login/`          | POST   | `{ "email", "password" }`                                                                                                                                       | Логин, возвращает JWT                        | No   |
| `/profile/`        | GET    | -                                                                                                                                                               | Просмотр данных текущего пользователя      | Yes  |
| `/update-profile/` | PUT    | `{ "first_name?", "last_name?", "email?", "first_address?", "second_address?", "city?", "country?", "province?", "postal_code?", "phone_number?" }`           | Редактирование данных пользователя         | Yes  |
| `/logout/`         | POST   | `{ "refresh": "<refresh_token>" }`                                                                                                                             | Логаут и деактивация refresh токена        | Yes  |
| `/deactivate/`     | DELETE | `{ "confirm": true }`                                                                                                                                           | Деактивация аккаунта (мягкое удаление)    | Yes  |
