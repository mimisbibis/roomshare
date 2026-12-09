# ================================================================
# WSGI-файл для PythonAnywhere.
#
# Его содержимое нужно СКОПИРОВАТЬ в файл, который PythonAnywhere
# создаёт сам: вкладка Web → ссылка «WSGI configuration file».
# Перед этим замените ВАШ_ЛОГИН и секретный ключ (см. DEPLOY.md).
# ================================================================
import os
import sys

# Путь к папке проекта (там, где лежит manage.py)
path = '/home/ВАШ_ЛОГИН/roomshare'
if path not in sys.path:
    sys.path.insert(0, path)

# Настройки для работы в интернете
os.environ['DJANGO_SETTINGS_MODULE'] = 'roomshare.settings'
os.environ['DJANGO_DEBUG'] = 'False'
os.environ['DJANGO_ALLOWED_HOSTS'] = 'ВАШ_ЛОГИН.pythonanywhere.com'
os.environ['DJANGO_SECRET_KEY'] = 'ВСТАВЬТЕ_СЮДА_СВОЙ_СЕКРЕТНЫЙ_КЛЮЧ'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
