from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .models import Student, Users
from .forms import StudentForm, UsersForm
from django.http import HttpResponseRedirect
from django.urls import reverse

# ----------------- Authentication ------------------

def register_user(request):
    if request.method == 'POST':
        form = UsersForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            mobile_number = form.cleaned_data['mobile_number']
            password = form.cleaned_data['password']

            if Users.objects.filter(mobile_number=mobile_number).exists():
                messages.error(request, 'Username already exists.')
            else:
                hashed_pwd = make_password(password)
                Users.objects.create(username=username, mobile_number=mobile_number, password=hashed_pwd)
                messages.success(request, 'Registration successful! Please log in.')
                return redirect('login')
    else:
        form = UsersForm()
    return render(request, 'students/register.html', {'form': form})


def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = Users.objects.get(username=username)
            if check_password(password, user.password):
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                messages.success(request, f'Welcome, {user.username}!')
                return redirect('index')
            else:
                messages.error(request, 'Invalid password.')
        except Users.DoesNotExist:
            messages.error(request, 'User not found.')
    return render(request, 'students/login.html')


def logout_user(request):
    request.session.flush()
    messages.info(request, 'You have been logged out.')
    return redirect('login')

# ----------------- Student Management ------------------

def index(request):
    if not request.session.get('user_id'):
        return redirect('login')
    return render(request, 'students/index.html', {'students': Student.objects.all()})


def view_student(request, id):
    return HttpResponseRedirect(reverse('index'))


def add(request):
    if not request.session.get('user_id'):
        return redirect('login')
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'students/add.html', {'form': StudentForm(), 'success': True})
    else:
        form = StudentForm()
    return render(request, 'students/add.html', {'form': form})


def edit(request, id):
    if not request.session.get('user_id'):
        return redirect('login')
    student = Student.objects.get(pk=id)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return render(request, 'students/edit.html', {'form': form, 'success': True})
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/edit.html', {'form': form})


def delete(request, id):
    if not request.session.get('user_id'):
        return redirect('login')
    if request.method == 'POST':
        Student.objects.get(pk=id).delete()
    return HttpResponseRedirect(reverse('index'))
