from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, OTPVerification

class CustomUserAdmin(UserAdmin):
    model = User
    # Customized display fields for the listing page
    list_display = ['email', 'username', 'is_verified', 'is_staff', 'is_active']
    # Add search capability
    search_fields = ['email', 'username']
    # Add filters on the right side
    list_filter = ['is_verified', 'is_staff', 'is_active']
    
    # Customizing the detail page fieldsets to include our custom 'is_verified' field
    fieldsets = UserAdmin.fieldsets + (
        ('Verification Information', {'fields': ('is_verified',)}),
    )

class OTPVerificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'expires_at', 'is_used', 'is_expired']
    search_fields = ['user__email']
    list_filter = ['is_used', 'created_at']

admin.site.register(User, CustomUserAdmin)
admin.site.register(OTPVerification, OTPVerificationAdmin)
