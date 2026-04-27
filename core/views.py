from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
import datetime

from .models import Doctor, Appointment, UserProfile, Review, SPECIALTY_CHOICES, COUNTY_CHOICES
from .notifications import send_appointment_notification


def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    featured_doctors = Doctor.objects.filter(is_verified=True)[:6]
    specialties = SPECIALTY_CHOICES[:8]
    total_doctors = Doctor.objects.count()
    total_verified = Doctor.objects.filter(is_verified=True).count()
    total_appointments = Appointment.objects.count()
    context = {
        'featured_doctors': featured_doctors,
        'specialties': specialties,
        'total_doctors': total_doctors,
        'total_verified': total_verified,
        'total_appointments': total_appointments,
    }
    return render(request, 'core/landing.html', context)


def doctor_list(request):
    doctors = Doctor.objects.all()
    query = request.GET.get('q', '')
    specialty = request.GET.get('specialty', '')
    location = request.GET.get('location', '')

    if query:
        doctors = doctors.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(hospital__icontains=query) |
            Q(specialty__icontains=query)
        )
    if specialty:
        doctors = doctors.filter(specialty=specialty)
    if location:
        doctors = doctors.filter(location=location)

    context = {
        'doctors': doctors,
        'query': query,
        'specialty': specialty,
        'location': location,
        'specialties': SPECIALTY_CHOICES,
        'counties': COUNTY_CHOICES,
        'count': doctors.count(),
    }
    return render(request, 'core/doctors.html', context)


def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    related = Doctor.objects.filter(specialty=doctor.specialty).exclude(pk=pk)[:3]
    reviews = doctor.reviews.all()[:10]  # Get latest 10 reviews
    
    # Check if current user has already reviewed this doctor
    user_review = None
    if request.user.is_authenticated:
        user_review = Review.objects.filter(doctor=doctor, user=request.user).first()
    
    context = {
        'doctor': doctor,
        'related': related,
        'reviews': reviews,
        'user_review': user_review,
    }
    return render(request, 'core/doctor_detail.html', context)


@login_required
def submit_review(request, pk):
    """Handle review submission for a doctor"""
    doctor = get_object_or_404(Doctor, pk=pk)
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()
        
        # Validation
        if not rating:
            messages.error(request, 'Please select a rating.')
            return redirect('doctor_detail', pk=pk)
        
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                messages.error(request, 'Rating must be between 1 and 5 stars.')
                return redirect('doctor_detail', pk=pk)
        except ValueError:
            messages.error(request, 'Invalid rating.')
            return redirect('doctor_detail', pk=pk)
        
        if not comment:
            messages.error(request, 'Please write a comment.')
            return redirect('doctor_detail', pk=pk)
        
        # Check if user has already reviewed this doctor
        existing_review = Review.objects.filter(doctor=doctor, user=request.user).first()
        
        if existing_review:
            # Update existing review
            existing_review.rating = rating
            existing_review.comment = comment
            existing_review.save()
            messages.success(request, 'Your review has been updated!')
        else:
            # Create new review
            Review.objects.create(
                doctor=doctor,
                user=request.user,
                rating=rating,
                comment=comment
            )
            messages.success(request, 'Thank you for your review!')
        
        # Update doctor's average rating
        update_doctor_rating(doctor)
        
        return redirect('doctor_detail', pk=pk)
    
    return redirect('doctor_detail', pk=pk)


def update_doctor_rating(doctor):
    """Update doctor's average rating based on all reviews"""
    reviews = doctor.reviews.all()
    if reviews.exists():
        avg_rating = sum(r.rating for r in reviews) / reviews.count()
        doctor.rating = round(avg_rating, 1)
        doctor.review_count = reviews.count()
        doctor.save()


