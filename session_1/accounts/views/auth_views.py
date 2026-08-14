# Handles login, signup, forgot-password, and logout
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from ..forms import LoginForm, SignUpForm


def login_view(request):
    # If they're already logged in, there's no point showing the login form
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm()
    status_message = None
    status_type = None

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                # Credentials check out — log them in and send them home
                login(request, user)
                status_message = "Login successful!"
                status_type = "success"
                return redirect('dashboard')
            else:
                status_message = "Invalid username or password."
                status_type = "error"
        else:
            # Gather up the per-field errors to show the user
            field_errors = []
            for field, errs in form.errors.items():
                if field != '__all__':
                    field_errors.extend(errs)
            status_message = " ".join(field_errors) if field_errors else "Invalid form data."
            status_type = "error"

    return render(request, 'accounts/login.html', {
        'form': form,
        'status_message': status_message,
        'status_type': status_type,
    })


def signup_view(request):
    # Already signed in? Skip the signup flow entirely
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = SignUpForm()
    status_message = None
    status_type = None

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            # Everything passed validation, so go ahead and create the account
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            User.objects.create_user(username=username, email=email, password=password)
            status_message = "Account created successfully! You can now log in."
            status_type = "success"
            return redirect('login')
        else:
            # Same drill as login — surface the individual field errors
            field_errors = []
            for field, errs in form.errors.items():
                if field != '__all__':
                    field_errors.extend(errs)
            status_message = " ".join(field_errors) if field_errors else "Invalid form data."
            status_type = "error"

    return render(request, 'accounts/signup.html', {
        'form': form,
        'status_message': status_message,
        'status_type': status_type,
    })


def forgot_password_view(request):
    # Placeholder for now — takes an email and shows a friendly note (nothing is actually sent)
    status_message = None
    status_type = None

    if request.method == 'POST':
        email = request.POST.get('email', '')
        if email:
            status_message = "If this email is registered, you will receive a password reset link."
            status_type = "success"
        else:
            status_message = "Please enter your email address."
            status_type = "error"

    return render(request, 'accounts/forgot_password.html', {
        'status_message': status_message,
        'status_type': status_type,
    })


def logout_view(request):
    # Log them out and land them right back on the login screen
    logout(request)
    return redirect('login')
