# Helpers that enforce our password policy
import re


def validate_password_policy(password):
    """Check the password against our policy.

    Goes through the rules we decided on — a minimum and maximum length,
    at least one uppercase letter, and at least one special character —
    and returns a list of the problems found. An empty list means the
    password is good to go.
    """
    errors = []
    if len(password) < 4:
        errors.append("Password must be at least 4 characters long.")
    if len(password) > 12:
        errors.append("Password must not exceed 12 characters.")
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter.")
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>/?`~]', password):
        errors.append("Password must contain at least one special character.")
    return errors