@login_required
def book_appointment(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)

    if request.method == 'POST':
        date_str = request.POST.get('appointment_date')
        time_str = request.POST.get('appointment_time')
        notes = request.POST.get('notes', '')
        patient_name = request.POST.get('patient_name', '')
        patient_age = request.POST.get('patient_age', None)

        try:
            appointment_date = datetime.date.fromisoformat(date_str)
            appointment_time = datetime.time.fromisoformat(time_str)

            if appointment_date < datetime.date.today():
                messages.error(request, 'Please select a future date.')
            else:
                appointment = Appointment.objects.create(
                    user=request.user,
                    doctor=doctor,
                    appointment_date=appointment_date,
                    appointment_time=appointment_time,
                    notes=notes,
                    patient_name=patient_name,
                    patient_age=patient_age if patient_age else None,
                )
                # Send confirmation SMS/Email
                send_appointment_notification(appointment, 'confirmation')
                messages.success(request, f'Appointment booked with {doctor.get_full_name()}! We will confirm shortly.')
                return redirect('dashboard')
        except (ValueError, TypeError):
            messages.error(request, 'Invalid date or time. Please try again.')

    today = datetime.date.today()
    min_date = today.strftime('%Y-%m-%d')
    max_date = (today + datetime.timedelta(days=90)).strftime('%Y-%m-%d')

    context = {
        'doctor': doctor,
        'min_date': min_date,
        'max_date': max_date,
    }
    return render(request, 'core/book_appointment.html', context)


@login_required
def dashboard(request):
    today = datetime.date.today()
    upcoming = Appointment.objects.filter(
        user=request.user,
        appointment_date__gte=today,
        status__in=['pending', 'confirmed']
    ).select_related('doctor')

    past = Appointment.objects.filter(
        user=request.user,
        appointment_date__lt=today
    ).select_related('doctor')[:5]

    cancelled = Appointment.objects.filter(
        user=request.user,
        status='cancelled'
    ).select_related('doctor')[:3]
    
    declined = Appointment.objects.filter(
        user=request.user,
        status='declined'
    ).select_related('doctor')[:3]

    context = {
        'upcoming': upcoming,
        'past': past,
        'cancelled': cancelled,
        'declined': declined,
        'total_upcoming': upcoming.count(),
        'total_past': past.count(),
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, user=request.user)
    if appointment.status in ['pending', 'confirmed']:
        appointment.status = 'cancelled'
        appointment.save()
        # Send SMS/Email notification to doctor
        send_appointment_notification(appointment, 'cancelled', cancelled_by='Patient')
        messages.success(request, 'Appointment cancelled successfully.')
    return redirect('dashboard')


@login_required
def doctor_dashboard(request):
    # Check if user is a doctor
    try:
        doctor = request.user.doctor_profile
    except Doctor.DoesNotExist:
        messages.error(request, 'You are not registered as a doctor.')
        return redirect('dashboard')
    
    # Get appointments for this doctor
    pending = Appointment.objects.filter(
        doctor=doctor,
        status='pending',
        appointment_date__gte=datetime.date.today()
    ).select_related('user')
    
    confirmed = Appointment.objects.filter(
        doctor=doctor,
        status='confirmed',
        appointment_date__gte=datetime.date.today()
    ).select_related('user')
    
    past = Appointment.objects.filter(
        doctor=doctor,
        appointment_date__lt=datetime.date.today()
    ).select_related('user')[:5]
    
    declined = Appointment.objects.filter(
        doctor=doctor,
        status='declined'
    ).select_related('user')[:3]
    
    context = {
        'doctor': doctor,
        'pending': pending,
        'confirmed': confirmed,
        'past': past,
        'declined': declined,
        'total_pending': pending.count(),
        'total_confirmed': confirmed.count(),
    }
    return render(request, 'core/doctor_dashboard.html', context)


@login_required
def accept_appointment(request, pk):
    try:
        doctor = request.user.doctor_profile
    except Doctor.DoesNotExist:
        messages.error(request, 'You are not registered as a doctor.')
        return redirect('dashboard')
    
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    if appointment.status == 'pending':
        appointment.status = 'confirmed'
        appointment.save()
        # Send SMS/Email notification
        send_appointment_notification(appointment, 'accepted')
        messages.success(request, f'Appointment with {appointment.user.get_full_name() or appointment.user.username} confirmed!')
    return redirect('doctor_dashboard')


