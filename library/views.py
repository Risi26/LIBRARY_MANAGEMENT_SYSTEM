from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
from datetime import timedelta
import csv

from .models import User, Book, BorrowRecord, Category
from .forms import UserRegistrationForm, UserLoginForm, BookForm, BookSearchForm, BorrowBookForm, ReturnBookForm


def home(request):
    """Home page with welcome message and quick stats"""
    total_books = Book.objects.count()
    available_books = Book.objects.filter(available_copies__gt=0).count()
    total_members = User.objects.filter(role='member').count()
    
    context = {
        'total_books': total_books,
        'available_books': available_books,
        'total_members': total_members,
    }
    return render(request, 'library/home.html', context)


def user_register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to the library.')
            return redirect('library:home')
    else:
        form = UserRegistrationForm()
    return render(request, 'library/register.html', {'form': form})


def user_login(request):
    """User login view"""
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('library:home')
    else:
        form = UserLoginForm()
    return render(request, 'library/login.html', {'form': form})


def user_logout(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('library:home')


def book_catalog(request):
    """Book catalog with search and filter functionality"""
    form = BookSearchForm(request.GET)
    books = Book.objects.all().order_by('title')
    
    if form.is_valid():
        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        availability = form.cleaned_data.get('availability')
        
        if query:
            books = books.filter(
                Q(title__icontains=query) |
                Q(author__icontains=query) |
                Q(isbn__icontains=query)
            )
        
        if category:
            books = books.filter(category=category)
        
        if availability == 'available':
            books = books.filter(available_copies__gt=0)
        elif availability == 'unavailable':
            books = books.filter(available_copies=0)
    
    paginator = Paginator(books, 12)  # Show 12 books per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'books': page_obj,
    }
    return render(request, 'library/book_catalog.html', context)


def book_detail(request, book_id):
    """Book detail view"""
    book = get_object_or_404(Book, id=book_id)
    user_has_borrowed = False
    
    if request.user.is_authenticated:
        user_has_borrowed = BorrowRecord.objects.filter(
            user=request.user,
            book=book,
            status='borrowed'
        ).exists()
    
    context = {
        'book': book,
        'user_has_borrowed': user_has_borrowed,
    }
    return render(request, 'library/book_detail.html', context)


@login_required
def borrow_book(request, book_id):
    """Borrow a book"""
    book = get_object_or_404(Book, id=book_id)
    
    # Check if book is available
    if book.available_copies <= 0:
        messages.error(request, 'This book is currently not available.')
        return redirect('library:book_detail', book_id=book.id)
    
    # Check if user already has this book borrowed
    existing_borrow = BorrowRecord.objects.filter(
        user=request.user,
        book=book,
        status='borrowed'
    ).exists()
    
    if existing_borrow:
        messages.error(request, 'You have already borrowed this book.')
        return redirect('library:book_detail', book_id=book.id)
    
    if request.method == 'POST':
        form = BorrowBookForm(request.POST)
        if form.is_valid():
            borrow_record = form.save(commit=False)
            borrow_record.user = request.user
            borrow_record.book = book
            borrow_record.save()
            
            # Decrease available copies
            book.available_copies -= 1
            book.save()
            
            messages.success(request, f'You have successfully borrowed "{book.title}".')
            return redirect('library:member_dashboard')
    else:
        form = BorrowBookForm()
    
    context = {
        'book': book,
        'form': form,
    }
    return render(request, 'library/borrow_book.html', context)


@login_required
def return_book(request, record_id):
    """Return a borrowed book"""
    borrow_record = get_object_or_404(BorrowRecord, id=record_id, user=request.user, status='borrowed')
    
    if request.method == 'POST':
        form = ReturnBookForm(request.POST, instance=borrow_record)
        if form.is_valid():
            borrow_record = form.save(commit=False)
            borrow_record.return_date = timezone.now()
            borrow_record.status = 'returned'
            borrow_record.save()
            
            # Increase available copies
            book = borrow_record.book
            book.available_copies += 1
            book.save()
            
            messages.success(request, f'You have successfully returned "{book.title}".')
            return redirect('library:member_dashboard')
    else:
        form = ReturnBookForm(instance=borrow_record)
    
    context = {
        'borrow_record': borrow_record,
        'form': form,
    }
    return render(request, 'library/return_book.html', context)


