from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q, F, Case, When, Value, DecimalField
from django.http import JsonResponse, HttpResponseForbidden
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.db import transaction
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from .models import (
    Student, Class, School, FeeStructure, FeePayment, FeeDiscount, StudentFee
)
from .fees_forms import FeeStructureForm, FeePaymentForm, FeeDiscountForm, StudentFeeForm
from .decorators import school_admin_required, teacher_required, same_school_required
from .mixins import SchoolMixin

# Fee Structure Views
@login_required
@school_admin_required
def fee_structure_list(request):
    fee_structures = FeeStructure.objects.filter(school=request.user.school)
    
    # Filtering
    class_filter = request.GET.get('class')
    fee_type = request.GET.get('fee_type')
    is_active = request.GET.get('is_active')
    
    if class_filter:
        fee_structures = fee_structures.filter(student_class_id=class_filter)
    if fee_type:
        fee_structures = fee_structures.filter(fee_type=fee_type)
    if is_active is not None:
        fee_structures = fee_structures.filter(is_active=(is_active.lower() == 'true'))
    
    # Get all classes for filter dropdown
    classes = Class.objects.filter(school=request.user.school)
    
    context = {
        'fee_structures': fee_structures.order_by('student_class__name', 'name'),
        'classes': classes,
        'fee_types': dict(FeeStructure.FEE_TYPES),
        'class_filter': int(class_filter) if class_filter else '',
        'fee_type_filter': fee_type,
        'is_active_filter': is_active,
    }
    return render(request, 'school_app/fees/fee_structure_list.html', context)


@login_required
@school_admin_required
def fee_structure_create(request):
    if request.method == 'POST':
        form = FeeStructureForm(request.POST, request=request)
        if form.is_valid():
            fee_structure = form.save(commit=False)
            fee_structure.school = request.user.school
            fee_structure.save()
            messages.success(request, 'Fee structure created successfully.')
            return redirect('fee_structure_list')
    else:
        form = FeeStructureForm(request=request)
    
    return render(request, 'school_app/fees/fee_structure_form.html', {
        'form': form,
        'title': 'Create Fee Structure'
    })


@login_required
@school_admin_required
def fee_structure_edit(request, pk):
    fee_structure = get_object_or_404(FeeStructure, pk=pk, school=request.user.school)
    
    if request.method == 'POST':
        form = FeeStructureForm(request.POST, instance=fee_structure, request=request)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fee structure updated successfully.')
            return redirect('fee_structure_list')
    else:
        form = FeeStructureForm(instance=fee_structure, request=request)
    
    return render(request, 'school_app/fees/fee_structure_form.html', {
        'form': form,
        'title': 'Edit Fee Structure'
    })


@login_required
@school_admin_required
def fee_structure_delete(request, pk):
    fee_structure = get_object_or_404(FeeStructure, pk=pk, school=request.user.school)
    
    if request.method == 'POST':
        fee_structure.delete()
        messages.success(request, 'Fee structure deleted successfully.')
        return redirect('fee_structure_list')
    
    return render(request, 'school_app/fees/fee_structure_confirm_delete.html', {
        'fee_structure': fee_structure
    })


# Fee Payment Views
@login_required
@school_admin_required
def fee_payment_list(request):
    payments = FeePayment.objects.filter(school=request.user.school).select_related(
        'student', 'fee_structure', 'received_by'
    ).order_by('-payment_date', '-created_at')
    
    # Filtering
    student_id = request.GET.get('student')
    fee_structure_id = request.GET.get('fee_structure')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    status = request.GET.get('status')
    
    if student_id:
        payments = payments.filter(student_id=student_id)
    if fee_structure_id:
        payments = payments.filter(fee_structure_id=fee_structure_id)
    if start_date:
        payments = payments.filter(payment_date__gte=start_date)
    if end_date:
        payments = payments.filter(payment_date__lte=end_date)
    if status:
        payments = payments.filter(status=status)
    
    # Get filter options
    students = Student.objects.filter(school=request.user.school, is_active=True)
    fee_structures = FeeStructure.objects.filter(school=request.user.school, is_active=True)
    
    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(payments, 25)  # Show 25 payments per page
    
    try:
        payments = paginator.page(page)
    except PageNotAnInteger:
        payments = paginator.page(1)
    except EmptyPage:
        payments = paginator.page(paginator.num_pages)
    
    context = {
        'payments': payments,
        'students': students,
        'fee_structures': fee_structures,
        'status_choices': dict(FeePayment.STATUS_CHOICES),
        'selected_student': int(student_id) if student_id else '',
        'selected_fee_structure': int(fee_structure_id) if fee_structure_id else '',
        'start_date': start_date,
        'end_date': end_date,
        'selected_status': status,
    }
    return render(request, 'school_app/fees/fee_payment_list.html', context)


