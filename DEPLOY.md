# 🚀 Как выложить «Соседей» в интернет (PythonAnywhere, бесплатно)

В итоге сайт будет открываться по адресу `https://ВАШ_ЛОГИН.pythonanywhere.com`.
На всё уходит примерно 20–30 минут.

---

## Шаг 1. Загрузить проект на GitHub
> ✅ **Уже сделано:** https://github.com/mimisbibis/roomshare (приватный репозиторий). Переходите к шагу 2.
1. Зарегистрируйтесь на https://github.com.
2. Нажмите **New repository**. Название — `roomshare`, галочки **не** ставьте и нажмите **Create repository**.
3. В PowerShell на своём компьютере выполните (замените `ВАШ_GITHUB_ЛОГИН`):
   ```powershell
   cd C:\Users\nikit\.gemini\antigravity\scratch\roomshare
   git remote add origin https://github.com/ВАШ_GITHUB_ЛОГИН/roomshare.git
   git push -u origin main
   ```
   Git попросит войти в GitHub, и откроется окно браузера.

> Папка `venv` и файл базы `db.sqlite3` на GitHub не попадут: они перечислены в `.gitignore`. Так и нужно.

## Шаг 2. Зарегистрироваться на PythonAnywhere
https://www.pythonanywhere.com → **Pricing & signup** → **Create a Beginner account** (бесплатно).
Ваш логин станет частью адреса сайта.

## Шаг 3. Скачать проект и установить Django
Откройте вкладку **Consoles** → **Bash** и выполните по очереди:
> **Репозиторий приватный**, поэтому при `git clone` Git спросит логин и пароль. Пароль от GitHub здесь **не подойдёт**,
> нужен токен: GitHub → Settings → Developer settings → Personal access tokens → **Fine-grained tokens** →
> Generate new token → доступ только к репозиторию `roomshare`, права **Contents: Read-only**.
> При запросе пароля вставьте этот токен.
> Есть путь проще: сделать репозиторий публичным (GitHub → Settings репозитория → Change visibility),
> тогда ни логин, ни токен не нужны.

```bash
git clone https://github.com/mimisbibis/roomshare.git
cd roomshare
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```
Если нужны тестовые пользователи:
```bash
python manage.py fill_demo
```
Если нужен свой администратор вместо `admin / admin123`:
```bash
python manage.py createsuperuser
```

Сгенерируйте секретный ключ. Он понадобится на шаге 5, скопируйте его:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Шаг 4. Создать веб-приложение
Вкладка **Web** → **Add a new web app** → **Next** → **Manual configuration** (не «Django»!) → **Python 3.12** → **Next**.

На открывшейся странице заполните:

| Раздел | Что указать |
|---|---|
| **Virtualenv** | `/home/ВАШ_ЛОГИН/roomshare/venv` |
| **Static files** → URL | `/static/` |
| **Static files** → Directory | `/home/ВАШ_ЛОГИН/roomshare/staticfiles` |
| **Security** → Force HTTPS | Включить |

## Шаг 5. Настроить WSGI-файл
1. На той же вкладке **Web** нажмите ссылку **WSGI configuration file** (`/var/www/..._wsgi.py`).
2. Удалите **всё**, что там написано.
3. Вставьте содержимое файла [`deploy/pythonanywhere_wsgi.py`](deploy/pythonanywhere_wsgi.py).
4. Замените `ВАШ_ЛОГИН` (2 места) и вставьте секретный ключ из шага 3.
5. Нажмите **Save**.

## Шаг 6. Запустить
Вкладка **Web** → зелёная кнопка **Reload**. Откройте `https://ВАШ_ЛОГИН.pythonanywhere.com` — сайт должен работать 🎉

---

## Как обновить сайт после изменений в коде
На компьютере:
```powershell
git add .
git commit -m "Что изменил"
git push
```
На PythonAnywhere в Bash-консоли:
```bash
cd roomshare
source venv/bin/activate
git pull
python manage.py migrate                  # если меняли models.py
python manage.py collectstatic --noinput  # если меняли CSS
```
Затем **Web → Reload**.

## Если что-то не работает
- На вкладке **Web** внизу есть ссылка **Error log**. Там видна причина ошибки.
- **«Bad Request (400)»** — неправильно указан `DJANGO_ALLOWED_HOSTS` в WSGI-файле.
- **Сайт без оформления** — проверьте настройку Static files и что выполнен `collectstatic`.
- **Бесплатный тариф:** раз в 3 месяца нужно заходить на PythonAnywhere и нажимать **«Run until 3 months from today»** на вкладке **Web**, иначе сайт отключат.
