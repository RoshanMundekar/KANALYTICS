from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages
from accounts.models import OTPVerification
from accounts.utils import generate_otp, send_otp_email
from django.contrib.auth.hashers import make_password, check_password

User = get_user_model()

class HomeView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return redirect('login')

class RegisterView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return render(request, 'accounts/register.html')
        
    def post(self, request):
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('register')
            
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_verified=False
        )
        
        otp = generate_otp()
        OTPVerification.objects.create(
            user=user,
            otp_hash=make_password(otp)
        )
        send_otp_email(user, otp)
        
        # Store email in session for verify otp page
        request.session['verify_email'] = email
        messages.success(request, 'Registration successful. Check your email for OTP.')
        return redirect('verify_otp')

class VerifyOTPView(View):
    def get(self, request):
        email = request.session.get('verify_email')
        if not email:
            messages.error(request, 'Please register or login first.')
            return redirect('login')
        return render(request, 'accounts/verify_otp.html', {'email': email})
        
    def post(self, request):
        email = request.session.get('verify_email') or request.POST.get('email')
        otp = request.POST.get('otp')
        
        if not email:
            messages.error(request, 'Session expired. Please try again.')
            return redirect('login')
            
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
            return redirect('login')
            
        otp_record = OTPVerification.objects.filter(
            user=user, 
            is_used=False
        ).order_by('-created_at').first()
        
        if not otp_record or otp_record.is_expired:
            messages.error(request, 'OTP expired or invalid.')
            return redirect('verify_otp')
            
        if check_password(otp, otp_record.otp_hash):
            otp_record.is_used = True
            otp_record.save()
            
            user.is_verified = True
            user.save()
            
            # Auto login after verify
            login(request, user)
            
            if 'verify_email' in request.session:
                del request.session['verify_email']
                
            messages.success(request, 'Email verified successfully.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid OTP.')
            return redirect('verify_otp')

class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return render(request, 'accounts/login.html')
        
    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None
            
        if user is not None:
            if not user.is_verified:
                request.session['verify_email'] = email
                
                # Resend OTP
                otp = generate_otp()
                OTPVerification.objects.create(
                    user=user,
                    otp_hash=make_password(otp)
                )
                send_otp_email(user, otp)
                
                messages.warning(request, 'Please verify your email. A new OTP has been sent.')
                return redirect('verify_otp')
                
            login(request, user)
            messages.success(request, 'Logged in successfully.')
            return redirect('dashboard')
        else:
            # Note: the user_login_failed signal will be sent automatically by django.contrib.auth
            messages.error(request, 'Invalid email or password.')
            return redirect('login')

class LogoutView(View):
    def get(self, request):
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('login')
        
    def post(self, request):
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('login')

class DashboardView(LoginRequiredMixin, View):
    login_url = '/login/'
    
    def get(self, request):
        return render(request, 'accounts/dashboard.html', {'user': request.user})
