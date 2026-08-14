# Make every view available at the package level so URL routing stays simple
from .auth_views import login_view, signup_view, forgot_password_view, logout_view
from .dashboard_views import dashboard_view
from .report_views import report_view
from .config_views import config_view
from .rules_views import rules_view
