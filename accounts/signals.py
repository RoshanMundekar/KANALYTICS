import logging
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_login_failed

logger = logging.getLogger('accounts')

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    """Log successful logins."""
    ip = request.META.get('REMOTE_ADDR', 'Unknown IP')
    logger.info(f"Login SUCCESS - User: {user.email} - IP: {ip}")

@receiver(user_login_failed)
def log_user_login_failed(sender, credentials, request, **kwargs):
    """Log failed logins."""
    ip = request.META.get('REMOTE_ADDR', 'Unknown IP')
    email = credentials.get('email', credentials.get('username', 'Unknown Email'))
    logger.warning(f"Login FAILED - Attempted Email/Username: {email} - IP: {ip}")
