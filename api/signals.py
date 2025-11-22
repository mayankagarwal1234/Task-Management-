from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import Task, ActivityLog

@receiver(pre_save, sender=Task)
def capture_old_status(sender, instance, **kwargs):
    # We need to check if the status *changed*
    if instance.pk:
        try:
            old_instance = Task.objects.get(pk=instance.pk)
            instance._old_status = old_instance.status
        except Task.DoesNotExist:
            instance._old_status = None
    else:
        instance._old_status = None

@receiver(post_save, sender=Task)
def log_task_status_change(sender, instance, created, **kwargs):
    if created:
        return # We only care about updates for this specific requirement

    if hasattr(instance, '_old_status') and instance._old_status != instance.status:
        # Capture who made the change (Note: Signals don't have access to 'request')
        # For this assignment, we log the 'assigned_to' user or the project owner
        # A real-world app would use middleware to get the request.user.
        # Here we will log it against the Project Owner for simplicity.
        
        ActivityLog.objects.create(
            user=instance.project.created_by,
            action=f"Task '{instance.title}' status changed from {instance._old_status} to {instance.status}"
        )