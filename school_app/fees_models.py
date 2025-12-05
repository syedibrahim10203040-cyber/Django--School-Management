from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model

User = get_user_model()

class FeeStructure(models.Model):
    """Defines a fee structure for a class"""
    FEE_TYPES = [
        ('T', 'Tuition'),
        ('A', 'Admission'),
        ('E', 'Examination'),
        ('L', 'Library'),
        ('O', 'Other'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    fee_type = models.CharField(max_length=1, choices=FEE_TYPES, default='T')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    student_class = models.ForeignKey('Class', on_delete=models.CASCADE, related_name='fee_structures')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    school = models.ForeignKey('School', on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['student_class__name', 'name']
        
    def __str__(self):
        return f"{self.get_fee_type_display()} - {self.name} ({self.student_class})"


class FeePayment(models.Model):
    """Records fee payments made by students"""
    PAYMENT_METHODS = [
        ('CASH', 'Cash'),
        ('CARD', 'Credit/Debit Card'),
        ('BANK', 'Bank Transfer'),
        ('CHECK', 'Check'),
        ('OTHER', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
    ]
    
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='fee_payments')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.PROTECT, related_name='payments')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    payment_date = models.DateField(default=timezone.now)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHODS, default='CASH')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='COMPLETED')
    notes = models.TextField(blank=True, null=True)
    received_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='fee_payments_received')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    school = models.ForeignKey('School', on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-payment_date', '-created_at']
        
    def __str__(self):
        return f"{self.student} - {self.fee_structure} - {self.amount_paid}"
    
    def save(self, *args, **kwargs):
        if not self.school_id:
            self.school = self.student.school
        super().save(*args, **kwargs)


class FeeDiscount(models.Model):
    """Fee discounts that can be applied to students"""
    DISCOUNT_TYPES = [
        ('PERCENT', 'Percentage'),
        ('FIXED', 'Fixed Amount'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPES, default='PERCENT')
    value = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    is_active = models.BooleanField(default=True)
    applies_to = models.ManyToManyField('Class', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    school = models.ForeignKey('School', on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['name']
        
    def __str__(self):
        return f"{self.name} ({self.get_discount_type_display()}: {self.value}{'%' if self.discount_type == 'PERCENT' else ''})"


class StudentFee(models.Model):
    """Links students to fee structures and tracks their payment status"""
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='fees')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE, related_name='student_fees')
    academic_year = models.CharField(max_length=9)  # Format: YYYY-YYYY
    due_date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    discount = models.ForeignKey(FeeDiscount, on_delete=models.SET_NULL, null=True, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['due_date', 'student__user__last_name', 'student__user__first_name']
        unique_together = ['student', 'fee_structure', 'academic_year']
        
    def __str__(self):
        return f"{self.student} - {self.fee_structure} ({self.academic_year})"
    
    @property
    def amount_after_discount(self):
        if self.discount and self.discount.is_active:
            if self.discount.discount_type == 'PERCENT':
                return self.amount * (1 - (self.discount.value / 100))
            return max(0, self.amount - self.discount.value)
        return self.amount
    
    @property
    def amount_paid(self):
        return self.payments.aggregate(total=models.Sum('amount_paid'))['total'] or 0
    
    @property
    def balance(self):
        return max(0, self.amount_after_discount - self.amount_paid)
    
    def update_payment_status(self):
        self.is_paid = self.balance <= 0
        self.save(update_fields=['is_paid'])
        return self.is_paid
