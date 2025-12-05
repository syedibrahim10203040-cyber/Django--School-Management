from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied
from functools import wraps


def role_required(*roles):
    """
    Decorator to check if user has one of the required roles
    Usage: @role_required('super_admin', 'school_admin')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.shortcuts import redirect
                from django.conf import settings
                return redirect(settings.LOGIN_URL)
            
            if request.user.role not in roles:
                raise PermissionDenied("You don't have permission to access this page.")
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def super_admin_required(view_func):
    """Decorator to check if user is a super admin"""
    return role_required('super_admin')(view_func)


def school_admin_required(view_func):
    """Decorator to check if user is a school admin or super admin"""
    return role_required('super_admin', 'school_admin')(view_func)


def teacher_required(view_func):
    """Decorator to check if user is a teacher, school admin, or super admin"""
    return role_required('super_admin', 'school_admin', 'teacher')(view_func)


def student_required(view_func):
    """Decorator to check if user is a student"""
    return role_required('student')(view_func)


def same_school_required(view_func):
    """
    Decorator to ensure user can only access data from their own school
    Super admins can access all schools
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.shortcuts import redirect
            from django.conf import settings
            return redirect(settings.LOGIN_URL)
        
        # Super admins can access everything
        if request.user.is_super_admin:
            return view_func(request, *args, **kwargs)
        
        # For other users, check if they have a school assigned
        if not request.user.school:
            raise PermissionDenied("You are not assigned to any school.")
        
        return view_func(request, *args, **kwargs)
    return wrapper
