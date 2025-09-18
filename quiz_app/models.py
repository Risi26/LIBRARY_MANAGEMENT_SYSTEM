from django.db import models
from django.contrib.auth.models import User

LEVEL_CHOICES = [
    ('easy', 'Easy'),
    ('medium', 'Medium'),
    ('hard', 'Hard'),
]

class Question(models.Model):
    text = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[
        ('1', 'Option 1'),
        ('2', 'Option 2'),
        ('3', 'Option 3'),
        ('4', 'Option 4'),
    ])
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.text[:50]}... ({self.level})"

    def get_correct_option_text(self):
        """Return the text of the correct option"""
        if self.correct_answer == '1':
            return self.option1
        elif self.correct_answer == '2':
            return self.option2
        elif self.correct_answer == '3':
            return self.option3
        elif self.correct_answer == '4':
            return self.option4
        return None

class QuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField()
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES)
    date_taken = models.DateTimeField(auto_now_add=True)
    total_questions = models.IntegerField(default=10)
    time_taken = models.DurationField(null=True, blank=True)

    class Meta:
        ordering = ['-score', '-date_taken']

    def __str__(self):
        return f"{self.user.username} - {self.level} - {self.score}/{self.total_questions}"

    def get_percentage(self):
        return round((self.score / self.total_questions) * 100, 1)

    def get_performance_message(self):
        percentage = self.get_percentage()
        if percentage >= 90:
            return "Excellent! Outstanding performance!"
        elif percentage >= 80:
            return "Great job! Well done!"
        elif percentage >= 70:
            return "Good work! Keep it up!"
        elif percentage >= 60:
            return "Not bad! You can do better!"
        else:
            return "Keep practicing! You'll improve!"
