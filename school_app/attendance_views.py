from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Case, When, IntegerField
from django.utils import timezone
from datetime import datetime, timedelta, date
from .models import Attendance, Student, Class, School
from .attendance_forms import AttendanceFilterForm, BulkAttendanceForm, AttendanceForm
from .decorators import same_school_required, school_admin_required, teacher_required


@login_required
@same_school_required
def attendance_dashboard(request):
    """Attendance dashboard with statistics"""
    # Get user's school
    if request.user.is_super_admin:
        school = School.objects.first()
    else:
        school = request.user.school
    
    # Get today's date
    today = date.today()
    
    # Get statistics
    total_students = Student.objects.filter(school=school, is_active=True).count()
    
    # Today's attendance
    today_attendance = Attendance.objects.filter(school=school, date=today)
    present_today = today_attendance.filter(status='present').count()
    absent_today = today_attendance.filter(status='absent').count()
    late_today = today_attendance.filter(status='late').count()
    
    # This week's statistics
    week_start = today - timedelta(days=today.weekday())
    week_attendance = Attendance.objects.filter(
        school=school,
        date__gte=week_start,
        date__lte=today
    )
    
    # Recent attendance records
    recent_attendance = Attendance.objects.filter(school=school).select_related(
        'student', 'student_class', 'marked_by'
    )[:10]
    
    # Classes with low attendance today
    classes_attendance = Class.objects.filter(school=school).annotate(
        total_students=Count('students', filter=Q(students__is_active=True)),
        present_count=Count('attendances', filter=Q(
            attendances__date=today,
            attendances__status='present'
        ))
    )
    
    context = {
        'total_students': total_students,
        'present_today': present_today,
        'absent_today': absent_today,
        'late_today': late_today,
        'attendance_percentage': round((present_today / total_students * 100) if total_students > 0 else 0, 1),
        'recent_attendance': recent_attendance,
        'classes_attendance': classes_attendance,
        'today': today,
    }
    return render(request, 'school_app/attendance/dashboard.html', context)


@login_required
@same_school_required
def attendance_list(request):
    """List all attendance records with filtering"""
    form = AttendanceFilterForm(request.GET, user=request.user)
    
    # Base queryset
    if request.user.is_super_admin:
        attendances = Attendance.objects.all()
    else:
        attendances = Attendance.objects.filter(school=request.user.school)
    
    attendances = attendances.select_related('student', 'student_class', 'marked_by')
    
    # Apply filters
    if form.is_valid():
        if form.cleaned_data.get('student_class'):
            attendances = attendances.filter(student_class=form.cleaned_data['student_class'])
        if form.cleaned_data.get('date'):
            attendances = attendances.filter(date=form.cleaned_data['date'])
        if form.cleaned_data.get('status'):
            attendances = attendances.filter(status=form.cleaned_data['status'])
    
    context = {
        'attendances': attendances,
        'form': form,
    }
    return render(request, 'school_app/attendance/attendance_list.html', context)


@login_required
@teacher_required
def mark_attendance(request):
    """Mark attendance for a class"""
    form = BulkAttendanceForm(request.GET or None, user=request.user)
    students = []
    selected_class = None
    selected_date = date.today()
    # Initialize with empty dictionary
    existing_attendance = {}
    
    if form.is_valid():
        selected_class = form.cleaned_data.get('student_class')
        selected_date = form.cleaned_data.get('date', date.today())
        
        if selected_class:
            # Get all active students in the class
            students = Student.objects.filter(
                student_class=selected_class,
                is_active=True
            ).order_by('roll_number')
            
            # Get existing attendance for this date
            try:
                existing = Attendance.objects.filter(
                    student_class=selected_class,
                    date=selected_date
                )
                existing_attendance = {str(att.student_id): att for att in existing}
            except Exception as e:
                # If there's any error, log it and continue with empty dict
                print(f"Error fetching existing attendance: {e}")
                existing_attendance = {}
    
    if request.method == 'POST' and selected_class:
        # Process attendance marking
        marked_count = 0
        
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            remarks = request.POST.get(f'remarks_{student.id}', '')
            
            if status:
                # Update or create attendance
                attendance, created = Attendance.objects.update_or_create(
                    student=student,
                    date=selected_date,
                    defaults={
                        'school': student.school,
                        'student_class': selected_class,
                        'status': status,
                        'remarks': remarks,
                        'marked_by': request.user,
                    }
                )
                marked_count += 1
        
        messages.success(request, f'Attendance marked for {marked_count} students!')
        from django.urls import reverse
        return redirect(f"{reverse('mark_attendance')}?student_class={selected_class.id}&date={selected_date}")
    
    context = {
        'form': form,
        'students': students,
        'selected_class': selected_class,
        'selected_date': selected_date,
        'existing_attendance': existing_attendance,
    }
    return render(request, 'school_app/attendance/mark_attendance.html', context)


