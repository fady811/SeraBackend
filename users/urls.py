from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    VerifyEmailView,
    VerifyOTPView,
    ResendOTPView,
    ForgotPasswordView,
    VerifyResetOTPView,
    verify_reset_otp_view,
    ResetPasswordView,
    RefreshTokenView,
)
from .views_2fa import (
    TwoFAEnableView,
    TwoFADisableView,
    TwoFAVerifyLoginView,
    TwoFAResendLoginView,
)
from .views_profile import (
    UserProfileView,
    ProfilePictureView,
    ChangePasswordView,
    DataExportView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('verify-email/', VerifyEmailView.as_view(), name='verify-email'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('resend-otp/', ResendOTPView.as_view(), name='resend-otp'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('verify-reset-otp/', verify_reset_otp_view, name='verify-reset-otp'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    path('2fa/enable/', TwoFAEnableView.as_view(), name='2fa-enable'),
    path('2fa/disable/', TwoFADisableView.as_view(), name='2fa-disable'),
    path('2fa/verify-login/', TwoFAVerifyLoginView.as_view(), name='2fa-verify-login'),
    path('2fa/resend-login/', TwoFAResendLoginView.as_view(), name='2fa-resend-login'),
    path('refresh-token/', RefreshTokenView.as_view(), name='refresh-token'),
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('me/picture/', ProfilePictureView.as_view(), name='profile-picture'),
    path('me/password/', ChangePasswordView.as_view(), name='change-password'),
    path('me/export/', DataExportView.as_view(), name='data-export'),
]
