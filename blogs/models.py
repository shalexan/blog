from django.contrib.auth.models import User
from django.db import models


class BlogPost(models.Model):
    """Публикация блога."""

    title = models.CharField('заголовок', max_length=200)
    text = models.TextField('текст')
    date_added = models.DateTimeField('дата публикации', auto_now_add=True)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='blog_posts',
        verbose_name='автор',
    )

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'публикации'
        # Новые записи первыми; id разрешает совпадение времени публикации.
        ordering = ['-date_added', '-id']

    def __str__(self):
        """Возвращает заголовок публикации."""
        return self.title
