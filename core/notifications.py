"""
Notification utility for sending SMS and Email notifications.
Supports multiple providers - currently uses logging for development.
"""

import logging
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending appointment notifications via SMS and Email."""
    
    def __init__(self):
        self.sms_provider = getattr(settings, 'SMS_PROVIDER', 'log')  # 'log', 'twilio', 'africastalking'
        self.email_provider = getattr(settings, 'EMAIL_PROVIDER', 'log')  # 'log', 'smtp'
        self.email_from = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@medifind.com')
    
    def send_appointment_confirmation(self, appointment):
        """Send confirmation when appointment is booked."""
        user = appointment.user
        doctor = appointment.doctor
        
        # Build message
        message = f"""Medifind Appointment Confirmation
        
Hello {user.get_full_name() or user.username},

Your appointment has been booked successfully!

Doctor: Dr. {doctor.first_name} {doctor.last_name}
Specialty: {doctor.get_specialty_display()}
Date: {appointment.appointment_date}
Time: {appointment.appointment_time}
Location: {doctor.hospital}, {doctor.get_location_display()}

Status: Pending Confirmation

We will notify you once the doctor confirms your appointment.

Thank you for using Medifind!
"""
        
        # Send SMS
        self.send_sms(user.profile.phone, message)
        
        # Send Email
        self.send_email(
            to=user.email,
            subject='Medifind - Appointment Confirmation',
            message=message
        )
        
        # Also notify the doctor
        self._notify_doctor_of_new_appointment(appointment)
        
        logger.info(f"Confirmation sent for appointment {appointment.id}")
    
    def _notify_doctor_of_new_appointment(self, appointment):
        """Notify doctor when a new appointment is booked."""
        doctor = appointment.doctor
        user = appointment.user
        
        if not doctor.email:
            logger.warning("Doctor has no email address")
            return
        
        message = f"""Medifind - New Appointment Request
        
Hello Dr. {doctor.first_name} {doctor.last_name},

You have a new appointment request!

Patient: {user.get_full_name() or user.username}
Date: {appointment.appointment_date}
Time: {appointment.appointment_time}
Patient Name: {appointment.patient_name or 'Not specified'}
Notes: {appointment.notes or 'None'}

Please log in to your dashboard to accept or decline this appointment.

Medifind Team
"""
        
        self.send_email(
            to=doctor.email,
            subject='Medifind - New Appointment Request',
            message=message
        )
        
        logger.info(f"Doctor notification sent for appointment {appointment.id}")
    
    def send_appointment_accepted(self, appointment):
        """Send notification when doctor accepts an appointment."""
        user = appointment.user
        doctor = appointment.doctor
        
        message = f"""Medifind - Appointment Confirmed! ✅
        
Hello {user.get_full_name() or user.username},

Great news! Your appointment has been CONFIRMED.

Doctor: Dr. {doctor.first_name} {doctor.last_name}
Specialty: {doctor.get_specialty_display()}
Date: {appointment.appointment_date}
Time: {appointment.appointment_time}
Location: {doctor.hospital}, {doctor.get_location_display()}

Please arrive 15 minutes early for check-in.

See you then!
"""
        
        self.send_sms(user.profile.phone, message)
        self.send_email(
            to=user.email,
            subject='Medifind - Appointment Confirmed!',
            message=message
        )
        
        logger.info(f"Acceptance notification sent for appointment {appointment.id}")
    
    def send_appointment_declined(self, appointment):
        """Send notification when doctor declines an appointment."""
        user = appointment.user
        doctor = appointment.doctor
        
        message = f"""Medifind - Appointment Update
        
Hello {user.get_full_name() or user.username},

Unfortunately, your appointment with Dr. {doctor.first_name} {doctor.last_name} on {appointment.appointment_date} has been declined.

Please book another appointment with a different doctor or try again on a different date.

Search doctors: https://medifind.com/doctors/

Sorry for any inconvenience.
"""
        
        self.send_sms(user.profile.phone, message)
        self.send_email(
            to=user.email,
            subject='Medifind - Appointment Declined',
            message=message
        )
        
        logger.info(f"Decline notification sent for appointment {appointment.id}")
    
    def send_appointment_cancelled(self, appointment, cancelled_by='Doctor'):
        """Send notification when an appointment is cancelled."""
        user = appointment.user
        doctor = appointment.doctor
        
        message = f"""Medifind - Appointment Cancelled
        
Hello {user.get_full_name() or user.username},

Your appointment with Dr. {doctor.first_name} {doctor.last_name} on {appointment.appointment_date} has been cancelled by {cancelled_by}.

Please book a new appointment if needed.

