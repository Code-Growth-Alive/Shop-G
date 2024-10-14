from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "Admin", "Admin"
        NORMAL = "Normal", "Normal"

    base_role = Role.NORMAL

    role = models.CharField(max_length=20, choices=Role.choices, default=base_role)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    
    def get_id(self):
        return f"OPER-#{self.id}"
    
    def __str__(self):
        return self.username
    
class Notification(models.Model):
    message = models.TextField()
    kind = models.CharField(max_length=20, choices=[("info", "info"), ("warning", "warning"), ("error", "error"), ("success", "success")])
    created_at = models.DateTimeField(auto_now_add=True)
    state = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.kind} - {self.created_at}"
    
    def read(self):
        self.state = True
        self.save()

    class Meta:
        ordering = ['-created_at']