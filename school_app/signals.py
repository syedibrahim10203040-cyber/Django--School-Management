"""
Signals for the school_app application.
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

# Import your models here if you need to connect signals to them
# from .models import YourModel

# Example signal handler (uncomment and modify as needed)
# @receiver(post_save, sender=YourModel)
# def your_signal_handler(sender, instance, created, **kwargs):
#     if created:
#         # Do something when a new instance is created
#         pass
#     else:
#         # Do something when an existing instance is updated
#         pass
