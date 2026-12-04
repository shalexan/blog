from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogPostTests(TestCase):
    """Проверки обязательных сценариев приёмки."""

    def setUp(self):
        self.author = User.objects.create_user(
            username='author',
            password='author-pass-123',
        )
        self.other = User.objects.create_user(
            username='other',
            password='other-pass-123',
        )
        self.first_post = BlogPost.objects.create(
            owner=self.author,
            title='Первая публикация',
            text='Текст первой публикации.',
        )
        self.second_post = BlogPost.objects.create(
            owner=self.author,
            title='Вторая публикация',
            text='Текст второй публикации.',
        )
        self.index_url = reverse('blogs:index')
        self.create_url = reverse('blogs:post_create')
        self.edit_url = reverse(
            'blogs:post_edit',
            args=[self.first_post.id],
        )

    def test_posts_are_public(self):
        response = self.client.get(self.index_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Первая публикация')
        self.assertContains(response, 'Вторая публикация')

    def test_posts_are_ordered_newest_first(self):
        response = self.client.get(self.index_url)
        posts = list(response.context['posts'])
        self.assertEqual(posts[0], self.second_post)
        self.assertEqual(posts[1], self.first_post)

    def test_empty_blog_shows_message(self):
        BlogPost.objects.all().delete()
        response = self.client.get(self.index_url)
        self.assertContains(response, 'Пока нет ни одной публикации')

    def test_anonymous_cannot_create_post(self):
        response = self.client.get(self.create_url)
        self.assertRedirects(
            response,
            reverse('users:login') + '?next=' + self.create_url,
        )
        self.assertNotContains(
            self.client.get(self.index_url),
            reverse('blogs:post_create'),
        )

    def test_create_assigns_current_user_as_author(self):
        self.client.force_login(self.author)
        response = self.client.post(self.create_url, {
            'title': 'Новая публикация',
            'text': 'Текст новой публикации.',
        })
        self.assertRedirects(response, self.index_url)
        post = BlogPost.objects.get(title='Новая публикация')
        self.assertEqual(post.owner, self.author)

    def test_author_can_edit_post(self):
        self.client.force_login(self.author)
        response = self.client.post(self.edit_url, {
            'title': 'Изменённая публикация',
            'text': 'Новый текст.',
        })
        self.assertRedirects(response, self.index_url)
        self.first_post.refresh_from_db()
        self.assertEqual(self.first_post.title, 'Изменённая публикация')
        self.assertEqual(self.first_post.text, 'Новый текст.')

    def test_other_user_cannot_edit_post(self):
        self.client.force_login(self.other)
        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 404)

    def test_edit_link_is_visible_only_to_author(self):
        self.client.force_login(self.author)
        self.assertContains(self.client.get(self.index_url), self.edit_url)

        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(self.index_url), self.edit_url)

    def test_missing_id_returns_404(self):
        self.client.force_login(self.author)
        response = self.client.get(
            reverse('blogs:post_edit', args=[999999]),
        )
        self.assertEqual(response.status_code, 404)

    def test_hidden_owner_field_cannot_change_author(self):
        self.client.force_login(self.author)
        self.client.post(self.edit_url, {
            'title': 'Первая публикация',
            'text': 'Текст первой публикации.',
            'owner': self.other.id,
        })
        self.first_post.refresh_from_db()
        self.assertEqual(self.first_post.owner, self.author)

    def test_registration_creates_user_and_logs_in(self):
        response = self.client.post(reverse('users:register'), {
            'username': 'newstudent',
            'password1': 'new-student-pass-123',
            'password2': 'new-student-pass-123',
        })
        self.assertRedirects(response, self.index_url)
        self.assertTrue(User.objects.filter(username='newstudent').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_get_logout_returns_405_and_keeps_session(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('users:logout'))
        self.assertEqual(response.status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)
