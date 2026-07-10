import re

def validate_phone(phone):
    """Validate Pakistani phone number (11 digits)"""
    if not phone:
        return False, "Phone number is required"
    if not re.match(r'^[0-9]{11}$', phone):
        return False, "Phone number must be exactly 11 digits (e.g., 03001234567)"
    return True, ""

def validate_cnic(cnic):
    """Validate CNIC (13 digits)"""
    if not cnic:
        return False, "CNIC is required"
    if not re.match(r'^[0-9]{13}$', cnic):
        return False, "CNIC must be exactly 13 digits"
    return True, ""

def validate_email(email):
    """Validate email format"""
    if not email:
        return False, "Email is required"
    if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
        return False, "Please enter a valid email address"
    return True, ""

def validate_name(name, field_name="Name"):
    """Validate name (letters and spaces only)"""
    if not name:
        return False, f"{field_name} is required"
    if not re.match(r'^[A-Za-z\s]{2,100}$', name):
        return False, f"{field_name} must contain only letters and spaces"
    return True, ""

def validate_amount(amount):
    """Validate donation amount"""
    try:
        amount = float(amount)
        if amount < 100:
            return False, "Minimum donation amount is ₨ 100"
        return True, ""
    except:
        return False, "Please enter a valid amount"

def validate_student_form(data):
    """Validate all student form fields"""
    errors = {}
    
    # Required fields
    required_fields = ['full_name', 'gender']
    for field in required_fields:
        if not data.get(field):
            errors[field] = f"{field.replace('_', ' ').title()} is required"
    
    # Phone validations
    phone_fields = ['guardian_contact', 'referrer_contact']
    for field in phone_fields:
        if data.get(field):
            is_valid, msg = validate_phone(data[field])
            if not is_valid:
                errors[field] = msg
    
    # CNIC validations
    cnic_fields = ['father_cnic', 'mother_cnic', 'guardian_cnic', 'reference_cnic']
    for field in cnic_fields:
        if data.get(field):
            is_valid, msg = validate_cnic(data[field])
            if not is_valid:
                errors[field] = msg
    
    return errors