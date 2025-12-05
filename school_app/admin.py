from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from .models import Student, Teacher, Class, Subject, School, Attendance

# Get the custom User model
User = get_user_model()


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'email', 'phone', 'is_active']
    list_filter = ['is_active', 'established_date']
    search_fields = ['name', 'code', 'email']
    list_per_page = 20


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'school', 'is_active']
    list_filter = ['role', 'school', 'is_active', 'is_staff']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'school', 'phone', 'date_of_birth', 'profile_picture', 'address')
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'school', 'email', 'first_name', 'last_name')
        }),
    )


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['roll_number', 'full_name', 'school', 'student_class', 'gender', 'is_active']
    list_filter = ['school', 'student_class', 'gender', 'is_active', 'admission_date']
    search_fields = ['first_name', 'last_name', 'roll_number', 'email']
    list_per_page = 20
    
    fieldsets = (
        ('School Information', {
            'fields': ('school', 'user')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'gender', 'date_of_birth', 'blood_group')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'address')
        }),
        ('Guardian Information', {
            'fields': ('guardian_name', 'guardian_phone', 'guardian_email')
        }),
        ('Academic Information', {
            'fields': ('roll_number', 'student_class', 'admission_date', 'is_active')
        }),
    )


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'school', 'email', 'phone', 'qualification', 'is_active']
    list_filter = ['school', 'gender', 'is_active', 'hire_date']
    search_fields = ['first_name', 'last_name', 'email', 'qualification']
    filter_horizontal = ['subjects']
    list_per_page = 20
    
    fieldsets = (
        ('School Information', {
            'fields': ('school', 'user')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'gender', 'date_of_birth')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'address')
        }),
        ('Professional Information', {
            'fields': ('qualification', 'subjects', 'hire_date', 'salary', 'is_active')
        }),
    )


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'school', 'room_number', 'capacity', 'student_count']
    list_filter = ['school', 'grade', 'section']
    search_fields = ['grade', 'section', 'room_number']
    
    def student_count(self, obj):
        return obj.students.count()
    student_count.short_description = 'Number of Students'


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'school', 'credits', 'teacher_count']
    search_fields = ['name', 'code']
    list_filter = ['school', 'credits']
    
    def teacher_count(self, obj):
        return obj.teachers.count()
    teacher_count.short_description = 'Number of Teachers'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'student_class', 'date', 'status', 'marked_by']
    list_filter = ['school', 'status', 'date', 'student_class']
    search_fields = ['student__first_name', 'student__last_name', 'student__roll_number']
    date_hierarchy = 'date'
    list_per_page = 50
    
    fieldsets = (
        ('Attendance Information', {
            'fields': ('school', 'student', 'student_class', 'date', 'status')
        }),
        ('Additional Information', {
            'fields': ('remarks', 'marked_by')
        }),
    )
