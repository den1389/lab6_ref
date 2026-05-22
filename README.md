# Flask + MongoDB REST API

REST API на базі Flask із MongoDB. Реалізовано контейнеризацію через Docker та CI/CD пайплайн через GitHub Actions.

---

## Зміст

- [Запуск через Docker](#запуск-через-docker)
- [Локальний запуск](#локальний-запуск)
- [Змінні середовища](#змінні-середовища)
- [API ендпоінти](#api-ендпоінти)
- [Тести](#тести)
- [Перевірка роботи](#перевірка-роботи)

---

## Запуск через Docker

### Вимоги

- Docker 24+
- Docker Compose 2.x

### Запуск застосунку + бази даних

```bash
docker-compose up --build
```

Застосунок буде доступний на `http://localhost:5000`.

### Запуск тестів у контейнері

```bash
docker-compose --profile testing run --rm tests
```

### Зупинка

```bash
docker-compose down
```

Щоб також видалити volumes з даними MongoDB:

```bash
docker-compose down -v
```

---

## Локальний запуск

### Вимоги

- Python 3.11+
- MongoDB (локально або через Docker)

### Кроки

```bash
# 1. Клонувати репозиторій
git clone https://github.com/your-username/your-repo.git
cd your-repo

# 2. Створити та активувати venv
python -m venv venv
source venv/bin/activate     # Linux/macOS
venv\Scripts\activate        # Windows

# 3. Встановити залежності
pip install -r requirements.txt

# 4. Запустити MongoDB (якщо не запущено)
docker run -d -p 27017:27017 mongo:7.0

# 5. Встановити змінні середовища
export MONGO_URI=mongodb://localhost:27017/
export DB_NAME=appdb

# 6. Запустити застосунок
python app/main.py
```

---

## Змінні середовища

| Змінна      | Опис                                       | Значення за замовчуванням |
| ----------- | ------------------------------------------ | ------------------------- |
| `MONGO_URI` | URI підключення до MongoDB                 | `mongodb://mongo:27017/`  |
| `DB_NAME`   | Назва бази даних                           | `appdb`                   |
| `FLASK_ENV` | Режим Flask (`development` / `production`) | `production`              |

---

## API ендпоінти

### `GET /`

Перевірка роботи сервера.

**Відповідь:**

```json
{ "status": "ok", "message": "Flask API is running" }
```

---

### `GET /health`

Перевірка підключення до бази даних.

**Відповідь (успіх):**

```json
{ "status": "healthy", "db": "connected" }
```

**Відповідь (помилка):** HTTP 500

---

### `GET /items`

Отримати всі елементи з колекції.

**Приклад запиту:**

```bash
curl http://localhost:5000/items
```

**Відповідь:**

```json
[
  { "name": "item1", "value": 10 },
  { "name": "item2", "value": 20 }
]
```

---

### `POST /items`

Створити новий елемент.

**Тіло запиту (JSON):**

```json
{ "name": "item1", "value": 42 }
```

**Приклад запиту:**

```bash
curl -X POST http://localhost:5000/items \
  -H "Content-Type: application/json" \
  -d '{"name": "item1", "value": 42}'
```

**Відповідь:** HTTP 201

```json
{ "message": "Item created", "item": { "name": "item1", "value": 42 } }
```

---

### `DELETE /items/<name>`

Видалити елемент за ім'ям.

**Приклад запиту:**

```bash
curl -X DELETE http://localhost:5000/items/item1
```

**Відповідь:**

```json
{ "message": "Item 'item1' deleted" }
```

---

## Тести

### Запуск тестів локально

```bash
pytest tests/ -v
```

### Очікуваний вивід

```
tests/test_app.py::test_index PASSED
tests/test_app.py::test_get_items_empty PASSED
tests/test_app.py::test_create_item_success PASSED
tests/test_app.py::test_create_item_missing_name PASSED
tests/test_app.py::test_delete_item_not_found PASSED
tests/test_app.py::test_delete_item_success PASSED

6 passed in 0.42s
```

### Запуск у Docker

```bash
docker-compose --profile testing run --rm tests
```

---

## Перевірка роботи

### Через браузер

Відкрийте `http://localhost:5000/` — має відображатися JSON-відповідь зі статусом `ok`.

### Через curl

```bash
# Перевірка статусу
curl http://localhost:5000/health

# Додати елемент
curl -X POST http://localhost:5000/items \
  -H "Content-Type: application/json" \
  -d '{"name": "test", "value": 99}'

# Отримати всі елементи
curl http://localhost:5000/items
```

### Через Postman

1. Імпортуйте `http://localhost:5000` як базовий URL.
2. Виконайте `GET /health` — статус повинен бути `200 OK`.
3. Виконайте `POST /items` із тілом `{"name": "hello", "value": 1}`.
4. Виконайте `GET /items` — новий елемент має бути у списку.

---

## CI/CD

Пайплайн GitHub Actions запускається при кожному push у гілки `main` та `dev`:

1. **Lint** — перевірка стилю коду через `flake8`
2. **Test** — запуск юніт-тестів через `pytest`
3. **Build** — збірка Docker-образів (app + test)

Конфігурація: `.github/workflows/ci.yml`
