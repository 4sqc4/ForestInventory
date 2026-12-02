# Forest Inventory

Учебное веб-приложение для учёта компьютерного оборудования. Приложение написано на Python (Flask), использует SQLite и HTML/CSS/JavaScript.

## Возможности

- просмотр списка оборудования;
- добавление, редактирование и удаление записей;
- главная панель со статистикой;
- страница с технической информацией.

## Требования

Для локального запуска рекомендуется Python 3.12. Gunicorn устанавливается только вне Windows.

Для контейнерного запуска: Docker Engine и Docker Compose plugin.

## Локальный запуск (Windows)

Откройте PowerShell в папке проекта и выполните:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Откройте http://127.0.0.1:5000.

В Linux/macOS активация окружения:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Запуск через Docker Compose

1. При необходимости скопируйте `.env.example` в `.env` и задайте собственный длинный случайный `SECRET_KEY`. Файл `.env` не нужно загружать на GitHub.
2. Соберите образ и запустите контейнер:

   ```bash
   docker compose up -d --build
   ```

3. Откройте в браузере `http://АДРЕС_СЕРВЕРА:5000`.

Проверить состояние:

```bash
docker compose ps
docker compose logs -f
```

Остановить приложение:

```bash
docker compose down
```

Данные SQLite сохраняются в Docker volume `forest_inventory_data`, поэтому обычное пересоздание контейнера их не удаляет. **Не используйте `docker compose down -v`, если хотите сохранить базу данных.**

## Загрузка на GitHub

1. Создайте на GitHub новый публичный репозиторий с именем `ForestInventory`.
2. Не добавляйте при создании README, `.gitignore` или лицензию — они уже есть в проекте.
3. Загрузите содержимое этой папки в репозиторий (Add file → Upload files) или выполните команды из раздела ниже.

### Загрузка через Git

```bash
git init
git add .
git commit -m "Initial commit: Forest Inventory"
git branch -M main
git remote add origin https://github.com/ВАШ_ЛОГИН/ForestInventory.git
git push -u origin main
```

Замените `ВАШ_ЛОГИН` на свой логин GitHub. Если Git сообщает, что `origin` уже существует, используйте `git remote set-url origin https://github.com/ВАШ_ЛОГИН/ForestInventory.git`.

## Структура проекта

```text
ForestInventory/
├── app.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── .env.example
├── README.md
├── templates/
└── static/
```

## Примечания

- При первом запуске создаётся таблица `equipment` и добавляются демонстрационные записи, только при создании таблицы.
- В Docker база хранится по пути `/data/database.db` в постоянном Docker volume.
- Для учебного проекта приложение публикует порт `5000`. Приложение не имеет авторизации: используйте только доверенную учебную сеть. Для публичной эксплуатации необходимы авторизация, HTTPS и защита от CSRF.

## Исправление ошибки Invalid requirement при сборке Docker

Если при `docker compose up -d --build` установка зависимостей завершается ошибкой `Invalid requirement`, проверьте `requirements.txt`: в старой версии вместо переносов строк могли быть записаны буквальные символы `\n`.

В консоли Debian, находясь в каталоге проекта (например, `/opt/ForestInventory`), выполните:

```bash
printf 'Flask>=3.0,<4.0\ngunicorn>=22.0,<24.0\n' > requirements.txt
cat requirements.txt
docker compose up -d --build
docker compose ps
ip -4 addr show eth0
```

Файл должен содержать две отдельные строки. После успешного запуска откройте `http://IP_КОНТЕЙНЕРА:5000`. Если возникнет другая ошибка, проверьте `docker compose logs --tail=50`. Переустанавливать Docker или пересоздавать CT не требуется.

Для нового развёртывания рекомендуется проверенная на Windows ветка `fix/deployment-audit`, где формат зависимостей уже исправлен:

```bash
git clone -b fix/deployment-audit https://github.com/4sqc4/ForestInventory.git
```
