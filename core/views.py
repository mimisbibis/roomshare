from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm, RegisterForm, ReportForm, SearchFilterForm
from .matching import calculate_score, is_suitable
from .models import Like, Message, Profile


# ---------- Вспомогательные функции ----------

def has_profile(user):
    """Есть ли у пользователя анкета."""
    return Profile.objects.filter(user=user).exists()


def is_match(user1, user2):
    """Матч — когда оба поставили друг другу «Интересно»."""
    liked_1 = Like.objects.filter(from_user=user1, to_user=user2, is_like=True).exists()
    liked_2 = Like.objects.filter(from_user=user2, to_user=user1, is_like=True).exists()
    return liked_1 and liked_2


# ---------- Главная и регистрация ----------

def home(request):
    """Главная страница."""
    return render(request, 'core/home.html')


def register(request):
    """Регистрация нового пользователя."""
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # сразу входим
            messages.success(request, 'Вы зарегистрированы! Теперь заполните анкету.')
            return redirect('profile_edit')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


# ---------- Анкета ----------

@login_required
def profile_edit(request):
    """Создание или редактирование своей анкеты."""
    profile = Profile.objects.filter(user=request.user).first()  # None, если анкеты ещё нет

    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            new_profile = form.save(commit=False)
            new_profile.user = request.user
            new_profile.save()
            messages.success(request, 'Анкета сохранена.')
            return redirect('search')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'core/profile_edit.html', {'form': form})


@login_required
def profile_view(request, user_id):
    """Просмотр чужой анкеты."""
    other_user = get_object_or_404(User, id=user_id)
    other = get_object_or_404(Profile, user=other_user)

    score, reasons = None, []
    if has_profile(request.user) and other_user != request.user:
        score, reasons = calculate_score(request.user.profile, other)

    matched = is_match(request.user, other_user)
    can_see_contacts = (other_user == request.user) or other.show_contacts_to_all or matched

    return render(request, 'core/profile_view.html', {
        'other': other,
        'score': score,
        'reasons': reasons,
        'matched': matched,
        'can_see_contacts': can_see_contacts,
    })


# ---------- Подбор и поиск соседей ----------

@login_required
def search(request):
    """Автоподбор по анкете или ручной поиск по выбранным фильтрам."""
    if not has_profile(request.user):
        messages.info(request, 'Сначала заполните анкету.')
        return redirect('profile_edit')

    me = request.user.profile
    filter_form = SearchFilterForm(request.GET or None)
    # Если пользователь указал хотя бы один фильтр — включаем режим ручного поиска
    is_manual = any(value.strip() for value in request.GET.values())

    if is_manual and filter_form.is_valid():
        data = filter_form.cleaned_data
        candidates = Profile.objects.exclude(user=request.user).filter(user__is_active=True)

        if data.get('gender'):
            candidates = candidates.filter(gender=data['gender'])
        if data.get('age_min') is not None:
            candidates = candidates.filter(age__gte=data['age_min'])
        if data.get('age_max') is not None:
            candidates = candidates.filter(age__lte=data['age_max'])
        if data.get('budget_min') is not None:
            candidates = candidates.filter(budget_max__gte=data['budget_min'])
        if data.get('budget_max') is not None:
            candidates = candidates.filter(budget_min__lte=data['budget_max'])
        if data.get('has_flat'):
            candidates = candidates.filter(has_flat=True)
        if data.get('no_smoking'):
            candidates = candidates.filter(smokes=False)
        if data.get('no_pets'):
            candidates = candidates.filter(has_pets=False)

        city_q = (data.get('city') or '').strip().lower()
        district_q = (data.get('district') or '').strip().lower()

        results = []
        for other in candidates:
            # Город и район проверяем в Python, чтобы в SQLite не зависеть от регистра кириллицы
            if city_q and city_q not in other.city.lower():
                continue
            if district_q and district_q not in other.district.lower():
                continue
            score, reasons = calculate_score(me, other)
            results.append({'profile': other, 'score': score, 'reasons': reasons})
    else:
        # Автоматический подбор: скрываем тех, кого уже отметили
        already_marked = Like.objects.filter(from_user=request.user).values_list('to_user_id', flat=True)
        candidates = (
            Profile.objects
            .exclude(user=request.user)
            .exclude(user_id__in=already_marked)
            .filter(user__is_active=True)
        )
        results = []
        for other in candidates:
            if is_suitable(me, other):
                score, reasons = calculate_score(me, other)
                results.append({'profile': other, 'score': score, 'reasons': reasons})

    # Сортируем: у кого больше баллов — выше
    results.sort(key=lambda item: item['score'], reverse=True)

    return render(request, 'core/search.html', {
        'results': results,
        'filter_form': filter_form,
        'is_manual': is_manual,
    })


