from django.urls import path

from .views import login_view, logout_view, dashboard, start_my_day, pause_day, tasks_list, create_task, task_toggle, task_delete, habit_list, habit_create, habit_delete, habit_mark_done, analytics

urlpatterns = [
    path('login', login_view, name="login"),
    path('logout', logout_view, name="logout"),
    path('dashboard', dashboard, name="dashboard"),
    path('start_my_day', start_my_day, name="start_my_day"),
    path('pause_day', pause_day, name="pause_day"),
    path('tasks_list', tasks_list, name="tasks_list"),
    path('task_create', create_task, name="task_create"),
    path('task_toggle/<int:task_id>', task_toggle, name="task_toggle"),
    path('task_delete/<int:task_id>', task_delete, name="task_delete"),
    path('habit_list', habit_list, name="habit_list"),
    path('habit_create', habit_create, name="habit_create"),
    path('habit_delete/<int:habit_id>', habit_delete, name="habit_delete"),
    path('habit_mark_done/<int:habit_id>', habit_mark_done, name="habit_mark_done"),
    path('analytics', analytics, name="analytics"),


]
