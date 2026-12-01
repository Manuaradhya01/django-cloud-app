from django.db import models
from django.contrib.auth.models import User


class Deployment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    application_name = models.CharField(max_length=200)
    environment = models.CharField(max_length=100)
    status = models.CharField(max_length=50, default='Pending')
    server_ip = models.GenericIPAddressField(
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return self.application_name