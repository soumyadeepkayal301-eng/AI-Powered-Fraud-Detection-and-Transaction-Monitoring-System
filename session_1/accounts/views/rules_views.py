# Rules page — create, edit, and delete monitoring rules and their conditions
import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from ..models import Rule


@login_required
def rules_view(request):
    # Handle the rules page — list, load, create, update, and delete monitoring rules
    # A GET with ?id=<rule_id> returns that rule as JSON so the editor can prefill
    if request.method == 'GET' and request.GET.get('id'):
        try:
            rule = Rule.objects.get(id=request.GET['id'])
            return JsonResponse({
                'id': rule.id,
                'name': rule.name,
                'description': rule.description,
                'conditions': rule.conditions,
            })
        except Rule.DoesNotExist:
            return JsonResponse({'error': 'Rule not found.'}, status=404)

    # POST is where create, update, and delete all come through
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            action = data.get('action')

            # Remove the rule with the given ID
            if action == 'delete':
                rule_id = data.get('rule_id')
                if not rule_id:
                    return JsonResponse({'success': False, 'error': 'Rule ID required.'})
                Rule.objects.filter(id=rule_id).delete()
                return JsonResponse({'success': True})

            # Handle both saving a new rule and updating an existing one
            name = data.get('name', '').strip()
            description = data.get('description', '').strip()
            conditions = data.get('conditions', [])
            rule_id = data.get('rule_id')

            if not name:
                return JsonResponse({'success': False, 'error': 'Rule name is required.'})

            # On update, make sure the new name isn't already in use elsewhere
            if rule_id:
                if Rule.objects.filter(name__iexact=name).exclude(id=rule_id).exists():
                    return JsonResponse({'success': False, 'error': 'A rule with this name already exists.'})
                rule = get_object_or_404(Rule, id=rule_id)
                rule.name = name
                rule.description = description
                rule.conditions = conditions
                rule.save()
            # And on create, reject a name that's already taken
            else:
                if Rule.objects.filter(name__iexact=name).exists():
                    return JsonResponse({'success': False, 'error': 'A rule with this name already exists.'})
                rule = Rule.objects.create(name=name, description=description, conditions=conditions)

            return JsonResponse({'success': True, 'rule_id': rule.id, 'is_update': bool(rule_id)})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    # Plain GET just renders the rules page with everything in the table
    rules = Rule.objects.all()
    return render(request, 'accounts/rules.html', {
        'page': 'rules',
        'rules': rules,
    })
