from django.db import models
from django.conf import settings
from main.models import Listings

class Complaints(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_progress', 'В обработке'),
        ('resolved', 'Решена'),
        ('rejected', 'Отклонена'),
    ]
    
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='complaints')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints')
    moderator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='moderated_complaints')

    class Meta:
        db_table = 'Complaints'
        verbose_name = 'Complaint'
        verbose_name_plural = 'Complaints'
        ordering = ['-created_at']

    def __str__(self):
        return f"Complaint #{self.id} - {self.status}"

    
class AdminLogs(models.Model):
    action_type = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    listing = models.ForeignKey(Listings, on_delete=models.SET_NULL, null=True, blank=True, related_name='admin_logs')
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='admin_actions')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='user_logs')
    details = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'AdminLogs'
        verbose_name = 'Admin Log'
        verbose_name_plural = 'Admin Logs'
        ordering = ['-created_at']

    def __str__(self):
        return f"Admin Log: {self.action_type} at {self.created_at}"