@login_required
@school_admin_required
def fee_payment_create(request):
    if request.method == 'POST':
        form = FeePaymentForm(request.POST, request=request)
        if form.is_valid():
            with transaction.atomic():
                payment = form.save(commit=False)
                payment.received_by = request.user
                payment.school = request.user.school
                payment.save()
                
                # Update student fee status if applicable
                student_fee = StudentFee.objects.filter(
                    student=payment.student,
                    fee_structure=payment.fee_structure,
                    academic_year=timezone.now().year  # This should be dynamic based on your academic year logic
                ).first()
                
                if student_fee:
                    student_fee.update_payment_status()
                
                messages.success(request, 'Payment recorded successfully.')
                
                if 'save_and_add_another' in request.POST:
                    return redirect('fee_payment_create')
                return redirect('fee_payment_list')
    else:
        form = FeePaymentForm(request=request)
    
    return render(request, 'school_app/fees/fee_payment_form.html', {
        'form': form,
        'title': 'Record Fee Payment'
    })


@login_required
@school_admin_required
def fee_payment_detail(request, pk):
    payment = get_object_or_404(FeePayment, pk=pk, school=request.user.school)
    return render(request, 'school_app/fees/fee_payment_detail.html', {
        'payment': payment
    })


@login_required
@school_admin_required
def fee_payment_receipt(request, pk):
    payment = get_object_or_404(FeePayment, pk=pk, school=request.user.school)
    # In a real app, you would generate a PDF receipt here
    # For now, we'll just render an HTML template
    return render(request, 'school_app/fees/receipt.html', {
        'payment': payment
    })


# Student Fee Views
@login_required
def student_fee_list(request):
    student_fees = StudentFee.objects.select_related(
        'student', 'fee_structure', 'discount'
    )
    
    # For non-admin users, only show their own fees
    if not request.user.is_school_admin and not request.user.is_superuser:
        student_fees = student_fees.filter(student__user=request.user)
    else:
        student_fees = student_fees.filter(school=request.user.school)
    
    # Filtering
    student_id = request.GET.get('student')
    fee_structure_id = request.GET.get('fee_structure')
    academic_year = request.GET.get('academic_year')
    is_paid = request.GET.get('is_paid')
    
    if student_id:
        student_fees = student_fees.filter(student_id=student_id)
    if fee_structure_id:
        student_fees = student_fees.filter(fee_structure_id=fee_structure_id)
    if academic_year:
        student_fees = student_fees.filter(academic_year=academic_year)
    if is_paid is not None:
        student_fees = student_fees.filter(is_paid=(is_paid.lower() == 'true'))
    
    # Calculate totals
    total_fees = student_fees.aggregate(
        total_amount=Sum('amount'),
        total_paid=Sum('amount_paid'),
        total_balance=Sum('balance')
    )
    
    # Get filter options
    students = Student.objects.filter(school=request.user.school, is_active=True)
    fee_structures = FeeStructure.objects.filter(school=request.user.school, is_active=True)
    
    # Get unique academic years for filter
    academic_years = StudentFee.objects.filter(school=request.user.school)\
        .values_list('academic_year', flat=True).distinct().order_by('-academic_year')
    
    context = {
        'student_fees': student_fees.order_by('-academic_year', 'student__user__last_name'),
        'students': students,
        'fee_structures': fee_structures,
        'academic_years': academic_years,
        'total_fees': total_fees,
        'selected_student': int(student_id) if student_id else '',
        'selected_fee_structure': int(fee_structure_id) if fee_structure_id else '',
        'selected_academic_year': academic_year,
        'selected_is_paid': is_paid,
    }
    return render(request, 'school_app/fees/student_fee_list.html', context)


@login_required
@school_admin_required
def student_fee_create(request):
    if request.method == 'POST':
        form = StudentFeeForm(request.POST, request=request)
        if form.is_valid():
            student_fee = form.save(commit=False)
            student_fee.school = request.user.school
            student_fee.save()
            messages.success(request, 'Student fee record created successfully.')
            return redirect('student_fee_list')
    else:
        form = StudentFeeForm(request=request)
    
    return render(request, 'school_app/fees/student_fee_form.html', {
        'form': form,
        'title': 'Create Student Fee Record'
    })


