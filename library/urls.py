from django.urls import path
from . import views

app_name = 'library'

urlpatterns = [
    # Home and authentication
    path('', views.home, name='home'),
    path('register/', views.user_register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Book catalog and details
    path('books/', views.book_catalog, name='book_catalog'),
    path('books/<int:book_id>/', views.book_detail, name='book_detail'),
    
    # Borrowing system
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('return/<int:record_id>/', views.return_book, name='return_book'),
    
    # Member dashboard
    path('dashboard/', views.member_dashboard, name='member_dashboard'),
    
    # Admin views
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/books/', views.manage_books, name='manage_books'),
    path('admin/books/add/', views.add_book, name='add_book'),
    path('admin/books/<int:book_id>/edit/', views.edit_book, name='edit_book'),
    path('admin/books/<int:book_id>/delete/', views.delete_book, name='delete_book'),
    path('admin/borrows/', views.manage_borrows, name='manage_borrows'),
    path('admin/export-csv/', views.export_borrows_csv, name='export_borrows_csv'),
]