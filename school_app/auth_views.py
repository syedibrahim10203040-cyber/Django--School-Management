from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash, get_user_model
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .auth_forms import UserLoginForm, UserRegistrationForm, SchoolForm
from .models import School
from .decorators import super_admin_required, school_admin_required

# Get the custom User model
User = get_user_model()


def user_login(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name()}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'school_app/auth/login.html', {'form': form})


def user_register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Registration successful! Welcome {user.get_full_name()}. Please log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    
    # Check if there are any schools
    from .models import School
    schools_exist = School.objects.filter(is_active=True).exists()
    
    context = {
        'form': form,
        'schools_exist': schools_exist,
    }
    return render(request, 'school_app/auth/register.html', context)


@login_required
def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def user_profile(request):
    """User profile view"""
    context = {
        'user': request.user,
    }
    return render(request, 'school_app/auth/profile.html', context)


@login_required
def user_settings(request):
    """User settings view"""
    context = {
        'user': request.user,
    }
    return render(request, 'school_app/auth/settings.html', context)


@login_required
def password_change(request):
    """Change user password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('settings')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PasswordChangeForm(request.user)
    
    # Style the form fields
    for field in form.fields.values():
        field.widget.attrs.update({
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent'
        })
    
    context = {
        'form': form,
    }
    return render(request, 'school_app/auth/password_change.html', context)


# School Management Views
@super_admin_required
def school_list(request):
    """List all schools (Super Admin only)"""
    query = request.GET.get('q', '')
    schools = School.objects.all()
    
    if query:
        schools = schools.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(email__icontains=query)
        )
    
    context = {
        'schools': schools,
        'query': query,
    }
    return render(request, 'school_app/schools/school_list.html', context)


@super_admin_required
def school_detail(request, pk):
    """View school details (Super Admin only)"""
    school = get_object_or_404(School, pk=pk)
    context = {
        'school': school,
        'total_students': school.students.filter(is_active=True).count(),
        'total_teachers': school.teachers.filter(is_active=True).count(),
        'total_classes': school.classes.count(),
        'total_subjects': school.subjects.count(),
    }
    return render(request, 'school_app/schools/school_detail.html', context)


@super_admin_required
def school_create(request):
    """Create a new school (Super Admin only)"""
    if request.method == 'POST':
        form = SchoolForm(request.POST, request.FILES)
        if form.is_valid():
            school = form.save()
            messages.success(request, f'School {school.name} created successfully!')
            return redirect('school_detail', pk=school.pk)
    else:
        form = SchoolForm()
    
    context = {'form': form, 'action': 'Create'}
    return render(request, 'school_app/schools/school_form.html', context)


@super_admin_required
def school_update(request, pk):
    """Update school information (Super Admin only)"""
    school = get_object_or_404(School, pk=pk)
    
    if request.method == 'POST':
        form = SchoolForm(request.POST, request.FILES, instance=school)
        if form.is_valid():
            school = form.save()
            messages.success(request, f'School {school.name} updated successfully!')
            return redirect('school_detail', pk=school.pk)
    else:
        form = SchoolForm(instance=school)
    
    context = {'form': form, 'action': 'Update', 'school': school}
    return render(request, 'school_app/schools/school_form.html', context)


@super_admin_required
def school_delete(request, pk):
    """Delete a school (Super Admin only)"""
    school = get_object_or_404(School, pk=pk)
    
    if request.method == 'POST':
        school_name = school.name
        school.delete()
        messages.success(request, f'School {school_name} deleted successfully!')
        return redirect('school_list')
    
    context = {'school': school}
    return render(request, 'school_app/schools/school_confirm_delete.html', context)


@school_admin_required
def user_list(request):
    """List users in the school"""
    users = User.objects.all()
    
    # Filter by school for non-super admins
    if not request.user.is_super_admin:
        users = users.filter(school=request.user.school)
    
    # Filter by role if specified
    role = request.GET.get('role', '')
    if role:
        users = users.filter(role=role)
    
    # Search
    query = request.GET.get('q', '')
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )
    
    context = {
        'users': users,
        'query': query,
        'selected_role': role,
    }
    return render(request, 'school_app/users/user_list.html', context)
