"""Определяет схемы URL для приложения blogs."""

from django.urls import path

from . import views

app_name = 'blogs'

urlpatterns = [
    # Домашняя страница со всеми публикациями.
    path('', views.index, name='index'),
    # Создание публикации.
    path('posts/new/', views.post_create, name='post_create'),
    # Редактирование публикации.
    path('posts/<int:post_id>/edit/', views.post_edit, name='post_edit'),
]
