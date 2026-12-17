
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now

from core.constants import POSTS_BY_PAGE
from .forms import (
    CommentForm,
    PostForm,
    ProfileForm,
    RegistrationForm,
)
from .models import Category, Comment, Post, Profile

User = get_user_model()


def visible_posts():
    return (
        Post.objects.select_related(
            'author', 'category', 'location'
        )
        .annotate(comment_count=Count('comments'))
        .filter(
            is_published=True,
            pub_date__lte=now(),
            category__is_published=True,
        )
        .order_by('-pub_date', '-created_at')
    )


def paginate(request, posts):
    return Paginator(
        posts.order_by('-pub_date', '-created_at'),
        POSTS_BY_PAGE,
    ).get_page(request.GET.get('page'))


def index(request):
    page_obj = paginate(request, visible_posts())
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )
    posts = visible_posts().filter(category=category)
    return render(request, 'blog/category.html', {
        'page_obj': paginate(request, posts),
        'category': category,
    })


def post_detail(request, post_id):
    post = get_object_or_404(
        Post.objects.select_related('author', 'category', 'location'),
        pk=post_id,
    )
    is_owner = (
        request.user.is_authenticated
        and request.user == post.author
    )

    if not is_owner and not visible_posts().filter(pk=post.pk).exists():
        raise Http404

    comments = post.comments.select_related('author').order_by('created_at')

    return render(request, 'blog/detail.html', {
        'post': post,
        'comments': comments,
        'form': CommentForm(),
    })


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)

    profile_data, created = Profile.objects.get_or_create(
        user=profile_user
    )

    posts = (
        Post.objects.filter(author=profile_user)
        .select_related('author', 'category', 'location')
        .annotate(comment_count=Count('comments'))
        .order_by('-pub_date', '-created_at')
    )

    if not (
        request.user.is_authenticated
        and request.user == profile_user
    ):
        posts = posts.filter(
            is_published=True,
            pub_date__lte=now(),
            category__is_published=True,
        )

    return render(request, 'blog/profile.html', {
        'profile': profile_user,
        'profile_data': profile_data,
        'page_obj': paginate(request, posts),
    })


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST or None,
        instance=request.user,
    )
    if form.is_valid():
        form.save()
        return redirect(
            'blog:profile',
            username=request.user.username,
        )

    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    form = PostForm(
        request.POST or None,
        request.FILES or None,
    )
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect(
            'blog:profile',
            username=request.user.username,
        )

    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.pk)

    form = PostForm(
        request.POST or None,
        request.FILES or None,
        instance=post,
    )

    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post.pk)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.pk)

    if request.method == 'POST':
        post.delete()
        return redirect(
            'blog:profile',
            username=request.user.username,
        )

    return render(request, 'blog/create.html', {'post': post})


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if request.method == 'POST':
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()

    return redirect('blog:post_detail', post_id=post.pk)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id,
    )

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    form = CommentForm(
        request.POST or None,
        instance=comment,
    )

    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {
        'form': form,
        'comment': comment,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id,
    )

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {
        'comment': comment,
    })


def registration(request):
    form = RegistrationForm(request.POST or None)

    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('blog:profile', username=user.username)

    return render(
        request,
        'registration/registration_form.html',
        {'form': form},
    )