@login_required
def student_fee_detail(request, pk):
    student_fee = get_object_or_404(StudentFee, pk=pk)
    
    # Check permission - user must be admin or the student
    if not request.user.is_school_admin and student_fee.student.user != request.user:
        return HttpResponseForbidden("You don't have permission to view this page.")
    
    payments = student_fee.payments.all().order_by('-payment_date')
    
    return render(request, 'school_app/fees/student_fee_detail.html', {
        'student_fee': student_fee,
        'payments': payments
    })


# Fee Discount Views
@login_required
@school_admin_required
def fee_discount_list(request):
    discounts = FeeDiscount.objects.filter(school=request.user.school)
    is_active = request.GET.get('is_active')
    
    if is_active is not None:
        discounts = discounts.filter(is_active=(is_active.lower() == 'true'))
    
    context = {
        'discounts': discounts.order_by('name'),
        'is_active_filter': is_active,
    }
    return render(request, 'school_app/fees/fee_discount_list.html', context)


@login_required
@school_admin_required
def fee_discount_create(request):
    if request.method == 'POST':
        form = FeeDiscountForm(request.POST, request=request)
        if form.is_valid():
            discount = form.save(commit=False)
            discount.school = request.user.school
            discount.save()
            form.save_m2m()  # Save many-to-many data
            messages.success(request, 'Fee discount created successfully.')
            return redirect('fee_discount_list')
    else:
        form = FeeDiscountForm(request=request)
    
    return render(request, 'school_app/fees/fee_discount_form.html', {
        'form': form,
        'title': 'Create Fee Discount'
    })


@login_required
@school_admin_required
def fee_discount_edit(request, pk):
    discount = get_object_or_404(FeeDiscount, pk=pk, school=request.user.school)
    
    if request.method == 'POST':
        form = FeeDiscountForm(request.POST, instance=discount, request=request)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fee discount updated successfully.')
            return redirect('fee_discount_list')
    else:
        form = FeeDiscountForm(instance=discount, request=request)
    
    return render(request, 'school_app/fees/fee_discount_form.html', {
        'form': form,
        'title': 'Edit Fee Discount'
    })


@login_required
@school_admin_required
def fee_discount_toggle(request, pk):
    discount = get_object_or_404(FeeDiscount, pk=pk, school=request.user.school)
    discount.is_active = not discount.is_active
    discount.save()
    
    action = 'enabled' if discount.is_active else 'disabled'
    messages.success(request, f'Discount {action} successfully.')
    return redirect('fee_discount_list')


# AJAX Views
@login_required
def get_student_fees(request, student_id):
    if not request.is_ajax():
        return JsonResponse({'error': 'Invalid request'}, status=400)
    
    try:
        student = Student.objects.get(id=student_id, school=request.user.school)
        current_year = timezone.now().year
        
        # Get fee structures for student's class
        fee_structures = FeeStructure.objects.filter(
            student_class=student.student_class,
            is_active=True
        )
        
        # Get existing student fees for the current academic year
        existing_fees = StudentFee.objects.filter(
            student=student,
            academic_year=f"{current_year}-{current_year + 1}"
        ).values_list('fee_structure_id', flat=True)
        
        # Exclude already assigned fees
        fee_structures = fee_structures.exclude(id__in=existing_fees)
        
        data = [
            {'id': fs.id, 'name': f"{fs.name} - {fs.amount}"}
            for fs in fee_structures
        ]
        
        return JsonResponse({'fee_structures': data})
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Student not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def get_fee_structure_details(request, fee_structure_id):
    if not request.is_ajax():
        return JsonResponse({'error': 'Invalid request'}, status=400)
    
    try:
        fee_structure = FeeStructure.objects.get(
            id=fee_structure_id,
            school=request.user.school
        )
        
        data = {
            'id': fee_structure.id,
            'name': fee_structure.name,
            'amount': str(fee_structure.amount),
            'fee_type': fee_structure.get_fee_type_display(),
            'description': fee_structure.description or ''
        }
        
        return JsonResponse(data)
    except FeeStructure.DoesNotExist:
        return JsonResponse({'error': 'Fee structure not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
