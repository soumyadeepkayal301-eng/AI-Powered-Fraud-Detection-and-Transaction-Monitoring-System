from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0007_alertdetail'),
    ]

    operations = [
        migrations.AddField(
            model_name='transactiondetail',
            name='is_processed',
            field=models.CharField(default='N', max_length=1),
        ),
    ]
