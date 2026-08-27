from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, LoginView, ProfileView, ChangePasswordView,
    ForgotPasswordView, ResetPasswordView, OTPRequestView, OTPVerifyView,
)

urlpatterns = [
    # staff (email + password)
    path("register/", RegisterView.as_view()),
    path("login/", LoginView.as_view()),
    path("refresh/", TokenRefreshView.as_view()),
    path("profile/", ProfileView.as_view()),
    path("change-password/", ChangePasswordView.as_view()),
    path("forgot-password/", ForgotPasswordView.as_view()),
    path("reset-password/", ResetPasswordView.as_view()),
    # customer (phone + OTP)
    path("otp/request/", OTPRequestView.as_view()),
    path("otp/verify/", OTPVerifyView.as_view()),
]
