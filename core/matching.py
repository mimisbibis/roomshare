"""
Алгоритм подбора соседей.

Работает в два шага:
1. is_suitable()  — отсеивает тех, кто точно не подходит (фильтр).
2. calculate_score() — считает баллы совместимости от 0 до 100.
"""


def gender_ok(me, other):
    """Подходит ли пол человека other под пожелания человека me."""
    return me.pref_gender == 'any' or me.pref_gender == other.gender


def age_ok(me, other):
    """Подходит ли возраст человека other под пожелания человека me."""
    return me.pref_age_min <= other.age <= me.pref_age_max


def budgets_overlap(me, other):
    """Пересекаются ли бюджеты. Например, 10–20 тыс. и 15–25 тыс. пересекаются."""
    return me.budget_min <= other.budget_max and other.budget_min <= me.budget_max


def is_suitable(me, other):
    """Шаг 1: фильтр. Возвращает True, если кандидата можно показывать."""
    if me.city.strip().lower() != other.city.strip().lower():
        return False
    if not budgets_overlap(me, other):
        return False
    # Пожелания должны выполняться в обе стороны
    if not gender_ok(me, other) or not gender_ok(other, me):
        return False
    if not age_ok(me, other) or not age_ok(other, me):
        return False
    return True


def calculate_score(me, other):
    """
    Шаг 2: считает баллы совместимости.
    Возвращает пару: (баллы, список причин), например (75, ['Один район', ...]).
    """
    score = 0
    reasons = []

    # Один район — 20 баллов
    if me.district and me.district.strip().lower() == other.district.strip().lower():
        score += 20
        reasons.append('Один район')

    # Бюджеты пересекаются — 20 баллов
    if budgets_overlap(me, other):
        score += 20
        reasons.append('Подходит бюджет')

    # Курение устраивает обоих — 20 баллов
    # (если человек курит, то другой должен быть не против)
    smoking_ok_for_me = (not other.smokes) or me.ok_smoking
    smoking_ok_for_other = (not me.smokes) or other.ok_smoking
    if smoking_ok_for_me and smoking_ok_for_other:
        score += 20
        reasons.append('Нет проблем с курением')

    # Животные устраивают обоих — 15 баллов
    pets_ok_for_me = (not other.has_pets) or me.ok_pets
    pets_ok_for_other = (not me.has_pets) or other.ok_pets
    if pets_ok_for_me and pets_ok_for_other:
        score += 15
        reasons.append('Нет проблем с животными')

    # Одинаковый режим дня — 15 баллов
    if me.schedule == other.schedule:
        score += 15
        reasons.append('Одинаковый режим дня')

    # Похожая чистоплотность (разница не больше 1) — 10 баллов
    if abs(me.cleanliness - other.cleanliness) <= 1:
        score += 10
        reasons.append('Похожая чистоплотность')

    return score, reasons
