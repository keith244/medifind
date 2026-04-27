from django.contrib import admin
from django.utils.html import format_html
from .models import Doctor, Appointment, UserProfile


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'specialty', 'hospital', 'location', 'experience_years', 'is_verified', 'verification_badge', 'rating']
    list_filter = ['specialty', 'location', 'is_verified', 'accepts_insurance']
    search_fields = ['first_name', 'last_name', 'hospital', 'specialty']
    list_editable = ['is_verified']
    list_per_page = 25
    actions = ['approve_doctors', 'reject_doctors']
    
    fieldsets = (
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone', 'bio', 'avatar_color')}),
        ('Professional', {'fields': ('specialty', 'hospital', 'location', 'address', 'experience_years', 'consultation_fee')}),
        ('Status', {'fields': ('is_verified', 'accepts_insurance', 'rating', 'review_count')}),
        ('Availability', {'fields': (
            'available_monday', 'available_tuesday', 'available_wednesday',
            'available_thursday', 'available_friday', 'available_saturday', 'available_sunday'
        )}),
    )

    def verification_badge(self, obj):
        if obj.is_verified:
            return format_html('<span style="color: green;">✓ Verified</span>')
        return format_html('<span style="color: orange;">⏳ Pending</span>')
    verification_badge.short_description = 'Status'

    def approve_doctors(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} doctor(s) approved and verified.')
    approve_doctors.short_description = 'Mark selected doctors as verified'

    def reject_doctors(self, request, queryset):
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} doctor(s) marked as unverified.')
    reject_doctors.short_description = 'Mark selected doctors as unverified'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'doctor', 'appointment_date', 'appointment_time', 'status', 'patient_name', 'created_at']
    list_filter = ['status', 'appointment_date', 'doctor__specialty']
    search_fields = ['user__username', 'user__email', 'doctor__first_name', 'doctor__last_name', 'patient_name']
    list_editable = ['status']
    date_hierarchy = 'appointment_date'
    list_per_page = 30


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'county', 'child_name']
    search_fields = ['user__username', 'user__email', 'child_name']


admin.site.site_header = "MEDIFIND Administration"
admin.site.site_title = "MEDIFIND Admin"
admin.site.index_title = "Doctor & Appointment Management"
