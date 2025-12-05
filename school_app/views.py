from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from .models import Student, Teacher, Class, Subject, School
from .forms import StudentForm, TeacherForm, ClassForm, SubjectForm
from .decorators import same_school_required, school_admin_required


# Home View
@login_required
@same_school_required
def home(request):
    """Dashboard view showing statistics"""
    # Filter by school for non-super admins
    if request.user.is_super_admin:
        students = Student.objects.filter(is_active=True)
        teachers = Teacher.objects.filter(is_active=True)
        classes = Class.objects.all()
        subjects = Subject.objects.all()
        schools = School.objects.filter(is_active=True)
    else:
        school = request.user.school
        students = Student.objects.filter(school=school, is_active=True)
        teachers = Teacher.objects.filter(school=school, is_active=True)
        classes = Class.objects.filter(school=school)
        subjects = Subject.objects.filter(school=school)
        schools = None
    
    context = {
        'total_students': students.count(),
        'total_teachers': teachers.count(),
        'total_classes': classes.count(),
        'total_subjects': subjects.count(),
        'total_schools': schools.count() if schools else None,
        'user_school': request.user.school,
    }
    return render(request, 'school_app/home.html', context)


# Student Views
@login_required
@same_school_required
def student_list(request):
    """List all students with search functionality"""
    query = request.GET.get('q', '')
    students = Student.objects.select_related('student_class', 'school').all()
    
    # Filter by school for non-super admins
    if not request.user.is_super_admin:
        students = students.filter(school=request.user.school)
    
    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(roll_number__icontains=query) |
            Q(email__icontains=query)
        )
    
    context = {
        'students': students,
        'query': query,
    }
    return render(request, 'school_app/student_list.html', context)


@login_required
@same_school_required
def student_detail(request, pk):
    """View details of a specific student"""
    student = get_object_or_404(Student, pk=pk)
    context = {'student': student}
    return render(request, 'school_app/student_detail.html', context)


@login_required
@school_admin_required
def student_create(request):
    """Create a new student"""
    if request.method == 'POST':
        form = StudentForm(request.POST, user=request.user)
        if form.is_valid():
            student = form.save(commit=False)
            # Set school based on user
            if request.user.is_super_admin:
                from .models import School
                student.school = School.objects.first()
            else:
                student.school = request.user.school
            student.save()
            messages.success(request, f'Student {student.full_name} created successfully!')
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm(user=request.user)
    
    context = {'form': form, 'action': 'Create'}
    return render(request, 'school_app/student_form.html', context)


@login_required
@school_admin_required
def student_update(request, pk):
    """Update an existing student"""
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student, user=request.user)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student {student.full_name} updated successfully!')
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student, user=request.user)
    
    context = {'form': form, 'action': 'Update', 'student': student}
    return render(request, 'school_app/student_form.html', context)


@login_required
@school_admin_required
def student_delete(request, pk):
    """Delete a student"""
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        student_name = student.full_name
        student.delete()
        messages.success(request, f'Student {student_name} deleted successfully!')
        return redirect('student_list')
    
    context = {'student': student}
    return render(request, 'school_app/student_confirm_delete.html', context)


# Teacher Views
@login_required
@same_school_required
def teacher_list(request):
    """List all teachers with search functionality"""
    query = request.GET.get('q', '')
    teachers = Teacher.objects.prefetch_related('subjects').all()
    
    if query:
        teachers = teachers.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(qualification__icontains=query)
        )
    
    context = {
        'teachers': teachers,
        'query': query,
    }
    return render(request, 'school_app/teacher_list.html', context)


@login_required
@same_school_required
def teacher_detail(request, pk):
    """View details of a specific teacher"""
    teacher = get_object_or_404(Teacher.objects.prefetch_related('subjects'), pk=pk)
    context = {'teacher': teacher}
    return render(request, 'school_app/teacher_detail.html', context)


@login_required
@school_admin_required
def teacher_create(request):
    """Create a new teacher"""
    if request.method == 'POST':
        form = TeacherForm(request.POST, user=request.user)
        if form.is_valid():
            teacher = form.save(commit=False)
            # Set school based on user
            if request.user.is_super_admin:
                from .models import School
                teacher.school = School.objects.first()
            else:
                teacher.school = request.user.school
            teacher.save()
            form.save_m2m()  # Save many-to-many relationships
            messages.success(request, f'Teacher {teacher.full_name} created successfully!')
            return redirect('teacher_detail', pk=teacher.pk)
    else:
        form = TeacherForm(user=request.user)
    
    context = {'form': form, 'action': 'Create'}
    return render(request, 'school_app/teacher_form.html', context)


@login_required
@school_admin_required
def teacher_update(request, pk):
    """Update an existing teacher"""
    teacher = get_object_or_404(Teacher, pk=pk)
    
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher, user=request.user)
        if form.is_valid():
            teacher = form.save()
            messages.success(request, f'Teacher {teacher.full_name} updated successfully!')
            return redirect('teacher_detail', pk=teacher.pk)
    else:
        form = TeacherForm(instance=teacher, user=request.user)
    
    context = {'form': form, 'action': 'Update', 'teacher': teacher}
    return render(request, 'school_app/teacher_form.html', context)


