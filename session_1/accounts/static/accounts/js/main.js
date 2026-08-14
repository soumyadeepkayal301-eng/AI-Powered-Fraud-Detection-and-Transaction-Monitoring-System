// Hold off until the page is ready before wiring up events
document.addEventListener('DOMContentLoaded', function () {
    // Grab the login form, and bail out if we're not on the login page
    var form = document.getElementById('loginForm');
    if (!form) return;

    // Listen for the submit so we can validate the password on the client
    form.addEventListener('submit', function (e) {
        var password = document.getElementById('password').value;
        var errors = [];

        // Password can't be shorter than 4 characters
        if (password.length < 4) {
            errors.push('Minimum 4 characters required.');
        }
        // And it can't run longer than 12 characters either
        if (password.length > 12) {
            errors.push('Maximum 12 characters allowed.');
        }
        // Make sure there's at least one uppercase letter
        if (!/[A-Z]/.test(password)) {
            errors.push('Need at least one uppercase letter.');
        }
        // And at least one special character
        if (!/[!@#$%^&*()_+\-=\[\]{};:'",.<>\/?`~]/.test(password)) {
            errors.push('Need at least one special character.');
        }

        // Show the validation errors, or clear them if everything's fine
        var errorDiv = document.getElementById('passwordErrors');
        if (errors.length > 0) {
            e.preventDefault(); // Stop the form from submitting when there are errors
            errorDiv.innerHTML = errors.join('<br>');
            errorDiv.style.display = 'block';
        } else {
            errorDiv.style.display = 'none';
        }
    });
});