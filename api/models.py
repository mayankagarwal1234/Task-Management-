import uuid
from django.db import models
from django.contrib.auth.models import User

class Project(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False) # [cite: 8]
    name = models.CharField(max_length=255) # [cite: 9]
    description = models.TextField() # [cite: 10]
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects') # [cite: 11]
    created_at = models.DateTimeField(auto_now_add=True) # [cite: 12]

    def __str__(self):
        return self.name

class Task(models.Model):
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('IN_PROGRESS', 'In Progress'),
        ('DONE', 'Done'),
    ] # [cite: 17]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False) # [cite: 14]
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks') # [cite: 15]
    title = models.CharField(max_length=255) # [cite: 16]
    description = models.TextField(blank=True, null=True) # Optional but good for detail
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='TODO')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks') # [cite: 18]
    created_at = models.DateTimeField(auto_now_add=True) # [cite: 19]

    def __str__(self):
        return self.title

# Extra: Activity Log [cite: 44-47]
class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action}"