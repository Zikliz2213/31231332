# 🎵 Lewin Music — Social Music Platform

Социальная платформа для поиска и прослушивания музыки из SoundCloud с живым чатом, плейлистами и системой друзей.

![Stack](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Stack](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)
![Stack](https://img.shields.io/badge/WebSocket-010101?style=flat&logo=websocket&logoColor=white)

## ✨ Возможности

- 🔍 **Поиск музыки** — поиск по SoundCloud через неофициальный API
- 📻 **Стриминг** — воспроизведение треков в браузере
- 👤 **Авторизация** — регистрация и вход через JWT токены
- ❤️ **Избранное** — сохранение любимых треков
- 📝 **Плейлисты** — создание и управление плейлистами
- 👥 **Друзья** — добавление друзей и просмотр профилей
- 💬 **Живой чат** — WebSocket чат в реальном времени
- 🎨 **Apple Music UI** — минималистичный тёмный дизайн

## 📁 Структура проекта

```
lewin-music/
├── main.py              # FastAPI entry + WebSocket chat
├── config.py            # Настройки приложения
├── database.py          # SQLAlchemy setup
├── models.py            # ORM модели (User, Playlist, etc.)
├── schemas.py           # Pydantic схемы
├── auth.py              # JWT аутентификация
├── soundcloud.py        # SoundCloud API wrapper
├── routers/
│   ├── auth.py          # /api/auth/*
│   ├── users.py         # /api/users/*
│   ├── friends.py       # /api/friends/*
│   ├── playlists.py     # /api/playlists/*
│   ├── favorites.py     # /api/favorites/*
│   └── music.py         # /api/search, /api/stream/*
├── static/
│   └── index.html       # Frontend SPA
├── data/                # SQLite database (монтируемый том)
├── requirements.txt
├── Procfile
└── railway.json
```

## 🗄️ База данных (SQLite)

**Таблицы:**
- `users` — пользователи (id, username, email, password_hash, avatar_url, bio)
- `friendships` — связи дружбы (user_id, friend_id, status: pending/accepted)
- `playlists` — плейлисты (user_id, name, is_public)
- `playlist_tracks` — треки в плейлистах
- `favorite_tracks` — избранные треки
- `chat_messages` — сообщения чата

## 🚀 Локальный запуск

```bash
# 1. Клонировать репозиторий
git clone <repo-url>
cd lewin-music

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или: venv\Scripts\activate  # Windows

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Запустить сервер
python main.py
# или: uvicorn main:app --reload

# 5. Открыть в браузере
# http://localhost:8000
```

## 🌐 Деплой на Railway

### Шаг 1: Подготовка репозитория

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

### Шаг 2: Создание проекта в Railway

1. Войдите на [railway.app](https://railway.app)
2. Нажмите **"New Project"** → **"Deploy from GitHub repo"**
3. Выберите ваш репозиторий

### Шаг 3: Настройка переменных окружения

В настройках проекта Railway добавьте:

| Variable | Value |
|----------|-------|
| `SECRET_KEY` | `your-super-secret-key-min-32-chars` |
| `DATA_DIR` | `/data` |

### Шаг 4: Монтирование тома для SQLite

**Важно!** Без тома данные будут теряться при каждом редеплое.

1. В Railway откройте ваш сервис
2. Перейдите в **Settings** → **Volumes**
3. Нажмите **"Add Volume"**
4. Mount Path: `/data`
5. Name: `lewin-music-data`

### Шаг 5: Деплой

Railway автоматически задеплоит при пуше в main:

```bash
git push origin main
```

### Шаг 6: Получение URL

После успешного деплоя Railway выдаст URL вида:
`https://lewin-music-production.up.railway.app`

## 📡 API Endpoints

### Auth
- `POST /api/auth/register` — регистрация
- `POST /api/auth/login` — вход
- `GET /api/auth/me` — текущий пользователь

### Music
- `GET /api/search?q=query` — поиск треков
- `GET /api/trending` — популярные треки
- `GET /api/stream/{track_id}` — получить stream URL

### Favorites
- `GET /api/favorites/` — список избранного
- `POST /api/favorites/` — добавить в избранное
- `DELETE /api/favorites/{track_id}` — удалить

### Playlists
- `GET /api/playlists/` — мои плейлисты
- `POST /api/playlists/` — создать плейлист
- `GET /api/playlists/{id}` — детали плейлиста
- `POST /api/playlists/{id}/tracks` — добавить трек
- `DELETE /api/playlists/{id}/tracks/{track_id}` — удалить трек

### Friends
- `GET /api/friends/` — список друзей
- `POST /api/friends/request` — отправить запрос
- `POST /api/friends/accept/{id}` — принять запрос
- `DELETE /api/friends/{id}` — удалить друга

### Chat (WebSocket)
- `WS /ws/chat?token=JWT` — подключение к чату

## 🔧 Конфигурация

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `SECRET_KEY` | `lewin-music-...` | Секрет для JWT |
| `DATA_DIR` | `./data` | Путь к директории БД |
| `PORT` | `8000` | Порт сервера |
| `DEBUG` | `false` | Режим отладки |

## 🎨 Дизайн

- **Стиль**: Apple Music минимализм (тёмная тема)
- **Шрифт**: Inter (Google Fonts)
- **Цвета**: 
  - Background: `#000000`, `#1C1C1E`
  - Accent: `#FF375F`
  - Text: `#FFFFFF`, `#8E8E93`
- **Эффекты**: Glassmorphism на плеере и чате

## ⚠️ Важно

- SoundCloud API неофициальный — `client_id` автоматически извлекается из JS-бандлов
- При 401 ошибке `client_id` автоматически обновляется
- WebSocket чат требует авторизации
- Для production обязательно смените `SECRET_KEY`!

## 📜 License

MIT
