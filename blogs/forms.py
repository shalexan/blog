from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Форма создания и редактирования публикации.

    Пользователь изменяет только заголовок и текст. Автор назначается
    в представлении, дата публикации заполняется автоматически.
    """

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        labels = {
            'title': 'Заголовок',
            'text': 'Текст публикации',
        }
        widgets = {
            'text': forms.Textarea(attrs={'rows': 8}),
        }
