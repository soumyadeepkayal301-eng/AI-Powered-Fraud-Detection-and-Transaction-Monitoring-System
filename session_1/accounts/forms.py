# Login and signup forms, with some validation built in
from django import forms
from django.contrib.auth.models import User
from .validators import validate_password_policy


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean_password(self):
        # Make sure the login password passes our policy checks
        # Reuse the shared validator so login and signup stay consistent
        password = self.cleaned_data.get('password')
        errors = validate_password_policy(password)
        if errors:
            raise forms.ValidationError(errors)
        return password


class SignUpForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')

    def clean_password(self):
        # Run the same policy checks on the password they pick for signup
        # Same shared validator as login, so both forms enforce the same rules
        password = self.cleaned_data.get('password')
        errors = validate_password_policy(password)
        if errors:
            raise forms.ValidationError(errors)
        return password

    def clean(self):
        # Check that the password and its confirmation actually match up
        # A classic signup mistake, so we catch it here before creating the user
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

    def clean_username(self):
        # Turn away usernames that are already taken by someone else
        # Usernames must be unique, so reject duplicates before they hit the DB
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already taken.")
        return username

    def clean_email(self):
        # Only let an email through if no account has claimed it yet
        # One email per account, so block anything already registered
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered.")
        return email