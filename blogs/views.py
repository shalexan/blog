from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    """Выводит все публикации, новые записи первыми."""
    # id разрешает совпадение времени публикации у записей, созданных подряд.
    posts = BlogPost.objects.order_by('-date_added', '-id')
    context = {'posts': posts}
    return render(request, 'blogs/index.html', context)


@login_required
def post_create(request):
    """Создаёт новую публикацию текущего пользователя."""
    if request.method != 'POST':
        form = BlogPostForm()
    else:
        form = BlogPostForm(data=request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            return redirect('blogs:index')
    context = {'form': form, 'title': 'Новая публикация'}
    return render(request, 'blogs/post_form.html', context)


@login_required
def post_edit(request, post_id):
    """Редактирует публикацию, принадлежащую текущему пользователю."""
    post = get_object_or_404(BlogPost, id=post_id, owner=request.user)
    if request.method != 'POST':
        form = BlogPostForm(instance=post)
    else:
        form = BlogPostForm(instance=post, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('blogs:index')
    context = {
        'form': form,
        'post': post,
        'title': 'Редактирование публикации',
    }
    return render(request, 'blogs/post_form.html', context)
