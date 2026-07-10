from flask_mail import Message
from app import mail

def send_donation_confirmation(email, name, amount):
    """Send donation confirmation email"""
    try:
        msg = Message(
            subject='Thank You for Your Donation!',
            recipients=[email],
            body=f"""
Dear {name},

Thank you for your generous donation of ${amount} to Helping Hands Orphanage.

Your support helps us provide love, care, and education to orphaned children.

With gratitude,
Helping Hands Orphanage Team
"""
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

def send_volunteer_confirmation(email, name, role):
    """Send volunteer application confirmation email"""
    try:
        msg = Message(
            subject='Volunteer Application Received',
            recipients=[email],
            body=f"""
Dear {name},

Thank you for applying to become a {role} at Helping Hands Orphanage.

We have received your application and will review it shortly. We will contact you within 5-7 business days.

Thank you for your interest in helping our children!

Best regards,
Helping Hands Orphanage Team
"""
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

def send_admin_notification(subject, message):
    """Send notification to admin"""
    try:
        msg = Message(
            subject=subject,
            recipients=['admin@helpinghands.org'],
            body=message
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False