@login_required
def member_dashboard(request):
    """Member dashboard showing borrowed books and history"""
    borrowed_books = BorrowRecord.objects.filter(
        user=request.user,
        status='borrowed'
    ).order_by('-borrow_date')
    
    overdue_books = BorrowRecord.objects.filter(
        user=request.user,
        status='borrowed',
        due_date__lt=timezone.now()
    )
    
    history = BorrowRecord.objects.filter(
        user=request.user,
        status='returned'
    ).order_by('-return_date')[:10]
    
    context = {
        'borrowed_books': borrowed_books,
        'overdue_books': overdue_books,
        'history': history,
    }
    return render(request, 'library/member_dashboard.html', context)


def is_admin(user):
    """Check if user is admin/librarian"""
    return user.is_authenticated and user.role == 'admin'


@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard with statistics and management options"""
    total_books = Book.objects.count()
    total_members = User.objects.filter(role='member').count()
    borrowed_books = BorrowRecord.objects.filter(status='borrowed').count()
    overdue_books = BorrowRecord.objects.filter(
        status='borrowed',
        due_date__lt=timezone.now()
    ).count()
    
    # Most borrowed books
    most_borrowed = Book.objects.annotate(
        borrow_count=Count('borrow_records')
    ).order_by('-borrow_count')[:5]
    
    # Recent activities
    recent_borrows = BorrowRecord.objects.filter(
        borrow_date__gte=timezone.now() - timedelta(days=7)
    ).order_by('-borrow_date')[:10]
    
    context = {
        'total_books': total_books,
        'total_members': total_members,
        'borrowed_books': borrowed_books,
        'overdue_books': overdue_books,
        'most_borrowed': most_borrowed,
        'recent_borrows': recent_borrows,
    }
    return render(request, 'library/admin_dashboard.html', context)


@user_passes_test(is_admin)
def manage_books(request):
    """Admin view to manage books"""
    books = Book.objects.all().order_by('title')
    
    paginator = Paginator(books, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'books': page_obj,
    }
    return render(request, 'library/manage_books.html', context)


@user_passes_test(is_admin)
def add_book(request):
    """Admin view to add a new book"""
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Book "{book.title}" has been added successfully.')
            return redirect('library:manage_books')
    else:
        form = BookForm()
    
    context = {
        'form': form,
        'title': 'Add New Book',
    }
    return render(request, 'library/book_form.html', context)


@user_passes_test(is_admin)
def edit_book(request, book_id):
    """Admin view to edit a book"""
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Book "{book.title}" has been updated successfully.')
            return redirect('library:manage_books')
    else:
        form = BookForm(instance=book)
    
    context = {
        'form': form,
        'book': book,
        'title': f'Edit Book: {book.title}',
    }
    return render(request, 'library/book_form.html', context)


@user_passes_test(is_admin)
def delete_book(request, book_id):
    """Admin view to delete a book"""
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        book_title = book.title
        book.delete()
        messages.success(request, f'Book "{book_title}" has been deleted successfully.')
        return redirect('library:manage_books')
    
    context = {
        'book': book,
    }
    return render(request, 'library/delete_book.html', context)


@user_passes_test(is_admin)
def manage_borrows(request):
    """Admin view to manage borrow records"""
    borrows = BorrowRecord.objects.all().order_by('-borrow_date')
    
    # Filter options
    status_filter = request.GET.get('status')
    if status_filter:
        borrows = borrows.filter(status=status_filter)
    
    paginator = Paginator(borrows, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'borrows': page_obj,
        'status_filter': status_filter,
    }
    return render(request, 'library/manage_borrows.html', context)


@user_passes_test(is_admin)
def export_borrows_csv(request):
    """Export borrow records to CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="borrow_records.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['User', 'Book', 'Author', 'Borrow Date', 'Due Date', 'Return Date', 'Status', 'Fine Amount'])
    
    borrows = BorrowRecord.objects.all().order_by('-borrow_date')
    for borrow in borrows:
        writer.writerow([
            borrow.user.username,
            borrow.book.title,
            borrow.book.author,
            borrow.borrow_date.strftime('%Y-%m-%d %H:%M'),
            borrow.due_date.strftime('%Y-%m-%d %H:%M'),
            borrow.return_date.strftime('%Y-%m-%d %H:%M') if borrow.return_date else '',
            borrow.get_status_display(),
            borrow.fine_amount,
        ])
    
    return response
