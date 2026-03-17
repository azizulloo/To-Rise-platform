from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Avg
from django.contrib.auth import get_user_model
from .models import Course, Enrollment, Lesson, Quiz, QuizAttempt, Assignment, AssignmentSubmission
from users.models import StudentParent

User = get_user_model()


@login_required
@require_http_methods(["GET"])
def dashboard(request):
    """Role-based dashboard - returns different content for each role."""
    user = request.user
    role = user.profile.role
    
    if role == 'student':
        return student_dashboard(request)
    elif role == 'teacher':
        return teacher_dashboard(request)
    elif role == 'parent':
        return parent_dashboard(request)
    else:
        return render(request, '404.html')


@login_required
@require_http_methods(["GET"])
def student_dashboard(request):
    """Student sees enrolled courses and progress."""
    enrollments = Enrollment.objects.filter(
        student=request.user,
        is_active=True
    ).select_related('course', 'course__teacher', 'course__category')
    
    stats = {
        'total_courses': enrollments.count(),
        'completed_courses': enrollments.filter(progress=100).count(),
        'in_progress': enrollments.filter(progress__gt=0, progress__lt=100).count(),
        'avg_progress': enrollments.aggregate(Avg('progress'))['progress__avg'] or 0,
    }
    
    context = {
        'role': 'student',
        'enrollments': enrollments,
        'stats': stats,
    }
    return render(request, 'courses/dashboard.html', context)


@login_required
@require_http_methods(["GET"])
def teacher_dashboard(request):
    """Teacher sees their courses and student enrollments."""
    courses = Course.objects.filter(
        teacher=request.user,
        is_active=True
    ).annotate(
        student_count=Count('enrollments', filter=Q(enrollments__is_active=True))
    )
    
    enrollments = Enrollment.objects.filter(
        course__teacher=request.user,
        is_active=True
    ).select_related('student', 'course')
    
    pending_submissions = AssignmentSubmission.objects.filter(
        assignment__lesson__course__teacher=request.user,
        grade_status__in=['pending', 'submitted']
    ).count()
    
    stats = {
        'total_courses': courses.count(),
        'total_students': enrollments.values('student').distinct().count(),
        'pending_grades': pending_submissions,
    }
    
    context = {
        'role': 'teacher',
        'courses': courses,
        'enrollments': enrollments,
        'stats': stats,
    }
    return render(request, 'courses/dashboard.html', context)


@login_required
@require_http_methods(["GET"])
def parent_dashboard(request):
    """Parent sees linked children's courses and progress."""
    children = StudentParent.objects.filter(
        parent=request.user
    ).select_related('student', 'student__profile')
    
    children_data = []
    for link in children:
        enrollments = Enrollment.objects.filter(
            student=link.student,
            is_active=True
        ).select_related('course', 'course__teacher')
        
        avg_progress = enrollments.aggregate(Avg('progress'))['progress__avg'] or 0
        pending_work = AssignmentSubmission.objects.filter(
            student=link.student,
            grade_status__in=['pending', 'submitted']
        ).count()
        
        children_data.append({
            'link': link,
            'enrollments': enrollments,
            'avg_progress': avg_progress,
            'pending_work': pending_work,
        })
    
    context = {
        'role': 'parent',
        'children_data': children_data,
        'total_children': len(children_data),
    }
    return render(request, 'courses/dashboard.html', context)


