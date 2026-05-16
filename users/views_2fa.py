import random
import logging
import traceback

from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .models import OTP
from .serializers import (
    UserSerializer,
    TwoFAOTPConfirmSerializer,
    TwoFAVerifyLoginSerializer,
    TwoFAResendLoginSerializer,
)

logger = logging.getLogger(__name__)
User = get_user_model()


def _generate_otp_code():
    return "".join([str(random.randint(0, 9)) for _ in range(6)])


def _invalidate_otps(user, purpose):
    OTP.objects.filter(user=user, purpose=purpose, is_used=False).update(is_used=True)


def _send_otp_email(user, otp_code, subject, intro_message):
    html_content = render_to_string('emails/otp_verification.html', {
        'otp_code': otp_code,
        'user_name': user.name,
        'intro_message': intro_message,
    })
    text_content = f"{intro_message}\n\nYour code is: {otp_code}. Expires in 10 minutes."
    msg = EmailMultiAlternatives(subject, text_content, None, [user.email])
    msg.attach_alternative(html_content, "text/html")
    msg.send()


def _create_and_send_otp(user, purpose, subject, intro_message):
    otp_code = _generate_otp_code()
    _invalidate_otps(user, purpose)
    OTP.objects.create(user=user, code=otp_code, purpose=purpose)
    try:
        _send_otp_email(user, otp_code, subject, intro_message)
    except Exception:
        logger.error(f"Failed to send OTP email to {user.email}")
        logger.error(traceback.format_exc())
        raise
    return otp_code


def _verify_otp(user, otp_code, purpose):
    otp_obj = OTP.objects.filter(
        user=user,
        code=otp_code,
        purpose=purpose,
    ).order_by('-created_at').first()

    if not otp_obj:
        return None, "Invalid verification code"
    if otp_obj.is_used:
        return None, "This code has already been used"
    if otp_obj.is_expired():
        return None, "This code has expired"

    otp_obj.is_used = True
    otp_obj.save()
    return otp_obj, None


class TwoFAEnableView(APIView):
    """Send OTP to enable 2FA, or confirm with otp_code to apply."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = TwoFAOTPConfirmSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        otp_code = serializer.validated_data.get('otp_code')

        if user.has_2fa_enabled and not otp_code:
            return Response(
                {"error": "Two-factor authentication is already enabled"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not otp_code:
            try:
                code = _create_and_send_otp(
                    user,
                    OTP.PURPOSE_TWO_FA_ENABLE,
                    "Confirm two-factor authentication",
                    "Use this code to enable two-factor authentication on your SERA account.",
                )
            except Exception:
                return Response(
                    {"error": "Failed to send verification email"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            return Response({
                "message": "Verification code sent to your email",
                "dev_otp": code,
            }, status=status.HTTP_200_OK)

        _, error = _verify_otp(user, otp_code, OTP.PURPOSE_TWO_FA_ENABLE)
        if error:
            return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)

        user.has_2fa_enabled = True
        user.save(update_fields=['has_2fa_enabled'])

        return Response({
            "message": "Two-factor authentication enabled",
            "has_2fa_enabled": True,
        }, status=status.HTTP_200_OK)


class TwoFADisableView(APIView):
    """Send OTP to disable 2FA, or confirm with otp_code to apply."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = TwoFAOTPConfirmSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        otp_code = serializer.validated_data.get('otp_code')

        if not user.has_2fa_enabled and not otp_code:
            return Response(
                {"error": "Two-factor authentication is not enabled"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not otp_code:
            try:
                code = _create_and_send_otp(
                    user,
                    OTP.PURPOSE_TWO_FA_DISABLE,
                    "Confirm disabling two-factor authentication",
                    "Use this code to disable two-factor authentication on your SERA account.",
                )
            except Exception:
                return Response(
                    {"error": "Failed to send verification email"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            return Response({
                "message": "Verification code sent to your email",
                "dev_otp": code,
            }, status=status.HTTP_200_OK)

        _, error = _verify_otp(user, otp_code, OTP.PURPOSE_TWO_FA_DISABLE)
        if error:
            return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)

        user.has_2fa_enabled = False
        user.save(update_fields=['has_2fa_enabled'])

        return Response({
            "message": "Two-factor authentication disabled",
            "has_2fa_enabled": False,
        }, status=status.HTTP_200_OK)


class TwoFAVerifyLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TwoFAVerifyLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        otp_code = serializer.validated_data['otp_code']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"error": "Invalid verification code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not user.has_2fa_enabled:
            return Response(
                {"error": "Two-factor authentication is not enabled for this account"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        _, error = _verify_otp(user, otp_code, OTP.PURPOSE_TWO_FA_LOGIN)
        if error:
            return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)

        refresh = RefreshToken.for_user(user)
        return Response({
            "message": "Login successful",
            "token": str(refresh.access_token),
            "access_token": str(refresh.access_token),
            "refresh": str(refresh),
            "refresh_token": str(refresh),
            "user": UserSerializer(user).data,
        }, status=status.HTTP_200_OK)


class TwoFAResendLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TwoFAResendLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        try:
            user = User.objects.get(email=email, has_2fa_enabled=True)
        except User.DoesNotExist:
            return Response(
                {"error": "Unable to resend code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            code = _create_and_send_otp(
                user,
                OTP.PURPOSE_TWO_FA_LOGIN,
                "Your SERA login verification code",
                "Use this code to complete your sign-in.",
            )
        except Exception:
            return Response(
                {"error": "Failed to send verification email"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response({
            "message": "Verification code resent",
            "dev_otp": code,
        }, status=status.HTTP_200_OK)


def send_login_2fa_otp(user):
    """Called from LoginView when 2FA is required."""
    return _create_and_send_otp(
        user,
        OTP.PURPOSE_TWO_FA_LOGIN,
        "Your SERA login verification code",
        "Use this code to complete your sign-in.",
    )
