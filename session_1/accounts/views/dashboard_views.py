# Dashboard page — builds the bar and pie charts for alert stats
import matplotlib
matplotlib.use('Agg')  # Charts are rendered server-side, so skip the interactive backend
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
from ..models import AlertDetail


@login_required
def dashboard_view(request):
    # Show the user a 7-day picture of alert activity as charts
    # Look at alerts from the past 7 days
    end_date = timezone.now()
    start_date = end_date - timedelta(days=6)

    # Pull alerts grouped by date and which rule flagged them
    alerts_data = (
        AlertDetail.objects
        .filter(created_at__date__gte=start_date.date())
        .annotate(alert_date=TruncDate('created_at'))
        .values('alert_date', 'rule_name')
        .annotate(count=Count('id'))
        .order_by('alert_date', 'rule_name')
    )

    # Set up the chart grid: 7 days across, one series per rule
    dates = [(start_date + timedelta(days=i)).date() for i in range(7)]
    date_labels = [d.strftime('%Y-%m-%d') for d in dates]
    rule_names = ['GST Refund', 'High Value Credit New Account', 'New Account Followed By ATM Withdrawal']
    colors = ['#e74c3c', '#3498db', '#2ecc71']
    chart_data = {rule: [0] * 7 for rule in rule_names}

    # Fill in the chart values from the query results
    for item in alerts_data:
        ad = item['alert_date']
        if ad is None:
            continue
        date_str = ad.strftime('%Y-%m-%d')
        if date_str in date_labels:
            day_index = date_labels.index(date_str)
            rule_name = item['rule_name']
            if rule_name in chart_data:
                chart_data[rule_name][day_index] = item['count']

    # Draw the grouped bar chart
    fig, ax = plt.subplots(figsize=(10, 5))
    x = range(7)
    bar_width = 0.25
    for i, rule in enumerate(rule_names):
        ax.bar([p + bar_width * i for p in x], chart_data[rule],
               bar_width, label=rule, color=colors[i])
    ax.set_xticks([p + bar_width for p in x])
    ax.set_xticklabels(date_labels, rotation=30, ha='right')
    ax.set_ylabel('Alert Count')
    ax.set_title('Alerts per Day (Last 7 Days)')
    ax.legend()
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    fig.tight_layout()

    # Encode the bar chart as a base64 string for the page
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=100)
    buf.seek(0)
    bar_chart_b64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)

    # Build a pie chart of total alerts per rule
    pie_labels = []
    pie_values = []
    pie_colors = []
    for i, rule in enumerate(rule_names):
        total = sum(chart_data[rule])
        if total > 0:
            pie_labels.append(rule)
            pie_values.append(total)
            pie_colors.append(colors[i])

    if pie_values:
        fig2, ax2 = plt.subplots(figsize=(9, 9))
        ax2.pie(pie_values, labels=pie_labels, colors=pie_colors,
                autopct='%1.1f%%', startangle=90, textprops={'fontsize': 15})
        ax2.set_title('Total Alerts by Rule', fontsize=18)
        fig2.tight_layout()

        # Same base64 treatment for the pie chart
        buf2 = BytesIO()
        fig2.savefig(buf2, format='png', dpi=100)
        buf2.seek(0)
        pie_chart_b64 = base64.b64encode(buf2.read()).decode()
        plt.close(fig2)
    else:
        pie_chart_b64 = None

    # Hand the chart images to the dashboard template
    return render(request, 'accounts/dashboard.html', {
        'page': 'home',
        'bar_chart': bar_chart_b64,
        'pie_chart': pie_chart_b64,
    })
