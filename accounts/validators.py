from wtforms.validators import ValidationError
import re

def validate_password(form, field):
    password = field.data

    # Check length
    if not (8 <= len(password) <= 15):
        raise ValidationError('Password must be between 8 and 15 characters.')

    # Check for at least one uppercase letter
    if not any(char.isupper() for char in password):
        raise ValidationError('Password must contain at least one uppercase letter.')

    # Check for at least one lowercase letter
    if not any(char.islower() for char in password):
        raise ValidationError('Password must contain at least one lowercase letter.')

    # Check for at least one digit
    if not any(char.isdigit() for char in password):
        raise ValidationError('Password must contain at least one digit.')

    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValidationError('Password must contain at least one special character.')

def validate_email(form, field):
    email = field.data
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, email):
        raise ValidationError('Invalid email address format.')

def validate_name(form, field):
    name = field.data
    if not re.match(r'^[a-zA-Z-]+$', name):
        raise ValidationError('Name can only contain letters and hyphens.')

def validate_phone(form, field):
    phone = field.data
    phone_regex = r'^(02\d-\d{8}|011\d-\d{7}|01\d1-\d{7}|01\d{3}-\d{5,6})$'
    if not re.match(phone_regex, phone):
        raise ValidationError('Invalid UK landline phone number format.')