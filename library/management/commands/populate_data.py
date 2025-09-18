from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from library.models import Book, Category, BorrowRecord
from datetime import date, timedelta, datetime
from django.utils import timezone
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Populate the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to populate database...'))

        # Create superuser
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_user(
                username='admin',
                email='admin@library.com',
                password='admin123',
                first_name='Library',
                last_name='Administrator',
                role='admin',
                phone='555-0001',
                address='123 Library St, Book City'
            )
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user: admin/admin123'))

        # Create sample members
        sample_members = [
            {
                'username': 'john_doe',
                'email': 'john@example.com',
                'password': 'member123',
                'first_name': 'John',
                'last_name': 'Doe',
                'phone': '555-0101',
                'address': '456 Reader Ave, Book City'
            },
            {
                'username': 'jane_smith',
                'email': 'jane@example.com',
                'password': 'member123',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'phone': '555-0102',
                'address': '789 Scholar Rd, Book City'
            },
            {
                'username': 'bob_wilson',
                'email': 'bob@example.com',
                'password': 'member123',
                'first_name': 'Bob',
                'last_name': 'Wilson',
                'phone': '555-0103',
                'address': '321 Student St, Book City'
            }
        ]

        for member_data in sample_members:
            if not User.objects.filter(username=member_data['username']).exists():
                User.objects.create_user(
                    username=member_data['username'],
                    email=member_data['email'],
                    password=member_data['password'],
                    first_name=member_data['first_name'],
                    last_name=member_data['last_name'],
                    role='member',
                    phone=member_data['phone'],
                    address=member_data['address']
                )
                self.stdout.write(f"Created member: {member_data['username']}/member123")

        # Create categories
        categories = [
            {'name': 'Science Fiction', 'description': 'Futuristic and speculative fiction'},
            {'name': 'Mystery', 'description': 'Crime and detective stories'},
            {'name': 'Romance', 'description': 'Love and relationship stories'},
            {'name': 'Biography', 'description': 'Life stories of notable people'},
            {'name': 'History', 'description': 'Historical events and periods'},
            {'name': 'Technology', 'description': 'Computer science and technology books'},
            {'name': 'Self Help', 'description': 'Personal development and improvement'},
            {'name': 'Fantasy', 'description': 'Magical and mythical stories'}
        ]

        for cat_data in categories:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            if created:
                self.stdout.write(f"Created category: {category.name}")

        # Create sample books
        sample_books = [
            {
                'title': 'The Hitchhiker\'s Guide to the Galaxy',
                'author': 'Douglas Adams',
                'isbn': '9780345391803',
                'category': 'science_fiction',
                'total_copies': 5,
                'available_copies': 3,
                'description': 'A comedic science fiction series about the adventures of Arthur Dent.'
            },
            {
                'title': 'Murder on the Orient Express',
                'author': 'Agatha Christie',
                'isbn': '9780062693662',
                'category': 'mystery',
                'total_copies': 4,
                'available_copies': 2,
                'description': 'A classic mystery novel featuring detective Hercule Poirot.'
            },
            {
                'title': 'Pride and Prejudice',
                'author': 'Jane Austen',
                'isbn': '9780141439518',
                'category': 'romance',
                'total_copies': 6,
                'available_copies': 4,
                'description': 'A romantic novel about Elizabeth Bennet and Mr. Darcy.'
            },
            {
                'title': 'Steve Jobs',
                'author': 'Walter Isaacson',
                'isbn': '9781451648539',
                'category': 'biography',
                'total_copies': 3,
                'available_copies': 1,
                'description': 'The authorized biography of Apple co-founder Steve Jobs.'
            },
            {
                'title': 'Sapiens: A Brief History of Humankind',
                'author': 'Yuval Noah Harari',
                'isbn': '9780062316097',
                'category': 'history',
                'total_copies': 4,
                'available_copies': 3,
                'description': 'An exploration of the history and impact of Homo sapiens.'
            },
            {
                'title': 'Clean Code',
                'author': 'Robert C. Martin',
                'isbn': '9780132350884',
                'category': 'technology',
                'total_copies': 5,
                'available_copies': 2,
                'description': 'A handbook of agile software craftsmanship.'
            },
            {
                'title': 'The 7 Habits of Highly Effective People',
                'author': 'Stephen R. Covey',
                'isbn': '9781982137274',
                'category': 'self_help',
                'total_copies': 4,
                'available_copies': 4,
                'description': 'Powerful lessons in personal change and effectiveness.'
            },
            {
                'title': 'The Lord of the Rings',
                'author': 'J.R.R. Tolkien',
                'isbn': '9780544003415',
                'category': 'fantasy',
                'total_copies': 6,
                'available_copies': 0,
                'description': 'Epic fantasy trilogy about the quest to destroy the One Ring.'
            },
            {
                'title': 'Dune',
                'author': 'Frank Herbert',
                'isbn': '9780441172719',
                'category': 'science_fiction',
                'total_copies': 3,
                'available_copies': 1,
                'description': 'A science fiction epic set on the desert planet Arrakis.'
            },
            {
                'title': 'The Girl with the Dragon Tattoo',
                'author': 'Stieg Larsson',
                'isbn': '9780307454546',
                'category': 'mystery',
                'total_copies': 4,
                'available_copies': 3,
                'description': 'A psychological thriller about a journalist and a hacker.'
            },
            {
                'title': 'Outlander',
                'author': 'Diana Gabaldon',
                'isbn': '9780440212560',
                'category': 'romance',
                'total_copies': 3,
                'available_copies': 2,
                'description': 'Time-traveling romance between Claire and Jamie Fraser.'
            },
            {
                'title': 'Becoming',
                'author': 'Michelle Obama',
                'isbn': '9781524763138',
                'category': 'biography',
                'total_copies': 5,
                'available_copies': 3,
                'description': 'Memoir of former First Lady Michelle Obama.'
            },
            {
                'title': 'The Alchemist',
                'author': 'Paulo Coelho',
                'isbn': '9780062315007',
                'category': 'self_help',
                'total_copies': 4,
                'available_copies': 2,
                'description': 'A philosophical story about following your dreams.'
            },
            {
                'title': 'Harry Potter and the Philosopher\'s Stone',
                'author': 'J.K. Rowling',
                'isbn': '9780747532699',
                'category': 'fantasy',
                'total_copies': 8,
                'available_copies': 5,
                'description': 'The first book in the Harry Potter series.'
            },
            {
                'title': 'The Martian',
                'author': 'Andy Weir',
                'isbn': '9780553418026',
                'category': 'science_fiction',
                'total_copies': 3,
                'available_copies': 1,
                'description': 'A survival story about an astronaut stranded on Mars.'
            }
        ]

        for book_data in sample_books:
            if not Book.objects.filter(isbn=book_data['isbn']).exists():
                Book.objects.create(
                    title=book_data['title'],
                    author=book_data['author'],
                    isbn=book_data['isbn'],
                    category=book_data['category'],
                    total_copies=book_data['total_copies'],
                    available_copies=book_data['available_copies'],
                    description=book_data['description']
                )
                self.stdout.write(f"Created book: {book_data['title']}")

        # Create some sample borrow records
        members = User.objects.filter(role='member')
        books = Book.objects.all()
        
        if members.exists() and books.exists():
            # Create some active borrows
            for i in range(5):
                member = random.choice(members)
                book = random.choice(books.filter(available_copies__gt=0))
                
                if not BorrowRecord.objects.filter(user=member, book=book, status='borrowed').exists():
                    borrow_date = timezone.now() - timedelta(days=random.randint(1, 20))
                    BorrowRecord.objects.create(
                        user=member,
                        book=book,
                        borrow_date=borrow_date,
                        due_date=borrow_date + timedelta(days=14),
                        status='borrowed'
                    )
                    # Update book availability
                    book.available_copies -= 1
                    book.save()
                    self.stdout.write(f"Created borrow record: {member.username} borrowed {book.title}")

            # Create some returned records
            for i in range(8):
                member = random.choice(members)
                book = random.choice(books)
                
                borrow_date = timezone.now() - timedelta(days=random.randint(20, 60))
                return_date = borrow_date + timedelta(days=random.randint(7, 21))
                
                BorrowRecord.objects.create(
                    user=member,
                    book=book,
                    borrow_date=borrow_date,
                    due_date=borrow_date + timedelta(days=14),
                    return_date=return_date,
                    status='returned'
                )
                self.stdout.write(f"Created return record: {member.username} returned {book.title}")

        self.stdout.write(self.style.SUCCESS('Database populated successfully!'))
        self.stdout.write(self.style.SUCCESS('Login credentials:'))
        self.stdout.write(self.style.SUCCESS('Admin: admin/admin123'))
        self.stdout.write(self.style.SUCCESS('Members: john_doe/member123, jane_smith/member123, bob_wilson/member123'))