"""Определяет схемы URL для пользователей."""

from django.urls import include, path

from . import views

app_name = 'users'

urlpatterns = [
    # Включить URL авторизации Django: вход, выход и другие.
    path('', include('django.contrib.auth.urls')),
    # Страница регистрации.
    path('register/', views.register, name='register'),
]
