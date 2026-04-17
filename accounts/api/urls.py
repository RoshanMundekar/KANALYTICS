from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from accounts.api import views

urlpatterns = [
    path('register/', views.RegisterAPIView.as_view(), name='api-register'),
    path('verify-otp/', views.VerifyOTPAPIView.as_view(), name='api-verify-otp'),
    path('login/', views.LoginAPIView.as_view(), name='api-login'),
    path('logout/', views.LogoutAPIView.as_view(), name='api-logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='api-token-refresh'),
    path('me/', views.ProfileAPIView.as_view(), name='api-me'),
]
