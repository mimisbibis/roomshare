from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import GENDER_CHOICES, Profile, Report


class RegisterForm(UserCreationForm):
    """Форма регистрации: логин, уникальная почта и пароль два раза."""

    email = forms.EmailField(label='Электронная почта', required=True)

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_email(self):
        """Проверяем, что на эту почту ещё не зарегистрирован другой аккаунт."""
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('На эту почту уже зарегистрирован аккаунт.')
        return email


class ProfileForm(forms.ModelForm):
    """Форма анкеты. Поля берутся прямо из модели Profile."""

    class Meta:
        model = Profile
        exclude = ['user']  # пользователя подставим сами в views.py
        widgets = {
            'about': forms.Textarea(attrs={'rows': 3}),
            'flat_description': forms.Textarea(attrs={'rows': 3}),
            'cleanliness': forms.NumberInput(attrs={'min': 1, 'max': 5}),
            'telegram': forms.TextInput(attrs={'placeholder': '@username или https://t.me/username'}),
            'other_contact': forms.TextInput(attrs={'placeholder': 'Телефон, VK, WhatsApp...'}),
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


class SearchFilterForm(forms.Form):
    """Форма ручного поиска соседей по параметрам."""

    city = forms.CharField(label='Город', required=False, widget=forms.TextInput(attrs={'placeholder': 'Например, Екатеринбург'}))
    district = forms.CharField(label='Район', required=False, widget=forms.TextInput(attrs={'placeholder': 'Например, Центр'}))
    gender = forms.ChoiceField(label='Пол', required=False, choices=[('', 'Любой')] + GENDER_CHOICES)
    age_min = forms.IntegerField(label='Возраст от', required=False, min_value=16, max_value=99)
    age_max = forms.IntegerField(label='Возраст до', required=False, min_value=16, max_value=99)
    budget_min = forms.IntegerField(label='Бюджет от (₽)', required=False, min_value=0)
    budget_max = forms.IntegerField(label='Бюджет до (₽)', required=False, min_value=0)
    has_flat = forms.BooleanField(label='Только у кого есть жильё', required=False)
    no_smoking = forms.BooleanField(label='Не курит', required=False)
    no_pets = forms.BooleanField(label='Без животных', required=False)
