from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile, Report


class RegisterForm(UserCreationForm):
    """Форма регистрации: логин + пароль два раза (всё уже есть в Django)."""

    class Meta:
        model = User
        fields = ['username']


class ProfileForm(forms.ModelForm):
    """Форма анкеты. Поля берутся прямо из модели Profile."""

    class Meta:
        model = Profile
        exclude = ['user']  # пользователя подставим сами в views.py
        widgets = {
            'about': forms.Textarea(attrs={'rows': 3}),
            'flat_description': forms.Textarea(attrs={'rows': 3}),
            'cleanliness': forms.NumberInput(attrs={'min': 1, 'max': 5}),
        }

    def clean(self):
        """Дополнительные проверки, которые затрагивают сразу несколько полей."""
        data = super().clean()

        if data.get('budget_min') and data.get('budget_max'):
            if data['budget_min'] > data['budget_max']:
                self.add_error('budget_max', 'Бюджет «до» должен быть больше бюджета «от».')

        if data.get('pref_age_min') and data.get('pref_age_max'):
            if data['pref_age_min'] > data['pref_age_max']:
                self.add_error('pref_age_max', 'Возраст «до» должен быть больше возраста «от».')

        age = data.get('age')
        if age is not None and (age < 16 or age > 99):
            self.add_error('age', 'Возраст должен быть от 16 до 99 лет.')

        clean_level = data.get('cleanliness')
        if clean_level is not None and not 1 <= clean_level <= 5:
            self.add_error('cleanliness', 'Укажите число от 1 до 5.')

        return data


class ReportForm(forms.ModelForm):
    """Форма жалобы."""

    class Meta:
        model = Report
        fields = ['reason', 'comment']
        widgets = {'comment': forms.Textarea(attrs={'rows': 3})}
