from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin/Librarian'),
        ('member', 'Member/Student'),
    ]
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Book(models.Model):
    CATEGORY_CHOICES = [
        ('fiction', 'Fiction'),
        ('non_fiction', 'Non-Fiction'),
        ('science', 'Science'),
        ('technology', 'Technology'),
        ('history', 'History'),
        ('biography', 'Biography'),
        ('mystery', 'Mystery'),
        ('romance', 'Romance'),
        ('fantasy', 'Fantasy'),
        ('educational', 'Educational'),
    ]
    
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=13, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    available_copies = models.PositiveIntegerField(default=0)
    total_copies = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True, null=True)
    publication_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} by {self.author}"
    
    @property
    def is_available(self):
        return self.available_copies > 0
    
    def save(self, *args, **kwargs):
        # Ensure available_copies doesn't exceed total_copies
        if self.available_copies > self.total_copies:
            self.available_copies = self.total_copies
        super().save(*args, **kwargs)


class BorrowRecord(models.Model):
    STATUS_CHOICES = [
        ('borrowed', 'Borrowed'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrow_records')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_records')
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    return_date = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='borrowed')
    fine_amount = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.status})"
    
    def save(self, *args, **kwargs):
        # Set due date if not provided (14 days from borrow date)
        if not self.due_date:
            self.due_date = self.borrow_date + timedelta(days=14)
        
        # Convert due_date to timezone-aware datetime if it's a date object
        if hasattr(self.due_date, 'date') and not hasattr(self.due_date, 'hour'):
            from django.utils import timezone as tz
            self.due_date = tz.make_aware(tz.datetime.combine(self.due_date, tz.datetime.min.time()))
        
        # Update status based on dates
        if self.return_date:
            self.status = 'returned'
        elif timezone.now() > self.due_date and self.status == 'borrowed':
            self.status = 'overdue'
            
        super().save(*args, **kwargs)
    
    @property
    def is_overdue(self):
        if self.status != 'borrowed':
            return False
        # Handle both date and datetime objects
        due_datetime = self.due_date
        if hasattr(self.due_date, 'date') and not hasattr(self.due_date, 'hour'):
            from django.utils import timezone as tz
            due_datetime = tz.make_aware(tz.datetime.combine(self.due_date, tz.datetime.min.time()))
        return timezone.now() > due_datetime
    
    @property
    def days_overdue(self):
        if self.is_overdue:
            return (timezone.now() - self.due_date).days
        return 0


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Categories"
