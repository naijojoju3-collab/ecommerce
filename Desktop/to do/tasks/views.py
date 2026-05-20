from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse

from .forms import RegisterForm, TaskForm
from .models import Task

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'tasks/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password')
    return render(request, 'tasks/login.html')

@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard_view(request):
    selected_date = request.GET.get('date')
    if selected_date:
        try:
            filter_date = timezone.datetime.fromisoformat(selected_date).date()
        except ValueError:
            filter_date = timezone.localdate()
    else:
        filter_date = timezone.localdate()

    user_tasks = Task.objects.filter(user=request.user)
    today_tasks = user_tasks.filter(date=filter_date, completed=False)
    upcoming_tasks = user_tasks.filter(date__gt=filter_date, completed=False)
    completed_tasks = user_tasks.filter(completed=True).order_by('-date', '-time')
    selected_day_tasks = user_tasks.filter(date=filter_date)
    total_tasks = selected_day_tasks.count()
    completed_count = selected_day_tasks.filter(completed=True).count()
    completion_rate = int((completed_count / total_tasks) * 100) if total_tasks else 0

    context = {
        'today': filter_date,
        'actual_today': timezone.localdate(),
        'today_tasks': today_tasks,
        'upcoming_tasks': upcoming_tasks,
        'completed_tasks': completed_tasks,
        'completion_rate': completion_rate,
        'selected_total': total_tasks,
        'selected_completed': completed_count,
        'selected_date': filter_date.isoformat(),
    }
    return render(request, 'tasks/dashboard.html', context)

@login_required
def task_list_view(request):
    selected_date = request.GET.get('date')
    search_query = request.GET.get('search', '').strip()
    tasks = Task.objects.filter(user=request.user)

    if selected_date:
        try:
            tasks = tasks.filter(date=timezone.datetime.fromisoformat(selected_date).date())
        except ValueError:
            pass

    if search_query:
        tasks = tasks.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))

    tasks = tasks.order_by('completed', 'date', 'time')
    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'search_query': search_query,
        'selected_date': selected_date,
        'actual_today': timezone.localdate(),
    })

@login_required
def add_task_view(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task added successfully.')
            return redirect('dashboard')
    else:
        form = TaskForm(initial={'date': timezone.localdate()})
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Add New Task'})

@login_required
def edit_task_view(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully.')
            return redirect('dashboard')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'task': task, 'title': 'Edit Task'})

@login_required
def delete_task_view(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully.')
        return redirect('dashboard')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})

@login_required
@require_POST
def toggle_task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.completed = not task.completed
    task.save()
    return JsonResponse({
        'completed': task.completed,
        'label': 'Completed' if task.completed else 'Pending',
    })
