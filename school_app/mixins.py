from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

class SchoolMixin(UserPassesTestMixin):
    """Mixin to ensure user has access to the school"""
    def test_func(self):
        # Super admin can access all schools
        if self.request.user.is_superuser or self.request.user.role == 'super_admin':
            return True
            
        # School admins can only access their own school
        if hasattr(self, 'get_school'):
            school = self.get_school()
        else:
            # Try to get school from view's kwargs or object
            school = self.get_object() if hasattr(self, 'get_object') else None
            if hasattr(school, 'school'):
                school = school.school
        
        if school and hasattr(self.request.user, 'school'):
            return school == self.request.user.school
            
        return False
    
    def handle_no_permission(self):
        messages.error(self.request, _("You don't have permission to access this page."))
        return super().handle_no_permission()


class SchoolAdminRequiredMixin(UserPassesTestMixin):
    """Mixin to ensure user is a school admin"""
    def test_func(self):
        user = self.request.user
        return user.is_authenticated and user.role in ['super_admin', 'school_admin']
    
    def handle_no_permission(self):
        messages.error(self.request, _("You must be a school administrator to access this page."))
        return super().handle_no_permission()


class TeacherRequiredMixin(UserPassesTestMixin):
    """Mixin to ensure user is a teacher"""
    def test_func(self):
        user = self.request.user
        return user.is_authenticated and user.role == 'teacher'
    
    def handle_no_permission(self):
        messages.error(self.request, _("You must be a teacher to access this page."))
        return super().handle_no_permission()
