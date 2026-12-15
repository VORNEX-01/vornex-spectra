# Generated for persisted website-audit progress.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0015_alter_websiteaudit_mobile_screenshot"),
    ]

    operations = [
        migrations.AddField(
            model_name="websiteaudit",
            name="progress",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
