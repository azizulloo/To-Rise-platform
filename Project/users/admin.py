from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Profile, StudentProfile, TeacherProfile, StudentParent


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User Admin."""
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff')
    list_filter = ('profile__role', 'is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    
    def get_role(self, obj):
        return obj.profile.get_role_display() if hasattr(obj, 'profile') else 'N/A'
    get_role.short_description = 'Role'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """User Profile Admin."""
    list_display = ('user', 'role', 'phone_number', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('User Info', {'fields': ('user', 'role')}),
        ('Contact Info', {'fields': ('phone_number',)}),
        ('Personal', {'fields': ('bio', 'profile_picture')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    """Student Profile Admin."""
    list_display = ('user', 'student_id', 'grade', 'school', 'enrollment_date')
    list_filter = ('grade', 'enrollment_date')
    search_fields = ('user__username', 'student_id', 'school')
    readonly_fields = ('enrollment_date',)


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    """Teacher Profile Admin."""
    list_display = ('user', 'specialization', 'is_verified', 'years_of_experience')
    list_filter = ('is_verified', 'specialization')
    search_fields = ('user__username', 'specialization')


@admin.register(StudentParent)
class StudentParentAdmin(admin.ModelAdmin):
    """Student-Parent Link Admin."""
    list_display = ('student', 'parent', 'relationship', 'added_at')
    list_filter = ('relationship', 'added_at')
    search_fields = ('student__username', 'parent__username')
    raw_id_fields = ('student', 'parent')
