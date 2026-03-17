from django.contrib import admin
from .models import Category, Course, Lesson, Enrollment, Quiz, QuizAttempt, Assignment, AssignmentSubmission


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


class LessonTabularInline(admin.TabularInline):
    """Inline editing of lessons within course."""
    model = Lesson
    extra = 1
    fields = ('title', 'content_type', 'order', 'is_published')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'teacher', 'category', 'level', 'is_active', 'created_at')
    list_filter = ('is_active', 'level', 'category', 'created_at')
    search_fields = ('title', 'teacher__username', 'description')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')
    inlines = [LessonTabularInline]
    fieldsets = (
        ('Course Info', {'fields': ('title', 'slug', 'category', 'teacher')}),
        ('Details', {'fields': ('description', 'short_description', 'level')}),
        ('Media', {'fields': ('image',)}),
        ('Constraints', {'fields': ('max_students', 'price')}),
        ('Status', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'content_type', 'order', 'is_published')
    list_filter = ('course', 'content_type', 'is_published')
    search_fields = ('title', 'course__title')
    fieldsets = (
        ('Lesson Info', {'fields': ('course', 'title', 'order')}),
        ('Content', {'fields': ('description', 'content', 'content_type')}),
        ('Media', {'fields': ('video_url', 'file')}),
        ('Status', {'fields': ('is_published',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'progress', 'is_active', 'enrolled_at')
    list_filter = ('is_active', 'course', 'enrolled_at')
    search_fields = ('student__username', 'course__title')
    readonly_fields = ('enrolled_at',)
    raw_id_fields = ('student', 'course')


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('lesson', 'correct_answer', 'points')
    list_filter = ('lesson__course', 'lesson')
    search_fields = ('question', 'lesson__title')
    fieldsets = (
        ('Quiz Info', {'fields': ('lesson', 'question', 'points')}),
        ('Options', {'fields': ('option1', 'option2', 'option3', 'option4')}),
        ('Answer', {'fields': ('correct_answer', 'explanation')}),
    )


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'quiz', 'answer', 'is_correct', 'attempted_at')
    list_filter = ('is_correct', 'attempted_at')
    search_fields = ('student__username', 'quiz__lesson__title')
    readonly_fields = ('attempted_at',)
    raw_id_fields = ('student', 'quiz')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'due_date', 'max_points')
    list_filter = ('lesson__course', 'due_date')
    search_fields = ('title', 'lesson__title')
    readonly_fields = ('created_at',)


@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ('student', 'assignment', 'grade_status', 'score', 'submitted_at')
    list_filter = ('grade_status', 'submitted_at', 'assignment__lesson__course')
    search_fields = ('student__username', 'assignment__title')
    readonly_fields = ('submitted_at', 'graded_at')
    raw_id_fields = ('student', 'assignment', 'graded_by')
