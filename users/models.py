from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('banned', 'Banned'),
        ('flagged', 'Flagged'),
    ]
    
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    isPremium = models.BooleanField(default=False)
    dob = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    profilePicture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    isActive = models.BooleanField(default=True)
    isEmailVerified = models.BooleanField(default=False)
    has_2fa_enabled = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    # Auth specific fields (Legacy, kept for compatibility if needed elsewhere)
    otp_code = models.CharField(max_length=6, null=True, blank=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    reset_token = models.CharField(max_length=100, null=True, blank=True)
    reset_expiry = models.DateTimeField(null=True, blank=True)
 
    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    def __str__(self):
        return self.email

class OTP(models.Model):
    PURPOSE_EMAIL_VERIFY = 'email_verify'
    PURPOSE_PASSWORD_RESET = 'password_reset'
    PURPOSE_TWO_FA_ENABLE = 'two_fa_enable'
    PURPOSE_TWO_FA_DISABLE = 'two_fa_disable'
    PURPOSE_TWO_FA_LOGIN = 'two_fa_login'
    PURPOSE_CHOICES = [
        (PURPOSE_EMAIL_VERIFY, 'Email verification'),
        (PURPOSE_PASSWORD_RESET, 'Password reset'),
        (PURPOSE_TWO_FA_ENABLE, '2FA enable'),
        (PURPOSE_TWO_FA_DISABLE, '2FA disable'),
        (PURPOSE_TWO_FA_LOGIN, '2FA login'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otps')
    code = models.CharField(max_length=6)
    purpose = models.CharField(
        max_length=20,
        choices=PURPOSE_CHOICES,
        default=PURPOSE_EMAIL_VERIFY,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_expired(self):
        # 10 minutes expiry
        return timezone.now() > self.created_at + timezone.timedelta(minutes=10)

    def __str__(self):
        return f"{self.code} for {self.user.email}"

class AccessibilitySettings(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='accessibility_settings')
    textToSpeech = models.BooleanField(default=False)
    captionsEnabled = models.BooleanField(default=True)
    largeText = models.BooleanField(default=False)
    highContrast = models.BooleanField(default=False)
    reduceMotion = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Accessibility Setting"
        verbose_name_plural = "Accessibility Settings"

    def __str__(self):
        return f"Accessibility for {self.user.email}"
