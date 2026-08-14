# Register our models so they show up in Django's admin
from django.contrib import admin
from .models import TransactionDetail, ConfigSetting, Rule

admin.site.register(TransactionDetail)
admin.site.register(ConfigSetting)
admin.site.register(Rule)
