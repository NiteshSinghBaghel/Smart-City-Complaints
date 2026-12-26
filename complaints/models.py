from django.contrib.auth.models import User
from django.db import models


class Complaint(models.Model):
    """Represents a civic complaint submitted by a citizen."""

    CATEGORY_CHOICES = [
        ('Garbage Collection', 'Garbage Collection'),
        ('Water Supply', 'Water Supply'),
        ('Road Damage', 'Road Damage'),
        ('Streetlight Issues', 'Streetlight Issues'),
        ('Drainage Problems', 'Drainage Problems'),
        ('Other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='complaints',
    )
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    description = models.TextField()
    location = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"#{self.id} - {self.category} ({self.status})"
