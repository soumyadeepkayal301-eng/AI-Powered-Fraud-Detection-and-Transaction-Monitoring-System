# The models backing the transaction monitoring system
from django.db import models


class TransactionDetail(models.Model):
    # One row per bank transaction pulled out of the CSV
    acn = models.CharField(max_length=50, verbose_name="Account Number")
    cid = models.CharField(max_length=50, verbose_name="Customer ID")
    sfd = models.CharField(max_length=50, verbose_name="Source of Fund", blank=True, default='')
    aod = models.DateField(verbose_name="Account Opening Date")
    drcr = models.IntegerField(verbose_name="Debit/Credit", choices=[(0, 'Debit'), (1, 'Credit')], default=0)
    channel = models.CharField(max_length=100, verbose_name="Channel", blank=True, default='')
    amount = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="Transaction Amount", default=0)
    occupation = models.CharField(max_length=100, verbose_name="Occupation", blank=True, default='')
    narration = models.TextField(verbose_name="Narration", blank=True, default='')
    transaction_date = models.DateField(verbose_name="Transaction Date", null=True, blank=True)
    gst_import = models.IntegerField(verbose_name="GST Import", default=0)
    is_processed = models.CharField(max_length=1, default='N')  # 'Y' or 'N' — has the rule engine touched this row yet?

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'transaction_details'
        verbose_name = "Transaction Detail"
        verbose_name_plural = "Transaction Details"

    def __str__(self):
        # Show the account number and amount so the admin listing makes sense
        return f"{self.acn} - {self.amount}"


class ConfigSetting(models.Model):
    # Simple key-value store for flipping app features on and off
    key = models.CharField(max_length=100, unique=True)
    value = models.BooleanField(default=False)

    def __str__(self):
        # Something like "data_pulling: True" — easy to read in the admin
        return f"{self.key}: {self.value}"


class Rule(models.Model):
    # The pickable options for condition fields, operators, and AND/OR connectors
    FIELD_CHOICES = [
        ('acn', 'Account Number'),
        ('cid', 'Customer ID'),
        ('sfd', 'Source of Fund'),
        ('aod', 'Account Opening Date'),
        ('drcr', 'Debit/Credit'),
        ('channel', 'Channel'),
        ('amount', 'Transaction Amount'),
        ('occupation', 'Occupation'),
        ('narration', 'Narration'),
        ('transaction_date', 'Transaction Date'),
        ('gst_import', 'GST Import'),
        ('cum_credit_amt', 'Cummulative Credit Amount'),
        ('cum_debit_amt', 'Cummulative Debit Amount'),
    ]
    OPERATOR_CHOICES = [
        ('eq', '='),
        ('neq', '!='),
        ('lt', '<'),
        ('gt', '>'),
        ('lte', '<='),
        ('gte', '>='),
    ]
    LOGIC_CHOICES = [
        ('AND', 'AND'),
        ('OR', 'OR'),
    ]

    # A monitoring rule: a name, an optional description, and a JSON list of conditions
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    conditions = models.JSONField(default=list, blank=True)  # Each entry is one condition dict
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        # Just the name; that's all we usually need to identify a rule
        return self.name


class AlertDetail(models.Model):
    # An alert the rule engine raises when it flags something suspicious
    acn = models.CharField(max_length=50, verbose_name="Account Number")
    cid = models.CharField(max_length=50, verbose_name="Customer ID")
    rule_id = models.IntegerField(verbose_name="Rule ID")
    rule_name = models.CharField(max_length=200, verbose_name="Rule Name")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alert_details'
        verbose_name = "Alert Detail"
        verbose_name_plural = "Alert Details"

    def __str__(self):
        # Account plus the rule that flagged it, all in one line
        return f"{self.acn} - {self.rule_name}"
