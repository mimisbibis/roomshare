from django.urls import path

from . import views

# Список адресов сайта: адрес → функция из views.py
urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('user/<int:user_id>/', views.profile_view, name='profile_view'),
    path('search/', views.search, name='search'),
    path('like/<int:user_id>/', views.like, name='like'),
    path('skip/<int:user_id>/', views.skip, name='skip'),
    path('matches/', views.matches, name='matches'),
    path('chat/<int:user_id>/', views.chat, name='chat'),
    path('chat/<int:user_id>/messages/', views.chat_messages, name='chat_messages'),
    path('report/<int:user_id>/', views.report, name='report'),
]