@login_required
@same_school_required
def attendance_report(request):
    """Generate attendance report"""
    form = AttendanceFilterForm(request.GET, user=request.user)
    report_data = []
    selected_class = None
    start_date = None
    end_date = None
    
    if form.is_valid():
        selected_class = form.cleaned_data.get('student_class')
        
        # Date range (default to current month)
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        else:
            start_date = date.today().replace(day=1)
        
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        else:
            end_date = date.today()
        
        if selected_class:
            # Get all students in the class
            students = Student.objects.filter(
                student_class=selected_class,
                is_active=True
            ).order_by('roll_number')
            
            # Calculate attendance for each student
            for student in students:
                attendances = Attendance.objects.filter(
                    student=student,
                    date__gte=start_date,
                    date__lte=end_date
                )
                
                total_days = attendances.count()
                present = attendances.filter(status='present').count()
                absent = attendances.filter(status='absent').count()
                late = attendances.filter(status='late').count()
                excused = attendances.filter(status='excused').count()
                
                percentage = round((present / total_days * 100) if total_days > 0 else 0, 1)
                
                report_data.append({
                    'student': student,
                    'total_days': total_days,
                    'present': present,
                    'absent': absent,
                    'late': late,
                    'excused': excused,
                    'percentage': percentage,
                })
    
    context = {
        'form': form,
        'report_data': report_data,
        'selected_class': selected_class,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'school_app/attendance/report.html', context)


@login_required
@same_school_required
def student_attendance_detail(request, student_id):
    """View detailed attendance for a specific student"""
    student = get_object_or_404(Student, pk=student_id)
    
    # Check permission
    if not request.user.is_super_admin and student.school != request.user.school:
        messages.error(request, 'You do not have permission to view this student.')
        return redirect('attendance_list')
    
    # Get attendance records
    attendances = Attendance.objects.filter(student=student).order_by('-date')
    
    # Calculate statistics
    total_days = attendances.count()
    present = attendances.filter(status='present').count()
    absent = attendances.filter(status='absent').count()
    late = attendances.filter(status='late').count()
    excused = attendances.filter(status='excused').count()
    
    percentage = round((present / total_days * 100) if total_days > 0 else 0, 1)
    
    context = {
        'student': student,
        'attendances': attendances,
        'total_days': total_days,
        'present': present,
        'absent': absent,
        'late': late,
        'excused': excused,
        'percentage': percentage,
    }
    return render(request, 'school_app/attendance/student_detail.html', context)


@login_required
@school_admin_required
def attendance_delete(request, pk):
    """Delete an attendance record"""
    attendance = get_object_or_404(Attendance, pk=pk)
    
    # Check permission
    if not request.user.is_super_admin and attendance.school != request.user.school:
        messages.error(request, 'You do not have permission to delete this record.')
        return redirect('attendance_list')
    
    if request.method == 'POST':
        attendance.delete()
        messages.success(request, 'Attendance record deleted successfully!')
        return redirect('attendance_list')
    
    context = {'attendance': attendance}
    return render(request, 'school_app/attendance/attendance_confirm_delete.html', context)
