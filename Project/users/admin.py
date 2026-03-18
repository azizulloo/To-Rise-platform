from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Profile, StudentProfile, TeacherProfile, StudentParent


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff', 'is_superuser')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')

    def get_role(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.get_role_display()
        return 'N/A'
    get_role.short_description = 'Role'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone_number', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('User Info', {'fields': ('user', 'role')}),
        ('Contact Info', {'fields': ('phone_number',)}),
        ('Personal', {'fields': ('bio', 'profile_picture')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'student_id', 'grade', 'school', 'enrollment_date')
    list_filter = ('grade', 'enrollment_date')
    search_fields = ('user__username', 'student_id', 'school')
    readonly_fields = ('enrollment_date',)


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'is_verified', 'years_of_experience')
    list_filter = ('is_verified', 'specialization')
    search_fields = ('user__username', 'specialization')


@admin.register(StudentParent)
class StudentParentAdmin(admin.ModelAdmin):
    list_display = ('student', 'parent', 'relationship', 'added_at')
    list_filter = ('relationship', 'added_at')
    search_fields = ('student__username', 'parent__username')
    raw_id_fields = ('student', 'parent')