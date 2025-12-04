from django.shortcuts import render, redirect
from django.contrib import messages, auth
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
import random

# --- REGISTER ---
def register(request):
    if request.method == 'POST':
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']

        if password != password2:
            messages.error(request, 'Passwords do not match')
            return redirect('register')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username taken')
            return redirect('register')
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email taken')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = first_name
        user.last_name = last_name
        user.save()
        messages.success(request, 'Registered! Please log in.')
        return redirect('login')
    else:
        return render(request, 'accounts/register.html')

# --- LOGIN WITH 2FA LOGIC ---
def login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        # 1. Check credentials (But DO NOT login yet)
        user = auth.authenticate(username=username, password=password)

        if user is not None:
            # 2. IF OWNER/STAFF -> ENFORCE 2FA
            if user.is_staff:
                # Generate Code
                otp = random.randint(100000, 999999)
                
                # Save in temporary session
                request.session['otp'] = otp
                request.session['temp_user_id'] = user.id

                # Send Email
                subject = 'PropHaven Security Code'
                message = f'Your Owner Login OTP is: {otp}'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [user.email]
                
                # Wrap in try/except so site doesn't crash if internet is bad
                try:
                    send_mail(subject, message, email_from, recipient_list)
                    messages.info(request, f'Security Code sent to {user.email}')
                    return redirect('otp_verify')
                except:
                    messages.error(request, 'Failed to send email. Check internet or settings.')
                    return redirect('login')

            # 3. IF REGULAR USER -> LOGIN IMMEDIATELY
            else:
                auth.login(request, user)
                messages.success(request, 'Welcome back!')
                return redirect('index')
        else:
            messages.error(request, 'Invalid credentials')
            return redirect('login')
    else:
        return render(request, 'accounts/login.html')

# --- OTP VERIFICATION ---
def otp_verify(request):
    if request.method == 'POST':
        entered_otp = request.POST['otp']
        generated_otp = request.session.get('otp')
        user_id = request.session.get('temp_user_id')

        if not user_id:
            messages.error(request, 'Session expired, please login again')
            return redirect('login')

        if int(entered_otp) == generated_otp:
            user = User.objects.get(id=user_id)
            auth.login(request, user)
            
            # Cleanup
            del request.session['otp']
            del request.session['temp_user_id']
            
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid OTP Code')
            return redirect('otp_verify')
    
    return render(request, 'accounts/otp.html')

# --- DASHBOARD ---
from contacts.models import Contact 

def dashboard(request):
    # SECURITY: If user is NOT staff, kick them to homepage
    if not request.user.is_staff:
        return redirect('index')

    # OWNER VIEW: Get ALL inquiries
    contacts = Contact.objects.order_by('-contact_date')

    context = {
        'contacts': contacts
    }
    return render(request, 'accounts/dashboard.html', context)

def logout(request):
    auth.logout(request)
    messages.success(request, 'Logged out')
    return redirect('index')