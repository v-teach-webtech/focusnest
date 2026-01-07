from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from functools import wraps
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Task, Habit, HabitLog
import json

def day_must_be_active(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.session.get('day_active', False):
            messages.warning(request, "You must start your day first!")
            return redirect('dashboard')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper
    





# Create your views here.
def login_view(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == "POST":
        username=request.POST.get('username')
        password=request.POST.get('password')


        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}")
            return redirect('dashboard')

        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')
    
    return render(request, 'auth/login.html')


@login_required
def logout_view(request):
    username = request.user.username
    logout(request)
    messages.info(request, f"Goodbye, {username}! Come back soon.")
    return redirect('login')


@login_required
def dashboard(request):
    day_active = request.session.get('day_active', False)
    started_at_str = request.session.get('started_at', '2026-01-05 14:34:44.631471+00:00')

    started_at = datetime.fromisoformat(started_at_str)

    today = timezone.now().date()

    tasks_today = Task.objects.filter(user=request.user, created_at__date=today)


    habits = Habit.objects.filter(user=request.user)

    habits_with_status= []
    for habit in habits:
        habits_with_status.append({
            'habit': habit,
            'completed_today': habit.is_completed_today()
        })

    total_tasks = tasks_today.count()
    pending_tasks = tasks_today.filter(completed=False).count()
    completed_tasks = tasks_today.filter(completed=True).count()

    context = {
        'day_active': day_active,
        'started_at':started_at,
        'tasks_today':tasks_today,
        'habits_with_status':habits_with_status,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'completed_tasks': completed_tasks

    }
    return render(request, 'dashboard/dashboard.html', context)


def start_my_day(request):
    if request.method == "POST":
        request.session['day_active'] = True
        request.session['started_at'] = timezone.now().isoformat()


        messages.success(request, "Your day has started! It's your time to focus")

    return redirect('dashboard')

def pause_day(request):
    if request.method == "POST":
        request.session['day_active'] = False
        request.session.pop('started_at', '')
        messages.info(request, "Your day is paused, Take a break")

    return redirect('dashboard')


@day_must_be_active
def tasks_list(request):
    tasks = Task.objects.filter(user=request.user)

    pending_tasks = tasks.filter(completed=False)
    completed_tasks = tasks.filter(completed=True)

    context = {
        'pending_tasks':pending_tasks,
        'completed_tasks':completed_tasks
    }

    return render(request, 'tasks/tasks.html', context)


@day_must_be_active
def create_task(request):

    if request.method == "POST":
        title = request.POST.get('title', '').strip()
        if title:
            Task.objects.create(user=request.user, title=title)
            messages.success(request, f"Task created: {title}")
            return redirect('tasks_list')
        
        else:
            messages.warning(request, "Task title cannot be empty")
            return redirect('tasks_list')
    return render(request, 'tasks/tasks.html')


@day_must_be_active
def task_toggle(request, task_id):

    if request.method == "POST":
        task = get_object_or_404(Task, id=task_id, user=request.user)

        task.completed = not task.completed

        task.save()

        status = "complted" if task.completed else "reopened"

        messages.success(request, f"Task {status}: {task.title}")
        return redirect('tasks_list')

    return render(request, 'tasks/tasks.html')


@day_must_be_active
def task_delete(request, task_id):

    if request.method == "POST":
        task = get_object_or_404(Task, id=task_id, user=request.user)
        title = task.title
        task.delete()

        messages.success(request, f"Task deleted: {title}")
        return redirect('tasks_list')

    return redirect(request, 'tasks_list')


@login_required
def habit_list(request):
    habits = Habit.objects.filter(user=request.user)
    day_active = request.session.get('day_active', False)

    habits_with_status= []
    for habit in habits:
        habits_with_status.append({
            'habit': habit,
            'completed_today': habit.is_completed_today()
        })

    context = {
        'habits_with_status': habits_with_status,
        'day_active':day_active

    }

    return render(request, 'habits/habits.html', context)



@login_required
def habit_create(request):

    if request.method == "POST":
        name = request.POST.get('name', '').strip()
        if name:
            habit, created = Habit.objects.get_or_create(user=request.user, name=name)

            if created:
                messages.success(request, f"Habit created: {name}")
            else:
                messages.warning(request, f"You already have this habit: {name}")

        else:
            messages.warning(request, "Habit name cannot be empty")

    return redirect('habit_list')


@login_required
def habit_delete(request, habit_id):
    if request.method == "POST":
        habit = get_object_or_404(Habit, id=habit_id, user=request.user)
        name = habit.name
        habit.delete()

        messages.success(request, f"Habit deleted: {name}")

    return redirect('habit_list')


@day_must_be_active
def habit_mark_done(request, habit_id):
    if request.method == "POST":
        habit = get_object_or_404(Habit, id=habit_id, user=request.user)
        today = timezone.now().date()

        log, created = HabitLog.objects.get_or_create(
            habit=habit,
            user=request.user,
            date=today,
            defaults={'completed': True}
        )

        if created:
            messages.success(request, f"Habit is comppleted: {habit.name} for today")

        else:
            messages.info(request, f"You already completed {habit.name} today")

        return redirect('habit_list')


@login_required()
def analytics(request):

    # Get last 7 days of habit completion
    today = timezone.now().date()
    last_7_days = [today - timedelta(days=i) for i in range(6,-1, -1)]


    habits = Habit.objects.filter(user=request.user)

    habit_data = []

    for habit in habits:
        daily_completion = []
        for date in last_7_days:
            completed = HabitLog.objects.filter(
                habit=habit,
                user=request.user,
                date=date,
                completed=True
            ).exists()

            daily_completion.append(1 if completed else 0)

        habit_data.append({
            'name':habit.name,
            'data': daily_completion
        })

    # Tasks
    all_tasks = Task.objects.filter(user=request.user)

    task_stats = {
        'total' : all_tasks.count(),
        'pending' : all_tasks.filter(completed=False).count(),
        'completed' : all_tasks.filter(completed=True).count()
    }

    date_labels = [date.strftime('%a %m/%d') for date in last_7_days]


    context = {
        'habit_data': json.dumps(habit_data),
        'date_labels': date_labels,
        'task_stats': task_stats,
        'habits': habits

    }

    print("context", context)
    return render(request, 'analytics/analytics.html', context)