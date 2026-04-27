from django.db import models
from django.contrib.auth.models import User


SPECIALTY_CHOICES = [
    ('pediatrics', 'Pediatrics'),
    ('cardiology', 'Cardiology'),
    ('neurology', 'Neurology'),
    ('oncology', 'Oncology'),
    ('orthopedics', 'Orthopedics'),
    ('dermatology', 'Dermatology'),
    ('psychiatry', 'Psychiatry'),
    ('endocrinology', 'Endocrinology'),
    ('gastroenterology', 'Gastroenterology'),
    ('pulmonology', 'Pulmonology'),
    ('nephrology', 'Nephrology'),
    ('rheumatology', 'Rheumatology'),
    ('hematology', 'Hematology'),
    ('infectious_disease', 'Infectious Disease'),
    ('neonatology', 'Neonatology'),
    ('developmental_pediatrics', 'Developmental Pediatrics'),
    ('pediatric_surgery', 'Pediatric Surgery'),
    ('general', 'General Practice'),
]

COUNTY_CHOICES = [
    ('nairobi', 'Nairobi'),
    ('mombasa', 'Mombasa'),
    ('kisumu', 'Kisumu'),
    ('nakuru', 'Nakuru'),
    ('eldoret', 'Eldoret'),
    ('thika', 'Thika'),
    ('nyeri', 'Nyeri'),
    ('machakos', 'Machakos'),
    ('meru', 'Meru'),
    ('kisii', 'Kisii'),
]


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile', null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=100, choices=SPECIALTY_CHOICES)
    hospital = models.CharField(max_length=200)
    location = models.CharField(max_length=100, choices=COUNTY_CHOICES)
    address = models.CharField(max_length=300, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=2500)
    is_verified = models.BooleanField(default=False)
    accepts_insurance = models.BooleanField(default=True)
    available_monday = models.BooleanField(default=True)
    available_tuesday = models.BooleanField(default=True)
    available_wednesday = models.BooleanField(default=True)
    available_thursday = models.BooleanField(default=True)
    available_friday = models.BooleanField(default=True)
    available_saturday = models.BooleanField(default=False)
    available_sunday = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.5)
    review_count = models.PositiveIntegerField(default=0)
    avatar_color = models.CharField(max_length=20, default='blue')
    # Education & Credentials
    university = models.CharField(max_length=200, blank=True, help_text="University/Medical school attended")
    graduation_year = models.PositiveIntegerField(null=True, blank=True, help_text="Year of graduation")
    certifications = models.TextField(blank=True, help_text="List of certifications, separated by commas")
    license_number = models.CharField(max_length=100, blank=True, help_text="Medical license number")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.first_name} {self.last_name} — {self.get_specialty_display()}"

    def get_full_name(self):
        return f"Dr. {self.first_name} {self.last_name}"

    def get_initials(self):
        return f"{self.first_name[0]}{self.last_name[0]}"

    def get_available_days(self):
        days = []
        if self.available_monday: days.append('Mon')
        if self.available_tuesday: days.append('Tue')
        if self.available_wednesday: days.append('Wed')
        if self.available_thursday: days.append('Thu')
        if self.available_friday: days.append('Fri')
        if self.available_saturday: days.append('Sat')
        if self.available_sunday: days.append('Sun')
        return days

    class Meta:
        ordering = ['-is_verified', '-rating', 'last_name']


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    county = models.CharField(max_length=100, blank=True)
    child_name = models.CharField(max_length=100, blank=True, help_text="Primary child/patient name")
    child_dob = models.DateField(null=True, blank=True, help_text="Child's date of birth")

    def __str__(self):
        return f"Profile: {self.user.get_full_name() or self.user.username}"


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('declined', 'Declined'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    patient_name = models.CharField(max_length=100, blank=True)
    patient_age = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} → {self.doctor} on {self.appointment_date}"

    class Meta:
        ordering = ['-appointment_date', '-appointment_time']


class Review(models.Model):
    """Patient reviews for doctors"""
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)], help_text="Rating from 1-5 stars")
    comment = models.TextField(help_text="Patient's review comment")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Review by {self.user.username} for Dr. {self.doctor.last_name} - {self.rating}★"

    class Meta:
        ordering = ['-created_at']
        unique_together = ['doctor', 'user']  # One review per user per doctor
