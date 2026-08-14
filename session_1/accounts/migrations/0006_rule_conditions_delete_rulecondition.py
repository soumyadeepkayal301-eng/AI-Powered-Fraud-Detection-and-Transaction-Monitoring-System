import json

from django.db import migrations, models


def migrate_conditions(apps, schema_editor):
    # Fold the old condition rows into the new JSON field on the Rule model
    # Before this migration, each rule's conditions lived as separate rows
    # in accounts_rulecondition. We read them all out, group them by rule,
    # and stuff the resulting list of dicts into the rule's conditions field
    # so nothing is lost when we drop the old table.
    with schema_editor.connection.cursor() as cursor:
        cursor.execute(
            "SELECT rule_id, field, operator, value, logic, `order` FROM accounts_rulecondition ORDER BY rule_id, `order`"
        )
        rows = cursor.fetchall()
        rules_conditions = {}
        for rule_id, field, operator, value, logic, order in rows:
            rules_conditions.setdefault(rule_id, []).append({
                'field': field,
                'operator': operator,
                'value': value,
                'logic': logic,
            })
        for rule_id, conditions in rules_conditions.items():
            cursor.execute(
                "UPDATE accounts_rule SET conditions = %s WHERE id = %s",
                [json.dumps(conditions), rule_id]
            )


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0005_alter_rulecondition_field'),
    ]

    operations = [
        migrations.AddField(
            model_name='rule',
            name='conditions',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.RunPython(migrate_conditions, reverse_code=migrations.RunPython.noop),
        migrations.DeleteModel(
            name='RuleCondition',
        ),
    ]
