"""
Definition of views.
"""

from datetime import datetime
import re
from django.shortcuts import render
from django.http import HttpRequest, HttpResponse
from .forms import BlogForm, FeedbackForm

from django.contrib.auth.forms import UserCreationForm ##lab 6
from django.shortcuts import render, redirect ##lab 6

from django.db import models ## lab 8
from .models import Blog ## lab 8
from .models import Comment # использование модели комментариев lab 8
from .forms import CommentForm # использование формы ввода комментария lab 8


def home(request):
    """Renders the home page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/index.html'
    )

def contact(request):
    """Renders the contact page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/contact.html'
    )

def about(request):
    """Renders the about page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/about.html'
    )

def links(request):
    """Renders the links page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/links.html'
    )

def get_feedback(request): ## lab 5
    """Renders the feedback page. """
    
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            # Получаем очищенные данные
            feedback_data = {
                'username': form.cleaned_data['username'],
                'email': form.cleaned_data['email'],
                'site_rating': dict(form.fields['site_rating'].choices)[int(form.cleaned_data['site_rating'])],
                'liked_features':[ dict(form.fields['liked_features'].choices).get(int(value), 'liked_features')
                    for value in form.cleaned_data['liked_features']],
                'visit_frequency': dict(form.fields['visit_frequency'].choices)[form.cleaned_data['visit_frequency']],
                'age': form.cleaned_data['age'],
                'suggestions': form.cleaned_data['suggestions'],
            }
            
            return render(request, 'app/pool.html', {
                'form': form,
                'fb_data': feedback_data
            })
        else:
            render(request, 'app/pool.html', {'form': form})
    else:
        form = FeedbackForm()
        return render(request, 'app/pool.html', {'form': form})

class User: UserCreationForm ## lab 6

def registration(request):
    """Renders the registration page."""

    assert isinstance(request, HttpRequest)

    if request.method == "POST": # после отправки формы
        regform = UserCreationForm (request.POST)

        if regform.is_valid(): #валидация полей формы
            regform = regform.save(commit=False) # не сохраняем автоматически данные формы
            regform.is_staff = False # запрещен вход в административный раздел
            regform.is_active = True # активный пользователь
            regform.is_superuser = False # не является суперпользователем
            regform.date_joined = datetime.now() # дата регистрации
            regform.last_login = datetime.now() # дата последней авторизации
            regform.save() # сохраняем изменения после добавления данных

            return redirect('home') # переадресация на главную страницу после регистрации
    else:
        regform = UserCreationForm() # создание объекта формы для ввода данных нового пользователя

    return render(
        request,
        'app/registration.html',
        {
        'regform': regform, # передача формы в шаблон веб-страницы
        'year':datetime.now().year,
        }
    ) #lab 6

def blog(request): # lab 8
    """Renders the blog page."""

    posts = Blog.objects.all() # запрос на выбор всех статей блога из модели
    assert isinstance(request, HttpRequest)

    return render(
        request,
        'app/blog.html',
        {
            'title':'Блог',
            'posts': posts, # передача списка статей в шаблон веб-страницы
            'year':datetime.now().year,
        }
    )

def blogpost(request, parametr): # lab 8
    """Renders the blogpost page."""
    assert isinstance(request, HttpRequest)

    post_1 = Blog.objects.get(id=parametr) # запрос на выбор конкретной статьи по параметру
    comments = Comment.objects.filter(post=parametr)
    form = CommentForm()

    if request.method == "POST": # после отправки данных формы на сервер методом POST
        form = CommentForm(request.POST)
        if form.is_valid():
            comment_form = form.save(commit=False)
            comment_form.author = request.user # добавляем (так как этого поля нет в форме) в модель Комментария (Comment) в поле автор авторизованного пользователя
            comment_form.date = datetime.now() # добавляем в модель Комментария (Comment) текущую дату
            comment_form.post = Blog.objects.get(id=parametr) # добавляем в модель Комментария (Comment) статью, для которой данный комментарий
            comment_form.save() # сохраняем изменения после добавления полей
            
            return redirect('blogpost', parametr=post_1.id) # переадресация на ту же страницу статьи после отправки комментария
        else:
            form = CommentForm() # создание формы для ввода комментария
    
    return render(
        request,
        'app/blogpost.html',
        {
            'post_1': post_1, # передача конкретной статьи в шаблон веб-страниц

            'comments': comments, # передача всех комментариев к данной статье в шаблон веб-страницы
            'form': form, # передача формы добавления комментария в шаблон веб-страницы

            'year':datetime.now().year,

            
        }
    )

def newpost(request): #lab 9
    assert isinstance(request, HttpRequest)

    if request.method == "POST":
        blogform = BlogForm(request.POST, request.FILES)
        if blogform.is_valid():
            blog_form = blogform.save(commit=False)
            blog_form.posted = datetime.now()
            blog_form.author = request.user
            blog_form.save()

            return redirect('blog')
    else:
        blogform = BlogForm()

    return render(
        request,
        'app/newpost.html',
        {
            'blogform': blogform,
            'title': 'Добавить статью блога',
            'year': datetime.now().year,
        }
    )

def videopost(request): #lab 9
    """Renders the videopost page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/videopost.html'
    )