@login_required
def like(request, user_id):
    """Отметка «Интересно»."""
    return mark_user(request, user_id, is_like=True)


@login_required
def skip(request, user_id):
    """Отметка «Пропустить»."""
    return mark_user(request, user_id, is_like=False)


def mark_user(request, user_id, is_like):
    """Общий код для like и skip."""
    if request.method != 'POST':
        return redirect('search')

    other_user = get_object_or_404(User, id=user_id)
    if other_user == request.user:
        return redirect('search')

    # update_or_create: если отметка уже есть — обновим, если нет — создадим
    Like.objects.update_or_create(
        from_user=request.user,
        to_user=other_user,
        defaults={'is_like': is_like},
    )

    if is_like and is_match(request.user, other_user):
        messages.success(request, f'Это взаимно! Теперь вы можете написать {other_user.profile.name}.')
    return redirect('search')


# ---------- Матчи и чат ----------

@login_required
def matches(request):
    """Список людей, с которыми есть взаимный интерес."""
    i_liked = Like.objects.filter(from_user=request.user, is_like=True).values_list('to_user_id', flat=True)
    liked_me = Like.objects.filter(to_user=request.user, is_like=True).values_list('from_user_id', flat=True)

    # Взаимные — это те, кто есть в обоих списках
    mutual_ids = set(i_liked) & set(liked_me)
    profiles = Profile.objects.filter(user_id__in=mutual_ids, user__is_active=True)

    return render(request, 'core/matches.html', {'profiles': profiles})


def get_chat_messages(user1, user2):
    """Все сообщения между двумя пользователями."""
    return Message.objects.filter(
        Q(sender=user1, receiver=user2) | Q(sender=user2, receiver=user1)
    )


@login_required
def chat(request, user_id):
    """Страница чата: показывает переписку и отправляет новые сообщения."""
    other_user = get_object_or_404(User, id=user_id)

    if not is_match(request.user, other_user):
        messages.error(request, 'Чат доступен только при взаимном интересе.')
        return redirect('matches')

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Message.objects.create(sender=request.user, receiver=other_user, text=text)
        return redirect('chat', user_id=user_id)

    return render(request, 'core/chat.html', {
        'other': other_user.profile,
        'chat_messages': get_chat_messages(request.user, other_user),
    })


@login_required
def chat_messages(request, user_id):
    """
    Возвращает только список сообщений (кусочек HTML).
    Страница чата вызывает этот адрес каждые 3 секунды, чтобы показать новые сообщения.
    """
    other_user = get_object_or_404(User, id=user_id)
    if not is_match(request.user, other_user):
        return render(request, 'core/_messages.html', {'chat_messages': []})

    return render(request, 'core/_messages.html', {
        'chat_messages': get_chat_messages(request.user, other_user),
    })


# ---------- Жалобы ----------

@login_required
def report(request, user_id):
    """Отправка жалобы на пользователя."""
    target = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            new_report = form.save(commit=False)
            new_report.reporter = request.user
            new_report.target = target
            new_report.save()
            messages.success(request, 'Жалоба отправлена. Модератор её рассмотрит.')
            return redirect('search')
    else:
        form = ReportForm()

    return render(request, 'core/report.html', {'form': form, 'target': target})
