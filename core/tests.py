"""Простые автотесты. Запуск:  python manage.py test"""
from django.contrib.auth.models import User
from django.test import TestCase

from .matching import calculate_score, is_suitable
from .models import Like, Message, Profile


def make_user(login, **fields):
    """Создаёт пользователя с анкетой. Поля анкеты можно переопределить."""
    user = User.objects.create_user(login, password='pass12345')
    data = dict(name=login, age=20, gender='f', city='Екатеринбург', district='Центр',
                budget_min=10000, budget_max=20000)
    data.update(fields)
    Profile.objects.create(user=user, **data)
    return user


class MatchingTests(TestCase):
    def test_perfect_match(self):
        a = make_user('a').profile
        b = make_user('b').profile
        self.assertTrue(is_suitable(a, b))
        score, reasons = calculate_score(a, b)
        self.assertEqual(score, 100)

    def test_other_city_filtered(self):
        a = make_user('a').profile
        b = make_user('b', city='Москва').profile
        self.assertFalse(is_suitable(a, b))

    def test_budget_not_overlap(self):
        a = make_user('a', budget_min=5000, budget_max=8000).profile
        b = make_user('b', budget_min=15000, budget_max=20000).profile
        self.assertFalse(is_suitable(a, b))

    def test_gender_preference(self):
        a = make_user('a', pref_gender='f').profile
        b = make_user('b', gender='m').profile
        self.assertFalse(is_suitable(a, b))

    def test_smoker_loses_points(self):
        a = make_user('a').profile  # не курит и против курения
        b = make_user('b', smokes=True).profile
        score, reasons = calculate_score(a, b)
        self.assertEqual(score, 80)


class ViewTests(TestCase):
    def test_like_creates_match_and_chat_works(self):
        anna = make_user('anna')
        maria = make_user('maria')

        # Анна отмечает Марию, чата ещё нет
        self.client.login(username='anna', password='pass12345')
        self.client.post(f'/like/{maria.id}/')
        response = self.client.get(f'/chat/{maria.id}/')
        self.assertRedirects(response, '/matches/')

        # Мария отмечает Анну — появляется матч
        self.client.login(username='maria', password='pass12345')
        self.client.post(f'/like/{anna.id}/')
        response = self.client.get(f'/chat/{anna.id}/')
        self.assertEqual(response.status_code, 200)

        # Мария пишет сообщение
        self.client.post(f'/chat/{anna.id}/', {'text': 'Привет!'})
        self.assertEqual(Message.objects.count(), 1)

    def test_search_page(self):
        make_user('anna')
        make_user('maria')
        self.client.login(username='anna', password='pass12345')
        response = self.client.get('/search/')
        self.assertContains(response, 'maria')

    def test_unique_email_on_register(self):
        # Первая регистрация проходит
        r1 = self.client.post('/register/', {
            'username': 'user1',
            'email': 'Test@Example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(r1.status_code, 302)
        # Вторая с той же почтой (даже в другом регистре) — ошибка
        r2 = self.client.post('/register/', {
            'username': 'user2',
            'email': 'test@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(r2.status_code, 200)
        self.assertContains(r2, 'На эту почту уже зарегистрирован аккаунт.')

    def test_contacts_visibility_and_telegram_url(self):
        anna = make_user('anna')
        maria = make_user('maria', telegram='@maria_tg', show_contacts_to_all=False)
        self.assertEqual(maria.profile.telegram_url(), 'https://t.me/maria_tg')

        self.client.login(username='anna', password='pass12345')
        # Пока нет матча — Telegram скрыт
        r = self.client.get(f'/user/{maria.id}/')
        self.assertNotContains(r, 'https://t.me/maria_tg')
        self.assertContains(r, 'Контакты откроются после взаимного')

        # Открываем контакты всем — теперь видно
        maria.profile.show_contacts_to_all = True
        maria.profile.save()
        r = self.client.get(f'/user/{maria.id}/')
        self.assertContains(r, 'https://t.me/maria_tg')

    def test_manual_search_filters(self):
        make_user('anna', city='Екатеринбург')
        make_user('sergey', city='Москва', smokes=False)
        make_user('smoker', city='Москва', smokes=True)
        self.client.login(username='anna', password='pass12345')

        # Ищем некурящих в Москве (в нижнем регистре)
        r = self.client.get('/search/', {'city': 'москва', 'no_smoking': 'on'})
        self.assertContains(r, 'sergey')
        self.assertNotContains(r, 'smoker')
