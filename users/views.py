import random
import secrets
import logging
import traceback

logger = logging.getLogger(__name__)

from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import authenticate, get_user_model
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .models import OTP
from .serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer,
    ForgotPasswordSerializer, VerifyResetOTPSerializer,
    ResetPasswordSerializer, VerifyEmailSerializer,
)
from .views_2fa import send_login_2fa_otp

User = get_user_model()

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print(f"DEBUG: RegisterView hit with data: {request.data}")
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate 6-digit OTP
            otp_code = "".join([str(random.randint(0, 9)) for _ in range(6)])
            OTP.objects.create(
                user=user,
                code=otp_code,
                purpose=OTP.PURPOSE_EMAIL_VERIFY,
            )
            
            # Send OTP email
            try:
                subject = "Your verification code"
                html_content = render_to_string('emails/otp_verification.html', {
                    'otp_code': otp_code,
                    'user_name': user.name,
                })
                text_content = f"Your verification code is: {otp_code}. Expires in 10 minutes."
                
                msg = EmailMultiAlternatives(subject, text_content, None, [user.email])
                msg.attach_alternative(html_content, "text/html")
                msg.send()
                print(f"DEBUG: Registration OTP email sent to {user.email}")
            except Exception as e:
                logger.error(f"Failed to send registration OTP email to {user.email}")
                logger.error(traceback.format_exc())
                print(f"Error sending email: {e}")
            
            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "User registered successfully. Please check your email for the OTP.",
                "token": str(refresh.access_token),
                "user": UserSerializer(user).data,
                "dev_otp": otp_code  # For development
            }, status=status.HTTP_201_CREATED)


        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print(f"DEBUG: LoginView hit with data: {request.data}")
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password']
            )
            if user:
                # Generate OTP if user is not verified
                if not user.isEmailVerified:
                    # Generate new 6-digit OTP
                    otp_code = "".join([str(random.randint(0, 9)) for _ in range(6)])
                    OTP.objects.create(
                        user=user,
                        code=otp_code,
                        purpose=OTP.PURPOSE_EMAIL_VERIFY,
                    )
                    
                    # Send OTP email
                    try:
                        subject = "Your verification code"
                        html_content = render_to_string('emails/otp_verification.html', {
                            'otp_code': otp_code,
                            'user_name': user.name,
                        })
                        text_content = f"Your verification code is: {otp_code}. Expires in 10 minutes."
                        
                        msg = EmailMultiAlternatives(subject, text_content, None, [user.email])
                        msg.attach_alternative(html_content, "text/html")
                        msg.send()
                        print(f"DEBUG: Login OTP email sent to {user.email}")
                    except Exception as e:
                        logger.error(f"Failed to send login OTP email to {user.email}")
                        logger.error(traceback.format_exc())
                        print(f"Error sending email: {e}")
                    
                    refresh = RefreshToken.for_user(user)
                    return Response({
                        "message": "Email not verified. OTP sent.",
                        "user": UserSerializer(user).data,
                        "dev_otp": otp_code,
                        "requires_verification": True,
                        "requires_2fa": False,
                    }, status=status.HTTP_200_OK)
                elif user.has_2fa_enabled:
                    print(f"DEBUG: Email verified. Checking 2FA. has_2fa_enabled = {user.has_2fa_enabled}")
                    try:
                        otp_code = send_login_2fa_otp(user)
                        print(f"DEBUG: Login 2FA OTP email sent to {user.email}")
                    except Exception as e:
                        logger.error(f"Failed to send login 2FA OTP to {user.email}")
                        logger.error(traceback.format_exc())
                        print(f"Error sending 2FA email: {e}")
                        return Response(
                            {"error": "Failed to send verification code"},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        )
                    return Response({
                        "message": "Two-factor authentication required. OTP sent.",
                        "user": UserSerializer(user).data,
                        "dev_otp": otp_code,
                        "requires_2fa": True,
                        "requires_verification": False,
                    }, status=status.HTTP_200_OK)
                else:
                    print(f"DEBUG: 2FA not enabled, returning tokens directly")
                    refresh = RefreshToken.for_user(user)
                    return Response({
                        "message": "Login successful",
                        "token": str(refresh.access_token),
                        "refresh": str(refresh),
                        "access_token": str(refresh.access_token),
                        "refresh_token": str(refresh),
                        "user": UserSerializer(user).data,
                        "requires_verification": False,
                        "requires_2fa": False,
                    }, status=status.HTTP_200_OK)
            return Response({"error": "Invalid email or password"}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refreshToken")
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Successfully logged out"}, status=status.HTTP_200_OK)
        except Exception:
            return Response({"error": "Invalid token"}, status=status.HTTP_401_UNAUTHORIZED)

class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print(f"DEBUG: VerifyOTPView hit with data: {request.data}")
        code = request.data.get('otp')
        if not code:
            return Response({"error": "OTP is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Get the latest unused OTP for this code
            otp_obj = OTP.objects.filter(code=code, is_used=False).order_by('-created_at').first()
            
            if not otp_obj:
                return Response({"error": "Invalid verification code"}, status=status.HTTP_400_BAD_REQUEST)
            
            if otp_obj.is_expired():
                return Response({"error": "Code has expired"}, status=status.HTTP_400_BAD_REQUEST)

            # Mark as used and verify user
            otp_obj.is_used = True
            otp_obj.save()
            
            user = otp_obj.user
            user.isEmailVerified = True
            user.save()

            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "Email verified successfully",
                "token": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class VerifyEmailView(VerifyOTPView):
    # Keep for backward compatibility with existing frontend calls if any
    pass

class ResendOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print(f"DEBUG: ResendOTPView hit with data: {request.data}")
        email = request.data.get('email')
        if not email:
            return Response({"error": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email=email)

            if user.isEmailVerified:
                print(f"DEBUG: ResendOTP skipped — user already verified: {email}")
                return Response(
                    {"error": "Email is already verified"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            
            # Generate new 6-digit OTP
            otp_code = "".join([str(random.randint(0, 9)) for _ in range(6)])
            OTP.objects.create(
                user=user,
                code=otp_code,
                purpose=OTP.PURPOSE_EMAIL_VERIFY,
            )
            
            # Send OTP email
            try:
                subject = "Your verification code"
                html_content = render_to_string('emails/otp_verification.html', {
                    'otp_code': otp_code,
                    'user_name': user.name,
                })
                text_content = f"Your verification code is: {otp_code}. Expires in 10 minutes."
                
                msg = EmailMultiAlternatives(subject, text_content, None, [user.email])
                msg.attach_alternative(html_content, "text/html")
                msg.send()
                print(f"DEBUG: Resend OTP email sent to {user.email}")
            except Exception as e:
                logger.error(f"Failed to send resend OTP email to {user.email}")
                logger.error(traceback.format_exc())
                print(f"Error sending email: {e}")
            
            return Response({
                "message": "OTP resent successfully",
                "dev_otp": otp_code # For development
            }, status=status.HTTP_200_OK)

        except User.DoesNotExist:
            return Response({"error": "User with this email does not exist"}, status=status.HTTP_404_NOT_FOUND)

def _send_password_reset_email(user, otp_code):
    subject = "Reset your password"
    html_content = render_to_string('emails/password_reset.html', {
        'otp_code': otp_code,
        'user_name': user.name,
    })
    text_content = (
        f"Your password reset code is: {otp_code}. "
        "This code expires in 10 minutes."
    )
    msg = EmailMultiAlternatives(subject, text_content, None, [user.email])
    msg.attach_alternative(html_content, "text/html")
    msg.send()


class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print(f"DEBUG: ForgotPasswordView hit with data: {request.data}")
        serializer = ForgotPasswordSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = User.objects.get(email=email)
                otp_code = "".join([str(random.randint(0, 9)) for _ in range(6)])

                OTP.objects.filter(
                    user=user,
                    purpose=OTP.PURPOSE_PASSWORD_RESET,
                    is_used=False,
                ).update(is_used=True)

                OTP.objects.create(
                    user=user,
                    code=otp_code,
                    purpose=OTP.PURPOSE_PASSWORD_RESET,
                )

                try:
                    _send_password_reset_email(user, otp_code)
                    print(f"DEBUG: Password reset OTP email sent to {user.email}")
                except Exception as e:
                    logger.error(f"Failed to send password reset email to {user.email}")
                    logger.error(traceback.format_exc())
                    print(f"Error sending email: {e}")

                return Response({
                    "message": "Password reset code sent to your email",
                    "dev_otp": otp_code,
                }, status=status.HTTP_200_OK)

            except User.DoesNotExist:
                return Response(
                    {"error": "User with this email does not exist"},
                    status=status.HTTP_404_NOT_FOUND,
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VerifyResetOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print(f"DEBUG: VerifyResetOTPView hit with data: {request.data}")
        serializer = VerifyResetOTPSerializer(data=request.data)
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

        otp_obj = OTP.objects.filter(
            user=user,
            code=otp_code,
            purpose=OTP.PURPOSE_PASSWORD_RESET,
        ).order_by('-created_at').first()

        if not otp_obj:
            return Response(
                {"error": "Invalid verification code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if otp_obj.is_used:
            return Response(
                {"error": "This code has already been used"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if otp_obj.is_expired():
            return Response(
                {"error": "This code has expired"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        otp_obj.is_used = True
        otp_obj.save()

        reset_token = secrets.token_urlsafe(32)
        user.reset_token = reset_token
        user.reset_expiry = timezone.now() + timedelta(minutes=15)
        user.save()

        return Response({
            "message": "OTP verified successfully",
            "reset_token": reset_token,
            "resetToken": reset_token,
        }, status=status.HTTP_200_OK)


verify_reset_otp_view = VerifyResetOTPView.as_view()


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print(f"DEBUG: ResetPasswordView hit with data: {request.data}")
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            reset_token = serializer.validated_data['resetToken']
            new_password = serializer.validated_data['newPassword']
            try:
                user = User.objects.get(
                    reset_token=reset_token,
                    reset_expiry__gt=timezone.now(),
                )
                user.set_password(new_password)
                user.reset_token = None
                user.reset_expiry = None
                user.save()
                return Response(
                    {"message": "Password reset successfully"},
                    status=status.HTTP_200_OK,
                )
            except User.DoesNotExist:
                return Response(
                    {"error": "Invalid or expired reset token"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from rest_framework_simplejwt.views import TokenRefreshView

class RefreshTokenView(TokenRefreshView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            # Match API documentation: { "token": "new-jwt-token" }
            return Response({
                "token": response.data.get("access")
            }, status=status.HTTP_200_OK)
        return response
