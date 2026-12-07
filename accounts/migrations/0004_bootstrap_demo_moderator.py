import os

from django.conf import settings
from django.db import migrations


def add_demo_moderator(apps, schema_editor):
    username = os.environ.get("NEWSHUB_DEMO_MODERATOR_USERNAME", "").strip()
    if not username:
        return

    database = schema_editor.connection.alias
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Group = apps.get_model("auth", "Group")
    users = User.objects.using(database).filter(username__iexact=username)

    if users.count() != 1:
        raise RuntimeError(
            "NEWSHUB_DEMO_MODERATOR_USERNAME must match exactly one NewsHub account."
        )

    group, _ = Group.objects.using(database).get_or_create(name="Moderators")
    users.first().groups.add(group)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_bootstrap_moderator_retry"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(add_demo_moderator, migrations.RunPython.noop),
    ]
