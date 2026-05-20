from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'date', 'time', 'completed', 'updated_at')
    list_filter = ('completed', 'date')
    search_fields = ('title', 'description', 'user__username')
