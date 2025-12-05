from django.urls import path, include
from . import views, auth_views, attendance_views

urlpatterns = [
    # Authentication URLs
    path('login/', auth_views.user_login, name='login'),
    path('register/', auth_views.user_register, name='register'),
    path('logout/', auth_views.user_logout, name='logout'),
    path('profile/', auth_views.user_profile, name='profile'),
    path('settings/', auth_views.user_settings, name='settings'),
    path('password-change/', auth_views.password_change, name='password_change'),
    
    # School Management URLs (Super Admin only)
    path('schools/', auth_views.school_list, name='school_list'),
    path('schools/<int:pk>/', auth_views.school_detail, name='school_detail'),
    path('schools/create/', auth_views.school_create, name='school_create'),
    path('schools/<int:pk>/update/', auth_views.school_update, name='school_update'),
    path('schools/<int:pk>/delete/', auth_views.school_delete, name='school_delete'),
    
    # Fees Management URLs
    path('fees/', include('school_app.urls_fees')),
    
    # User Management URLs
    path('users/', auth_views.user_list, name='user_list'),
    
    # Home
    path('', views.home, name='home'),
    
    # Student URLs
    path('students/', views.student_list, name='student_list'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('students/create/', views.student_create, name='student_create'),
    path('students/<int:pk>/update/', views.student_update, name='student_update'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    
    # Teacher URLs
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('teachers/<int:pk>/', views.teacher_detail, name='teacher_detail'),
    path('teachers/create/', views.teacher_create, name='teacher_create'),
    path('teachers/<int:pk>/update/', views.teacher_update, name='teacher_update'),
    path('teachers/<int:pk>/delete/', views.teacher_delete, name='teacher_delete'),
    
    # Class URLs
    path('classes/', views.class_list, name='class_list'),
    path('classes/<int:pk>/', views.class_detail, name='class_detail'),
    path('classes/create/', views.class_create, name='class_create'),
    path('classes/<int:pk>/update/', views.class_update, name='class_update'),
    path('classes/<int:pk>/delete/', views.class_delete, name='class_delete'),
    
    # Subject URLs
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/<int:pk>/', views.subject_detail, name='subject_detail'),
    path('subjects/create/', views.subject_create, name='subject_create'),
    path('subjects/<int:pk>/update/', views.subject_update, name='subject_update'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),
    
    # Attendance URLs
    path('attendance/', attendance_views.attendance_dashboard, name='attendance_dashboard'),
    path('attendance/list/', attendance_views.attendance_list, name='attendance_list'),
    path('attendance/mark/', attendance_views.mark_attendance, name='mark_attendance'),
    path('attendance/report/', attendance_views.attendance_report, name='attendance_report'),
    path('attendance/student/<int:student_id>/', attendance_views.student_attendance_detail, name='student_attendance_detail'),
    path('attendance/<int:pk>/delete/', attendance_views.attendance_delete, name='attendance_delete'),
    
]