@require_http_methods(["GET"])
def course_detail(request, slug):
    """
    View course details and lessons.
    - If user is not authenticated: show full course info + Enroll button
    - If user is authenticated but NOT enrolled: show full course info + Enroll button
    - If user is enrolled: show lessons and Video Lessons section
    """
    course = get_object_or_404(Course, slug=slug, is_active=True)
    
    # Default values
    is_enrolled = False
    enrollment = None
    lessons = course.lessons.filter(is_published=True).order_by('order')
    
    # Check if user is authenticated
    if request.user.is_authenticated:
        user_role = request.user.profile.role
        
        # Student viewing course details
        if user_role == 'student':
            try:
                enrollment = Enrollment.objects.get(student=request.user, course=course)
                is_enrolled = enrollment.is_active
            except Enrollment.DoesNotExist:
                is_enrolled = False
        
        # Teacher viewing own course
        elif user_role == 'teacher':
            if course.teacher == request.user:
                # Teacher sees all lessons
                lessons = course.lessons.all().order_by('order')
            else:
                # Teacher viewing someone else's course - show as student would
                pass
    
    # Get course teacher info
    teacher = course.teacher
    teacher_profile = teacher.profile
    
    context = {
        'course': course,
        'lessons': lessons,
        'enrollment': enrollment,
        'is_enrolled': is_enrolled,
        'teacher': teacher,
        'teacher_profile': teacher_profile,
    }
    return render(request, 'courses/course_detail.html', context)


@login_required
@require_http_methods(["GET"])
def lesson_detail(request, lesson_id):
    """View lesson content."""
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.course
    
    # Check if student enrolled
    if request.user.profile.role == 'student':
        enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    elif request.user.profile.role == 'teacher':
        if course.teacher != request.user:
            return render(request, '403.html')
    else:
        return render(request, '403.html')
    
    quizzes = lesson.quizzes.all()
    assignments = lesson.assignments.all()
    
    context = {
        'lesson': lesson,
        'course': course,
        'quizzes': quizzes,
        'assignments': assignments,
    }
    return render(request, 'courses/lesson_detail.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def course_enroll(request, course_id):
    """Student enrolls in a course."""
    if request.user.profile.role != 'student':
        return render(request, '403.html')
    
    course = get_object_or_404(Course, id=course_id)
    
    if request.method == "POST":
        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=course,
            defaults={'is_active': True}
        )
        if created:
            return redirect('course_detail', slug=course.slug)
    
    context = {'course': course}
    return render(request, 'courses/enroll.html', context)


@login_required
@require_http_methods(["GET"])
def course_students(request, slug):
    """Teacher views students in a course."""
    course = get_object_or_404(Course, slug=slug)
    
    if course.teacher != request.user:
        return render(request, '403.html')
    
    enrollments = Enrollment.objects.filter(
        course=course,
        is_active=True
    ).select_related('student', 'student__profile')
    
    context = {
        'course': course,
        'enrollments': enrollments,
    }
    return render(request, 'courses/course_students.html', context)


@login_required
@require_http_methods(["GET"])
def student_progress(request, student_id):
    """Teacher or Parent views student progress."""
    student = get_object_or_404(User, id=student_id)
    
    # Check permissions
    user_role = request.user.profile.role
    if user_role == 'teacher':
        # Check if student in teacher's courses
        has_access = Enrollment.objects.filter(
            student=student,
            course__teacher=request.user
        ).exists()
    elif user_role == 'parent':
        # Check if student is child
        has_access = StudentParent.objects.filter(
            parent=request.user,
            student=student
        ).exists()
    else:
        has_access = False
    
    if not has_access:
        return render(request, '403.html')
    
    enrollments = Enrollment.objects.filter(
        student=student,
        is_active=True
    ).select_related('course')
    
    context = {
        'student': student,
        'enrollments': enrollments,
    }
    return render(request, 'courses/student_progress.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def submit_assignment(request, submission_id=None):
    """Student submits an assignment."""
    if request.user.profile.role != 'student':
        return render(request, '403.html')
    
    if request.method == "POST":
        assignment_id = request.POST.get('assignment_id')
        assignment = get_object_or_404(Assignment, id=assignment_id)
        
        submission, created = AssignmentSubmission.objects.get_or_create(
            student=request.user,
            assignment=assignment,
            defaults={'grade_status': 'submitted'}
        )
        
        if 'file' in request.FILES:
            submission.file = request.FILES['file']
            submission.save()
        
        return redirect('course_detail', slug=assignment.lesson.course.slug)
    
    context = {}
    return render(request, 'courses/submit_assignment.html', context)
