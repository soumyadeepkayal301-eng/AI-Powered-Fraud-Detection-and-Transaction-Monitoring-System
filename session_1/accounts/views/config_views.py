# Config page — lets the user toggle data pulling and the rule engine
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from ..models import ConfigSetting
from ..data_pull import run_data_pull
from ..rule_engine import run_rule_engine


@login_required
def config_view(request):
    # Serve the config page: flip data pulling and the rule engine toggles, or run either one right away
    # Read the current on/off state of each toggle from the database
    data_pulling_enabled = ConfigSetting.objects.filter(key='data_pulling').first()
    rule_engine_enabled = ConfigSetting.objects.filter(key='rule_engine').first()

    status_message = None
    status_type = None

    if request.method == 'POST':
        action = request.POST.get('action')

        # Flip the data pulling switch
        if action == 'toggle_data_pulling':
            enabled = request.POST.get('enabled') == 'true'
            setting, _ = ConfigSetting.objects.get_or_create(key='data_pulling')
            setting.value = enabled
            setting.save()
            data_pulling_enabled = setting

        # Flip the rule engine switch
        elif action == 'toggle_rule_engine':
            enabled = request.POST.get('enabled') == 'true'
            setting, _ = ConfigSetting.objects.get_or_create(key='rule_engine')
            setting.value = enabled
            setting.save()
            rule_engine_enabled = setting

        # Kick off an immediate pull from the CSV into the database
        elif action == 'pull_data':
            # Only pull if the toggle is on, and report what happened
            enabled_setting = ConfigSetting.objects.filter(key='data_pulling').first()
            if enabled_setting and enabled_setting.value:
                try:
                    count = run_data_pull()
                    status_message = f"Data pulled successfully! {count} records inserted into transaction_details table."
                    status_type = "success"
                except Exception as e:
                    status_message = f"Data pulling failed: {str(e)}"
                    status_type = "error"
            else:
                status_message = "Data pulling is disabled. Enable it first."
                status_type = "error"

        # Manually trigger a rule engine pass
        elif action == 'run_rule_engine':
            # Same guard here — the engine has to be switched on first
            enabled_setting = ConfigSetting.objects.filter(key='rule_engine').first()
            if enabled_setting and enabled_setting.value:
                try:
                    count = run_rule_engine()
                    status_message = f"Rule engine executed successfully! {count} alerts generated."
                    status_type = "success"
                    request.session['rule_engine_notification'] = status_message
                except Exception as e:
                    status_message = f"Rule engine failed: {str(e)}"
                    status_type = "error"
                    request.session['rule_engine_notification'] = status_message
            else:
                status_message = "Rule engine is disabled. Enable it first."
                status_type = "error"
                request.session['rule_engine_notification'] = status_message

    return render(request, 'accounts/config.html', {
        'page': 'config',
        'data_pulling_enabled': data_pulling_enabled.value if data_pulling_enabled else False,
        'rule_engine_enabled': rule_engine_enabled.value if rule_engine_enabled else False,
        'status_message': status_message,
        'status_type': status_type,
    })