@login_required
@school_admin_required
def teacher_delete(request, pk):
    """Delete a teacher"""
    teacher = get_object_or_404(Teacher, pk=pk)
    
    if request.method == 'POST':
        teacher_name = teacher.full_name
        teacher.delete()
        messages.success(request, f'Teacher {teacher_name} deleted successfully!')
        return redirect('teacher_list')
    
    context = {'teacher': teacher}
    return render(request, 'school_app/teacher_confirm_delete.html', context)


# Class Views
@login_required
@same_school_required
def class_list(request):
    """List all classes"""
    classes = Class.objects.annotate(student_count=Count('students')).all()
    context = {'classes': classes}
    return render(request, 'school_app/class_list.html', context)


@login_required
@same_school_required
def class_detail(request, pk):
    """View details of a specific class"""
    class_obj = get_object_or_404(Class.objects.prefetch_related('students'), pk=pk)
    context = {'class': class_obj}
    return render(request, 'school_app/class_detail.html', context)


@login_required
@school_admin_required
def class_create(request):
    """Create a new class"""
    if request.method == 'POST':
        form = ClassForm(request.POST, user=request.user)
        if form.is_valid():
            class_obj = form.save(commit=False)
            # Set school based on user
            if request.user.is_super_admin:
                # Super admin must have a school selected or use first school
                from .models import School
                class_obj.school = School.objects.first()
            else:
                class_obj.school = request.user.school
            class_obj.save()
            messages.success(request, f'Class {class_obj} created successfully!')
            return redirect('class_detail', pk=class_obj.pk)
    else:
        form = ClassForm(user=request.user)
    
    context = {'form': form, 'action': 'Create'}
    return render(request, 'school_app/class_form.html', context)


@login_required
@school_admin_required
def class_update(request, pk):
    """Update an existing class"""
    class_obj = get_object_or_404(Class, pk=pk)
    
    if request.method == 'POST':
        form = ClassForm(request.POST, instance=class_obj, user=request.user)
        if form.is_valid():
            class_obj = form.save()
            messages.success(request, f'Class {class_obj} updated successfully!')
            return redirect('class_detail', pk=class_obj.pk)
    else:
        form = ClassForm(instance=class_obj, user=request.user)
    
    context = {'form': form, 'action': 'Update', 'class': class_obj}
    return render(request, 'school_app/class_form.html', context)


@login_required
@school_admin_required
def class_delete(request, pk):
    """Delete a class"""
    class_obj = get_object_or_404(Class, pk=pk)
    
    if request.method == 'POST':
        class_name = str(class_obj)
        class_obj.delete()
        messages.success(request, f'Class {class_name} deleted successfully!')
        return redirect('class_list')
    
    context = {'class': class_obj}
    return render(request, 'school_app/class_confirm_delete.html', context)


# Subject Views
@login_required
@same_school_required
def subject_list(request):
    """List all subjects"""
    subjects = Subject.objects.annotate(teacher_count=Count('teachers')).all()
    context = {'subjects': subjects}
    return render(request, 'school_app/subject_list.html', context)


@login_required
@same_school_required
def subject_detail(request, pk):
    """View details of a specific subject"""
    subject = get_object_or_404(Subject.objects.prefetch_related('teachers'), pk=pk)
    context = {'subject': subject}
    return render(request, 'school_app/subject_detail.html', context)


@login_required
@school_admin_required
def subject_create(request):
    """Create a new subject"""
    if request.method == 'POST':
        form = SubjectForm(request.POST, user=request.user)
        if form.is_valid():
            subject = form.save(commit=False)
            # Set school based on user
            if request.user.is_super_admin:
                from .models import School
                subject.school = School.objects.first()
            else:
                subject.school = request.user.school
            subject.save()
            messages.success(request, f'Subject {subject.name} created successfully!')
            return redirect('subject_detail', pk=subject.pk)
    else:
        form = SubjectForm(user=request.user)
    
    context = {'form': form, 'action': 'Create'}
    return render(request, 'school_app/subject_form.html', context)


@login_required
@school_admin_required
def subject_update(request, pk):
    """Update an existing subject"""
    subject = get_object_or_404(Subject, pk=pk)
    
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject, user=request.user)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f'Subject {subject.name} updated successfully!')
            return redirect('subject_detail', pk=subject.pk)
    else:
        form = SubjectForm(instance=subject, user=request.user)
    
    context = {'form': form, 'action': 'Update', 'subject': subject}
    return render(request, 'school_app/subject_form.html', context)


@login_required
@school_admin_required
def subject_delete(request, pk):
    """Delete a subject"""
    subject = get_object_or_404(Subject, pk=pk)
    
    if request.method == 'POST':
        subject_name = subject.name
        subject.delete()
        messages.success(request, f'Subject {subject_name} deleted successfully!')
        return redirect('subject_list')
    
    context = {'subject': subject}
    return render(request, 'school_app/subject_confirm_delete.html', context)
