from django.contrib.auth.models import User
from django.db import models

# Варианты выбора для полей (первое значение хранится в базе, второе видит пользователь)
GENDER_CHOICES = [
    ('m', 'Мужской'),
    ('f', 'Женский'),
]

PREF_GENDER_CHOICES = [
    ('any', 'Не важно'),
    ('m', 'Мужской'),
    ('f', 'Женский'),
]

SCHEDULE_CHOICES = [
    ('lark', 'Жаворонок (рано ложусь, рано встаю)'),
    ('owl', 'Сова (поздно ложусь, поздно встаю)'),
]

REASON_CHOICES = [
    ('spam', 'Спам'),
    ('fraud', 'Мошенничество'),
    ('rude', 'Оскорбления'),
    ('fake', 'Фейковая анкета'),
    ('other', 'Другое'),
]


class Profile(models.Model):
    """Анкета пользователя. У каждого пользователя ровно одна анкета."""

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    # --- Основное ---
    name = models.CharField('Имя', max_length=50)
    age = models.PositiveIntegerField('Возраст')
    gender = models.CharField('Пол', max_length=1, choices=GENDER_CHOICES)
    city = models.CharField('Город', max_length=50)
    district = models.CharField('Район', max_length=50, blank=True)
    about = models.TextField('О себе', blank=True)

    # --- Жильё и деньги ---
    budget_min = models.PositiveIntegerField('Бюджет от (₽/мес)')
    budget_max = models.PositiveIntegerField('Бюджет до (₽/мес)')
    has_flat = models.BooleanField('У меня уже есть жильё, ищу соседа', default=False)
    flat_price = models.PositiveIntegerField('Полная цена жилья (₽/мес)', null=True, blank=True)
    flat_description = models.TextField('Описание жилья', blank=True)

    # --- Привычки ---
    smokes = models.BooleanField('Я курю', default=False)
    has_pets = models.BooleanField('У меня есть животные', default=False)
    schedule = models.CharField('Режим дня', max_length=4, choices=SCHEDULE_CHOICES, default='lark')
    cleanliness = models.PositiveIntegerField('Чистоплотность (1–5)', default=3)

    # --- Пожелания к соседу ---
    pref_gender = models.CharField('Пол соседа', max_length=3, choices=PREF_GENDER_CHOICES, default='any')
    pref_age_min = models.PositiveIntegerField('Возраст соседа от', default=18)
    pref_age_max = models.PositiveIntegerField('Возраст соседа до', default=99)
    ok_smoking = models.BooleanField('Сосед может курить', default=False)
    ok_pets = models.BooleanField('У соседа могут быть животные', default=True)

    # --- Способы связи ---
    telegram = models.CharField('Telegram (@ник или ссылка)', max_length=100, blank=True)
    other_contact = models.CharField('Другой способ связи (телефон, VK и т.п.)', max_length=120, blank=True)
    show_contacts_to_all = models.BooleanField(
        'Показывать контакты всем (если выключено — только при взаимном интересе)',
        default=False,
    )

    def telegram_url(self):
        """Превращает '@ivan' или 't.me/ivan' в рабочую ссылку https://t.me/ivan."""
        raw = self.telegram.strip()
        if not raw:
            return ''
        # Убираем начало ссылки, если пользователь вставил её целиком
        for prefix in ('https://t.me/', 'http://t.me/', 't.me/', '@'):
            if raw.lower().startswith(prefix):
                raw = raw[len(prefix):]
        raw = raw.strip('/ ')
        # Оставляем только безопасные символы для ника Telegram
        if raw and all(ch.isalnum() or ch == '_' for ch in raw):
            return f'https://t.me/{raw}'
        return ''

    def has_contacts(self):
        """Указал ли пользователь хоть какой-то способ связи."""
        return bool(self.telegram.strip() or self.other_contact.strip())

    def __str__(self):
        return f'{self.name}, {self.age} ({self.city})'

    class Meta:
        verbose_name = 'Анкета'
        verbose_name_plural = 'Анкеты'


class Like(models.Model):
    """Отметка «Интересно» (is_like=True) или «Пропустить» (is_like=False)."""

    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes_sent')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes_received')
    is_like = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        mark = 'Интересно' if self.is_like else 'Пропустить'
        return f'{self.from_user} → {self.to_user}: {mark}'

    class Meta:
        verbose_name = 'Отметка'
        verbose_name_plural = 'Отметки'


class Message(models.Model):
    """Сообщение в чате между двумя пользователями."""

    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_sent')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_received')
    text = models.TextField('Текст')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.sender} → {self.receiver}: {self.text[:30]}'

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['created_at']  # старые сообщения сверху, новые снизу


class Report(models.Model):
    """Жалоба одного пользователя на другого."""

    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports_sent')
    target = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports_received')
    reason = models.CharField('Причина', max_length=10, choices=REASON_CHOICES)
    comment = models.TextField('Комментарий', blank=True)
    is_resolved = models.BooleanField('Рассмотрена', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Жалоба на {self.target} от {self.reporter}'

    class Meta:
        verbose_name = 'Жалоба'
        verbose_name_plural = 'Жалобы'