Search doctors: https://medifind.com/doctors/
"""
        
        self.send_sms(user.profile.phone, message)
        self.send_email(
            to=user.email,
            subject='Medifind - Appointment Cancelled',
            message=message
        )
        
        # Also notify the doctor
        self._notify_doctor_of_cancellation(appointment, cancelled_by)
        
        logger.info(f"Cancellation notification sent for appointment {appointment.id}")
    
    def _notify_doctor_of_cancellation(self, appointment, cancelled_by):
        """Notify doctor when an appointment is cancelled."""
        doctor = appointment.doctor
        user = appointment.user
        
        if not doctor.email:
            logger.warning("Doctor has no email address")
            return
        
        message = f"""Medifind - Appointment Cancelled
        
Hello Dr. {doctor.first_name} {doctor.last_name},

An appointment has been cancelled.

Patient: {user.get_full_name() or user.username}
Date: {appointment.appointment_date}
Time: {appointment.appointment_time}
Cancelled by: {cancelled_by}

This slot is now available for other patients.

Medifind Team
"""
        
        self.send_email(
            to=doctor.email,
            subject='Medifind - Appointment Cancelled',
            message=message
        )
        
        logger.info(f"Doctor cancellation notification sent for appointment {appointment.id}")
    
    def send_sms(self, phone_number, message):
        """Send SMS via configured provider."""
        if not phone_number:
            logger.warning("No phone number provided for SMS")
            return
        
        if self.sms_provider == 'log':
            # Development: just log the SMS
            logger.info(f"📱 SMS to {phone_number}: {message[:100]}...")
        
        elif self.sms_provider == 'twilio':
            self._send_twilio_sms(phone_number, message)
        
        elif self.sms_provider == 'africastalking':
            self._send_africas_talking_sms(phone_number, message)
        
        else:
            logger.warning(f"Unknown SMS provider: {self.sms_provider}")
    
    def _send_twilio_sms(self, phone_number, message):
        """Send SMS via Twilio."""
        try:
            from twilio.rest import Client
            client = Client(
                settings.TWILIO_ACCOUNT_SID,
                settings.TWILIO_AUTH_TOKEN
            )
            client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone_number
            )
            logger.info(f"SMS sent via Twilio to {phone_number}")
        except Exception as e:
            logger.error(f"Twilio SMS failed: {e}")
    
    def _send_africas_talking_sms(self, phone_number, message):
        """Send SMS via Africa's Talking."""
        try:
            import requests
            url = "https://api.africastalking.com/version1/messaging"
            headers = {
                'ApiKey': settings.AFRICAS_TALKING_API_KEY,
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            data = {
                'username': settings.AFRICAS_TALKING_USERNAME,
                'to': phone_number,
                'message': message
            }
            response = requests.post(url, headers=headers, data=data)
            logger.info(f"SMS sent via Africa's Talking to {phone_number}")
        except Exception as e:
            logger.error(f"Africa's Talking SMS failed: {e}")
    
    def send_email(self, to, subject, message):
        """Send email notification."""
        if not to:
            logger.warning("No email address provided")
            return
        
        if self.email_provider == 'log':
            # Development: just log the email
            logger.info(f"📧 Email to {to}: {subject}")
            logger.info(f"   {message[:200]}...")
            return
        
        # Real email sending using Django's email backend
        try:
            from django.core.mail import EmailMultiAlternatives
            from django.template.loader import render_to_string
            
            # Create HTML version of the message
            html_message = f"""
            <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(135deg, #3b82f6, #0ea5e9); padding: 20px; text-align: center;">
                    <h1 style="color: white; margin: 0;">MEDIFIND</h1>
                </div>
                <div style="padding: 20px; background: #f8fafc; border: 1px solid #e2e8f0;">
                    {message.replace('\n', '<br>')}
                </div>
                <div style="padding: 15px; text-align: center; color: #64748b; font-size: 12px;">
                    <p>This is an automated message from MEDIFIND.</p>
                </div>
            </body>
            </html>
            """
            
            email = EmailMultiAlternatives(
                subject=subject,
                body=message,
                from_email=self.email_from,
                to=[to],
            )
            email.attach_alternative(html_message, 'text/html')
            email.send(fail_silently=False)
            logger.info(f"Email sent to {to}")
        except Exception as e:
            logger.error(f"Email failed: {e}")


# Singleton instance
notification_service = NotificationService()


def send_appointment_notification(appointment, notification_type, cancelled_by=None):
    """
    Convenience function to send appointment notifications.
    
    Args:
        appointment: The Appointment object
        notification_type: One of 'confirmation', 'accepted', 'declined', 'cancelled'
        cancelled_by: Optional - who cancelled the appointment (for 'cancelled' type)
    """
    handlers = {
        'confirmation': notification_service.send_appointment_confirmation,
        'accepted': notification_service.send_appointment_accepted,
        'declined': notification_service.send_appointment_declined,
        'cancelled': notification_service.send_appointment_cancelled,
    }
    
    handler = handlers.get(notification_type)
    if handler:
        if notification_type == 'cancelled':
            handler(appointment, cancelled_by=cancelled_by or 'Doctor')
        else:
            handler(appointment)
    else:
        logger.warning(f"Unknown notification type: {notification_type}")