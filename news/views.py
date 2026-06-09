from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import News, Comment
from .forms import RegisterForm, CommentForm


def index(request):
    latest_news = News.objects.all()[:3]
    return render(request, 'news/index.html', {'latest_news': latest_news})


def contacts(request):
    return render(request, 'news/contacts.html')


def news_list(request):
    search = request.GET.get('search', '')
    sort = request.GET.get('sort', 'newest')

    news_qs = News.objects.all()

    if search:
        news_qs = news_qs.filter(title__icontains=search)

    if sort == 'newest':
        news_qs = news_qs.order_by('-date')
    else:
        news_qs = news_qs.order_by('date')

    return render(request, 'news/news_list.html', {
        'news_list': news_qs,
        'search': search,
        'sort': sort,
    })


def news_detail(request, pk):
    news_item = get_object_or_404(News, pk=pk)
    comments = news_item.comments.all()

    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.news = news_item
            comment.author = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен!')
            return redirect('news_detail', pk=pk)
    else:
        form = CommentForm()

    return render(request, 'news/news_detail.html', {
        'news': news_item,
        'comments': comments,
        'form': form,
    })


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('index')
    else:
        form = RegisterForm()
    return render(request, 'news/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Вход выполнен!')
            return redirect('index')
        else:
            messages.error(request, 'Неверные данные')
    return render(request, 'news/login.html')


def user_logout(request):
    logout(request)
    messages.success(request, 'Вы вышли из системы')
    return redirect('index')