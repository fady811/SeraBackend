from django.contrib import admin
from .models import User, AccessibilitySettings

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'name', 'isPremium', 'status', 'isEmailVerified', 'last_login')
    search_fields = ('email', 'name')
    list_filter = ('status', 'isPremium', 'isEmailVerified', 'is_staff')
    readonly_fields = ('otp_code', 'otp_expiry', 'reset_token', 'reset_expiry', 'last_login')
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('name', 'dob', 'phone', 'profilePicture')}),
        ('Status & Premium', {'fields': ('status', 'isPremium', 'isEmailVerified', 'isActive')}),
        ('Auth Data (Read Only)', {
            'classes': ('collapse',),
            'fields': ('otp_code', 'otp_expiry', 'reset_token', 'reset_expiry', 'last_login'),
        }),
        ('Permissions', {'fields': ('is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )

@admin.register(AccessibilitySettings)
class AccessibilitySettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'textToSpeech', 'captionsEnabled', 'largeText')
    list_filter = ('textToSpeech', 'captionsEnabled', 'largeText')
