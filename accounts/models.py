from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import timedelta

class User(AbstractUser):
    # AbstractUser gives us email, username, password, is_active, etc.
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    
    # We will login with email instead of username, but in Django we can still keep username for display.
    # We will enforce unique email.
    
    def __str__(self):
        return self.email

class OTPVerification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otps')
    # we'll store hash here if we want PBKDF2, but for simplicity let's use make_password from django.contrib.auth.hashers
    # which we can use to hash the OTP and check it.
    otp_hash = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=10)
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"{self.user.email} - {'Used' if self.is_used else 'Valid' if not self.is_expired else 'Expired'}"
