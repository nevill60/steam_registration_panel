# Безопасная панель регистраций на FastAPI

Это легальный шаблон: публичная форма **не имитирует вход Steam** и не запрашивает пароль, 2FA, cookie, API-токены или другие данные авторизации. Она сохраняет только безопасные поля заявки: ник, email, ссылку на публичный профиль и комментарий.

## Что внутри

- Публичная форма: `app.public_app:app`, порт `8000`
- Админ-панель: `app.admin_app:app`, порт `8001`
- Хранилище: SQLite
- Администраторы: только через `config.yaml`
- Сессия админа: подписанная HttpOnly-cookie

## Быстрый запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_dev.py
```

Открой:

- Форма: `http://127.0.0.1:8000/`
- Панель: `http://127.0.0.1:8001/`

Демо-админ в `config.yaml`:

- логин: `admin`
- пароль: `admin123`

Сразу замени пароль и `security.secret_key` перед любым реальным использованием.

## Добавление админа через config.yaml

1. Создай хэш пароля:

```bash
python -m app.create_admin_hash "my-strong-password"
```

2. Добавь нового администратора в `config.yaml`:

```yaml
admins:
  - username: "admin"
    password_hash: "pbkdf2_sha256$..."
  - username: "manager"
    password_hash: "pbkdf2_sha256$..."
```

3. Перезапусти админ-панель.

## Раздельный запуск портов

```bash
uvicorn app.public_app:app --host 127.0.0.1 --port 8000 --reload
uvicorn app.admin_app:app --host 127.0.0.1 --port 8001 --reload
```

## Важные замечания по безопасности

- Не проси и не сохраняй пароли Steam, коды Steam Guard, cookie, токены или одноразовые коды.
- Для продакшена включи HTTPS и поставь `security.cookie_secure: true`.
- Поменяй `security.secret_key` на длинную случайную строку.
- Закрой порт админ-панели фаерволом или VPN, если панель не должна быть публичной.
