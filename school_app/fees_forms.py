from django import forms
from django.forms import ModelForm, inlineformset_factory
from django.utils import timezone
from django.contrib.auth import get_user_model

from .models import (
    Student, Class, School, FeeStructure, FeePayment, FeeDiscount, StudentFee
)

User = get_user_model()

class FeeStructureForm(ModelForm):
    class Meta:
        model = FeeStructure
        fields = ['name', 'description', 'fee_type', 'amount', 'student_class', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'amount': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        # Filter classes by school for non-superusers
        if not self.request.user.is_superuser:
            self.fields['student_class'].queryset = Class.objects.filter(school=self.request.user.school)
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.school_id:
            instance.school = self.request.user.school
        if commit:
            instance.save()
        return instance


class FeePaymentForm(ModelForm):
    class Meta:
        model = FeePayment
        fields = ['student', 'fee_structure', 'amount_paid', 'payment_date', 
                 'payment_method', 'transaction_id', 'status', 'notes']
        widgets = {
            'payment_date': forms.DateInput(attrs={'type': 'date'}),
            'amount_paid': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        # Set initial school and filter querysets
        if self.request and hasattr(self.request.user, 'school'):
            school = self.request.user.school
            self.fields['student'].queryset = Student.objects.filter(school=school, is_active=True)
            self.fields['fee_structure'].queryset = FeeStructure.objects.filter(school=school, is_active=True)
            
            # Set default received_by to current user
            if 'received_by' in self.fields:
                self.fields['received_by'].initial = self.request.user
                self.fields['received_by'].widget = forms.HiddenInput()
    
    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        fee_structure = cleaned_data.get('fee_structure')
        
        if student and fee_structure and student.school != fee_structure.school:
            raise forms.ValidationError("Student and fee structure must belong to the same school.")
            
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.school_id and hasattr(self.request.user, 'school'):
            instance.school = self.request.user.school
        if commit:
            instance.save()
        return instance


class FeeDiscountForm(ModelForm):
    class Meta:
        model = FeeDiscount
        fields = ['name', 'description', 'discount_type', 'value', 'is_active', 'applies_to']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'value': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        # Filter classes by school for non-superusers
        if not self.request.user.is_superuser and 'applies_to' in self.fields:
            self.fields['applies_to'].queryset = Class.objects.filter(school=self.request.user.school)
    
    def clean_value(self):
        value = self.cleaned_data['value']
        discount_type = self.cleaned_data.get('discount_type', 'PERCENT')
        
        if discount_type == 'PERCENT' and (value <= 0 or value > 100):
            raise forms.ValidationError("Percentage discount must be between 0 and 100.")
            
        return value
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.school_id and hasattr(self.request.user, 'school'):
            instance.school = self.request.user.school
        if commit:
            instance.save()
            self.save_m2m()
        return instance


class StudentFeeForm(ModelForm):
    class Meta:
        model = StudentFee
        fields = ['student', 'fee_structure', 'academic_year', 'due_date', 'amount', 'discount']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'amount': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'academic_year': forms.TextInput(attrs={'placeholder': 'YYYY-YYYY'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        # Set initial school and filter querysets
        if self.request and hasattr(self.request.user, 'school'):
            school = self.request.user.school
            self.fields['student'].queryset = Student.objects.filter(school=school, is_active=True)
            self.fields['fee_structure'].queryset = FeeStructure.objects.filter(school=school, is_active=True)
            self.fields['discount'].queryset = FeeDiscount.objects.filter(school=school, is_active=True)
    
    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        fee_structure = cleaned_data.get('fee_structure')
        academic_year = cleaned_data.get('academic_year')
        
        if student and fee_structure and student.school != fee_structure.school:
            raise forms.ValidationError("Student and fee structure must belong to the same school.")
            
        # Validate academic year format (YYYY-YYYY)
        if academic_year:
            try:
                start_year, end_year = map(int, academic_year.split('-'))
                if end_year != start_year + 1 or len(academic_year) != 9:
                    raise ValueError
            except (ValueError, AttributeError):
                raise forms.ValidationError("Academic year must be in the format 'YYYY-YYYY' (e.g., 2023-2024).")
            
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # Calculate discount amount if discount is applied
        if instance.discount and instance.discount.is_active:
            if instance.discount.discount_type == 'PERCENT':
                instance.discount_amount = (instance.amount * instance.discount.value) / 100
            else:
                instance.discount_amount = min(instance.amount, instance.discount.value)
        else:
            instance.discount_amount = 0
            
        if commit:
            instance.save()
        return instance
