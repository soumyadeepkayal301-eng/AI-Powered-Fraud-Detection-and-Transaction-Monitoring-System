# Report page — shows an alert summary or full alert list, filterable by date
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from accounts.models import AlertDetail
from django.db.models import Count
from datetime import datetime


@login_required
def report_view(request):
    # Render the report page — a summary count or the full alert list, both filterable by date range
    # Pick the section to show: 'summary' or the full 'report'
    section = request.GET.get('section', 'summary')
    context = {'page': 'report', 'section': section}

    # Read the from/to dates out of the query string
    from_date = request.GET.get('from_date', '')
    to_date = request.GET.get('to_date', '')
    context['from_date'] = from_date
    context['to_date'] = to_date

    # Only filter if we have both ends of the range
    qs = None
    if from_date and to_date:
        try:
            fd = timezone.make_aware(datetime.strptime(from_date, '%Y-%m-%d'))
            td = timezone.make_aware(datetime.strptime(to_date, '%Y-%m-%d'))
            td = td.replace(hour=23, minute=59, second=59)  # Cover the whole of the end day
            qs = AlertDetail.objects.filter(
                created_at__gte=fd,
                created_at__lte=td
            )
        except ValueError:
            pass

    # Summary view: the total count plus a per-rule breakdown
    if section == 'summary':
        alert_count = None
        rule_breakdown = None
        if qs is not None:
            alert_count = qs.count()
            rule_breakdown = qs.values('rule_name').annotate(
                count=Count('id')
            ).order_by('-count')
        context['alert_count'] = alert_count
        context['rule_breakdown'] = rule_breakdown

    # Report view: list every alert within the chosen dates
    elif section == 'report':
        alerts = None
        if qs is not None:
            alerts = qs.order_by('-created_at')
        context['alerts'] = alerts

    return render(request, 'accounts/report.html', context)