from django import forms
from .models import Attendance, Class, Student
from datetime import date


class AttendanceFilterForm(forms.Form):
    """Form for filtering attendance records"""
    student_class = forms.ModelChoiceField(
        queryset=Class.objects.none(),
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
        }),
        label='Class'
    )
    date = forms.DateField(
        required=False,
        initial=date.today,
        widget=forms.DateInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'type': 'date'
        })
    )
    status = forms.ChoiceField(
        choices=[('', 'All Status')] + Attendance.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
        })
    )
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            if user.is_super_admin:
                self.fields['student_class'].queryset = Class.objects.all()
            else:
                self.fields['student_class'].queryset = Class.objects.filter(school=user.school)


class BulkAttendanceForm(forms.Form):
    """Form for marking attendance for multiple students"""
    student_class = forms.ModelChoiceField(
        queryset=Class.objects.none(),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'onchange': 'this.form.submit()'
        }),
        label='Select Class'
    )
    date = forms.DateField(
        initial=date.today,
        widget=forms.DateInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'type': 'date'
        })
    )
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            if user.is_super_admin:
                self.fields['student_class'].queryset = Class.objects.all()
            else:
                self.fields['student_class'].queryset = Class.objects.filter(school=user.school)


class AttendanceForm(forms.ModelForm):
    """Form for individual attendance record"""
    
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'status', 'remarks']
        widgets = {
            'student': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
            }),
            'date': forms.DateInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                'type': 'date'
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
                'rows': 3,
                'placeholder': 'Optional remarks'
            }),
        }
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            if user.is_super_admin:
                self.fields['student'].queryset = Student.objects.filter(is_active=True)
            else:
                self.fields['student'].queryset = Student.objects.filter(
                    school=user.school, 
                    is_active=True
                )