@login_required
def decline_appointment(request, pk):
    try:
        doctor = request.user.doctor_profile
    except Doctor.DoesNotExist:
        messages.error(request, 'You are not registered as a doctor.')
        return redirect('dashboard')
    
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    if appointment.status == 'pending':
        appointment.status = 'declined'
        appointment.save()
        # Send SMS/Email notification
        send_appointment_notification(appointment, 'declined')
        messages.success(request, f'Appointment with {appointment.user.get_full_name() or appointment.user.username} declined.')
    return redirect('doctor_dashboard')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip()
        phone = request.POST.get('phone', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
        elif len(password1) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name,
            )
            UserProfile.objects.create(user=user, phone=phone)
            login(request, user)
            messages.success(request, f'Welcome to MEDIFIND, {first_name}!')
            return redirect('dashboard')

    return render(request, 'core/register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'core/login.html')


def logout_view(request):
    logout(request)
    return redirect('landing')


@login_required
def profile_view(request):
    """View user profile and prompt for phone if missing."""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    # Check if phone is missing
    if not profile.phone:
        messages.warning(request, 'Please add your phone number to receive appointment notifications.')
        return redirect('edit_profile')
    
    context = {
        'profile': profile,
        'user': request.user,
    }
    return render(request, 'core/profile.html', context)


@login_required
def edit_profile(request):
    """Edit user profile - phone, county, child details."""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        county = request.POST.get('county', '').strip()
        child_name = request.POST.get('child_name', '').strip()
        child_dob = request.POST.get('child_dob', '').strip()
        
        profile.phone = phone
        profile.county = county
        profile.child_name = child_name
        
        if child_dob:
            try:
                profile.child_dob = datetime.date.fromisoformat(child_dob)
            except ValueError:
                pass
        
        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    context = {
        'profile': profile,
        'counties': COUNTY_CHOICES,
    }
    return render(request, 'core/edit_profile.html', context)


def doctor_register(request):
    if request.user.is_authenticated:
        # Check if already a doctor
        try:
            request.user.doctor_profile
            return redirect('doctor_dashboard')
        except Doctor.DoesNotExist:
            pass
    
    if request.method == 'POST':
        # User account details
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        
        # Doctor details
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        specialty = request.POST.get('specialty', '')
        hospital = request.POST.get('hospital', '').strip()
        location = request.POST.get('location', '')
        phone = request.POST.get('phone', '').strip()
        bio = request.POST.get('bio', '').strip()
        
        # Education & Credentials
        university = request.POST.get('university', '').strip()
        graduation_year = request.POST.get('graduation_year', '').strip()
        license_number = request.POST.get('license_number', '').strip()
        certifications = request.POST.get('certifications', '').strip()
        
        # Validation
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
        elif len(password1) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
        elif not first_name or not last_name or not specialty or not hospital or not location:
            messages.error(request, 'Please fill in all required doctor details.')
        else:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name,
            )
            
            # Parse graduation year
            grad_year = None
            if graduation_year:
                try:
                    grad_year = int(graduation_year)
                except ValueError:
                    pass
            
            # Create doctor profile linked to user
            Doctor.objects.create(
                user=user,
                first_name=first_name,
                last_name=last_name,
                specialty=specialty,
                hospital=hospital,
                location=location,
                phone=phone,
                email=email,
                bio=bio,
                university=university,
                graduation_year=grad_year,
                license_number=license_number,
                certifications=certifications,
                is_verified=False,  # Requires admin approval
            )
            
            # Auto-login the doctor
            login(request, user)
            messages.success(request, f'Welcome, Dr. {first_name}! Your account has been created. Please note that verification is pending.')
            return redirect('doctor_dashboard')
    
    context = {
        'specialties': SPECIALTY_CHOICES,
        'counties': COUNTY_CHOICES,
    }
    return render(request, 'core/doctor_register.html', context)
