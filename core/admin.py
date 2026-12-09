from django.contrib import admin

from .models import Like, Message, Profile, Report

# Здесь мы настраиваем админ-панель — она же панель модератора (адрес /admin)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'age', 'gender', 'city', 'budget_min', 'budget_max', 'user_is_active']
    list_filter = ['city', 'gender']
    search_fields = ['name', 'city', 'user__username']

    @admin.display(boolean=True, description='Активен')
    def user_is_active(self, obj):
        return obj.user.is_active


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['target', 'reporter', 'reason', 'created_at', 'is_resolved']
    list_filter = ['is_resolved', 'reason']
    actions = ['mark_resolved', 'block_users']

    @admin.action(description='Отметить как рассмотренные')
    def mark_resolved(self, request, queryset):
        queryset.update(is_resolved=True)

    @admin.action(description='Заблокировать нарушителей')
    def block_users(self, request, queryset):
        for report in queryset:
            report.target.is_active = False  # заблокированный не сможет войти
            report.target.save()
        queryset.update(is_resolved=True)
        self.message_user(request, 'Пользователи заблокированы.')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'text', 'created_at']
    search_fields = ['text']


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['from_user', 'to_user', 'is_like', 'created_at']
