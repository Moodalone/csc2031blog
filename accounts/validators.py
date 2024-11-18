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
