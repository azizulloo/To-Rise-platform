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
    user = request.user
    role = user.profile.role

    if role == 'admin':
        return redirect('/admin/')
    elif role == 'student':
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
    course = get_object_or_404(Course, slug=slug, is_active=True)

    is_enrolled = False
    enrollment = None
    lessons = course.lessons.filter(is_published=True).order_by('order')

    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        user_role = request.user.profile.role

        if user_role == 'student':
            enrollment = Enrollment.objects.filter(
                student=request.user,
                course=course,
                is_active=True
            ).first()
            is_enrolled = enrollment is not None

        elif user_role == 'teacher' and course.teacher == request.user:
            lessons = course.lessons.all().order_by('order')

    teacher = course.teacher
    teacher_profile = getattr(teacher, 'profile', None)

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
def learn_course(request, slug):
    course = get_object_or_404(Course, slug=slug, is_active=True)
    lessons = course.lessons.filter(is_published=True).order_by('order')
    current_lesson = lessons.first()

    if request.user.profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student=request.user,
            course=course,
            is_active=True
        ).first()

        if not enrollment:
            return redirect('course_detail', slug=course.slug)

    elif request.user.profile.role == 'teacher':
        if course.teacher != request.user:
            return render(request, '403.html')
        enrollment = None
        lessons = course.lessons.all().order_by('order')
        current_lesson = lessons.first()
    else:
        return render(request, '403.html')

    context = {
        'course': course,
        'lessons': lessons,
        'current_lesson': current_lesson,
        'enrollment': enrollment,
    }
    return render(request, 'courses/learn_course.html', context)


@login_required
@require_http_methods(["GET"])
def learn_course_lesson(request, slug, lesson_id):
    course = get_object_or_404(Course, slug=slug, is_active=True)

    if request.user.profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student=request.user,
            course=course,
            is_active=True
        ).first()

        if not enrollment:
            return redirect('course_detail', slug=course.slug)

        lessons = course.lessons.filter(is_published=True).order_by('order')

    elif request.user.profile.role == 'teacher':
        if course.teacher != request.user:
            return render(request, '403.html')
        enrollment = None
        lessons = course.lessons.all().order_by('order')
    else:
        return render(request, '403.html')

    current_lesson = get_object_or_404(lessons, id=lesson_id)

    context = {
        'course': course,
        'lessons': lessons,
        'current_lesson': current_lesson,
        'enrollment': enrollment,
    }
    return render(request, 'courses/learn_course.html', context)


@login_required
@require_http_methods(["GET"])
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.course

    if request.user.profile.role == 'student':
        get_object_or_404(Enrollment, student=request.user, course=course)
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
    if request.user.profile.role != 'student':
        return render(request, '403.html')

    course = get_object_or_404(Course, id=course_id)

    if request.method == "POST":
        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=course,
            defaults={'is_active': True}
        )

        if not created and not enrollment.is_active:
            enrollment.is_active = True
            enrollment.save()

        return redirect('course_detail', slug=course.slug)

    context = {'course': course}
    return render(request, 'courses/enroll.html', context)


@login_required
@require_http_methods(["GET"])
def course_students(request, slug):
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
    student = get_object_or_404(User, id=student_id)

    user_role = request.user.profile.role
    if user_role == 'teacher':
        has_access = Enrollment.objects.filter(
            student=student,
            course__teacher=request.user
        ).exists()
    elif user_role == 'parent':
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