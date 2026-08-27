from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import (
    RegisterSerializer, UserSerializer, EmailTokenObtainSerializer,
    ChangePasswordSerializer, ForgotPasswordSerializer, ResetPasswordSerializer,
)

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        s = RegisterSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = s.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = EmailTokenObtainSerializer


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        return Response(UserSerializer(request.user).data)
    def patch(self, request):
        s = UserSerializer(request.user, data=request.data, partial=True)
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        s = ChangePasswordSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        if not request.user.check_password(s.validated_data["old_password"]):
            return Response({"old_password": "Incorrect."}, status=400)
        request.user.set_password(s.validated_data["new_password"])
        request.user.save()
        return Response({"detail": "Password changed."})


class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        s = ForgotPasswordSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            user = User.objects.get(email=s.validated_data["email"])
        except User.DoesNotExist:
            # do not leak which emails exist
            return Response({"detail": "If the email exists, a reset link was sent."})
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        # In production this goes by email; for dev we return it directly.
        return Response({"detail": "Reset link generated.", "uid": uid, "token": token})


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        s = ResetPasswordSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            uid = force_str(urlsafe_base64_decode(s.validated_data["uid"]))
            user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError):
            return Response({"detail": "Invalid link."}, status=400)
        if not default_token_generator.check_token(user, s.validated_data["token"]):
            return Response({"detail": "Invalid or expired token."}, status=400)
        user.set_password(s.validated_data["new_password"])
        user.save()
        return Response({"detail": "Password reset successful."})


# ---------------------------------------------------------------------------
# Phone + OTP authentication (customers)
# ---------------------------------------------------------------------------
import os
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from .models import PhoneOTP
from .serializers import OTPRequestSerializer, OTPVerifySerializer
from .sms import send_otp_sms


def _tokens_for(user):
    refresh = RefreshToken.for_user(user)
    refresh["role"] = user.role
    if user.phone:
        refresh["phone"] = user.phone
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


class OTPRequestView(APIView):
    """Step 1: customer submits phone -> we generate + send an OTP."""
    permission_classes = [AllowAny]

    def post(self, request):
        s = OTPRequestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        phone = s.validated_data["phone"]
        otp = PhoneOTP.issue(phone)
        try:
            send_otp_sms(phone, otp.code)
        except Exception as e:  # provider failure shouldn't 500 the client
            return Response({"detail": f"Could not send OTP: {e}"}, status=502)

        payload = {"detail": "OTP sent.", "phone": phone, "expires_in": 300}
        # In console/dev mode, surface the code so it can be tested without SMS.
        if os.environ.get("OTP_PROVIDER", "console").lower() == "console" and settings.DEBUG:
            payload["debug_code"] = otp.code
        return Response(payload, status=status.HTTP_200_OK)


class OTPVerifyView(APIView):
    """Step 2: customer submits phone + code (+ optional table) -> logged in."""
    permission_classes = [AllowAny]
    MAX_ATTEMPTS = 5

    def post(self, request):
        s = OTPVerifySerializer(data=request.data)
        s.is_valid(raise_exception=True)
        phone = s.validated_data["phone"]
        code = s.validated_data["code"]

        otp = PhoneOTP.objects.filter(phone=phone, is_verified=False).order_by("-created_at").first()
        if not otp:
            return Response({"detail": "Request a new OTP."}, status=400)
        if otp.is_expired:
            return Response({"detail": "OTP expired. Request a new one."}, status=400)
        if otp.attempts >= self.MAX_ATTEMPTS:
            return Response({"detail": "Too many attempts. Request a new OTP."}, status=429)
        if otp.code != code:
            otp.attempts += 1
            otp.save(update_fields=["attempts"])
            return Response({"detail": "Incorrect code."}, status=400)

        otp.is_verified = True
        otp.save(update_fields=["is_verified"])

        # get or create the customer
        name = s.validated_data.get("name", "").strip()
        extra = {"first_name": name} if name else {}
        user, created = User.objects.get_or_create_customer(phone, **extra)
        if name and not created and not user.first_name:
            user.first_name = name
            user.save(update_fields=["first_name"])

        # bind to table (register customer with table)
        table_number = s.validated_data.get("table")
        table_info = None
        if table_number:
            from apps.tables.models import Table, DiningSession
            table = Table.objects.filter(number=table_number).first()
            if table:
                DiningSession.open_for(user, table)
                table_info = {"number": table.number}

        return Response({
            **_tokens_for(user),
            "user": UserSerializer(user).data,
            "table": table_info,
            "new_user": created,
        }, status=status.HTTP_200_OK)
