from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Create your models here.
class Task(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at'] # newest task first

    
    def __str__(self):
        status = "✓" if self.completed else "○"
        return f"{status} {self.title}"
    

    

class Habit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habits')
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['name']
        unique_together = ['user', 'name'] # no duplicate habit name per user

    def __str__(self):
        return self.name
    

    def is_completed_today(self):
        today = timezone.now().date()

        return HabitLog.objects.filter(
            habit=self,
            user= self.user,
            date=today,
            completed=True
        ).exists()


# Task completed

# habit1

# HabitLog
# habit1 - on 1 Jan - completed
# habit1 - on 2nd Jan - not completed
# habit1 - on 3rd Jan - completed
class HabitLog(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='logs')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habit_logs')
    date = models.DateField(default=timezone.now)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-date']
        unique_together = ['habit', 'user', 'date'] # One log per habit per day

    def __str__(self):
        return f"{self.habit.name} - {self.date}"

