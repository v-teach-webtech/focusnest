from django.contrib import admin
from .models import Task, Habit, HabitLog

# Register your models here.
admin.site.register(Habit)
admin.site.register(HabitLog)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display=('title', 'user', 'completed', 'created_at')
    list_filter=('completed', 'created_at', 'user')
    search_fields=('title', 'user__username')
    ordering=('-created_at',)

    readonly_fields=('created_at',)

admin.site.site_header = "FocusNest Administration"
admin.site.site_title = "FocusNest Admin"
admin.site.index_title="Welcome to FocusNest"