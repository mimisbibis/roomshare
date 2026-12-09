"""
Команда для заполнения базы тестовыми данными.
Запуск:  python manage.py fill_demo

Создаёт администратора (admin / admin123) и несколько тестовых пользователей
с паролем demo12345.
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Like, Profile

DEMO_PEOPLE = [
    # логин, имя, возраст, пол, город, район, бюджет от, до, курит, животные, режим, чистота
    ('anna', 'Анна', 20, 'f', 'Екатеринбург', 'Центр', 12000, 18000, False, False, 'lark', 5),
    ('maria', 'Мария', 22, 'f', 'Екатеринбург', 'Центр', 10000, 16000, False, True, 'lark', 4),
    ('olga', 'Ольга', 24, 'f', 'Екатеринбург', 'Уралмаш', 15000, 22000, True, False, 'owl', 3),
    ('ivan', 'Иван', 19, 'm', 'Екатеринбург', 'Центр', 9000, 15000, False, False, 'owl', 3),
    ('dmitry', 'Дмитрий', 23, 'm', 'Екатеринбург', 'ВИЗ', 12000, 20000, False, True, 'lark', 4),
    ('ahmed', 'Ахмед', 26, 'm', 'Екатеринбург', 'Центр', 14000, 25000, False, False, 'lark', 5),
    ('sergey', 'Сергей', 21, 'm', 'Москва', 'Арбат', 25000, 40000, False, False, 'owl', 2),
]


class Command(BaseCommand):
    help = 'Заполняет базу тестовыми пользователями'

    def handle(self, *args, **options):
        # Администратор (он же модератор)
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write('Создан администратор: admin / admin123')

        for (login, name, age, gender, city, district, b_min, b_max,
             smokes, pets, schedule, clean) in DEMO_PEOPLE:
            if User.objects.filter(username=login).exists():
                continue  # уже создан раньше
            user = User.objects.create_user(login, password='demo12345')
            Profile.objects.create(
                user=user, name=name, age=age, gender=gender, city=city, district=district,
                budget_min=b_min, budget_max=b_max, smokes=smokes, has_pets=pets,
                schedule=schedule, cleanliness=clean,
                about=f'Привет! Меня зовут {name}, ищу соседа для совместной аренды.',
                ok_smoking=smokes, ok_pets=True,
            )
            self.stdout.write(f'Создан пользователь: {login} / demo12345')

        # Пусть Анна и Мария уже отметили друг друга — чтобы сразу был пример чата
        anna = User.objects.get(username='anna')
        maria = User.objects.get(username='maria')
        Like.objects.get_or_create(from_user=anna, to_user=maria, defaults={'is_like': True})
        Like.objects.get_or_create(from_user=maria, to_user=anna, defaults={'is_like': True})

        self.stdout.write(self.style.SUCCESS('Готово!'))
