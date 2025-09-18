from django.contrib import admin
from .models import Question, QuizAttempt

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'level', 'correct_answer', 'created_at']
    list_filter = ['level', 'created_at']
    search_fields = ['text']
    ordering = ['level', 'created_at']

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'level', 'score', 'total_questions', 'get_percentage', 'date_taken']
    list_filter = ['level', 'date_taken']
    search_fields = ['user__username']
    ordering = ['-date_taken']
    readonly_fields = ['date_taken']
