from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import OTPVerification
from accounts.utils import generate_otp, send_otp_email
from .serializers import RegisterSerializer, VerifyOTPSerializer, LoginSerializer, UserSerializer
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator

class RegisterAPIView(APIView):
    permission_classes = [AllowAny]
    
    @method_decorator(ratelimit(key='ip', rate='5/h', method='POST', block=True))
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate and save OTP
            otp = generate_otp()
            OTPVerification.objects.create(
                user=user,
                otp_hash=make_password(otp)
            )
            
            # Send email
            send_otp_email(user, otp)
            
            return Response(
                {"message": "User registered successfully. Please check your email for the OTP."},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class VerifyOTPAPIView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='10/h', method='POST', block=True))
    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            otp_record = serializer.validated_data['otp_record']
            
            # Mark OTP as used and user as verified
            otp_record.is_used = True
            otp_record.save()
            
            user.is_verified = True
            user.save()
            
            # Generate JWT Token Pair
            refresh = RefreshToken.for_user(user)
            
            return Response({
                "message": "Email verified successfully.",
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token)
                },
                "user": UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='5/m', method='POST', block=True))
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        # Using dispatch signal for failure is handled by django sessions, 
        # but for DRF we might need to trigger it manually if we want it in logs
        from django.contrib.auth.signals import user_login_failed
        user_login_failed.send(sender=__name__, credentials={'username': request.data.get('email')}, request=request)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response({"message": "Successfully logged out."}, status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response({"error": "Invalid token or already logged out."}, status=status.HTTP_400_BAD_REQUEST)

class ProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response(UserSerializer(request.user).data)
