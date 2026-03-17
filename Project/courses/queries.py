"""
Query helpers for role-based filtering and data access.
"""
from django.db.models import Q, Count, Avg
from courses.models import Enrollment, Course, Lesson, Quiz, Assignment, AssignmentSubmission


class StudentQueries:
    """Helper queries for student-related data."""
    
    @staticmethod
    def get_enrolled_courses(student):
        """Get all courses student is enrolled in."""
        return Course.objects.filter(
            enrollments__student=student,
            enrollments__is_active=True,
            is_active=True
        ).select_related('teacher', 'category').prefetch_related('lessons')
    
    @staticmethod
    def get_course_progress(student, course):
        """Get student's progress in a specific course."""
        enrollment = Enrollment.objects.filter(
            student=student,
            course=course
        ).first()
        return enrollment
    
    @staticmethod
    def get_pending_assignments(student):
        """Get all pending assignments for student."""
        from django.utils.timezone import now
        
        return AssignmentSubmission.objects.filter(
            student=student,
            grade_status__in=['pending', 'submitted'],
            assignment__due_date__gte=now()
        ).select_related('assignment__lesson__course')
    
    @staticmethod
    def get_quiz_results(student):
        """Get all quiz attempts for student."""
        from courses.models import QuizAttempt
        return QuizAttempt.objects.filter(student=student).select_related(
            'quiz__lesson__course'
        ).order_by('-attempted_at')


class TeacherQueries:
    """Helper queries for teacher-related data."""
    
    @staticmethod
    def get_teacher_courses(teacher):
        """Get all courses created by teacher."""
        return Course.objects.filter(teacher=teacher).prefetch_related(
            'enrollments__student'
        ).annotate(
            student_count=Count('enrollments', filter=Q(enrollments__is_active=True))
        )
    
    @staticmethod
    def get_course_students(course):
        """Get all students enrolled in a course."""
        return Enrollment.objects.filter(
            course=course,
            is_active=True
        ).select_related('student__profile').values_list('student', flat=True)
    
    @staticmethod
    def get_student_progress_in_course(student, course):
        """Get detailed progress of student in course."""
        enrollment = Enrollment.objects.filter(
            student=student,
            course=course
        ).first()
        
        # Get submission status
        submissions = AssignmentSubmission.objects.filter(
            student=student,
            assignment__lesson__course=course
        )
        
        # Get quiz scores
        from courses.models import QuizAttempt
        quiz_attempts = QuizAttempt.objects.filter(
            student=student,
            quiz__lesson__course=course
        )
        
        correct_answers = quiz_attempts.filter(is_correct=True).count()
        total_attempts = quiz_attempts.count()
        
        return {
            'enrollment': enrollment,
            'submissions': submissions,
            'quiz_score': (correct_answers / total_attempts * 100) if total_attempts > 0 else 0,
            'graded_submissions': submissions.filter(grade_status='graded').count(),
        }
    
    @staticmethod
    def get_students_needing_attention(teacher):
        """Get students with low progress in teacher's courses."""
        low_progress_threshold = 30
        
        return Enrollment.objects.filter(
            course__teacher=teacher,
            progress__lt=low_progress_threshold,
            is_active=True
        ).select_related('student').order_by('progress')
    
    @staticmethod
    def get_assignment_submissions(teacher, course=None):
        """Get all assignment submissions for teacher's courses."""
        if course:
            return AssignmentSubmission.objects.filter(
                assignment__lesson__course=course
            ).select_related('student', 'assignment')
        
        return AssignmentSubmission.objects.filter(
            assignment__lesson__course__teacher=teacher
        ).select_related('student', 'assignment')


class ParentQueries:
    """Helper queries for parent-related data."""
    
    @staticmethod
    def get_children(parent):
        """Get all students linked to parent."""
        from users.models import StudentParent
        return StudentParent.objects.filter(parent=parent).select_related(
            'student__profile'
        )
    
    @staticmethod
    def get_child_enrollments(parent, child):
        """Get child's course enrollments visible to parent."""
        from users.models import StudentParent
        
        # Verify parent-child relationship
        if not StudentParent.objects.filter(parent=parent, student=child).exists():
            return Enrollment.objects.none()
        
        return Enrollment.objects.filter(
            student=child,
            is_active=True
        ).select_related('course__teacher', 'course__category')
    
    @staticmethod
    def get_child_pending_work(parent, child):
        """Get pending assignments and incomplete quizzes for child."""
        from users.models import StudentParent
        from django.utils.timezone import now
        
        # Verify parent-child relationship
        if not StudentParent.objects.filter(parent=parent, student=child).exists():
            return {
                'pending_assignments': AssignmentSubmission.objects.none(),
                'incomplete_lessons': Lesson.objects.none(),
            }
        
        pending_assignments = AssignmentSubmission.objects.filter(
            student=child,
            assignment__due_date__gte=now(),
            grade_status__in=['pending', 'submitted']
        ).select_related('assignment__lesson__course')
        
        return {
            'pending_assignments': pending_assignments,
        }
    
    @staticmethod
    def get_child_average_progress(parent, child):
        """Get average progress across all child's courses."""
        from users.models import StudentParent
        
        # Verify parent-child relationship
        if not StudentParent.objects.filter(parent=parent, student=child).exists():
            return 0
        
        enrollments = Enrollment.objects.filter(student=child, is_active=True)
        avg = enrollments.aggregate(Avg('progress'))['progress__avg']
        return avg or 0


# =====================
# PERMISSION CHECKING HELPERS
# =====================

def can_view_course(user, course):
    """Check if user can view a course."""
    # Teachers see their own courses
    if user.profile.role == 'teacher' and course.teacher == user:
        return True
    
    # Students see enrolled courses
    if user.profile.role == 'student':
        return Enrollment.objects.filter(student=user, course=course).exists()
    
    # Public/preview access can be added here
    return False


def can_manage_course(user, course):
    """Check if user can manage (edit) a course."""
    return user.profile.role == 'teacher' and course.teacher == user


def can_view_student_progress(user, student):
    """Check if user can view a student's progress."""
    # Teachers see students in own courses
    if user.profile.role == 'teacher':
        from courses.models import Enrollment
        return Enrollment.objects.filter(
            student=student,
            course__teacher=user
        ).exists()
    
    # Parents see linked children
    if user.profile.role == 'parent':
        from users.models import StudentParent
        return StudentParent.objects.filter(parent=user, student=student).exists()
    
    # Students see themselves
    if user.profile.role == 'student':
        return user == student
    
    return False
