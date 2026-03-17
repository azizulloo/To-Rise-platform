"""
Decorators for role-based access control.
"""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.http import HttpForbidden


def role_required(*allowed_roles):
    """
    Decorator to restrict view access to specific roles.
    
    Usage:
        @role_required('student', 'parent')
        def my_view(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if hasattr(request.user, 'profile') and request.user.profile.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            return HttpForbidden("You don't have permission to access this page.")
        return wrapper
    return decorator


def student_required(view_func):
    """Restrict view to students only."""
    return role_required('student')(view_func)


def teacher_required(view_func):
    """Restrict view to teachers only."""
    return role_required('teacher')(view_func)


def parent_required(view_func):
    """Restrict view to parents only."""
    return role_required('parent')(view_func)


def course_owner_required(view_func):
    """
    Decorator to ensure user is the course owner.
    
    Usage:
        @course_owner_required
        def manage_course(request, course_id):
            ...
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        course_id = kwargs.get('course_id') or kwargs.get('id')
        from courses.models import Course
        
        try:
            course = Course.objects.get(id=course_id)
            if course.teacher != request.user:
                return HttpForbidden("You don't own this course.")
        except Course.DoesNotExist:
            return HttpForbidden("Course not found.")
        
        return view_func(request, *args, **kwargs)
    return wrapper


def enrolled_student_required(view_func):
    """
    Decorator to ensure student is enrolled in the course.
    
    Usage:
        @enrolled_student_required
        def view_course(request, course_id):
            ...
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        course_id = kwargs.get('course_id') or kwargs.get('id')
        from courses.models import Enrollment
        
        if not Enrollment.objects.filter(
            student=request.user,
            course_id=course_id,
            is_active=True
        ).exists():
            return HttpForbidden("You are not enrolled in this course.")
        
        return view_func(request, *args, **kwargs)
    return wrapper
