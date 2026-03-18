from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError


class User(AbstractUser):
    """
    Custom User Model extending Django's AbstractUser.
    Role is managed via Profile model.
    """
    email = models.EmailField(unique=True)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ['-date_joined']

    def __str__(self):
        full_name = self.get_full_name().strip()
        return f"{full_name} ({self.username})" if full_name else self.username


class Profile(models.Model):
    """
    User Profile with role-based access control.
    """
    ROLE_ADMIN = 'admin'
    ROLE_STUDENT = 'student'
    ROLE_TEACHER = 'teacher'
    ROLE_PARENT = 'parent'

    ROLE_CHOICES = [
        (ROLE_ADMIN, 'Admin'),
        (ROLE_STUDENT, 'Student'),
        (ROLE_TEACHER, 'Teacher'),
        (ROLE_PARENT, 'Parent'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)
    bio = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"
        indexes = [
            models.Index(fields=['role']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        full_name = self.user.get_full_name().strip() or self.user.username
        return f"{full_name} ({self.get_role_display()})"

    def save(self, *args, **kwargs):
        if self.user.is_superuser or self.user.is_staff:
            self.role = self.ROLE_ADMIN
        super().save(*args, **kwargs)


class StudentProfile(models.Model):
    """
    Extended profile for students.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile',
        limit_choices_to={'profile__role': Profile.ROLE_STUDENT}
    )
    grade = models.CharField(max_length=50, blank=True, null=True, help_text="e.g., Grade 10")
    school = models.CharField(max_length=200, blank=True, null=True)
    student_id = models.CharField(max_length=100, unique=True)
    enrollment_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Student Profile"
        verbose_name_plural = "Student Profiles"

    def __str__(self):
        return f"Student: {self.user.get_full_name() or self.user.username}"


class TeacherProfile(models.Model):
    """
    Extended profile for teachers.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile',
        limit_choices_to={'profile__role': Profile.ROLE_TEACHER}
    )
    specialization = models.CharField(max_length=200, blank=True, help_text="e.g., Mathematics, Programming")
    certification = models.CharField(max_length=200, blank=True, null=True)
    bio_detail = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    years_of_experience = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Teacher Profile"
        verbose_name_plural = "Teacher Profiles"

    def __str__(self):
        return f"Teacher: {self.user.get_full_name() or self.user.username}"


class StudentParent(models.Model):
    """
    Links Parents to Students.
    """
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='parents_linked',
        limit_choices_to={'profile__role': Profile.ROLE_STUDENT}
    )
    parent = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='children_linked',
        limit_choices_to={'profile__role': Profile.ROLE_PARENT}
    )
    relationship = models.CharField(max_length=50, help_text="e.g., Mother, Father, Guardian")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Student-Parent Link"
        verbose_name_plural = "Student-Parent Links"
        unique_together = [['student', 'parent']]
        indexes = [
            models.Index(fields=['student']),
            models.Index(fields=['parent']),
        ]

    def __str__(self):
        parent_name = self.parent.get_full_name() or self.parent.username
        student_name = self.student.get_full_name() or self.student.username
        return f"{parent_name} is parent of {student_name}"

    def clean(self):
        if self.student == self.parent:
            raise ValidationError("A user cannot be their own parent.")