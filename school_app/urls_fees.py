from django.urls import path
from . import fees_views

app_name = 'fees'

urlpatterns = [
    # Fee Structure URLs
    path('fee-structures/', fees_views.fee_structure_list, name='fee_structure_list'),
    path('fee-structures/create/', fees_views.fee_structure_create, name='fee_structure_create'),
    path('fee-structures/<int:pk>/edit/', fees_views.fee_structure_edit, name='fee_structure_edit'),
    path('fee-structures/<int:pk>/delete/', fees_views.fee_structure_delete, name='fee_structure_delete'),
    
    # Fee Payment URLs
    path('fee-payments/', fees_views.fee_payment_list, name='fee_payment_list'),
    path('fee-payments/create/', fees_views.fee_payment_create, name='fee_payment_create'),
    path('fee-payments/<int:pk>/', fees_views.fee_payment_detail, name='fee_payment_detail'),
    path('fee-payments/<int:pk>/receipt/', fees_views.fee_payment_receipt, name='fee_payment_receipt'),
    
    # Student Fee URLs
    path('student-fees/', fees_views.student_fee_list, name='student_fee_list'),
    path('student-fees/create/', fees_views.student_fee_create, name='student_fee_create'),
    path('student-fees/<int:pk>/', fees_views.student_fee_detail, name='student_fee_detail'),
    
    # Fee Discount URLs
    path('fee-discounts/', fees_views.fee_discount_list, name='fee_discount_list'),
    path('fee-discounts/create/', fees_views.fee_discount_create, name='fee_discount_create'),
    path('fee-discounts/<int:pk>/edit/', fees_views.fee_discount_edit, name='fee_discount_edit'),
    path('fee-discounts/<int:pk>/toggle/', fees_views.fee_discount_toggle, name='fee_discount_toggle'),
    
    # AJAX URLs
    path('ajax/student/<int:student_id>/fees/', fees_views.get_student_fees, name='ajax_student_fees'),
    path('ajax/fee-structure/<int:fee_structure_id>/', fees_views.get_fee_structure_details, name='ajax_fee_structure_details'),
]
