from django.db import models
from django.conf import settings
from django.utils.timezone import now


class Category(models.Model):
    """Course categories (e.g., Programming, Languages, Mathematics)."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    icon_class = models.CharField(max_length=50, help_text="Bootstrap Icon class, e.g., bi-code-slash")
    slug = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
        ]
    
    def __str__(self):
        return self.name


class Course(models.Model):
    """Courses created by teachers, grouped by category."""
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='courses')
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='courses_taught',
                                limit_choices_to={'profile__role': 'teacher'})
    title = models.CharField(max_length=200)
    description = models.TextField()
    short_description = models.CharField(max_length=500, blank=True)
    image = models.ImageField(upload_to='courses/')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    max_students = models.IntegerField(null=True, blank=True, help_text="Leave blank for unlimited")
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="0 for free")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    slug = models.SlugField(unique=True)
    
    class Meta:
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['teacher']),
            models.Index(fields=['category']),
            models.Index(fields=['slug']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.teacher.get_full_name()})"
    
    def get_enrolled_count(self):
        """Return count of enrolled students."""
        return self.enrollments.filter(is_active=True).count()


class Lesson(models.Model):
    """Lessons/Topics within a course."""
    CONTENT_TYPE_CHOICES = [
        ('text', 'Text'),
        ('video', 'Video'),
        ('file', 'File'),
        ('mixed', 'Mixed Content'),
    ]
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    description = models.TextField()
    content = models.TextField(help_text="Lesson content in HTML or Markdown")
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, default='text')
    video_url = models.URLField(blank=True, null=True, help_text="YouTube or Vimeo URL")
    file = models.FileField(upload_to='lessons/', blank=True, null=True)
    order = models.IntegerField(default=0, help_text="Order of lesson in the course")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Lesson"
        verbose_name_plural = "Lessons"
        ordering = ['course', 'order']
        indexes = [
            models.Index(fields=['course']),
            models.Index(fields=['is_published']),
        ]
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Enrollment(models.Model):
    """Tracks student enrollment in courses."""
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments',
                                limit_choices_to={'profile__role': 'student'})
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    progress = models.IntegerField(default=0, help_text="Completion percentage (0-100)")
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Enrollment"
        verbose_name_plural = "Enrollments"
        unique_together = [['student', 'course']]
        indexes = [
            models.Index(fields=['student']),
            models.Index(fields=['course']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.student.get_full_name()} -> {self.course.title}"
    
    def mark_completed(self):
        """Mark course as completed."""
        self.progress = 100
        self.completed_at = now()
        self.save()


class Quiz(models.Model):
    """Quiz/Test for a lesson."""
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='quizzes')
    question = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200, blank=True, null=True)
    correct_answer = models.IntegerField(choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')])
    explanation = models.TextField(blank=True, null=True, help_text="Explanation for correct answer")
    points = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Quiz"
        verbose_name_plural = "Quizzes"
        ordering = ['lesson', 'id']
        indexes = [
            models.Index(fields=['lesson']),
        ]
    
    def __str__(self):
        return f"Quiz: {self.lesson.title}"


class QuizAttempt(models.Model):
    """Tracks student quiz attempts."""
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    answer = models.IntegerField()
    is_correct = models.BooleanField()
    attempted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Quiz Attempt"
        verbose_name_plural = "Quiz Attempts"
        indexes = [
            models.Index(fields=['student']),
            models.Index(fields=['quiz']),
        ]
    
    def __str__(self):
        return f"{self.student.get_full_name()} - Quiz #{self.quiz.id}"


class Assignment(models.Model):
    """Assignment for a lesson."""
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField()
    file = models.FileField(upload_to='assignments/')
    due_date = models.DateTimeField()
    max_points = models.IntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Assignment"
        verbose_name_plural = "Assignments"
        ordering = ['lesson', '-due_date']
        indexes = [
            models.Index(fields=['lesson']),
        ]
    
    def __str__(self):
        return f"{self.lesson.course.title} - {self.title}"


class AssignmentSubmission(models.Model):
    """Student assignment submission."""
    GRADE_CHOICES = [
        ('pending', 'Pending'),
        ('submitted', 'Submitted'),
        ('graded', 'Graded'),
        ('late', 'Late'),
    ]
    
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions')
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    file = models.FileField(upload_to='submissions/')
    submitted_at = models.DateTimeField(auto_now_add=True)
    grade_status = models.CharField(max_length=20, choices=GRADE_CHOICES, default='submitted')
    score = models.IntegerField(blank=True, null=True)
    feedback = models.TextField(blank=True, null=True)
    graded_at = models.DateTimeField(blank=True, null=True)
    graded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='graded_submissions')
    
    class Meta:
        verbose_name = "Assignment Submission"
        verbose_name_plural = "Assignment Submissions"
        unique_together = [['student', 'assignment']]
        indexes = [
            models.Index(fields=['student']),
            models.Index(fields=['assignment']),
            models.Index(fields=['grade_status']),
        ]
    
    def __str__(self):
        return f"{self.student.get_full_name()} - {self.assignment.title}"
