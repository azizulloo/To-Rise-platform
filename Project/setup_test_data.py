"""
Run this script to populate database with test data:
python manage.py shell < setup_test_data.py
"""

from django.contrib.auth import get_user_model
from users.models import Profile, StudentParent, TeacherProfile, StudentProfile
from courses.models import Category, Course, Lesson, Enrollment

User = get_user_model()

# Create test users
print("Creating test users...")

# Student 1
student1, _ = User.objects.get_or_create(
    username='student1',
    defaults={
        'email': 'student1@example.com',
        'first_name': 'Ahmed',
        'last_name': 'Ali',
    }
)
student1.set_password('password123')
student1.save()
profile1, _ = Profile.objects.get_or_create(user=student1, defaults={'role': 'student'})
StudentProfile.objects.get_or_create(user=student1, defaults={'student_id': 'STU001'})

# Student 2
student2, _ = User.objects.get_or_create(
    username='student2',
    defaults={
        'email': 'student2@example.com',
        'first_name': 'Fatima',
        'last_name': 'Hassan',
    }
)
student2.set_password('password123')
student2.save()
profile2, _ = Profile.objects.get_or_create(user=student2, defaults={'role': 'student'})
StudentProfile.objects.get_or_create(user=student2, defaults={'student_id': 'STU002'})

# Teacher
teacher, _ = User.objects.get_or_create(
    username='teacher1',
    defaults={
        'email': 'teacher1@example.com',
        'first_name': 'Mohammad',
        'last_name': 'Khan',
    }
)
teacher.set_password('password123')
teacher.save()
profile_teacher, _ = Profile.objects.get_or_create(user=teacher, defaults={'role': 'teacher'})
TeacherProfile.objects.get_or_create(user=teacher, defaults={'specialization': 'Programming'})

# Parent
parent, _ = User.objects.get_or_create(
    username='parent1',
    defaults={
        'email': 'parent1@example.com',
        'first_name': 'Ibrahim',
        'last_name': 'Ahmed',
    }
)
parent.set_password('password123')
parent.save()
profile_parent, _ = Profile.objects.get_or_create(user=parent, defaults={'role': 'parent'})

# Link parent to students
StudentParent.objects.get_or_create(
    parent=parent,
    student=student1,
    defaults={'relationship': 'Father'}
)
StudentParent.objects.get_or_create(
    parent=parent,
    student=student2,
    defaults={'relationship': 'Father'}
)

print("✓ Users created successfully!")

# Create categories
print("\nCreating course categories...")

cat_programming, _ = Category.objects.get_or_create(
    name='Programming',
    defaults={
        'slug': 'programming',
        'icon_class': 'bi-code-slash',
        'description': 'Learn programming languages'
    }
)

cat_languages, _ = Category.objects.get_or_create(
    name='Languages',
    defaults={
        'slug': 'languages',
        'icon_class': 'bi-globe',
        'description': 'Learn world languages'
    }
)

print("✓ Categories created successfully!")

# Create courses
print("\nCreating courses...")

course1, _ = Course.objects.get_or_create(
    title='Python Basics',
    teacher=teacher,
    slug='python-basics',
    defaults={
        'category': cat_programming,
        'description': 'Learn Python from scratch',
        'short_description': 'Beginner Python course',
        'level': 'beginner',
    }
)

course2, _ = Course.objects.get_or_create(
    title='English for Beginners',
    teacher=teacher,
    slug='english-beginners',
    defaults={
        'category': cat_languages,
        'description': 'Basic English language course',
        'short_description': 'Starter English course',
        'level': 'beginner',
    }
)

print("✓ Courses created successfully!")

# Create lessons
print("\nCreating lessons...")

lesson1, _ = Lesson.objects.get_or_create(
    course=course1,
    title='Introduction to Python',
    order=1,
    defaults={
        'description': 'Python basics',
        'content': '<h2>Welcome to Python!</h2><p>Python is a great language for beginners...</p>',
        'is_published': True,
    }
)

lesson2, _ = Lesson.objects.get_or_create(
    course=course1,
    title='Variables and Data Types',
    order=2,
    defaults={
        'description': 'Learn about variables',
        'content': '<h2>Variables</h2><p>Variables store data values...</p>',
        'is_published': True,
    }
)

print("✓ Lessons created successfully!")

# Enroll students
print("\nEnrolling students in courses...")

enrollment1, _ = Enrollment.objects.get_or_create(
    student=student1,
    course=course1,
    defaults={'progress': 45}
)

enrollment2, _ = Enrollment.objects.get_or_create(
    student=student1,
    course=course2,
    defaults={'progress': 25}
)

enrollment3, _ = Enrollment.objects.get_or_create(
    student=student2,
    course=course1,
    defaults={'progress': 75}
)

enrollment4, _ = Enrollment.objects.get_or_create(
    student=student2,
    course=course2,
    defaults={'progress': 100}
)

print("✓ Students enrolled successfully!")

print("\n" + "="*50)
print("✅ TEST DATA SETUP COMPLETE!")
print("="*50)
print("\nLogin credentials:")
print("Student: username='student1' password='password123'")
print("Teacher: username='teacher1' password='password123'")
print("Parent:  username='parent1' password='password123'")
print("\n✓ Go to http://127.0.0.1:8000/auth/login/")
